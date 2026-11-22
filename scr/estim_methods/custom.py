import pandas as pd
import numpy as np

# Import względny - działa niezależnie od tego, czy pakiet jest importowany
# jako `estim_methods` (aplikacja), czy `scr.estim_methods` (Analyzer, notebooki)
from .baselines import _sin_ewma_design_matrix, _fit_harmonic_spline_ols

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
                    'multivariate',           #potrzebuje wszystkich szeregów naraz: Analyzer woła func(P, df=..., sex=..., col=...)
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


@register_method('sin-EWMA - odporny (Tukey IRLS)', short_name='sin-EWMA odporny', tags=['robust', 'no denoising'])
def sin_ewma_robust(data, p=365.2425 / 7, K=2, tukey_c=4.685, clip=2.5, span=104):
    """LTSC_t = exp(S_t + T_t) dla tygodniowego szeregu współczynników zgonów P_t.

    tukey_c - mniejsze = agresywniejsze odrzucanie anomalii przy dopasowaniu S_t,
    clip    - próg przycięcia reszt przed EWMA (w jednostkach MAD),
    span    - gładkość dryfu T_t (104 ~ 2 lata).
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
    "RSC - odporna sezonowość (kwartalna)",
    short_name="RSC (13 tyg.)",
    tags=['robust', 'requires detrending', 'no denoising'],
)
def rsc(data: np.ndarray, period: int = 13) -> np.ndarray:
    """
    Odporny komponent sezonowy (Robust Seasonal Component) oparty na medianie.

    Parametry:
    - data: 1D tablica NumPy z zdetrendowanym szeregiem czasowym (bez prognoz).
    - period: długość cyklu sezonowego w tygodniach (domyślnie 13 = 1 kwartał).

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

#region ====== LASSO-DFM ======
# Opis: notes/metody_odpornej_estymacji_w_danych_energetycznych.md (LASSO-DFM),
# implementacja krok po kroku: notebooks/lasso_dfm.ipynb.
# Chou, Yen, Yen (2020); przegląd Peña i Yohai (2026), rozdz. 2.3.2.
#
# Metoda WIELOWYMIAROWA (tag 'multivariate'): outliery wykrywa, porównując grupy wieku
# między sobą, więc Analyzer przekazuje jej całą tabelę danych (df) oraz płeć i kolumnę.
# Panel szeregów:
#   sex = 'm' albo 'f' -> 5 grup wieku × 2 płcie (10 szeregów),
#   sex = 'b'          -> 5 grup wieku dla obu płci łącznie (5 szeregów),
#   col = 'Total.1'    -> dokładany do panelu jako dodatkowy szereg.

LASSO_AGE_COLS = ['0-14.1', '15-64.1', '65-74.1', '75-84.1', '85+.1']


def _soft_threshold(x, lam, only_positive=False):
    """ST(x, lam) = sign(x) * max(|x| - lam, 0); przy only_positive: max(x - lam, 0)."""
    if only_positive:
        return np.maximum(x - lam, 0.0)
    return np.sign(x) * np.maximum(np.abs(x) - lam, 0.0)


def _pca_lowrank(C, r):
    """PCA z normalizacją F'F/N = I_r: średnie kolumn mu, czynniki F (N x r), ładunki P (m x r)."""
    N = C.shape[0]
    mu = C.mean(axis=0)
    U, s, Vt = np.linalg.svd(C - mu, full_matrices=False)
    F = np.sqrt(N) * U[:, :r]
    P = Vt[:r].T * s[:r] / np.sqrt(N)
    return mu, F, P


def _lasso_dfm(X, r=1, delta=None, only_positive=False, max_iter=500, tol=1e-8):
    """min ||X - FP' - J||_F^2 + delta * ||J||_1. Zwraca macierz outlierów J (N x m)."""
    N = X.shape[0]
    if delta is None:
        mu, F, P = _pca_lowrank(X, r)
        delta = (X - mu - F @ P.T).std(axis=0, ddof=1).mean() * np.sqrt(8 * np.log(N))

    J = np.zeros_like(X)
    for _ in range(max_iter):
        mu, F, P = _pca_lowrank(X - J, r)
        J_new = _soft_threshold(X - mu - F @ P.T, delta / 2, only_positive)
        change = np.linalg.norm(J_new - J) / max(np.linalg.norm(J_new), 1e-12)
        J = J_new
        if change < tol:
            break
    return J


def _lasso_panel(df, sex, col):
    """Tabela N x m szeregów do LASSO (kolejność tygodni jak w Analyzer: po Year, Week)
    oraz indeks kolumny docelowej."""
    sexes = ['m', 'f'] if sex in ('m', 'f') else [sex]
    cols = LASSO_AGE_COLS if col in LASSO_AGE_COLS else LASSO_AGE_COLS + [col]

    series, names = [], []
    for s in sexes:
        rows = df[df['Sex'] == s].sort_values(['Year', 'Week'])
        for c in cols:
            series.append(rows[c].to_numpy(dtype=float))
            names.append((s, c))

    if len({len(x) for x in series}) != 1:
        raise ValueError('LASSO-DFM: szeregi różnych płci mają różną liczbę tygodni')
    return np.column_stack(series), names.index((sex, col))


@register_method("OLS + LASSO-DFM - Regresja harmoniczno-splajnowa z wielowymiarowym LASSO",
                 short_name='OLS + LASSO-DFM', tags=['robust', 'no denoising', 'multivariate'])
def baseline_ols_lasso_dfm(data, df=None, sex=None, col=None, r=1, standardize=True,
                           only_positive=False, df_trend=6, period=52.1775):
    """
    Metoda OLS + LASSO-DFM opisana w notebooku lasso_dfm.ipynb.
    Pełny pipeline (na logarytmach współczynników, dla wszystkich szeregów panelu naraz):
    1. Wstępna estymacja OLS -> reszty E_0
    2. LASSO-DFM na resztach (po standaryzacji MAD) -> rzadka macierz outlierów J
    3. Rekonstrukcja oczyszczonych danych: Y_hat_0 + E_0 - J
    4. Ponowna estymacja OLS -> linia bazowa; zwracana dla szeregu (sex, col)

    Uwaga: wspólne szoki (COVID, grypa) dotykające wszystkich grup naraz trafiają do
    czynnika F, a nie do J, więc metoda ich nie usuwa - patrz wnioski w notebooku.
    """
    if df is None or sex is None or col is None:
        raise ValueError('OLS + LASSO-DFM jest metodą wielowymiarową: wymaga df, sex i col '
                         '(Analyzer przekazuje je metodom z tagiem "multivariate")')

    panel, k = _lasso_panel(df, sex, col)
    target = np.asarray(data, dtype=float)
    if panel.shape[0] != len(target) or not np.allclose(panel[:, k], target, equal_nan=True):
        raise ValueError('LASSO-DFM: szereg z panelu nie zgadza się z szeregiem przekazanym metodzie')
    if not np.all(panel > 0):
        raise ValueError('LASSO-DFM: współczynniki muszą być dodatnie (liczymy logarytm)')

    Y = np.log(panel)

    # Krok 1: wstępna linia bazowa i reszty (lstsq liczy wszystkie kolumny naraz)
    Y_hat_0 = _fit_harmonic_spline_ols(Y, df_trend=df_trend, period=period)
    E_0 = Y - Y_hat_0

    # Krok 2: LASSO-DFM na resztach wyrażonych w jednostkach MAD każdego szeregu
    scale = np.array([_mad(e) for e in E_0.T]) if standardize else np.ones(Y.shape[1])
    scale[scale == 0] = 1.0
    J = _lasso_dfm(E_0 / scale, r=r, only_positive=only_positive) * scale

    # Krok 3: rekonstrukcja oczyszczonych danych
    Y_clean = Y_hat_0 + E_0 - J

    # Krok 4: ponowna estymacja linii bazowej
    Y_hat_final = _fit_harmonic_spline_ols(Y_clean, df_trend=df_trend, period=period)
    return np.exp(Y_hat_final[:, k])
#endregion
