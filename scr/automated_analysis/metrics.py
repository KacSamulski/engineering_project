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
def cum_excess_error(
    pred: np.ndarray,
    true: np.ndarray,
    anomaly_threshold: float = 0.0,
) -> float:
    """Błąd skumulowanego excessu w oknie anomalii: sum(pred - true)."""
    pred = np.asarray(pred, dtype=float)
    true = np.asarray(true, dtype=float)
    mask = true > anomaly_threshold

    if not np.any(mask):
        return np.nan

    return float(np.sum(pred[mask] - true[mask]))


def cum_excess_rel_error(
    pred: np.ndarray,
    true: np.ndarray,
    anomaly_threshold: float = 0.0,
) -> float:
    """Względny błąd skumulowanego excessu (%) w oknie anomalii."""
    pred = np.asarray(pred, dtype=float)
    true = np.asarray(true, dtype=float)
    mask = true > anomaly_threshold

    if not np.any(mask):
        return np.nan

    total_true = float(np.sum(true[mask]))
    if total_true == 0.0:
        return np.nan

    return float(np.sum(pred[mask] - true[mask]) / total_true * 100.0)


def peak_error(
    pred: np.ndarray,
    true: np.ndarray,
    anomaly_threshold: float = 0.0,
) -> float:
    """Błąd w szczycie fali (Peak Error): pred[t_peak] - true[t_peak]."""
    pred = np.asarray(pred, dtype=float)
    true = np.asarray(true, dtype=float)

    if not np.any(true > anomaly_threshold):
        return np.nan

    t_peak = int(np.argmax(true))
    return float(pred[t_peak] - true[t_peak])

excess_estim_metrics = [cum_excess_error,cum_excess_rel_error, peak_error]
#endregion

#region ======== compare to baseline metrics ========

def skill_score(pred,true):
    """
    Skill score (SS) - miara jakości predykcji w stosunku do baseline'u
    Args:
        pred (np.array): predykcja BASELINE'U
        true (np.array): BASELINE

    Returns:
        np.float: wynik
    """
    return 1 - mse(pred,true)/mse(np.zeros_like(true),true)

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

def abs_error(pred,true):
    """
    Średni błąd bezwzględny predykcji w stosunku do baseline'u
    Args:
        pred (np.array): predykcja BASELINE'U
        true (np.array): BASELINE

    Returns:
        np.float: wynik
    """
    return np.mean(np.abs(pred - true))

def rolling_error_stability(pred,true,window=4):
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

def rougness_ratio(pred,true):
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
                     abs_error, rolling_error_stability, error_stability, rougness_ratio]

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
    'rolling_error_stability': 'min', 'error_stability': 'min', 'rougness_ratio': 'min',
}

#region ========= other =========
#TODO: dodać better than baseline,
# rozrzut i stabilność, 
# czas obliczeń moze???