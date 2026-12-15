"""Krok 3: kształt, wysokość i częstość fal (grypa) oraz parametry pandemii (COVID).

Do każdego epizodu dopasowywana jest krzywa z generatora:
    rel(t) = c + gamma * shape(t - t0; k, theta)
Uruchomienie (z katalogu głównego repozytorium):
    .venv/bin/python case_study/generator_calibration/03_waves.py
"""
import warnings

import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

from common import MODEL_LABEL, episodes, load_reference_series, relative_excess, wave_shape, wave_widths

warnings.filterwarnings("ignore")

WINDOWS = {
    "grypa 2000": ("1999-12-01", "2000-04-01"), "grypa 2003": ("2003-01-15", "2003-05-01"),
    "grypa 2009": ("2008-11-15", "2009-04-15"), "grypa 2013": ("2012-11-15", "2013-04-15"),
    "grypa 2015": ("2014-12-15", "2015-05-15"), "grypa 2017": ("2016-11-15", "2017-04-15"),
    "grypa 2018": ("2017-12-01", "2018-05-15"), "grypa 2019": ("2018-12-15", "2019-04-30"),
    "grypa 2023": ("2022-11-01", "2023-03-15"), "grypa 2024": ("2023-10-15", "2024-03-15"),
    "grypa 2025": ("2024-11-01", "2025-04-01"), "grypa 2026": ("2025-12-01", "2026-04-15"),
    "COVID jesień 2020": ("2020-08-15", "2021-01-15"),
    "COVID wiosna 2021": ("2021-01-20", "2021-07-15"),
    "COVID jesień 2021": ("2021-08-15", "2022-03-01"),
}


def model(t, g, t0, k, th, c):
    return c + g * wave_shape(t - t0, k, th)


def fit_window(seg: pd.Series):
    tt = np.arange(len(seg), dtype=float)
    yy = seg.to_numpy()
    ip = int(np.argmax(yy))
    best = None
    for k0 in (2, 4, 8):
        for th0 in (1, 2, 4):
            p0 = [yy.max(), max(ip - (k0 - 1) * th0, -5), k0, th0, 0]
            try:
                p, _ = curve_fit(model, tt, yy, p0=p0, maxfev=20000,
                                 bounds=([0, -30, 1.05, 0.1, -0.1], [3, len(tt), 60, 40, 0.1]))
            except RuntimeError:
                continue
            sse = np.sum((model(tt, *p) - yy) ** 2)
            if best is None or sse < best[1]:
                best = (p, sse)
    p, sse = best
    r2 = 1 - sse / np.sum((yy - yy.mean()) ** 2)
    return p, r2


print(f"[{MODEL_LABEL}]")
rel = relative_excess(load_reference_series())

rows = []
for name, (a, z) in WINDOWS.items():
    seg = rel[a:z]
    (g, t0, k, th, c), r2 = fit_window(seg)
    rise, fwhm, _ = wave_widths(k, th, horizon=300, step=0.1)
    rows.append([name, seg.idxmax().date(), g, k, th, rise, fwhm, r2])
fits = pd.DataFrame(rows, columns=["epizod", "szczyt", "gamma", "k", "theta", "tyg. do szczytu", "FWHM", "R2"])
fits = fits.set_index("epizod")
print("=== Dopasowanie kształtu fali generatora do epizodów ===")
print(fits.round(2).to_string())
print("(k = 60 to górna granica dopasowania: fala prawie symetryczna; k i theta osobno są słabo")
print(" identyfikowalne, stabilne są FWHM i amplituda)")

flu = fits[fits.index.str.startswith("grypa")]
covid = fits[fits.index.str.startswith("COVID")]
print(f"\nGrypa: gamma {flu.gamma.min():.2f}-{flu.gamma.max():.2f} (mediana {flu.gamma.median():.2f}), "
      f"FWHM {flu.FWHM.min():.1f}-{flu.FWHM.max():.1f} (mediana {flu.FWHM.median():.1f}) tyg.")
print(f"COVID: gamma {covid.gamma.min():.2f}-{covid.gamma.max():.2f}, "
      f"FWHM {covid.FWHM.min():.1f}-{covid.FWHM.max():.1f} tyg.")

# Częstość fal: wyraźne epizody grypy (>= 3 tyg. powyżej 10%) przed pandemią
pre = rel[rel.index < "2020-01-01"]
flu_eps = [(a, e) for a, e in episodes((pre > 0.10).to_numpy()) if e - a + 1 >= 3]
years = len(pre) / 52.18
print(f"\nWyraźne fale 2000-2019 (>= 3 tyg. powyżej 10%): {len(flu_eps)} w {years:.1f} lat "
      f"= {len(flu_eps) / years:.2f}/rok -> p_wave ~ {len(flu_eps) / len(pre):.4f} na tydzień")

# Pandemia: odstępy między szczytami fal COVID
peaks = pd.to_datetime(covid["szczyt"])
gaps = (peaks.diff().dt.days / 7).dropna()
print("\nSzczyty fal COVID:", ", ".join(str(d.date()) for d in peaks))
print("Odstępy między szczytami (tyg.):", ", ".join(f"{g:.0f}" for g in gaps))

# Sprawdzenie przyjętych zakresów k i theta
rng = np.random.default_rng(1)
check = pd.DataFrame([wave_widths(k, th, horizon=400, step=0.25)
                      for k, th in zip(rng.uniform(5, 15, 3000), rng.uniform(0.6, 1.4, 3000))],
                     columns=["tyg. do szczytu", "FWHM", "czas > 10% szczytu"])
print("\n=== Przyjęte k ~ U(5, 15), theta ~ U(0.6, 1.4): szerokości fal (3000 losowań) ===")
print(check.describe(percentiles=[.05, .5, .95]).round(1).T.to_string())
