"""Krok 5: weryfikacja - statystyki trajektorii z generatora a dane rzeczywiste.

Porównanie 1 (bez pandemii): dane 2000-2019 vs stare ustawienia, wariant pośredni
i obecne wartości domyślne z p_pandemic = 0.
Porównanie 2 (z pandemią): dane 2000-2026 vs obecne wartości domyślne (p_pandemic = 0.8).
Uruchomienie (z katalogu głównego repozytorium):
    .venv/bin/python case_study/generator_calibration/05_verify.py
"""
import numpy as np
import pandas as pd

from common import episodes, load_reference_series, relative_excess
from scr.automated_analysis.baseline_gen import BaselineGenerator, trend_functions
from scr.automated_analysis.excess_gen import ExcessGenerator

N_SIM = 300

OLD = dict(
    baseline=dict(min_y=0.05, max_y=0.25, seasonality_amp=0.03),
    excess=dict(p_spike=0.05, min_gamma_spike=0.3, max_gamma_spike=1.0, p_wave=0.003,
                min_gamma_wave=0.3, max_gamma_wave=1.2, min_k=1.1, max_k=10.0,
                min_theta=1.0, max_theta=100.0, p_pandemic=0.0),
    noise=dict(sigma=0.02, phi=0.01),
)
# Wariant pośredni z kalibracji: górny ogon nadwyżki był za ciężki, więc max_gamma_wave obniżono do 0.28
VARIANT_A = dict(baseline={}, excess=dict(max_gamma_wave=0.35, p_pandemic=0.0), noise={})
CURRENT_NO_PANDEMIC = dict(baseline={}, excess=dict(p_pandemic=0.0), noise={})
CURRENT = dict(baseline={}, excess={}, noise={})


def stats(rel: np.ndarray) -> dict:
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


def simulate(n: int, cfg: dict, seed: int = 0) -> pd.Series:
    """Mediana statystyk po N_SIM trajektoriach (nadwyżka względem prawdziwej bazy)."""
    rng = np.random.default_rng(seed)
    bgen = BaselineGenerator(n, trend_functions, seed=seed)
    rows, ratios = [], []
    for _ in range(N_SIM):
        b = bgen.create_baseline(**cfg["baseline"])
        egen = ExcessGenerator(b, rng=rng)
        ex = egen.get_excess(**cfg["excess"])
        y = (b + ex) * np.exp(egen.generate_epsilon(**cfg["noise"]))
        rows.append(stats(y / b - 1))
        ratios.append(b.max() / b.min())
    out = pd.DataFrame(rows).median()
    out["baza maks./min."] = np.median(ratios)
    return out


s = load_reference_series()
fit_rel = relative_excess(s)
rel_all = fit_rel.to_numpy()
rel_pre = fit_rel[fit_rel.index < "2020-01-01"].to_numpy()
n_pre, n_all = len(rel_pre), len(rel_all)

# Zakres bazy w danych (trend + sezonowość) dla odniesienia
from common import fit_reference_baseline  # noqa: E402
b_ref = fit_reference_baseline(s)["baseline"]

data_pre = pd.Series(stats(rel_pre))
data_pre["baza maks./min."] = b_ref.max() / b_ref.min()
table1 = pd.DataFrame({
    "dane 2000-2019": data_pre,
    "stare ustawienia": simulate(n_pre, OLD),
    "wariant A (max_gamma_wave=0.35)": simulate(n_pre, VARIANT_A),
    "obecne (p_pandemic=0)": simulate(n_pre, CURRENT_NO_PANDEMIC),
})
print(f"=== Porównanie 1: bez pandemii, n = {n_pre} tygodni, {N_SIM} trajektorii ===")
print(table1.round(3).to_string())

data_all = pd.Series(stats(rel_all))
data_all["baza maks./min."] = b_ref.max() / b_ref.min()
table2 = pd.DataFrame({
    "dane 2000-2026": data_all,
    "obecne (p_pandemic=0.8)": simulate(n_all, CURRENT),
})
print(f"\n=== Porównanie 2: z pandemią, n = {n_all} tygodni, {N_SIM} trajektorii ===")
print(table2.round(3).to_string())
