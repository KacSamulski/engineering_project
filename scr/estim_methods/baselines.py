import numpy as np
import pandas as pd
from patsy import dmatrix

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
                    'multivariate',           #potrzebuje wszystkich szeregów naraz: Analyzer woła func(P, df=..., sex=..., col=...)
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


@register_method('sin-EWMA - podstawowy (nieodporny)', short_name='sin-EWMA', tags=None)
def sin_ewma(data, p=365.2425 / 7, K=2, span=104):
    """LTSC_t = exp(S_t + T_t) dla tygodniowego szeregu współczynników zgonów P_t.

    S_t - trend liniowy + K harmonicznych o okresie p (MNK na log P_t),
    T_t - EWMA reszt r_t = log P_t - S_t.
    Wersja nieodporna: anomalie (np. COVID) wpływają na S_t i T_t.
    """
    y = np.log(np.asarray(data, dtype=float))
    _, S = _sin_ewma_fit_parametric(y, p, K)
    T = _ewma(y - S, span)
    return np.exp(S + T)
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

@register_method("OLS - Bazowa regresja harmoniczno-splajnowa", short_name='OLS', tags=None)
def baseline_ols_raw(data, df_trend=6, period=52.1775, return_components=False):
    """
    Czysta estymacja OLS bez usuwania outlierów.
    Może posłużyć jako punkt odniesienia do porównania z metodą OLS + RFD.
    """
    Y = np.asarray(data, dtype=float)
    return _fit_harmonic_spline_ols(
        Y, df_trend=df_trend, period=period, return_components=return_components
    )


@register_method("OLS + RFD - Regresja harmoniczno-splajnowa z iteracyjnym RFD", short_name='OLS + RFD', tags=['robust', 'no denoising'])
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

@register_method("OLS + VPT1 - Regresja harmoniczno-splajnowa z jednostronnym VPT1", short_name='OLS + VPT1', tags=['robust', 'no denoising'])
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


#--------------------------------------
# DO METODY LASSO-DFM
#--------------------------------------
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

# funkcje pomocnicze

LASSO_AGE_COLS = ['0-14.1', '15-64.1', '65-74.1', '75-84.1', '85+.1']


def _mad_scale(x):
    """Odporna skala szeregu: 1.4826 * MAD (dla rozkładu normalnego równa odchyleniu standardowemu)."""
    return 1.4826 * np.median(np.abs(x - np.median(x)))


def _soft_threshold(x, lam, only_positive=False):
    """
    Miękkie progowanie ST(x, lam) = sign(x) * max(|x| - lam, 0).
    Przy only_positive=True: max(x - lam, 0) - tylko dodatnie outliery (jak jednostronny VPT1).
    """
    if only_positive:
        return np.maximum(x - lam, 0.0)
    return np.sign(x) * np.maximum(np.abs(x) - lam, 0.0)


def _pca_lowrank(C, r):
    """
    PCA z normalizacją F'F/N = I_r.
    Zwraca średnie kolumn mu, czynniki F (N x r) i ładunki P (m x r).
    """
    N = C.shape[0]
    mu = C.mean(axis=0)
    U, s, Vt = np.linalg.svd(C - mu, full_matrices=False)
    F = np.sqrt(N) * U[:, :r]
    P = Vt[:r].T * s[:r] / np.sqrt(N)
    return mu, F, P


def _lasso_dfm(X, r=1, delta=None, only_positive=False, max_iter=500, tol=1e-8):
    """
    Zadanie lasso min ||X - FP' - J||_F^2 + delta * ||J||_1 (Chou i in. 2020).
    Na zmianę: PCA na X - J (czynniki F, ładunki P) i miękkie progowanie reszt (outliery J).
    Kara domyślnie z artykułu: delta = sigma * sqrt(8 ln N).
    Zwraca rzadką macierz outlierów J (N x m).
    """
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
    """
    Tabela N x m szeregów do LASSO-DFM (kolejność tygodni jak w Analyzer: po Year, Week)
    oraz indeks kolumny docelowej (sex, col).
    """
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


# rejestracja metody OLS + LASSO-DFM

@register_method("OLS + LASSO-DFM - Regresja harmoniczno-splajnowa z wielowymiarowym LASSO",
                 short_name='OLS + LASSO-DFM', tags=['robust', 'no denoising', 'multivariate'])
def baseline_ols_lasso_dfm(data, df=None, sex=None, col=None, r=1, standardize=True,
                           only_positive=False, df_trend=6, period=52.1775):
    """
    Metoda OLS + LASSO-DFM opisana w notebooku lasso_dfm.ipynb
    Pełny pipeline (na logarytmach współczynników, dla wszystkich szeregów panelu naraz):
    1. Wstępna estymacja OLS -> wyznaczenie reszt E_0
    2. LASSO-DFM na resztach (po standaryzacji MAD) -> rzadka macierz outlierów J
    3. Rekonstrukcja oczyszczonych danych: Y_clean = Y_hat_0 + E_0 - J
    4. Finalna estymacja trendu i sezonowości na oczyszczonych danych

    Zwraca linię bazową (trend + sezonowość) dla szeregu (sex, col), w skali danych.

    Uwaga: wspólne szoki (COVID, grypa) dotykające wszystkich grup naraz trafiają do
    wspólnego czynnika F, a nie do J, więc metoda ich nie usuwa - patrz wnioski w notebooku.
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

    # Krok 1: Wstępna estymacja linii bazowej i reszt (lstsq liczy wszystkie kolumny naraz)
    Y_hat_0 = _fit_harmonic_spline_ols(Y, df_trend=df_trend, period=period)
    E_0 = Y - Y_hat_0

    # Krok 2: Wykrycie outlierów metodą LASSO-DFM (reszty w jednostkach MAD każdego szeregu)
    scale = np.array([_mad_scale(e) for e in E_0.T]) if standardize else np.ones(Y.shape[1])
    scale[scale == 0] = 1.0
    J = _lasso_dfm(E_0 / scale, r=r, only_positive=only_positive) * scale

    # Krok 3: Rekonstrukcja oczyszczonego szeregu
    Y_clean = Y_hat_0 + E_0 - J

    # Krok 4: Ponowna estymacja linii bazowej OLS na oczyszczonych danych
    Y_hat_final = _fit_harmonic_spline_ols(Y_clean, df_trend=df_trend, period=period)
    return np.exp(Y_hat_final[:, k])
