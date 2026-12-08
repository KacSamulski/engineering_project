"""Filtry outlierów - KROK 2 pipeline'u iteracyjnego (scr/estim_methods/iterative.py).

Każdy filtr dostaje względne reszty r_t = y_t / B_t - 1 (ułamek bazy; Excess raportujemy bezwzględnie)
i zwraca oczyszczone reszty tej samej długości. Tygodnie uznane za outliery
dostają resztę 0, czyli po kroku 3 wartość bazy z kroku 1 - z wyjątkiem RFD,
który zostaje w oryginalnej postaci (wartość z poprzedniego tygodnia).
"""
import numpy as np

from .baselines import _clean_residuals_rfd_iterative, _clean_residuals_vpt1_one_sided


def _robust_z(r):
    """(r - mediana) / sigma_MAD; sigma_MAD = 1.4826 * MAD normalizuje MAD do odchylenia std."""
    median = np.median(r)
    sigma = 1.4826 * np.median(np.abs(r - median))
    if sigma == 0:
        sigma = 1e-8
    return (r - median) / sigma


def _zero_out(r, mask):
    r_clean = np.array(r, dtype=float, copy=True)
    r_clean[mask] = 0.0
    return r_clean


def filter_rfd(r, threshold=3.0, max_iter=50):
    """RFD bez zmian (jak w OLS + RFD): skok w różnicach > threshold·std(diff)
    zastępowany wartością z poprzedniego tygodnia. Na wielotygodniowych falach
    oznacza głównie ich początek."""
    return _clean_residuals_rfd_iterative(np.asarray(r, dtype=float), threshold=threshold, max_iter=max_iter)


def filter_vpt1(r, percentile=95.0):
    """VPT1 (jak w OLS + VPT1): reszty powyżej danego percentyla -> 0."""
    return _clean_residuals_vpt1_one_sided(np.asarray(r, dtype=float), percentile=percentile)


# Progi domyślne MAD i histerezy dobrane na trajektoriach z generatora (OLS, 3 iteracje,
# kryterium: względny RMSE linii bazowej): case_study/MAD_dobor_progu.ipynb
# i case_study/Histereza_dobor_progow.ipynb. Wcześniej: k = 3 oraz (k_high, k_low) = (3; 1,5).

def filter_mad(r, k=2.25):
    """MAD dwustronny: |r - mediana| > k·sigma_MAD -> 0 (usuwa nadwyżki i niedobory).

    k = 2,25 - optimum z case_study/MAD_dobor_progu.ipynb (niższy próg wycina też niedobory,
    co podnosi linię bazową)."""
    return _zero_out(r, np.abs(_robust_z(r)) > k)


def filter_mad_one_sided(r, k=1.5):
    """MAD jednostronny: r - mediana > k·sigma_MAD -> 0 (tylko nadwyżki).

    k = 1,5 - optimum z case_study/MAD_dobor_progu.ipynb."""
    return _zero_out(r, _robust_z(r) > k)


def filter_hysteresis(r, k_high=2.25, k_low=0.25):
    """Histereza (jednostronna, tylko nadwyżki).

    (k_high, k_low) = (2,25; 0,25) - optimum z case_study/Histereza_dobor_progow.ipynb.

    Outlierem jest każdy ciągły odcinek z z_t > k_low, w którym co najmniej
    jeden tydzień ma z_t > k_high. Łapie więc całą falę - narastające
    i opadające zbocze - a nie tylko jej szczyt, jak MAD z jednym progiem.
    """
    z = _robust_z(r)
    above_low = z > k_low
    above_high = z > k_high

    mask = np.zeros(len(z), dtype=bool)
    # granice odcinków z z > k_low
    edges = np.diff(np.concatenate([[0], above_low.astype(int), [0]]))
    starts, ends = np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)
    for s, e in zip(starts, ends):
        if above_high[s:e].any():
            mask[s:e] = True
    return _zero_out(r, mask)


#region ===== MRS - Markov regime-switching ======
# Opis: notes/mrs.md. Źródła: Hamilton (1989); Janczura i Weron (2010) - MRS dla skoków
# cen energii; Robben, Barigou, Kleinow (2026) - MRS dla tygodniowej śmiertelności.
#
# Reszty r_t pochodzą z jednego z dwóch ukrytych stanów S_t ∈ {0 - spokój, 1 - epidemia}:
#     r_t | S_t = k ~ N(mu_k, sigma_k^2),   P(S_t = j | S_{t-1} = i) = p_ij.
# Parametry szacujemy algorytmem EM (filtr Hamiltona + wygładzanie), a outlierem jest
# tydzień z P(S_t = 1 | wszystkie dane) > próg. Progu na wielkość reszty nie ma -
# granicę między zwykłą zmiennością a epidemią model wyznacza sam z danych.

def _mrs_forward_backward(x, mu, sd, P, pi0):
    """Filtr Hamiltona (w przód) i wygładzanie (wstecz) dla 2 stanów z rozkładami normalnymi.

    Zwraca: gamma (N x 2) - P(S_t = k | wszystkie dane),
            xi_sum (2 x 2) - suma P(S_{t-1} = i, S_t = j | wszystkie dane) po t,
            loglik - log-wiarygodność.
    """
    N = len(x)
    dens = np.exp(-0.5 * ((x[:, None] - mu) / sd) ** 2) / (np.sqrt(2 * np.pi) * sd)
    dens = np.maximum(dens, 1e-300)

    # Rekurencje są sekwencyjne, a stanów tylko 2 - na skalarach Pythona są wielokrotnie
    # szybsze niż małe operacje numpy (@, sum) w każdym z N kroków. Reszta jest zwektoryzowana.
    d0, d1 = dens[:, 0].tolist(), dens[:, 1].tolist()
    p00, p01, p10, p11 = P.ravel().tolist()
    pi00, pi01 = np.asarray(pi0, dtype=float).tolist()

    a0_l, a1_l, c_l = [0.0] * N, [0.0] * N, [0.0] * N
    a0, a1 = pi00 * d0[0], pi01 * d1[0]
    c = a0 + a1
    a0, a1 = a0 / c, a1 / c
    a0_l[0], a1_l[0], c_l[0] = a0, a1, c
    for t in range(1, N):
        n0 = (a0 * p00 + a1 * p10) * d0[t]        # prognoza stanu × gęstość obserwacji
        n1 = (a0 * p01 + a1 * p11) * d1[t]
        c = n0 + n1
        a0, a1 = n0 / c, n1 / c                   # P(S_t | dane do t)
        a0_l[t], a1_l[t], c_l[t] = a0, a1, c

    b0_l, b1_l = [1.0] * N, [1.0] * N
    b0 = b1 = 1.0
    for t in range(N - 2, -1, -1):
        v0, v1 = d0[t + 1] * b0, d1[t + 1] * b1
        c = c_l[t + 1]
        b0, b1 = (p00 * v0 + p01 * v1) / c, (p10 * v0 + p11 * v1) / c
        b0_l[t], b1_l[t] = b0, b1

    alpha = np.column_stack([a0_l, a1_l])
    beta = np.column_stack([b0_l, b1_l])
    c = np.array(c_l)

    gamma = alpha * beta
    gamma /= gamma.sum(axis=1, keepdims=True)
    xi_sum = (alpha[:-1].T @ (dens[1:] * beta[1:] / c[1:, None])) * P
    return gamma, xi_sum, np.log(c).sum()


def _stationary(P):
    """Rozkład stacjonarny łańcucha o 2 stanach - prawdopodobieństwa stanów na starcie szeregu."""
    p01, p10 = P[0, 1], P[1, 0]
    return np.array([p10, p01]) / max(p01 + p10, 1e-12)


def mrs_fit(r, max_iter=200, tol=1e-6):
    """Dopasowanie 2-stanowego modelu MRS algorytmem EM.

    Zwraca słownik: prob - P(epidemia) dla każdego tygodnia, mu, sigma (w skali reszt),
    P - macierz przejść, mean_duration - średnia długość epidemii w tygodniach, loglik.
    Stan 1 (epidemia) to stan o większej średniej.
    """
    r = np.asarray(r, dtype=float)
    # standaryzacja odporna - tylko dla stabilności numerycznej
    med = np.median(r)
    scale = 1.4826 * np.median(np.abs(r - med))
    if scale == 0:
        scale = 1e-8
    x = (r - med) / scale

    # start: 10% największych reszt jako "epidemia"
    start = x > np.quantile(x, 0.9)
    mu = np.array([x[~start].mean(), x[start].mean()])
    sd = np.maximum(np.array([x[~start].std(), x[start].std()]), 1e-3)
    P = np.array([[0.97, 0.03], [0.15, 0.85]])

    loglik = -np.inf
    for _ in range(max_iter):
        gamma, xi_sum, new_loglik = _mrs_forward_backward(x, mu, sd, P, _stationary(P))
        # krok M: średnie ważone prawdopodobieństwami stanów
        w = gamma.sum(axis=0)
        mu = (gamma * x[:, None]).sum(axis=0) / w
        sd = np.sqrt((gamma * (x[:, None] - mu) ** 2).sum(axis=0) / w)
        sd = np.maximum(sd, 1e-3)
        P = xi_sum / xi_sum.sum(axis=1, keepdims=True)
        if abs(new_loglik - loglik) < tol * abs(new_loglik):
            loglik = new_loglik
            break
        loglik = new_loglik

    gamma, _, loglik = _mrs_forward_backward(x, mu, sd, P, _stationary(P))
    epi = int(np.argmax(mu))                      # stan epidemii = większa średnia
    order = [1 - epi, epi]
    P = P[np.ix_(order, order)]
    return {
        'prob': gamma[:, epi],
        'mu': mu[order] * scale + med,
        'sigma': sd[order] * scale,
        'P': P,
        'mean_duration': 1.0 / max(1.0 - P[1, 1], 1e-12),
        'loglik': loglik,
    }


def mrs_has_epidemic_state(fit, min_shift=1.0, min_vol_ratio=1.5):
    """Czy drugi stan modelu to naprawdę epidemia, czyli stan:
      - wyżej: średnia większa o co najmniej min_shift odchyleń stanu spokoju,
      - bardziej zmienny: odchylenie co najmniej min_vol_ratio razy większe,
      - rzadszy niż spokój: długookresowy udział tygodni epidemii < 50%.

    Na naszych danych prawdziwe fale (grypa, COVID) mają przesunięcie 1,3-5,6
    odchylenia i zmienność 2-4,7 razy większą. W grupie 0-14 (mało zgonów,
    rosnący szum) model potrafi zamiast epidemii znaleźć "okres większego
    szumu" albo pojedyncze skoki o tej samej zmienności - wtedy filtr nic nie usuwa.
    """
    mu, sigma, P = fit['mu'], fit['sigma'], fit['P']
    shift = (mu[1] - mu[0]) / sigma[0]
    vol_ratio = sigma[1] / sigma[0]
    share = _stationary(P)[1]                     # długookresowy udział tygodni epidemii
    return shift >= min_shift and vol_ratio >= min_vol_ratio and share < 0.5


def filter_mrs(r, p_threshold=0.5):
    """MRS (jednostronny, tylko nadwyżki).

    Outlierem jest tydzień, w którym model przełączania reżimów daje
    P(epidemia) > p_threshold, a reszta jest powyżej mediany. Fale wykrywa
    jako całość, bo stan epidemii z założenia trwa (macierz przejść Markowa).
    Jeśli model nie znalazł stanu epidemii (mrs_has_epidemic_state), nic nie usuwa.
    """
    r = np.asarray(r, dtype=float)
    fit = mrs_fit(r)
    if not mrs_has_epidemic_state(fit):
        return r.copy()
    return _zero_out(r, (fit['prob'] > p_threshold) & (r > np.median(r)))
#endregion


# Nazwa krótka -> filtr; kolejność = kolejność w rejestrze metod
OUTLIER_FILTERS = {
    'RFD': filter_rfd,
    'VPT1': filter_vpt1,
    'MAD': filter_mad,
    'MAD jednostronny': filter_mad_one_sided,
    'Histereza': filter_hysteresis,
    'MRS': filter_mrs,
}
