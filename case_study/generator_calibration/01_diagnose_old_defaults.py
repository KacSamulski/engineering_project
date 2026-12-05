"""Krok 1: diagnoza starych ustawień - jak długie były fale generatora w porównaniu z danymi.

Stare domyślne: k ~ U(1.1, 10), theta ~ U(1, 100) tygodni.
Uruchomienie (z katalogu głównego repozytorium):
    .venv/bin/python case_study/generator_calibration/01_diagnose_old_defaults.py
"""
import numpy as np
import pandas as pd

from common import episodes, load_reference_series, relative_excess, wave_widths

OLD_K = (1.1, 10.0)
OLD_THETA = (1.0, 100.0)

rng = np.random.default_rng(0)
ks = rng.uniform(*OLD_K, 5000)
thetas = rng.uniform(*OLD_THETA, 5000)
widths = pd.DataFrame([wave_widths(k, th) for k, th in zip(ks, thetas)],
                      columns=["tyg. do szczytu", "FWHM", "czas > 10% szczytu"])

print("=== Fale ze starymi ustawieniami (5000 losowań, w tygodniach) ===")
print(widths.describe(percentiles=[.05, .25, .5, .75, .95]).round(1).T.to_string())
print(f"P(FWHM <= 12 tyg.) = {(widths['FWHM'] <= 12).mean():.3f}")
print(f"P(FWHM > 52 tyg.)  = {(widths['FWHM'] > 52).mean():.3f}")

s = load_reference_series()
rel = relative_excess(s)
print(f"\n=== Dane POL: {len(s)} tygodni, {s.index.min().date()} - {s.index.max().date()} ===")
for thr in (0.10, 0.20):
    ep = episodes((rel > thr).to_numpy())
    lengths = np.array([e - a + 1 for a, e in ep])
    print(f"\nEpizody nadwyżki > {thr:.0%}: {len(ep)}, długość mediana {np.median(lengths):.0f}, "
          f"maks. {lengths.max()} tyg.")
    for a, e in ep:
        if e - a + 1 >= 3:
            print(f"  {rel.index[a].date()} - {rel.index[e].date()}: {e - a + 1:2d} tyg., "
                  f"szczyt {rel.iloc[a:e + 1].max():.0%}")
