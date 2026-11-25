"""Filtry outlierów - KROK 2 pipeline'u iteracyjnego (scr/estim_methods/iterative.py).

Każdy filtr dostaje względne reszty r_t = y_t / B_t - 1 (ta sama skala co Excess)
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


def filter_mad(r, k=3.0):
    """MAD dwustronny: |r - mediana| > k·sigma_MAD -> 0 (usuwa nadwyżki i niedobory)."""
    return _zero_out(r, np.abs(_robust_z(r)) > k)


def filter_mad_one_sided(r, k=3.0):
    """MAD jednostronny: r - mediana > k·sigma_MAD -> 0 (tylko nadwyżki)."""
    return _zero_out(r, _robust_z(r) > k)


def filter_hysteresis(r, k_high=3.0, k_low=1.5):
    """Histereza (jednostronna, tylko nadwyżki).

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


# Nazwa krótka -> filtr; kolejność = kolejność w rejestrze metod
OUTLIER_FILTERS = {
    'RFD': filter_rfd,
    'VPT1': filter_vpt1,
    'MAD': filter_mad,
    'MAD jednostronny': filter_mad_one_sided,
    'Histereza': filter_hysteresis,
}
