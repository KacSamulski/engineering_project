"""Krok 4: krótkie piki (1-2 tygodnie) - częstość i wysokość.

Pik to epizod, w którym log-nadwyżka przekracza 0.09 (ok. 3 sigma szumu) przez 1-2 tygodnie.
Uruchomienie (z katalogu głównego repozytorium):
    .venv/bin/python case_study/generator_calibration/04_spikes.py
"""
import numpy as np

from common import episodes, load_reference_series, relative_excess

THRESHOLD = 0.09

rel = relative_excess(load_reference_series())
lr = np.log1p(rel)
eps = episodes((lr > THRESHOLD).to_numpy())
short = [(a, e) for a, e in eps if e - a + 1 <= 2]

print(f"Epizody log-nadwyżki > {THRESHOLD}: {len(eps)}, w tym krótkich (1-2 tyg.): {len(short)}")
for a, e in short:
    print(f"  {rel.index[a].date()}  {e - a + 1} tyg.  szczyt {rel.iloc[a:e + 1].max():.0%}  "
          f"miesiąc {rel.index[a].month}")

amps = np.array([rel.iloc[a:e + 1].max() for a, e in short])
months = np.array([rel.index[a].month for a, _ in short])
print(f"\nwysokość: mediana {np.median(amps):.3f}, zakres {amps.min():.3f}-{amps.max():.3f}")
print(f"lato (VI-VIII): {np.isin(months, [6, 7, 8]).sum()}, przełom roku (XII-I): {np.isin(months, [12, 1]).sum()}")
print(f"częstość: {len(short) / len(rel):.4f} na tydzień")
print("\nPrzyjęto p_spike = 0.02, gamma_spike 0.05-0.20: obserwowana wysokość zawiera szum,")
print("a piki mniejsze niż próg nie są tu widoczne, więc zakres jest przesunięty w dół.")
