import numpy as np
import pandas as pd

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
