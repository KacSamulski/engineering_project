"""Krok 2: parametry linii bazowej i szumu.

Wyznacza: długość szeregu (n), zakres trendu (min_y, max_y), amplitudę sezonowości,
proporcje harmonicznych, sigma i phi szumu AR(1).
Model wybiera zmienna CALIB_MODEL (model_domyslny albo model_domyslny_2, patrz common.py).
Uruchomienie (z katalogu głównego repozytorium):
    .venv/bin/python case_study/generator_calibration/02_baseline_and_noise.py
    CALIB_MODEL=model_domyslny_2 .venv/bin/python case_study/generator_calibration/02_baseline_and_noise.py
"""
import numpy as np
import pandas as pd

from common import MODEL, MODEL_LABEL, PIPELINE_MODELS, fit_reference_baseline, load_reference_series

s = load_reference_series()
fit = fit_reference_baseline(s)
r, quiet, train = fit["log_resid"], fit["quiet"], fit["train"]

print(f"[{MODEL_LABEL}]")
print(f"=== Długość szeregu ===\nn = {len(s)} tygodni (2000-2019: {train.sum()})")

trend = np.exp(fit["log_trend"])
seas = fit["log_seasonality"]
level = fit["baseline"].mean()
print("\n=== Linia bazowa ===")
print(f"średni poziom bazy: {level:.5f}")
print(f"trend: {trend[0]:.5f} -> {trend[-1]:.5f}  (zmiana x{trend[-1] / trend[0]:.3f} na cały szereg)")
if MODEL in PIPELINE_MODELS:
    # Trend z dryfem (EWMA albo wavelet) nie jest monotoniczny - ważny jest zakres, który generator ma pokryć
    i_min, i_max = int(trend.argmin()), int(trend.argmax())
    print(f"zakres trendu: min {trend.min():.5f} ({s.index[i_min].date()}), maks. {trend.max():.5f} "
          f"({s.index[i_max].date()}), maks./min. x{trend.max() / trend.min():.3f}")
print(f"sezonowość (log): min {seas.min():.3f}, maks. {seas.max():.3f}, maks. |.| {np.abs(seas).max():.3f}")
amps = fit["harmonic_amps"]
for h, a in enumerate(amps):
    print(f"  harmoniczna {h + 1}: amplituda {a:.4f} ({a / amps[0]:.2f} pierwszej)")
print(f"amplituda sezonowości w jednostkach bazy: ok. {np.abs(seas).max() * level:.5f}")

annual = s.groupby(s.index.year).mean()
print("\nśrednie roczne względem 2000:")
print((annual / annual.iloc[0]).round(3).to_string())

if MODEL in PIPELINE_MODELS:
    annual_b = pd.Series(fit["baseline"], index=s.index).groupby(s.index.year).mean()
    print("\nśrednie roczne bazy względem 2000:")
    print((annual_b / annual_b.iloc[0]).round(3).to_string())
    out = fit["outliers"]
    print(f"\ntygodnie oznaczone przez histerezę: {out.mean():.1%} wszystkich, "
          f"{out[train].mean():.1%} w latach 2000-2019; pipeline: {fit['pipeline_info']}")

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

if MODEL in PIPELINE_MODELS:
    # Wrażliwość na liczbę iteracji pipeline'u (w projekcie N_ITER = 3, pętla nie zbiega)
    print(f"\n=== Wrażliwość na n_iter pipeline'u ({MODEL_LABEL}) ===")
    for n_iter in (3, 6, 10):
        f = fit_reference_baseline(s, n_iter=n_iter)
        tr = np.exp(f["log_trend"])
        rq_i = pd.Series(np.where(f["quiet"], f["log_resid"], np.nan))
        lag_i = pd.concat([rq_i.shift(1), rq_i], axis=1).dropna()
        print(f"n_iter = {n_iter:2d} (zbiega: {f['pipeline_info']['converged']}): trend {tr.min():.5f} - {tr.max():.5f} "
              f"(x{tr.max() / tr.min():.3f}), sezonowość {np.abs(f['log_seasonality']).max() * f['baseline'].mean():.5f}, "
              f"sigma {np.nanstd(rq_i):.4f}, phi {np.corrcoef(lag_i.iloc[:, 0], lag_i.iloc[:, 1])[0, 1]:.3f}")

print("\n=== Przyjęte wartości domyślne ===")
if MODEL in PIPELINE_MODELS:
    from scr.automated_analysis.presets import PRESETS_ASCII

    P = PRESETS_ASCII[MODEL]

    b, e = P["bgen_gen_kwargs"], P["eps_kwargs"]
    print(f"wyznaczone z danych: min_y = {np.floor(trend.min() * 1e4) / 1e4:.4f}, max_y = {np.ceil(trend.max() * 1e4) / 1e4:.4f} "
          f"(zakres trendu bazy zaokrąglony na zewnątrz do 4 miejsc), seasonality_amp = {np.abs(seas).max() * level:.5f}, "
          f"3. harmoniczna = {amps[2] / amps[0]:.3f} pierwszej, sigma = {sigma:.4f}, phi = {phi:.3f}")
    print(f"presets ({MODEL_LABEL}): n = {len(s)}; min_y = {b['min_y']}, max_y = {b['max_y']}; "
          f"seasonality_amp = {b['seasonality_amp']}; n_harmonics = {b['n_harmonics']}; "
          f"sigma = {e['sigma']}; phi = {e['phi']}")
else:
    print("n = 1383; min_y = 0.0095, max_y = 0.0110 (zakres x1.16 wokół poziomu ~0.0102);")
    print("seasonality_amp = 0.0008 (~0.08 x 0.0102); n_harmonics = 3; sigma = 0.03; phi = 0.4")
