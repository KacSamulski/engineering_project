"""Krok 2: parametry linii bazowej i szumu.

Wyznacza: długość szeregu (n), zakres trendu (min_y, max_y), amplitudę sezonowości,
proporcje harmonicznych, sigma i phi szumu AR(1).
Uruchomienie (z katalogu głównego repozytorium):
    .venv/bin/python case_study/generator_calibration/02_baseline_and_noise.py
"""
import numpy as np
import pandas as pd

from common import fit_reference_baseline, load_reference_series

s = load_reference_series()
fit = fit_reference_baseline(s)
beta, X = fit["beta"], fit["X"]
r, quiet, train = fit["log_resid"], fit["quiet"], fit["train"]

print(f"=== Długość szeregu ===\nn = {len(s)} tygodni (2000-2019: {train.sum()})")

trend = np.exp(X[:, :2] @ beta[:2])
seas = X[:, 2:] @ beta[2:]
level = fit["baseline"].mean()
print("\n=== Linia bazowa ===")
print(f"średni poziom bazy: {level:.5f}")
print(f"trend: {trend[0]:.5f} -> {trend[-1]:.5f}  (zmiana x{trend[-1] / trend[0]:.3f} na cały szereg)")
print(f"sezonowość (log): min {seas.min():.3f}, maks. {seas.max():.3f}, maks. |.| {np.abs(seas).max():.3f}")
amp1 = np.hypot(beta[2], beta[3])
for h in range(3):
    a = np.hypot(beta[2 + 2 * h], beta[3 + 2 * h])
    print(f"  harmoniczna {h + 1}: amplituda {a:.4f} ({a / amp1:.2f} pierwszej)")
print(f"amplituda sezonowości w jednostkach bazy: ok. {np.abs(seas).max() * level:.5f}")

annual = s.groupby(s.index.year).mean()
print("\nśrednie roczne względem 2000:")
print((annual / annual.iloc[0]).round(3).to_string())

print("\n=== Szum (log-reszty w spokojnych tygodniach 2000-2019) ===")
rq = pd.Series(np.where(quiet, r, np.nan))
sigma = np.nanstd(rq)
lagged = pd.concat([rq.shift(1), rq], axis=1).dropna()
phi = np.corrcoef(lagged.iloc[:, 0], lagged.iloc[:, 1])[0, 1]
r_train = r[train]
mad = 1.4826 * np.median(np.abs(r_train - np.median(r_train)))
print(f"sigma = {sigma:.4f}")
print(f"phi (AR(1)) = {phi:.3f}")
print(f"sigma z MAD na wszystkich tygodniach 2000-2019 (z małymi falami) = {mad:.4f}")

print("\n=== Przyjęte wartości domyślne ===")
print("n = 1383; min_y = 0.0095, max_y = 0.0110 (zakres x1.16 wokół poziomu ~0.0102);")
print("seasonality_amp = 0.0008 (~0.08 x 0.0102); n_harmonics = 3; sigma = 0.03; phi = 0.4")
