"""Wspólne elementy skryptów kalibracji generatora (baza referencyjna, nadwyżka, kształt fali).

Szereg referencyjny: STMF dla Polski, rate_Total, obie płcie (b), 2000-2026.

Kalibrację można wykonać względem trzech baz referencyjnych; wybiera ją zmienna środowiskowa
CALIB_MODEL (domyślnie model_domyslny):
  model_domyslny   - odporny OLS (trend liniowy + 3 harmoniczne, log(y), tylko lata 2000-2019),
  model_domyslny_2 - sin-EWMA z histerezą (iteracyjny pipeline z projektu, cały szereg 2000-2026),
  model_domyslny_3 - Wavelet 6 + RSC z histerezą (jak wyżej, inna dekompozycja).
Wyniki zapisują run_model_domyslny_2.sh i run_model_domyslny_3.sh do outputs/model_domyslny_N/;
wyniki model_domyslny są w outputs/.
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scr.preprocessing.load import get_series, load_stmf  # noqa: E402

WEEKLY_YEAR_PERIOD = 365.2425 / 7
PRE_COVID_END = "2020-01-01"

MODEL_OLS = "model_domyslny"
MODEL_SIN_EWMA_HYST = "model_domyslny_2"
MODEL_WAVELET_RSC_HYST = "model_domyslny_3"
PIPELINE_MODELS = (MODEL_SIN_EWMA_HYST, MODEL_WAVELET_RSC_HYST)  # bazy z pipeline'u iteracyjnego projektu
MODEL = os.environ.get("CALIB_MODEL", MODEL_OLS).replace("ś", "s")
if MODEL not in (MODEL_OLS, *PIPELINE_MODELS):
    raise SystemExit(f"CALIB_MODEL musi być jednym z {(MODEL_OLS, *PIPELINE_MODELS)}, jest {MODEL!r}")
# Etykiety do wyświetlania
MODEL_LABELS = {MODEL_OLS: "model_domyślny", MODEL_SIN_EWMA_HYST: "model_domyślny_2",
                MODEL_WAVELET_RSC_HYST: "model_domyślny_3"}
MODEL_LABEL = MODEL_LABELS[MODEL]


def load_reference_series() -> pd.Series:
    """Tygodniowy współczynnik zgonów (rate_Total, obie płcie) z indeksem dat."""
    return get_series(load_stmf(), sex="b", age="Total", kind="rate")


def design_matrix(n: int, n_harmonics: int = 3) -> np.ndarray:
    """Stała, trend liniowy na [0, 1) i n_harmonics par sin/cos o okresie roku."""
    t = np.arange(n)
    cols = [np.ones(n), t / n]
    for h in range(1, n_harmonics + 1):
        cols += [np.sin(2 * np.pi * h * t / WEEKLY_YEAR_PERIOD), np.cos(2 * np.pi * h * t / WEEKLY_YEAR_PERIOD)]
    return np.column_stack(cols)


def _harmonic_amplitudes(beta_harmonics: np.ndarray) -> np.ndarray:
    """Amplitudy kolejnych harmonicznych z par współczynników (sin, cos)."""
    return np.hypot(beta_harmonics[0::2], beta_harmonics[1::2])


def fit_reference_baseline(s: pd.Series, **kwargs):
    """Baza referencyjna wybranego modelu (CALIB_MODEL).

    Wspólne klucze wyniku: baseline (B_t), log_resid (log y - log B), train (maska 2000-2019),
    quiet (maska tygodni "spokojnych", z których liczony jest szum),
    log_trend i log_seasonality (log B = log_trend + log_seasonality),
    harmonic_amps (amplitudy 3 harmonicznych w log_seasonality).
    """
    if MODEL == MODEL_SIN_EWMA_HYST:
        return fit_reference_baseline_sin_ewma_hysteresis(s, **kwargs)
    if MODEL == MODEL_WAVELET_RSC_HYST:
        return fit_reference_baseline_wavelet_rsc_hysteresis(s, **kwargs)
    return fit_reference_baseline_ols(s, **kwargs)


def fit_reference_baseline_sin_ewma_hysteresis(s: pd.Series, n_iter: int = 3):
    """Baza referencyjna model_domyślny_2: sin-EWMA z histerezą (iteracyjny pipeline projektu).

    To ta sama metoda co 'Iteracyjny - sin-EWMA + Histereza' w scr/estim_methods/iterative.py
    (sin-EWMA nieodporny, K = 2, span = 91; histereza (k_high, k_low) = (2,25; 0,25); n_iter = 3),
    zastosowana do całego szeregu 2000-2026 - bez wyłączania COVID z dopasowania, bo filtr
    ma go usunąć sam. Tygodnie oznaczone przez filtr w ostatnim przebiegu pętli to nadwyżki,
    reszta (w latach 2000-2019) to tygodnie "spokojne" do oszacowania szumu.

    Dodatkowy klucz: outliers (maska tygodni oznaczonych przez histerezę).
    """
    return _fit_reference_pipeline(s, "sin-EWMA", n_iter=n_iter, smooth_trend=False)


def fit_reference_baseline_wavelet_rsc_hysteresis(s: pd.Series, n_iter: int = 3):
    """Baza referencyjna model_domyślny_3: Wavelet 6 + RSC z histerezą (pipeline iteracyjny projektu).

    Jak model_domyślny_2, ale dekompozycja to nieodporny Wavelet LTSC (6 poziomów) + RSC (mediana
    profilu rocznego, okres 52 tygodnie). Bez filtra taka baza wchłania COVID (sigma szumu 0,050
    wobec 0,032 z histerezą), dlatego filtr jest taki sam jak w model_domyslny_2.
    Trend jest wygładzony 53-tygodniową średnią kroczącą, bo RSC zostawia w "reszcie po harmonicznych"
    szczegóły roczne, które nie są trendem.
    """
    return _fit_reference_pipeline(s, "Wavelet 6 + RSC", n_iter=n_iter, smooth_trend=True)


def _fit_reference_pipeline(s: pd.Series, decomposition: str, n_iter: int, smooth_trend: bool):
    """Baza z pipeline'u iteracyjnego `decomposition | Histereza` na całym szeregu."""
    from scr.estim_methods.iterative import DECOMPOSITIONS, IterativePipeline
    from scr.estim_methods.outlier_filters import filter_hysteresis

    y = s.to_numpy()
    pipeline = IterativePipeline(DECOMPOSITIONS[decomposition], filter_hysteresis, n_iter=n_iter)
    baseline, outliers = pipeline.run(y)
    baseline = np.asarray(baseline, dtype=float)
    train = np.asarray(s.index < PRE_COVID_END)

    # log B = trend + sezonowość: sezonowość to część harmoniczna regresji log B na
    # wielomian 5. stopnia (trend nieliniowy) i 3 harmoniczne roku.
    log_b = np.log(baseline)
    n = len(y)
    t = np.arange(n)
    poly = np.column_stack([(t / n) ** d for d in range(6)])
    harm = []
    for h in range(1, 4):
        harm += [np.sin(2 * np.pi * h * t / WEEKLY_YEAR_PERIOD), np.cos(2 * np.pi * h * t / WEEKLY_YEAR_PERIOD)]
    X = np.column_stack([poly, *harm])
    beta = np.linalg.lstsq(X, log_b, rcond=None)[0]
    log_seasonality = X[:, 6:] @ beta[6:]
    log_trend = log_b - log_seasonality
    if smooth_trend:
        log_trend = np.log(pd.Series(np.exp(log_trend)).rolling(53, center=True, min_periods=27).mean().to_numpy())
    return {
        "baseline": baseline,
        "log_resid": np.log(y) - log_b,
        "train": train,
        "quiet": train & ~outliers,
        "outliers": outliers,
        "log_trend": log_trend,
        "log_seasonality": log_seasonality,
        "harmonic_amps": _harmonic_amplitudes(beta[6:]),
        "pipeline_info": dict(pipeline.last_run_info),
    }


def fit_reference_baseline_ols(s: pd.Series, n_iter: int = 15):
    """Odporna baza referencyjna w skali logarytmicznej (model_domyślny).

    log(y) = trend liniowy + 3 harmoniczne, dopasowane tylko na latach 2000-2019.
    Iteracyjnie odrzucane są tygodnie z resztą > 2 sd (nadwyżki: grypa, upały)
    i < -3 sd, aby baza nie była podciągana przez epidemie.

    Zwraca słownik: baseline (B_t), beta, X, log_resid, train (maska 2000-2019),
    quiet (maska tygodni "spokojnych", użytych w ostatniej iteracji) oraz wspólne
    klucze log_trend, log_seasonality, harmonic_amps (patrz fit_reference_baseline).
    """
    y = s.to_numpy()
    X = design_matrix(len(y))
    train = np.asarray(s.index < PRE_COVID_END)
    ly = np.log(y)
    quiet = train.copy()
    for _ in range(n_iter):
        beta = np.linalg.lstsq(X[quiet], ly[quiet], rcond=None)[0]
        r = ly - X @ beta
        sd = np.std(r[quiet])
        quiet = train & (r < 2 * sd) & (r > -3 * sd)
    baseline = np.exp(X @ beta)
    return {
        "baseline": baseline,
        "beta": beta,
        "X": X,
        "log_resid": ly - np.log(baseline),
        "train": train,
        "quiet": quiet,
        "log_trend": X[:, :2] @ beta[:2],
        "log_seasonality": X[:, 2:] @ beta[2:],
        "harmonic_amps": _harmonic_amplitudes(beta[2:]),
    }


def relative_excess(s: pd.Series) -> pd.Series:
    """Nadwyżka względna y / B - 1 względem bazy referencyjnej."""
    fit = fit_reference_baseline(s)
    return pd.Series(s.to_numpy() / fit["baseline"] - 1, index=s.index, name="rel_excess")


def wave_shape(x: np.ndarray, k: float, theta: float) -> np.ndarray:
    """Kształt fali z ExcessGenerator._wave_curve (szczyt = 1 po (k-1)*theta)."""
    out = np.zeros_like(x, dtype=float)
    m = x > 0
    out[m] = np.exp((k - 1) * np.log(x[m] / ((k - 1) * theta)) + (k - 1) - x[m] / theta)
    return out


def wave_widths(k: float, theta: float, horizon: float = 20000, step: float = 0.25):
    """(tygodnie do szczytu, FWHM, czas powyżej 10% szczytu) dla fali o danych k, theta."""
    x = np.arange(0, horizon, step)
    f = wave_shape(x, k, theta)
    above50, above10 = x[f >= 0.5], x[f >= 0.1]
    fwhm = np.ptp(above50) if above50.size else 0.0
    dur10 = np.ptp(above10) if above10.size else 0.0
    return (k - 1) * theta, fwhm, dur10


def episodes(mask) -> list[tuple[int, int]]:
    """Ciągłe przedziały (start, koniec włącznie), w których mask jest prawdą."""
    out, start = [], None
    for i, v in enumerate(mask):
        if v and start is None:
            start = i
        if not v and start is not None:
            out.append((start, i - 1))
            start = None
    if start is not None:
        out.append((start, len(mask) - 1))
    return out


def preset_cfg(name: str, **excess_overrides) -> dict:
    """Parametry generatora z scr/automated_analysis/presets.py w formacie simulate()."""
    from scr.automated_analysis.presets import PRESETS_ASCII

    p = PRESETS_ASCII[name]
    return dict(baseline=dict(p["bgen_gen_kwargs"]),
                excess={**p["egen_gen_kwargs"], **excess_overrides},
                noise=dict(p["eps_kwargs"]))


def stats(rel: np.ndarray) -> dict:
    """Statystyki nadwyżki względnej (y / B - 1) jednej trajektorii albo danych."""
    lr = np.log1p(rel)
    e10 = [e - a + 1 for a, e in episodes(rel > 0.10)] or [0]
    e20 = [e - a + 1 for a, e in episodes(rel > 0.20)] or [0]
    return {
        "mediana": np.median(rel),
        "90. percentyl": np.quantile(rel, 0.90),
        "99. percentyl": np.quantile(rel, 0.99),
        "maksimum": rel.max(),
        "tyg. > 10%": (rel > 0.10).mean(),
        "tyg. > 20%": (rel > 0.20).mean(),
        "autokorelacja lag 1": np.corrcoef(lr[:-1], lr[1:])[0, 1],
        "epizody >10% / 1000 tyg.": 1000 * len([x for x in e10 if x > 0]) / len(rel),
        "epizody >10% (>=3 tyg.) / 1000 tyg.": 1000 * sum(x >= 3 for x in e10) / len(rel),
        "najdłuższy epizod >10%": max(e10),
        "najdłuższy epizod >20%": max(e20),
    }


def simulate(n: int, cfg: dict, seed: int = 0, n_sim: int = 300) -> pd.Series:
    """Mediana statystyk po n_sim trajektoriach (nadwyżka względem prawdziwej bazy generatora).

    cfg: słownik z kluczami baseline / excess / noise (argumenty create_baseline,
    get_excess i generate_epsilon).
    """
    from scr.automated_analysis.baseline_gen import BaselineGenerator, trend_functions
    from scr.automated_analysis.excess_gen import ExcessGenerator

    rng = np.random.default_rng(seed)
    bgen = BaselineGenerator(n, trend_functions, seed=seed)
    rows, ratios = [], []
    for _ in range(n_sim):
        b = bgen.create_baseline(**cfg["baseline"])
        egen = ExcessGenerator(b, rng=rng)
        ex = egen.get_excess(**cfg["excess"])
        y = (b + ex) * np.exp(egen.generate_epsilon(**cfg["noise"]))
        rows.append(stats(y / b - 1))
        ratios.append(b.max() / b.min())
    out = pd.DataFrame(rows).median()
    out["baza maks./min."] = np.median(ratios)
    return out
