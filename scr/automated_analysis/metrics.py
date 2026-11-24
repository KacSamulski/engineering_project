import numpy as np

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

#region ========= other =========
#TODO: dodać better than baseline,
# rozrzut i stabilność, 
# czas obliczeń moze???