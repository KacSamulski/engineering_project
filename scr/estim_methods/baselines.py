import numpy as np
import pandas as pd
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

# short_name - krótka nazwa do tytułów wykresów, legend i tabel
# robust     - True dla metod odpornych na anomalie (np. COVID)
# Każda metoda dostaje szereg P_t (np.ndarray) i zwraca LTSC_t tej samej długości.
def register_method(display_name, short_name=None, robust=False):
    def decorator(func):
        func.display_name = display_name
        func.short_name = short_name or display_name
        func.robust = robust
        BASELINE_ESTIMATION_METHODS[display_name] = func
        return func
    return decorator
#endregion

# Nazwa metody zwracającej surowe dane - dla niej Excess jest zawsze 0,
# więc wykres Excess ją pomija
ORG_METHOD_NAME = "ORG - Metoda Oryginalna"

@register_method(ORG_METHOD_NAME, short_name='ORG')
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


@register_method('sin-EWMA - podstawowy (nieodporny)', short_name='sin-EWMA', robust=False)
def sin_ewma(data, p=365.2425 / 7, K=2, span=104, return_components=False):
    """LTSC_t = exp(S_t + T_t) dla tygodniowego szeregu współczynników zgonów P_t.

    S_t - trend liniowy + K harmonicznych o okresie p (MNK na log P_t),
    T_t - EWMA reszt r_t = log P_t - S_t.
    Wersja nieodporna: anomalie (np. COVID) wpływają na S_t i T_t.

    return_components=True zwraca (LTSC, trend, sezonowość) w skali poziomów:
    trend = exp(stała + trend liniowy + T_t), sezonowość = LTSC - trend.
    """
    y = np.log(np.asarray(data, dtype=float))
    theta, S = _sin_ewma_fit_parametric(y, p, K)
    T = _ewma(y - S, span)
    ltsc = np.exp(S + T)
    if return_components:
        t = np.arange(len(y), dtype=float)
        trend = np.exp(theta[0] + theta[1] * t / p + T)
        return ltsc, trend, ltsc - trend
    return ltsc
#endregion

#region ===== sin-EWMA (odporny) ======
# Implementacja: notebooks/sin-ewma.ipynb

def _mad(x):
    return 1.4826 * np.median(np.abs(x - np.median(x)))


def _sin_ewma_robust_fit(X, y, c, n_iter=50):
    """IRLS z wagami Tukeya (biweight)."""
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    for _ in range(n_iter):
        r = y - X @ beta
        scale = c * _mad(r)
        if scale == 0:  # idealne dopasowanie - nie ma czego ważyć
            break
        u = r / scale
        w = np.where(np.abs(u) < 1, (1 - u**2) ** 2, 0.0)
        sw = np.sqrt(w)
        new_beta = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
        converged = np.allclose(new_beta, beta, atol=1e-8)
        beta = new_beta
        if converged:
            break
    return beta


@register_method('sin-EWMA - odporny (IRLS Tukey + przycięta EWMA)', short_name='sin-EWMA odp.', robust=True)
def sin_ewma_robust(data, p=365.2425 / 7, K=2, tukey_c=4.685, clip=2.5, span=104,
                    return_components=False):
    """LTSC_t = exp(S_t + T_t), wersja odporna.

    S_t - trend liniowy + K harmonicznych o okresie p, dopasowane na log P_t
          metodą IRLS z wagami Tukeya (tygodnie epidemiczne dostają wagę ~0),
    T_t - dwustronna EWMA reszt przyciętych do mediana ± clip·MAD.

    return_components=True zwraca (LTSC, trend, sezonowość) w skali poziomów:
    trend = exp(stała + trend liniowy + T_t), sezonowość = LTSC - trend.
    """
    y = np.log(np.asarray(data, dtype=float))
    t = np.arange(len(y), dtype=float)
    X = _sin_ewma_design_matrix(t, p, K)

    beta = _sin_ewma_robust_fit(X, y, tukey_c)
    S = X @ beta

    R = y - S
    med, s = np.median(R), _mad(R)
    R = pd.Series(np.clip(R, med - clip * s, med + clip * s))
    T = ((R.ewm(span=span).mean() + R[::-1].ewm(span=span).mean()[::-1]) / 2).to_numpy()

    ltsc = np.exp(S + T)
    if return_components:
        trend = np.exp(X[:, :2] @ beta[:2] + T)
        return ltsc, trend, ltsc - trend
    return ltsc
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

@register_method("OLS - Bazowa regresja harmoniczno-splajnowa", short_name='OLS', robust=False)
def baseline_ols_raw(data, df_trend=6, period=52.1775, return_components=False):
    """
    Czysta estymacja OLS bez usuwania outlierów.
    Może posłużyć jako punkt odniesienia do porównania z metodą OLS + RFD.
    """
    Y = np.asarray(data, dtype=float)
    return _fit_harmonic_spline_ols(
        Y, df_trend=df_trend, period=period, return_components=return_components
    )


@register_method("OLS + RFD - Regresja harmoniczno-splajnowa z iteracyjnym RFD", short_name='OLS + RFD', robust=True)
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

@register_method("OLS + VPT1 - Regresja harmoniczno-splajnowa z jednostronnym VPT1", short_name='OLS + VPT1', robust=True)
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
