import numpy as np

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

#endregion

#region ======== excess estimation ========
#TODO: dodać bład skumulowanego excessu w oknie anomalii,
#Względny błąd skumulowanego excessu (%),
#Błąd w szczycie fali (Peak Error)
#endregion

#region ========= other =========
#TODO: dodać better than baseline,
# rozrzut i stabilność, 
# czas obliczeń moze???

