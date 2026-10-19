import pandas as pd
import numpy as np
import pywt
from scipy.optimize import curve_fit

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