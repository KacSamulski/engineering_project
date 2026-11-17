import pandas as pd
import numpy as np
from .baselines import BASELINE_ESTIMATION_METHODS

# ========================================================================
# NOTE:KIEDY DODAJESZ JAKĄŚ METODĘ UŻYJ @register_method('nazwa metody')
# Dzięki temu automatycznie mamy spis tego co jest napisane 
# co przyda się do automatycznej analizy
# ========================================================================

#region ===== methods-registry ======
CUSTOM_ESTIMATION_METHODS = {}

def register_method(display_name):
    def decorator(func):
        CUSTOM_ESTIMATION_METHODS[display_name] = func
        return func
    return decorator
#endregion

def _mad(x):
    return 1.4826 * np.median(np.abs(x - np.median(x)))

@register_method("Wavelet LTSC - odporna", short_name="Wavelet LTSC", robust=True)
def wavelet_ltsc(signal: np.ndarray , levels: int=6, max_iter: int=3, threshold_k: float=3.0):
    """
    Odporna wersja algorytmu Wavelet LTSC (à trous) z iteracyjnym usuwaniem outlierów (MAD).
    
    Parametry:
    - signal: 1D tablica NumPy z danymi szeregu czasowego.
    - levels: poziom dekompozycji (dla danych tygodniowych: 6).
    - max_iter: liczba iteracji korekty odpornej (zazwyczaj 2-3 w zupełności wystarczą).
    - threshold_k: mnożnik MAD definiujący próg odcięcia anomalii (domyślnie 3.0).
    
    Zwraca:
    - ltsc_robust: odporny, wygładzony trend długoterminowy.
    - signal_clean: oczyszczony z wstrząsów sygnał roboczy.
    """

    h0 = np.array([1/16, 1/4, 3/8, 1/4, 1/16], dtype=float)

    signal_clean = signal.astype(float).copy()
    ltsc = None
    
    for i in range(max_iter):
        current_approx = signal_clean.copy()
        for j in range(levels):
            step = 2**j
            dilated_h = np.zeros(len(h0) + (len(h0) - 1) * (step - 1))
            dilated_h[::step] = h0
            pad_len = len(dilated_h) // 2
            padded = np.pad(current_approx, pad_len, mode='reflect')
            current_approx = np.convolve(padded, dilated_h, mode='valid')
        
        ltsc = current_approx
        
        residuals = signal - ltsc

        median_res = np.median(residuals)
        sigma_mad = _mad(residuals) if _mad(residuals) > 0 else 1e-8

        outlier_mask = np.abs(residuals - median_res) > (threshold_k * sigma_mad)
        
        if not np.any(outlier_mask):
            break 
            
        signal_clean[outlier_mask] = ltsc[outlier_mask] + median_res
    return ltsc, signal_clean