"""Krok 5: weryfikacja - statystyki trajektorii z generatora a dane rzeczywiste.

Porównanie 1 (bez pandemii): dane 2000-2019 vs stare ustawienia, wariant pośredni
i obecne wartości domyślne z p_pandemic = 0.
Porównanie 2 (z pandemią): dane 2000-2026 vs obecne wartości domyślne (p_pandemic = 0.8).
Model referencyjny wybiera zmienna CALIB_MODEL (patrz common.py). Dla model_domyslny_2 i _3 tabele
zawierają kalibrację model_domyslny oraz wybraną (parametry z scr/automated_analysis/presets.py)
zestawione z danymi liczonymi względem odpowiedniej bazy.
Uruchomienie (z katalogu głównego repozytorium):
    .venv/bin/python case_study/generator_calibration/05_verify.py
    CALIB_MODEL=model_domyslny_2 .venv/bin/python case_study/generator_calibration/05_verify.py
"""
import numpy as np
import pandas as pd

from common import (MODEL, MODEL_LABEL, MODEL_OLS, fit_reference_baseline, load_reference_series, preset_cfg,
                    relative_excess, simulate, stats)

N_SIM = 300  # trajektorii na kolumnę tabeli (domyślny n_sim w common.simulate)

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
# Zestawy z presets.py: model_domyslny = wartości domyślne w kodzie, model_domyslny_2 = kalibracja
# względem bazy sin-EWMA z histerezą
M1 = preset_cfg("model_domyslny")
M1_NO_PANDEMIC = preset_cfg("model_domyslny", p_pandemic=0.0)
# Wybrany model (dla model_domyslny_2 i _3 to zestaw z presets.py odpowiadający bazie referencyjnej)
M2 = preset_cfg(MODEL) if MODEL != MODEL_OLS else None
M2_NO_PANDEMIC = preset_cfg(MODEL, p_pandemic=0.0) if MODEL != MODEL_OLS else None


s = load_reference_series()
fit_rel = relative_excess(s)
rel_all = fit_rel.to_numpy()
rel_pre = fit_rel[fit_rel.index < "2020-01-01"].to_numpy()
n_pre, n_all = len(rel_pre), len(rel_all)

# Zakres bazy w danych (trend + sezonowość) dla odniesienia
b_ref = fit_reference_baseline(s)["baseline"]

data_pre = pd.Series(stats(rel_pre))
data_pre["baza maks./min."] = b_ref.max() / b_ref.min()
if MODEL == MODEL_OLS:
    table1 = pd.DataFrame({
        "dane 2000-2019": data_pre,
        "stare ustawienia": simulate(n_pre, OLD),
        "wariant A (max_gamma_wave=0.35)": simulate(n_pre, VARIANT_A),
        "obecne (p_pandemic=0)": simulate(n_pre, CURRENT_NO_PANDEMIC),
    })
else:
    table1 = pd.DataFrame({
        "dane 2000-2019": data_pre,
        "model_domyślny (p_pandemic=0)": simulate(n_pre, M1_NO_PANDEMIC),
        f"{MODEL_LABEL} (p_pandemic=0)": simulate(n_pre, M2_NO_PANDEMIC),
    })
print(f"[dane liczone względem bazy: {MODEL_LABEL}]")
print(f"=== Porównanie 1: bez pandemii, n = {n_pre} tygodni, {N_SIM} trajektorii ===")
print(table1.round(3).to_string())

data_all = pd.Series(stats(rel_all))
data_all["baza maks./min."] = b_ref.max() / b_ref.min()
if MODEL == MODEL_OLS:
    table2 = pd.DataFrame({
        "dane 2000-2026": data_all,
        "obecne (p_pandemic=0.8)": simulate(n_all, CURRENT),
    })
else:
    table2 = pd.DataFrame({
        "dane 2000-2026": data_all,
        "model_domyślny (p_pandemic=0.8)": simulate(n_all, M1),
        f"{MODEL_LABEL} (p_pandemic=0.8)": simulate(n_all, M2),
    })
print(f"\n=== Porównanie 2: z pandemią, n = {n_all} tygodni, {N_SIM} trajektorii ===")
print(table2.round(3).to_string())
