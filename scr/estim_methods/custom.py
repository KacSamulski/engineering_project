import pandas as pd
import numpy as np

# Import względny - działa niezależnie od tego, czy pakiet jest importowany
# jako `estim_methods` (aplikacja), czy `scr.estim_methods` (Analyzer, notebooki)
from .baselines import _sin_ewma_design_matrix

# ========================================================================
# NOTE:KIEDY DODAJESZ JAKĄŚ METODĘ UŻYJ @register_method('nazwa metody')
# Dzięki temu automatycznie mamy spis tego co jest napisane 
# co przyda się do automatycznej analizy
#
#   short_name - krótka nazwa do tytułów wykresów, legend i tabel
#   robust     - True dla metod odpornych na anomalie (np. COVID)
#
# Każda metoda dostaje szereg P_t (np.ndarray) i zwraca LTSC_t tej samej długości.
# ========================================================================

#region ===== methods-registry ======
CUSTOM_ESTIMATION_METHODS = {}

def register_method(display_name, short_name=None, robust=False):
    def decorator(func):
        func.display_name = display_name
        func.short_name = short_name or display_name
        func.robust = robust
        CUSTOM_ESTIMATION_METHODS[display_name] = func
        return func
    return decorator
#endregion

#region ===== sin-EWMA (odporny) ======
# Implementacja: notebooks/sin-ewma.ipynb, wersja nieodporna: baselines.sin_ewma.
# Różnice względem wersji nieodpornej:
#   1. S_t dopasowane metodą IRLS z wagami Tukeya - tygodnie z dużymi resztami
#      (epidemie, COVID) dostają małe albo zerowe wagi,
#   2. reszty przycięte do mediana ± clip·MAD, zanim trafią do EWMA,
#   3. EWMA dwustronna (średnia z przebiegu w przód i w tył) - bez opóźnienia,
#      ale korzysta z przyszłych tygodni, więc nadaje się do analizy wstecznej,
#      a nie do bieżącego monitoringu.

def _mad(x):
    return 1.4826 * np.median(np.abs(x - np.median(x)))


def _tukey_irls(X, y, c, n_iter=50):
    """Odporna regresja liniowa: IRLS z wagami Tukeya (bisquare)."""
    beta = np.linalg.lstsq(X, y, rcond=None)[0]  # start: zwykłe MNK
    w = np.ones_like(y)
    for _ in range(n_iter):
        r = y - X @ beta
        scale = c * _mad(r)
        if scale == 0:  # idealne dopasowanie - nie ma czego ważyć
            break
        u = r / scale
        w = np.where(np.abs(u) < 1, (1 - u**2) ** 2, 0.0)  # wagi Tukeya
        sw = np.sqrt(w)
        new_beta = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
        converged = np.allclose(new_beta, beta, atol=1e-8)
        beta = new_beta
        if converged:
            break
    return beta, w


@register_method('sin-EWMA - odporny (Tukey IRLS)', short_name='sin-EWMA odporny', robust=True)
def sin_ewma_robust(data, p=365.2425 / 7, K=2, tukey_c=4.685, clip=2.5, span=104):
    """LTSC_t = exp(S_t + T_t) dla tygodniowego szeregu współczynników zgonów P_t.

    tukey_c - mniejsze = agresywniejsze odrzucanie anomalii przy dopasowaniu S_t,
    clip    - próg przycięcia reszt przed EWMA (w jednostkach MAD),
    span    - gładkość dryfu T_t (104 ~ 2 lata).
    """
    y = np.log(np.asarray(data, dtype=float))
    t = np.arange(len(y), dtype=float)
    X = _sin_ewma_design_matrix(t, p, K)

    beta, _ = _tukey_irls(X, y, c=tukey_c)
    S = X @ beta

    R = y - S
    center, spread = np.median(R), clip * _mad(R)
    r = pd.Series(np.clip(R, center - spread, center + spread))

    forward = r.ewm(span=span).mean()
    backward = r[::-1].ewm(span=span).mean()[::-1]
    T = ((forward + backward) / 2).to_numpy()

    return np.exp(S + T)
#endregion

