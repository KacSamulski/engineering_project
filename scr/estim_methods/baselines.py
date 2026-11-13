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

@register_method('VPT1 - Zmienny próg cenowy')
def filter_vpt1(data, window=30, threshold=3.0):
    series = pd.Series(data)

    rolling_mean = series.rolling(window=window, center=True).mean()
    rolling_std = series.rolling(window=window, center=True).std()

    rolling_mean.bfill(inplace=True); rolling_mean.ffill(inplace=True)
    rolling_std.bfill(inplace=True); rolling_std.ffill(inplace=True)
    
    upper_bound = rolling_mean + threshold * rolling_std
    lower_bound = rolling_mean - threshold * rolling_std
    
    filtered = np.where(series > upper_bound, rolling_mean, series)
    filtered = np.where(filtered < lower_bound, rolling_mean, filtered)
    
    return filtered

@register_method('RFD - rekursywny oparty na różnicach.')
def filter_rfd(data, threshold=3.0):
    filtered = np.copy(data)
    n = len(data)

    diffs = np.diff(data)
    std_diff = np.std(diffs)
    
    for i in range(1, n):
        diff = filtered[i] - filtered[i-1]
        if abs(diff) > threshold * std_diff:
            filtered[i] = filtered[i-1]
            
    return filtered

@register_method('RSC - odporny komponent cenowy')
def calc_rsc_weekly(data):
    n_days = len(data)
    n_weeks = n_days // 7
    truncated_data = data[:n_weeks * 7]
    
    weekly_matrix = truncated_data.reshape((n_weeks, 7))

    robust_seasonal_profile = np.median(weekly_matrix, axis=0)

    rsc_full = np.tile(robust_seasonal_profile, n_weeks)

    remainder = n_days % 7
    if remainder > 0:
        rsc_full = np.concatenate([rsc_full, robust_seasonal_profile[:remainder]])
        
    return rsc_full

@register_method('LTSC - estymacja długoterminowego trendu')
def wavelet_ltsc(data, wavelet='db4', level=5):
    if pywt is None:
        raise ImportError("Library 'pywt' is required for wavelet-based methods.")

    coeffs = pywt.wavedec(data, wavelet, level=level)

    for i in range(1, len(coeffs)):
        coeffs[i] = np.zeros_like(coeffs[i])

    smoothed_data = pywt.waverec(coeffs, wavelet)

    return smoothed_data[:len(data)]

@register_method('sin-EWMA LTSC - parametryczno-sochastyczna')
def sin_ewma_ltsc(data, span=30):
    t = np.arange(len(data))

    def sin_func(t, A, phi, C):
        return A * np.sin(2 * np.pi * t / 365.25 + phi) + C

    popt, _ = curve_fit(sin_func, t, data, p0=[np.std(data), 0, np.mean(data)])

    sin_component = sin_func(t, *popt)

    residuals = data - sin_component

    ewma_residuals = pd.Series(residuals).ewm(span=span, adjust=False).mean().values

    ltsc = sin_component + ewma_residuals
    
    return ltsc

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