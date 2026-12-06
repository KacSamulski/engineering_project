import numpy as np
import pandas as pd
from patsy import dmatrix
from scipy.optimize import minimize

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
BASELINE_ESTIMATION_METHODS = {}

permitted_tags = [
                    'robust', 
                    'requires detrending',    #wymaga usunięcia trendu
                    'no denoising',
                    'trend+seasonality'
                  ]

def register_method(display_name, short_name=None, tags:list[str] | None =None):
    def decorator(func):
        func.display_name = display_name
        func.short_name = short_name or display_name
        func.tags = tags or []
        BASELINE_ESTIMATION_METHODS[display_name] = func
        return func
    return decorator
#endregion

# Nazwa metody zwracającej surowe dane - dla niej Excess jest zawsze 0,
# więc wykres Excess ją pomija
ORG_METHOD_NAME = "ORG - Metoda Oryginalna"

@register_method(ORG_METHOD_NAME, short_name='ORG', tags=None)
def filter_org(data):
    return np.copy(data)

#region ===== sin-EWMA (podstawowy, nieodporny) ======
# Opis: notes/sin_ewma_ltsc.md, implementacja: notebooks/sin_ewma_podstawowy.ipynb

def _sin_ewma_design_matrix(t, p, K):
    cols = [np.ones_like(t), t / p]
    for k in range(1, K + 1):
        cols += [np.sin(2 * np.pi * k * t / p), np.cos(2 * np.pi * k * t / p)]
    return np.column_stack(cols)


def _sin_ewma_fit_parametric(y, p, K):
    t = np.arange(len(y), dtype=float)
    X = _sin_ewma_design_matrix(t, p, K)
    theta = np.linalg.lstsq(X, y, rcond=None)[0]
    return theta, X @ theta


def _ewma(r, span):
    return pd.Series(r).ewm(span=span, adjust=False).mean().to_numpy()


@register_method('sin-EWMA - podstawowy (nieodporny)', short_name='sin-EWMA', tags=['trend+seasonality'])
def sin_ewma(data, p=365.2425 / 7, K=2, span=91):
    """LTSC_t = exp(S_t + T_t) dla tygodniowego szeregu współczynników zgonów P_t.

    S_t - trend liniowy + K harmonicznych o okresie p (MNK na log P_t),
    T_t - EWMA reszt r_t = log P_t - S_t.
    Wersja nieodporna: anomalie (np. COVID) wpływają na S_t i T_t.
    span = 91 - optimum min max(a, b) na trajektoriach z generatora z pandemią
    (case_study/sin_ewma_span_generator.ipynb).
    """
    y = np.log(np.asarray(data, dtype=float))
    _, S = _sin_ewma_fit_parametric(y, p, K)
    T = _ewma(y - S, span)
    return np.exp(S + T)
#endregion

#region ===== Wavelet LTSC (nieodporny) ======
# Opis: notes/wavelet_ltsc.md, wersja odporna: custom.wavelet_ltsc_robust.
# To ten sam algorytm à trous przy max_iter = 1: pojedyncza dekompozycja bez
# korekty outlierów MAD, więc anomalie (np. COVID) wpływają na trend.

@register_method("Wavelet LTSC - podstawowy (nieodporny, levels: 6)", short_name="Wavelet LTSC (lev: 6)", tags=['no denoising'])
def wavelet_ltsc(data: np.ndarray, levels: int = 6):
    """
    Nieodporna wersja Wavelet LTSC (à trous, filtr B3-spline) - odpowiednik
    wavelet_ltsc_robust z max_iter=1 (jedna dekompozycja, bez usuwania outlierów).

    Parametry:
    - data: 1D tablica NumPy z danymi szeregu czasowego.
    - levels: poziom dekompozycji (dla danych tygodniowych: 6).

    Zwraca:
    - ltsc: wygładzony trend długoterminowy (aproksymacja A_J) tej samej długości co data.
    """
    h0 = np.array([1/16, 1/4, 3/8, 1/4, 1/16], dtype=float)

    current_approx = np.asarray(data, dtype=float).copy()
    for j in range(levels):
        step = 2**j
        dilated_h = np.zeros(len(h0) + (len(h0) - 1) * (step - 1))
        dilated_h[::step] = h0
        pad_len = len(dilated_h) // 2
        padded = np.pad(current_approx, pad_len, mode='reflect')
        current_approx = np.convolve(padded, dilated_h, mode='valid')
    return current_approx
#endregion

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

@register_method("OLS - Bazowa regresja harmoniczno-splajnowa", short_name='OLS', tags=['trend+seasonality'])
def baseline_ols_raw(data, df_trend=6, period=52.1775, return_components=False):
    """
    Czysta estymacja OLS bez usuwania outlierów.
    Może posłużyć jako punkt odniesienia do porównania z metodą OLS + RFD.
    """
    Y = np.asarray(data, dtype=float)
    return _fit_harmonic_spline_ols(
        Y, df_trend=df_trend, period=period, return_components=return_components
    )


@register_method("OLS + RFD - Regresja harmoniczno-splajnowa z iteracyjnym RFD", short_name='OLS + RFD', tags=['robust', 'no denoising', 'trend+seasonality'])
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

def _vpt1_preclean_ols(data, percentile=95.0, df_trend=6, period=52.1775):
    """Kroki 1–3 dla wariantów VPT1: wstępny OLS, filtracja reszt VPT1 i rekonstrukcja."""
    Y = np.asarray(data, dtype=float)
    Y_hat_0 = _fit_harmonic_spline_ols(Y, df_trend=df_trend, period=period)
    e_0 = Y - Y_hat_0
    e_0_clean = _clean_residuals_vpt1_one_sided(e_0, percentile=percentile)
    return Y_hat_0 + e_0_clean


@register_method("OLS + VPT1 - Regresja harmoniczno-splajnowa z jednostronnym VPT1", short_name='OLS + VPT1', tags=['robust', 'no denoising', 'trend+seasonality'])
def baseline_ols_vpt(data, percentile=95.0, df_trend=6, period=52.1775, return_components=False):
    """
    Metoda OLS + VPT1 opisana w notebooku VPT.ipynb
    Pełny pipeline:
    1. Wstępna estymacja OLS -> wyznaczenie reszt e_0
    2. Jednostronna filtracja reszt e_0 metodą VPT1 (odcięcie powyżej 95. percentyla)
    3. Rekonstrukcja oczyszczonego szeregu Y_clean
    4. Finalna estymacja trendu i sezonowości na oczyszczonych danych
    """
    Y_clean = _vpt1_preclean_ols(data, percentile=percentile, df_trend=df_trend, period=period)
    return _fit_harmonic_spline_ols(
        Y_clean, df_trend=df_trend, period=period, return_components=return_components
    )


@register_method('OLS + Median (L1) - Regresja medianowa (Autorska)', short_name='robust OLS', tags=['trend+seasonality'])
def baseline_median_l1(data, df_trend=6, period=52.1775, return_components=False):
    """
    Modyfikacja bazowego OLS: Zamiast klasycznej metody najmniejszych kwadratów 
    (minimalizacja normy L2 / średniej), zastosowano minimalizację sumy 
    wartości bezwzględnych (norma L1 / regresja medianowa).
    """
    n = len(data)
    t = np.arange(n)

    trend_spline = np.asarray(dmatrix(f"cr(t, df={df_trend}) - 1", {"t": t}), dtype=float)
    X_trend = np.column_stack([np.ones(n), trend_spline])
    X_season = np.column_stack([
        np.cos(2 * np.pi * t / period),
        np.sin(2 * np.pi * t / period),
        np.cos(4 * np.pi * t / period),
        np.sin(4 * np.pi * t / period)
    ])
    X = np.hstack([X_trend, X_season])

    initial_params, _, _, _ = np.linalg.lstsq(X, data, rcond=None)

    def l1_cost(params):
        residuals = data - (X @ params)
        return np.sum(np.abs(residuals))

    res = minimize(l1_cost, initial_params, method='Powell')
    params = res.x

    n_trend = X_trend.shape[1]
    trend = X_trend @ params[:n_trend]
    seasonality = X_season @ params[n_trend:]
    baseline = trend + seasonality

    if return_components:
        return baseline, trend, seasonality
    return baseline


@register_method("OLS + VPT1 + Median (L1) - Hybrydowa regresja medianowa", short_name='OLS + VPT1 + L1', tags=['robust', 'no denoising', 'trend+seasonality'])
def baseline_ols_vpt_median(data, percentile=95.0, df_trend=6, period=52.1775, return_components=False):
    """
    Hybrydowy wariant łączący filtrację VPT1 z końcową estymacją w normie L1:
    1. Wstępna estymacja OLS -> wyznaczenie reszt e_0
    2. Jednostronna filtracja reszt e_0 metodą VPT1
    3. Rekonstrukcja oczyszczonego szeregu Y_clean
    4. Końcowa estymacja linią bazową w normie L1 (baseline_median_l1)
    """
    Y_clean = _vpt1_preclean_ols(data, percentile=percentile, df_trend=df_trend, period=period)
    return baseline_median_l1(
        Y_clean, df_trend=df_trend, period=period, return_components=return_components
    )
