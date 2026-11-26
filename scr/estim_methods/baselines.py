import pandas as pd
import numpy as np
try:
    import pywt
except ImportError:
    pywt = None
from scipy.optimize import curve_fit
from patsy import dmatrix

# ========================================================================
#
# NOTE:KIEDY DODAJESZ JAKĄŚ METODĘ UŻYJ @register_method('nazwa metody')
# Dzięki temu automatycznie mamy spis tego co jest napisane 
# co przyda się do automatycznej analizy
#
# ========================================================================

#region ===== methods-registry ======
BASELINE_ESTIMATION_METHODS = {}

def register_method(display_name):
    def decorator(func):
        BASELINE_ESTIMATION_METHODS[display_name] = func
        return func
    return decorator
#endregion

@register_method("ORG - Metoda Oryginalna")
def filter_org(data):
    return np.copy(data)

#--------------------------------------
# DO METODY RFD
#--------------------------------------

# funkcje pomocnicze (wspólne dla dekompozycji harmoniczno-splajnowej)

def _fit_harmonic_spline_ols(Y, df_trend=6, period=52.1775, return_components=False):
    """
    Dopasowuje model regresji harmoniczno-splajnowej metodą najmniejszych kwadratów (OLS).
    Domyślnie zwraca wyestymowaną linię bazową (trend + sezonowość).
    Jeśli return_components=True, zwraca krotkę: (Y_hat, trend, seasonality).
    """
    N = len(Y)
    t = np.arange(N)

    # Sezonowość: harmoniczne Fouriera (rząd 2)
    cos1 = np.cos(2 * np.pi * t / period)
    sin1 = np.sin(2 * np.pi * t / period)
    cos2 = np.cos(4 * np.pi * t / period)
    sin2 = np.sin(4 * np.pi * t / period)

    # Trend: naturalna funkcja sklejana
    trend_spline = dmatrix(f"cr(t, df={df_trend}) - 1", {"t": t})

    # Złożenie macierzy planu M: [stała, trend, sezonowość]
    M = np.column_stack([np.ones(N), trend_spline, cos1, sin1, cos2, sin2])

    # Estymacja parametrów i wyznaczenie wartości dopasowanych
    beta = np.linalg.lstsq(M, Y, rcond=None)[0]
    Y_hat = M @ beta

    if return_components:
        trend = M[:, :1 + df_trend] @ beta[:1 + df_trend]
        seasonality = M[:, -4:] @ beta[-4:]
        return Y_hat, trend, seasonality

    return Y_hat


def _clean_residuals_rfd_iterative(residuals, threshold=3.0, max_iter=50):
    """
    Iteracyjny filtr RFD (Recursive Filter on Differences) działający na wektorze reszt.
    """
    e_clean = np.copy(residuals)

    for _ in range(max_iter):
        diff = np.diff(e_clean)
        sigma_diff = np.std(diff)
        prog_rfd = threshold * sigma_diff

        spikes = np.where(np.abs(diff) > prog_rfd)[0] + 1
        if len(spikes) == 0:
            break

        for idx in spikes:
            e_clean[idx] = e_clean[idx - 1]

    return e_clean


# główne metody do rejestru aplikacji

@register_method("OLS - Bazowa regresja harmoniczno-splajnowa")
def baseline_ols_raw(data, df_trend=6, period=52.1775, return_components=False):
    """
    Czysta estymacja OLS bez usuwania outlierów.
    Może posłużyć jako punkt odniesienia do porównania z metodą OLS + RFD.
    """
    Y = np.asarray(data, dtype=float)
    return _fit_harmonic_spline_ols(
        Y, df_trend=df_trend, period=period, return_components=return_components
    )


@register_method("OLS + RFD - Regresja harmoniczno-splajnowa z iteracyjnym RFD")
def baseline_ols_rfd(data, threshold=3.0, max_iter=50, df_trend=6, period=52.1775, return_components=False):
    """
    Metoda OLS + RFD opisana w notebooku RFD.ipynb 
    Pełny pipeline:
    1. Wstępna dekompozycja OLS -> wyznaczenie reszt e_0
    2. Iteracyjne czyszczenie reszt e_0 metodą RFD
    3. Rekonstrukcja szeregu Y_clean
    4. Ponowna estymacja linii bazowej OLS na oczyszczonych danych
    """
    Y = np.asarray(data, dtype=float)

    # Krok 1: Wstępna estymacja linii bazowej i reszt
    Y_hat_0 = _fit_harmonic_spline_ols(Y, df_trend=df_trend, period=period)
    e_0 = Y - Y_hat_0

    # Krok 2: Usunięcie anomalii z reszt metodą RFD
    e_0_clean = _clean_residuals_rfd_iterative(e_0, threshold=threshold, max_iter=max_iter)

    # Krok 3: Rekonstrukcja oczyszczonego szeregu
    Y_clean = Y_hat_0 + e_0_clean

    # Krok 4: Finalna estymacja trendu i sezonowości na oczyszczonych danych
    return _fit_harmonic_spline_ols(
        Y_clean, df_trend=df_trend, period=period, return_components=return_components
    )


#--------------------------------------
# DO METODY VPT
#--------------------------------------

# funkcja pomocnicza

def _clean_residuals_vpt1_one_sided(residuals, percentile=95.0):
    """
    Jednostronny filtr kwantylowy VPT1 zaadaptowany do danych umieralności.
    Odcina wyłącznie górne anomalie powyżej zadanego percentyla i zastępuje je zerem.
    """
    e_clean = np.copy(residuals)
    threshold = np.percentile(e_clean, percentile)
    is_spike = e_clean > threshold
    e_clean[is_spike] = 0.0
    return e_clean


# rejestracja metody OLS + VPT1 

@register_method("OLS + VPT1 - Regresja harmoniczno-splajnowa z jednostronnym VPT1")
def baseline_ols_vpt(data, percentile=95.0, df_trend=6, period=52.1775, return_components=False):
    """
    Metoda OLS + VPT1 opisana w notebooku VPT.ipynb
    Pełny pipeline:
    1. Wstępna estymacja OLS -> wyznaczenie reszt e_0
    2. Jednostronna filtracja reszt e_0 metodą VPT1 (odcięcie powyżej 95. percentyla)
    3. Rekonstrukcja oczyszczonego szeregu Y_clean
    4. Finalna estymacja trendu i sezonowości na oczyszczonych danych
    """
    Y = np.asarray(data, dtype=float)

    # Krok 1: Wstępna estymacja linii bazowej i reszt
    Y_hat_0 = _fit_harmonic_spline_ols(Y, df_trend=df_trend, period=period)
    e_0 = Y - Y_hat_0

    # Krok 2: Usunięcie górnych pików z reszt metodą VPT1
    e_0_clean = _clean_residuals_vpt1_one_sided(e_0, percentile=percentile)

    # Krok 3: Rekonstrukcja oczyszczonego szeregu
    Y_clean = Y_hat_0 + e_0_clean

    # Krok 4: Ponowna estymacja linii bazowej OLS na oczyszczonych danych
    return _fit_harmonic_spline_ols(
        Y_clean, df_trend=df_trend, period=period, return_components=return_components
    )

#---------------------------------
#metodia ols mediana
#---------------------------------

import numpy as np
from scipy.optimize import minimize

@register_method('OLS + Median (L1) - Regresja medianowa (Autorska)')
def baseline_median_l1(data, return_components=False):
    """
    Modyfikacja bazowego OLS: Zamiast klasycznej metody najmniejszych kwadratów 
    (minimalizacja normy L2 / średniej), zastosowano minimalizację sumy 
    wartości bezwzględnych (norma L1 / regresja medianowa).
    """
    n = len(data)
    t = np.arange(n)
    period = 52.1775
    
    # 1. Dokładnie ta sama macierz projektowa X co w Twoim bazowym OLS
    X_trend = np.column_stack([
        np.ones_like(t),
        t / n,
        (t / n) ** 2
    ])
    X_season = np.column_stack([
        np.cos(2 * np.pi * t / period),
        np.sin(2 * np.pi * t / period),
        np.cos(4 * np.pi * t / period),
        np.sin(4 * np.pi * t / period)
    ])
    X = np.hstack([X_trend, X_season])
    
    # 2. Punkt startowy z klasycznego OLS (dla szybkiej zbieżności optymalizatora)
    initial_params, _, _, _ = np.linalg.lstsq(X, data, rcond=None)
    
    # 3. Funkcja celu oparta na normie L1 (odpowiednik mediany / absolutnych odchyłek)
    def l1_cost(params):
        residuals = data - (X @ params)
        return np.sum(np.abs(residuals))
        
    # Optymalizacja numeryczna minimalizująca sumę modułów reszt
    res = minimize(l1_cost, initial_params, method='Powell')
    params = res.x
    
    # 4. Rekonstrukcja składowych trendu i sezonowości
    trend_params = params[:3]
    seas_params = params[3:]
    
    trend = X_trend @ trend_params
    seasonality = X_season @ seas_params
    baseline = trend + seasonality
    
    if return_components:
        return baseline, trend, seasonality
    return baseline

#--------------------------------------
# AUTORSKA METODA: OLS + VPT + Median (L1)
#--------------------------------------

@register_method("OLS + VPT + Median (Autorska)")
def baseline_ols_vpt_median(data, percentile=95.0, df_trend=6, period=52.1775, return_components=False):
    """
    Autorska hybryda:
    1. Wstępna estymacja OLS -> wyznaczenie reszt e_0
    2. Jednostronna filtracja reszt e_0 metodą VPT1 (odcięcie powyżej 95. percentyla)
    3. Rekonstrukcja oczyszczonego szeregu Y_clean
    4. ZAMIAST DRUGIEGO OLS: Finalna estymacja trendu i sezonowości za pomocą 
       odpornej regresji medianowej (L1) na oczyszczonych danych.
    """
    Y = np.asarray(data, dtype=float)
    n = len(Y)
    t = np.arange(n)

    # Krok 1: Wstępna estymacja linii bazowej i reszt (zwykłe OLS)
    Y_hat_0 = _fit_harmonic_spline_ols(Y, df_trend=df_trend, period=period)
    e_0 = Y - Y_hat_0

    # Krok 2: Usunięcie górnych pików z reszt metodą VPT1
    e_0_clean = _clean_residuals_vpt1_one_sided(e_0, percentile=percentile)

    # Krok 3: Rekonstrukcja oczyszczonego szeregu
    Y_clean = Y_hat_0 + e_0_clean

    # Krok 4: Finalna estymacja MEDIANOWA (L1) na oczyszczonych danych
    # (Budujemy macierz planu M dokładnie tak samo jak w OLS)
    from patsy import dmatrix
    from scipy.optimize import minimize

    trend_spline = dmatrix("cr(t, df=df_trend) - 1", {"t": t})
    cos1 = np.cos(2 * np.pi * t / period)
    sin1 = np.sin(2 * np.pi * t / period)
    cos2 = np.cos(4 * np.pi * t / period)
    sin2 = np.sin(4 * np.pi * t / period)
    M = np.column_stack([np.ones(n), trend_spline, cos1, sin1, cos2, sin2])

    # Punkt startowy z OLS na oczyszczonych danych dla szybkiej zbieżności
    beta_init = np.linalg.lstsq(M, Y_clean, rcond=None)[0]

    # Funkcja kosztu L1
    def l1_cost(params):
        residuals = Y_clean - (M @ params)
        return np.sum(np.abs(residuals))

    # Optymalizacja numeryczna (regresja medianowa)
    res = minimize(l1_cost, beta_init, method='Powell')
    params = res.x

    # Rozbicie na składowe (trend i sezonowość)
    # Pierwsze kolumny po stałej to trend_spline, a ostatnie 4 to Fouriery
    n_trend_cols = 1 + trend_spline.shape[1]
    trend_params = params[:n_trend_cols]
    seas_params = params[n_trend_cols:]

    X_trend_part = np.column_stack([np.ones(n), trend_spline])
    X_season_part = np.column_stack([cos1, sin1, cos2, sin2])

    trend = X_trend_part @ trend_params
    seasonality = X_season_part @ seas_params
    baseline = trend + seasonality

    if return_components:
        return baseline, trend, seasonality
    return baseline