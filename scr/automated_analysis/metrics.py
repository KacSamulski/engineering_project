import numpy as np
import pandas as pd

#=============NOTE:kiedy dodajesz nowa metrykę 
# KONIECZNIE dwa pierwsze argumenty to pred, true,
# super by było gdyby pozostałe argumenty mialy wartości domyślne
#=============


#region ===== baseline reconstruction ======

def mse(pred,true):
    """
    Bład średniokwadratowy
    Args:
        pred (np.array): predykcja BASELINE'U
        true (np.array): BASELINE

    Returns:
        np.float: wynik
    """
    return np.mean((true - pred) ** 2)

def rmse(pred,true):
    """ 
    Pierwiastek błędu średniokwadratowego

    Args:
    pred (np.array): predykcja BASELINE'U
            true (np.array): BASELINE
    
    Returns:
        np.float: wynik
    """
    return np.sqrt(np.mean((true - pred) ** 2))

def mae(pred,true):
    """ 
    Odchylenie średnie

    Args:
    pred (np.array): predykcja BASELINE'U
            true (np.array): BASELINE
    
    Returns:
        np.float: wynik
    """
    return np.abs(true - pred).mean()

def bias(pred,true):
    """ 
    średni bias kierunkowy

    Args:
    pred (np.array): predykcja BASELINE'U
    true (np.array): BASELINE
    
    Returns:
        np.float: wynik
    """
    return np.mean(pred - true)


baseline_estim_metrics = [mse,rmse,mae, bias]
#endregion

#region ======== excess estimation ========
# MonteCarloTester podaje:
#   pred = ex_hat = y - b_hat           (estymowany excess),
#   true = y - b_t                      (nadwyżka obserwowana: prawdziwy excess + szum),
# więc pred - true = b_t - b_hat - różnica nie zawiera szumu, a idealna baza daje błąd 0.
# Okno anomalii wyznacza prawdziwy excess generatora (excess_true) względem bazy:
# tygodnie, w których excess_true > anomaly_threshold * baseline_true (domyślnie 5% bazy).
# Bez kontekstu (wywołanie z dwoma argumentami) oknem są tygodnie z true > 0.

def _anomaly_window(true, excess_true=None, baseline_true=None, anomaly_threshold=0.05):
    if excess_true is None or baseline_true is None:
        return np.asarray(true, dtype=float) > 0
    return np.asarray(excess_true, dtype=float) > anomaly_threshold * np.asarray(baseline_true, dtype=float)


def cum_excess_error(
    pred: np.ndarray,
    true: np.ndarray,
    excess_true: np.ndarray | None = None,
    baseline_true: np.ndarray | None = None,
    anomaly_threshold: float = 0.05,
) -> float:
    """Błąd skumulowanego excessu w oknie anomalii: sum(pred - true)."""
    pred = np.asarray(pred, dtype=float)
    true = np.asarray(true, dtype=float)
    mask = _anomaly_window(true, excess_true, baseline_true, anomaly_threshold)

    if not np.any(mask):
        return np.nan

    return float(np.sum(pred[mask] - true[mask]))


def cum_excess_rel_error(
    pred: np.ndarray,
    true: np.ndarray,
    excess_true: np.ndarray | None = None,
    baseline_true: np.ndarray | None = None,
    anomaly_threshold: float = 0.05,
) -> float:
    """Względny błąd skumulowanego excessu (%) w oknie anomalii."""
    pred = np.asarray(pred, dtype=float)
    true = np.asarray(true, dtype=float)
    mask = _anomaly_window(true, excess_true, baseline_true, anomaly_threshold)

    if not np.any(mask):
        return np.nan

    total_true = float(np.sum(true[mask]))
    if total_true <= 0.0:
        return np.nan

    return float(np.sum(pred[mask] - true[mask]) / total_true * 100.0)


def peak_error(
    pred: np.ndarray,
    true: np.ndarray,
    excess_true: np.ndarray | None = None,
) -> float:
    """Błąd w szczycie fali (Peak Error): pred[t_peak] - true[t_peak].

    t_peak to szczyt prawdziwego excessu generatora (bez szumu); bez kontekstu - szczyt true.
    """
    pred = np.asarray(pred, dtype=float)
    true = np.asarray(true, dtype=float)
    reference = true if excess_true is None else np.asarray(excess_true, dtype=float)

    if not np.any(reference > 0):
        return np.nan

    t_peak = int(np.argmax(reference))
    return float(pred[t_peak] - true[t_peak])

excess_estim_metrics = [cum_excess_error,cum_excess_rel_error, peak_error]
#endregion

#region ======== compare to baseline metrics ========

def skill_score(pred, true, reference_baseline=None):
    """
    Skill score (SS) = 1 - MSE(metoda) / MSE(odniesienie).

    Odniesieniem jest metoda nieodporna - OLS bez filtra (MonteCarloTester podaje
    jej estymatę na tej samej trajektorii jako reference_baseline).
    SS = 1: idealna baza, SS = 0: jak OLS bez filtra, SS < 0: gorzej niż OLS bez filtra.

    Args:
        pred (np.array): predykcja BASELINE'U
        true (np.array): BASELINE
        reference_baseline (np.array): predykcja BASELINE'U metodą odniesienia

    Returns:
        np.float: wynik (NaN bez odniesienia albo gdy odniesienie jest bezbłędne)
    """
    if reference_baseline is None:
        return np.nan
    ref_mse = mse(np.asarray(reference_baseline, dtype=float), true)
    if ref_mse == 0:
        return np.nan
    return 1 - mse(pred, true) / ref_mse

def points_over_baseline(pred,true):
    """
    Procent punktów powyżej baseline'u
    Args:
        pred (np.array): predykcja BASELINE'U
        true (np.array): BASELINE

    Returns:
        np.float: wynik
    """
    return np.mean(pred > true)

def error_std(pred,true):
    """
    Odchylenie standardowe błędu predykcji w stosunku do baseline'u
    Args:
        pred (np.array): predykcja BASELINE'U
        true (np.array): BASELINE

    Returns:
        np.float: wynik
    """
    return np.std(pred - true)

def error_iqr(pred,true):
    """
    Rozstęp międzykwartylowy błędu predykcji w stosunku do baseline'u
    Args:
        pred (np.array): predykcja BASELINE'U
        true (np.array): BASELINE

    Returns:
        np.float: wynik
    """
    return np.percentile(pred - true, 75) - np.percentile(pred - true, 25)

def error_stability(pred,true,window=4):
    """
    Stabilność błędu predykcji w stosunku do baseline'u w oknie ruchomym
    Args:
        pred (np.array): predykcja BASELINE'U
        true (np.array): BASELINE
        window (int): rozmiar okna ruchomego

    Returns:
        np.float: wynik
    """
    error = pred - true
    rolling_std = pd.Series(error).rolling(window=window, min_periods=1).std()
    return float(rolling_std.mean())

def roughness_ratio(pred,true):
    """
    Wskaźnik szorstkości (Roughness Ratio) - stosunek odchylenia standardowego błędu do odchylenia standardowego baseline'u
    Args:
        pred (np.array): predykcja BASELINE'U
        true (np.array): BASELINE

    Returns:
        np.float: wynik
    """
    error_std = np.std(pred - true)
    baseline_std = np.std(true)
    if baseline_std == 0:
        return np.nan
    return error_std / baseline_std

base_comp_metrics = [skill_score, points_over_baseline, error_std, error_iqr, 
                     error_stability, roughness_ratio]

# Co znaczy "lepiej" dla każdej metryki - używane do podświetlania najlepszych
# wyników w porównywarce. Nowa metryka bez wpisu jest traktowana jak 'min'.
#   'min'  - im mniej, tym lepiej (błędy, rozrzut)
#   'max'  - im więcej, tym lepiej
#   'zero' - najlepiej najbliżej 0 (błędy ze znakiem: obciążenie, skumulowany excess)
#   ('target', x) - najlepiej najbliżej x
METRIC_GOALS = {
    'mse': 'min', 'rmse': 'min', 'mae': 'min', 'bias': 'zero',
    'cum_excess_error': 'zero', 'cum_excess_rel_error': 'zero', 'peak_error': 'zero',
    'skill_score': 'max',
    'points_over_baseline': ('target', 0.5),  # nieobciążona baza: połowa punktów powyżej
    'error_std': 'min', 'error_iqr': 'min', 'abs_error': 'min',
    'rolling_error_stability': 'min', 'error_stability': 'min', 'roughness_ratio': 'min',
}

#region ========= other =========
#TODO: dodać better than baseline,
# rozrzut i stabilność, 
# czas obliczeń moze???