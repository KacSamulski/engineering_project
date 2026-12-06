import pandas as pd
import numpy as np

# Import względny - działa niezależnie od tego, czy pakiet jest importowany
# jako `estim_methods` (aplikacja), czy `scr.estim_methods` (Analyzer, notebooki)
from .baselines import _sin_ewma_design_matrix

# ========================================================================
# NOTE:KIEDY DODAJESZ JAKĄŚ METODĘ UŻYJ @register_method('nazwa metody', 'skrócona nazwa metody', tagi)
# Dzięki temu automatycznie mamy spis tego co jest napisane 
# co przyda się do automatycznej analizy
#
#   short_name - krótka nazwa do tytułów wykresów, legend i tabel
#   tags     - lista właściwości z permitted_tags (lista jest po to zeby wiedziec czy to
#               czego potrzebujesz juz jest w formie tagu czy musisz sam go dodac)
#
# Każda metoda dostaje szereg P_t (np.ndarray) i zwraca LTSC_t tej samej długości.
# ========================================================================

#region ===== methods-registry ======
CUSTOM_ESTIMATION_METHODS = {}

permitted_tags = [
                    'robust', 
                    'requires detrending',    #wymaga usunięcia trendu
                    'no denoising',
                    'trend+seasonality'
                  ]

def register_method(display_name, short_name=None, tags:list[str] | None = None):
    def decorator(func):
        func.display_name = display_name
        func.short_name = short_name or display_name
        func.tags = tags or []
        CUSTOM_ESTIMATION_METHODS[display_name] = func
        return func
    return decorator
#endregion

#region ===== sin-EWMA (odporny) ======
# Implementacja: notebooks/sin-ewma.ipynb, wersja nieodporna: baselines.sin_ewma.
# Różnice względem wersji nieodpornej:
#   1. S_t dopasowane metodą IRLS z wagami Tukeya - tygodnie z dużymi resztami
#      (epidemie, COVID) dostają małe albo zerowe wagi,
#   2. reszty przycięte do mediana ± clip·MAD, zanim trafią do EWMA,
#   3. EWMA dwustronna (średnia z przebiegu w przód i w tył) - bez opóźnienia,
#      ale korzysta z przyszłych tygodni, więc nadaje się do analizy wstecznej,
#      a nie do bieżącego monitoringu.

def _mad(x):
    return 1.4826 * np.median(np.abs(x - np.median(x)))


def _tukey_irls(X, y, c, n_iter=50):
    """Odporna regresja liniowa: IRLS z wagami Tukeya (bisquare)."""
    beta = np.linalg.lstsq(X, y, rcond=None)[0]  # start: zwykłe MNK
    w = np.ones_like(y)
    for _ in range(n_iter):
        r = y - X @ beta
        scale = c * _mad(r)
        if scale == 0:  # idealne dopasowanie - nie ma czego ważyć
            break
        u = r / scale
        w = np.where(np.abs(u) < 1, (1 - u**2) ** 2, 0.0)  # wagi Tukeya
        sw = np.sqrt(w)
        new_beta = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
        converged = np.allclose(new_beta, beta, atol=1e-8)
        beta = new_beta
        if converged:
            break
    return beta, w


@register_method('sin-EWMA - odporny (Tukey IRLS)', short_name='sin-EWMA odporny', tags=['robust', 'no denoising', 'trend+seasonality'])
def sin_ewma_robust(data, p=365.2425 / 7, K=2, tukey_c=4.685, clip=2.5, span=52):
    """LTSC_t = exp(S_t + T_t) dla tygodniowego szeregu współczynników zgonów P_t.

    tukey_c - mniejsze = agresywniejsze odrzucanie anomalii przy dopasowaniu S_t,
    clip    - próg przycięcia reszt przed EWMA (w jednostkach MAD),
    span    - gładkość dryfu T_t (52 ~ rok; optimum min max(a, b) na trajektoriach
              z generatora z pandemią, case_study/sin_ewma_span_generator.ipynb).
    """
    y = np.log(np.asarray(data, dtype=float))
    t = np.arange(len(y), dtype=float)
    X = _sin_ewma_design_matrix(t, p, K)

    beta, _ = _tukey_irls(X, y, c=tukey_c)
    S = X @ beta

    R = y - S
    center, spread = np.median(R), clip * _mad(R)
    r = pd.Series(np.clip(R, center - spread, center + spread))

    forward = r.ewm(span=span).mean()
    backward = r[::-1].ewm(span=span).mean()[::-1]
    T = ((forward + backward) / 2).to_numpy()

    return np.exp(S + T)
#endregion

#region ====== Wavelet LTSC ======
@register_method("Wavelet LTSC - odporna (levels: 6)", short_name="Wavelet LTSC odporny (lev: 6)", tags=['robust', 'no denoising'])
def wavelet_ltsc_robust(data: np.ndarray , levels: int=6, max_iter: int=3, threshold_k: float=3.0):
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

    signal_clean = data.astype(float).copy()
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
        
        residuals = data - ltsc

        median_res = np.median(residuals)
        sigma_mad = _mad(residuals) if _mad(residuals) > 0 else 1e-8

        outlier_mask = np.abs(residuals - median_res) > (threshold_k * sigma_mad)
        
        if not np.any(outlier_mask):
            break 
            
        signal_clean[outlier_mask] = ltsc[outlier_mask] + median_res
    return ltsc

@register_method("Wavelet LTSC - odporna (levels: 4)", short_name="Wavelet LTSC odporny (lev: 4)", tags=['robust', 'no denoising'])
def wavelet_ltsc_robust(data: np.ndarray , levels: int=4, max_iter: int=3, threshold_k: float=3.0):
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

    signal_clean = data.astype(float).copy()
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
        
        residuals = data - ltsc

        median_res = np.median(residuals)
        sigma_mad = _mad(residuals) if _mad(residuals) > 0 else 1e-8

        outlier_mask = np.abs(residuals - median_res) > (threshold_k * sigma_mad)
        
        if not np.any(outlier_mask):
            break 
            
        signal_clean[outlier_mask] = ltsc[outlier_mask] + median_res
    return ltsc

@register_method("Wavelet LTSC - odporna (levels: 3)", short_name="Wavelet LTSC odporny (lev: 3)", tags=['robust', 'no denoising'])
def wavelet_ltsc_robust(data: np.ndarray , levels: int=3, max_iter: int=3, threshold_k: float=3.0):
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

    signal_clean = data.astype(float).copy()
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
        
        residuals = data - ltsc

        median_res = np.median(residuals)
        sigma_mad = _mad(residuals) if _mad(residuals) > 0 else 1e-8

        outlier_mask = np.abs(residuals - median_res) > (threshold_k * sigma_mad)
        
        if not np.any(outlier_mask):
            break 
            
        signal_clean[outlier_mask] = ltsc[outlier_mask] + median_res
    return ltsc
#endregion
#region ====== RSC ======
@register_method(
    "RSC - odporna sezonowość (roczna)",
    short_name="RSC (52 tyg.)",
    tags=['robust', 'requires detrending', 'no denoising'],
)
def rsc(data: np.ndarray, period: int = 52) -> np.ndarray:
    """
    Odporny komponent sezonowy (Robust Seasonal Component) oparty na medianie.

    Parametry:
    - data: 1D tablica NumPy z zdetrendowanym szeregiem czasowym (bez prognoz).
    - period: długość cyklu sezonowego w tygodniach (domyślnie 52 = 1 rok; cykl jest cięty co 52 pozycje, bez wyrównania do tygodni ISO, więc po latach z tygodniem 53 faza przesuwa się o 1 tydz.).

    Zwraca:
    - rsc_full: 1D tablica NumPy tej samej długości co `data` ze zrekonstruowaną sezonowością.
    """
    y = np.asarray(data, dtype=float)
    n = len(y)
    full_cycles = n // period

    if full_cycles == 0:
        return np.full(n, np.median(y), dtype=float)

    cycles_data = y[:full_cycles * period].reshape(full_cycles, period)
    medians = np.median(cycles_data, axis=0)

    rsc_full = np.tile(medians, full_cycles)
    remainder = n % period
    if remainder > 0:
        rsc_full = np.concatenate([rsc_full, medians[:remainder]])

    return rsc_full
#endregion
# Rejestruje kombinacje pipeline'u iteracyjnego (dekompozycja × filtr outlierów)
# w CUSTOM_ESTIMATION_METHODS. Import na końcu, bo iterative.py korzysta z rsc.
from . import iterative  # noqa: E402,F401
