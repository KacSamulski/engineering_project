"""Pipeline iteracyjny: nieodporna dekompozycja + filtr outlierów w pętli.

    KROK 1 - wstępna dekompozycja (trend + sezonowość) metodą nieodporną: B_t
    KROK 2 - filtr outlierów na względnych resztach r_t = y_t / B_t - 1
    KROK 3 - dodanie z powrotem trendu i sezonowości: y_clean = B_t · (1 + r_clean)
    pętla 1-3 (n_iter razy; wcześniej koniec, gdy zbiór outlierów się nie zmienia)
    KROK 4 - ostateczna dekompozycja tą samą metodą co w kroku 1, na y_clean

W kolejnych przebiegach krok 1 liczy się na y_clean, ale reszty w kroku 2
liczone są względem ORYGINALNYCH danych - tydzień, który przestał być
outlierem, wraca do swojej prawdziwej wartości.

Aplikacja tworzy instancje IterativePipeline w kreatorze (scr/app/pipeline_creator.py).
Instancja ma get_B_pred, więc działa w MonteCarloTester. Dodatkowo 15 gotowych
kombinacji (dekompozycja × filtr) jest w CUSTOM_ESTIMATION_METHODS - do notebooków.
Opis: dokumentacja/dokumentacja.md (sekcja 6)
"""
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from .baselines import baseline_median_l1, baseline_ols_raw, sin_ewma, wavelet_ltsc
from .custom import CUSTOM_ESTIMATION_METHODS, rsc
from .outlier_filters import OUTLIER_FILTERS


#region ===== KROK 1 / 4 - dekompozycje nieodporne ======
def decomp_wavelet6_rsc(y):
    """Wavelet LTSC (lev 6, nieodporny) + RSC (okres 52) na szeregu bez trendu."""
    ltsc = wavelet_ltsc(y, levels=6)
    return ltsc + rsc(y - ltsc, period=52)


DECOMPOSITIONS = {
    'OLS': baseline_ols_raw,
    'sin-EWMA': sin_ewma,
    'Wavelet 6 + RSC': decomp_wavelet6_rsc,
    'Robust OLS': baseline_median_l1,
}

# Pełne nazwy do wyświetlania (np. w aplikacji)
DECOMPOSITION_LABELS = {
    'OLS': 'Regresja harmoniczno-splajnowa (OLS)',
    'sin-EWMA': 'sin-EWMA (nieodporny)',
    'Wavelet 6 + RSC': 'Wavelet 6 (nieodporny) + RSC',
    'Robust OLS': 'Regresja medianowa (Robust OLS)'
}
#endregion


@dataclass(eq=False)  # eq=False -> hashowalna po tożsamości (klucz cache w Analyzerze)
class IterativePipeline:
    decomposition: Callable
    outlier_filter: Callable | None = None   # None = sam krok 1, bez pętli (punkt odniesienia)
    n_iter: int = 3
    name: str | None = None

    def __post_init__(self):
        # Tagi jak w rejestrze metod (Analyzer na ich podstawie pisze [odporna]/[nieodporna])
        self.tags = ['no denoising', 'trend+seasonality']
        if self.outlier_filter is not None:
            self.tags.insert(0, 'robust')

    def run(self, data):
        """Zwraca (B_final, outlier_mask) - maska z ostatniego przebiegu pętli."""
        y = np.asarray(data, dtype=float)
        mask = np.zeros(len(y), dtype=bool)
        if self.outlier_filter is None:
            self.last_run_info = {"iterations": 0, "converged": True}
            return np.asarray(self.decomposition(y), dtype=float), mask

        y_work = y.copy()
        converged = False

        for i in range(1, self.n_iter + 1):
            B = np.asarray(self.decomposition(y_work), dtype=float)   # KROK 1
            r = y / B - 1
            r_clean = self.outlier_filter(r)                          # KROK 2
            new_mask = r_clean != r
            y_work = B * (1 + r_clean)                                # KROK 3
            if np.array_equal(new_mask, mask):
                converged = True
                break
            mask = new_mask

        # Diagnostyka ostatniego wywołania: liczba przebiegów pętli i czy zbiór
        # outlierów przestał się zmieniać przed limitem n_iter
        self.last_run_info = {"iterations": i, "converged": converged}
        return np.asarray(self.decomposition(y_work), dtype=float), mask  # KROK 4

    def get_B_pred(self, data):
        return self.run(data)[0]

    def __call__(self, data):
        return self.get_B_pred(data)

    def rename(self, name: str):
        self.name = name


#region ===== rejestracja kombinacji ======
N_ITER = 3

for _d_name, _decomp in DECOMPOSITIONS.items():
    for _f_name, _filter in OUTLIER_FILTERS.items():
        _p = IterativePipeline(_decomp, _filter, n_iter=N_ITER, name=f'{_d_name} | {_f_name}')
        _p.display_name = f'Iteracyjny - {_d_name} + {_f_name}'
        _p.short_name = f'{_d_name} | {_f_name} (iter.)'
        _p.tags = ['robust', 'no denoising', 'trend+seasonality']
        CUSTOM_ESTIMATION_METHODS[_p.display_name] = _p
#endregion
