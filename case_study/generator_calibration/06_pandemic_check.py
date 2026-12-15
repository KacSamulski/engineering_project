"""Krok 6: sprawdzenie składnika pandemicznego generatora z wartościami domyślnymi.

Porównuje wygenerowane serie fal pandemicznych z falami COVID w Polsce
(3 fale, odstępy szczytów 22 i 35 tygodni; wysokość szczytów i długość epizodu zależą od bazy:
model_domyslny - szczyty 64-89% bazy, epizod wrzesień 2020 - kwiecień 2022,
model_domyslny_2 - szczyty 58-86% bazy, epizod wrzesień 2020 - luty 2022).
Parametry generatora: model_domyslny = wartości domyślne w kodzie, model_domyslny_2 = presets.py.
Uruchomienie (z katalogu głównego repozytorium):
    .venv/bin/python case_study/generator_calibration/06_pandemic_check.py
    CALIB_MODEL=model_domyslny_2 .venv/bin/python case_study/generator_calibration/06_pandemic_check.py
"""
import numpy as np

from common import MODEL, MODEL_LABEL, MODEL_OLS, preset_cfg

from scr.automated_analysis.baseline_gen import DEFAULT_N, BaselineGenerator
from scr.automated_analysis.excess_gen import ExcessGenerator

N_SIM = 500

cfg = preset_cfg(MODEL)
TARGET = {  # wartości z danych dla danej bazy referencyjnej (03_waves.py, 01_diagnose_old_defaults.py)
    MODEL_OLS: dict(gamma="0.64-0.89", length="2020-09-14 - 2022-04-04, ok. 81"),
    "model_domyslny_2": dict(gamma="0.58-0.86", length="2020-09-14 - 2022-02-21, ok. 75"),
    "model_domyslny_3": dict(gamma="0.56-0.84", length="2020-10-05 - 2022-02-21, ok. 72"),
}[MODEL]
print(f"[{MODEL_LABEL}]")

baseline = BaselineGenerator(DEFAULT_N, seed=1).create_baseline(**cfg["baseline"])
rng = np.random.default_rng(0)
peaks, n_peaks, gaps, lengths = [], [], [], []
for _ in range(N_SIM):
    egen = ExcessGenerator(baseline, rng=rng)
    egen.get_excess(**{**cfg["excess"], "p_pandemic": 1.0})
    if egen.pandemic_period is None:
        continue
    pand = egen.components["pandemic"] / baseline
    pk = [t for t in range(1, len(pand) - 1) if pand[t] >= pand[t - 1] and pand[t] > pand[t + 1] and pand[t] > 0.2]
    peaks += list(pand[pk])
    n_peaks.append(len(pk))
    gaps += list(np.diff(pk))
    start, end = egen.pandemic_period
    lengths.append(end - start + 1)

print(f"=== Pandemia z wartościami domyślnymi ({N_SIM} trajektorii, p_pandemic = 1) ===")
print(f"szczyty fal (x baza): {min(peaks):.2f}-{max(peaks):.2f}, mediana {np.median(peaks):.2f}   [COVID: {TARGET['gamma']}]")
counts = np.bincount(n_peaks)
print("liczba widocznych szczytów:", {i: int(c) for i, c in enumerate(counts) if c}, "  [COVID: 3]")
print(f"odstępy szczytów (tyg.): mediana {np.median(gaps):.0f}, zakres {min(gaps)}-{max(gaps)}   [COVID: 22, 35]")
print(f"długość okresu pandemii (tyg.): mediana {np.median(lengths):.0f}, zakres {min(lengths)}-{max(lengths)}"
      f"   [COVID: {TARGET['length']}]")

rng = np.random.default_rng(1)
hits = 0
for _ in range(1000):
    egen = ExcessGenerator(baseline, rng=rng)
    egen.get_excess(**cfg["excess"])
    hits += egen.pandemic_period is not None
print(f"\nudział trajektorii z pandemią przy domyślnym p_pandemic: {hits / 1000:.3f}")
