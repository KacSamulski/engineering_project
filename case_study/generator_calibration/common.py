"""Wspólne elementy skryptów kalibracji generatora (baza referencyjna, nadwyżka, kształt fali).

Szereg referencyjny: STMF dla Polski, rate_Total, obie płcie (b), 2000-2026.
"""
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


def fit_reference_baseline(s: pd.Series, n_iter: int = 15):
    """Odporna baza referencyjna w skali logarytmicznej.

    log(y) = trend liniowy + 3 harmoniczne, dopasowane tylko na latach 2000-2019.
    Iteracyjnie odrzucane są tygodnie z resztą > 2 sd (nadwyżki: grypa, upały)
    i < -3 sd, aby baza nie była podciągana przez epidemie.

    Zwraca słownik: baseline (B_t), beta, X, log_resid, train (maska 2000-2019),
    quiet (maska tygodni "spokojnych", użytych w ostatniej iteracji).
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
