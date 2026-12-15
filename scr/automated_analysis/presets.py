"""Gotowe zestawy parametrów generatora danych syntetycznych.

Każdy zestaw to słowniki argumentów w formacie `MonteCarloTester.perform_test`:
    bgen_gen_kwargs -> BaselineGenerator.create_baseline,
    egen_gen_kwargs -> ExcessGenerator.get_excess,
    eps_kwargs      -> ExcessGenerator.generate_epsilon.
Wszystkie skalibrowano na danych STMF dla Polski (rate_Total, obie płcie, 2000-2026),
różnią się bazą referencyjną, względem której liczono nadwyżkę i szum:

  model_domyślny   - odporny OLS (log y, trend liniowy + 3 harmoniczne, dopasowanie na 2000-2019).
                     To wartości domyślne w kodzie (create_baseline, get_excess, generate_epsilon),
                     więc słowniki są puste.
  model_domyślny_2 - sin-EWMA z histerezą (iteracyjny pipeline z projektu, cały szereg 2000-2026).
  model_domyślny_3 - Wavelet 6 + RSC z histerezą (jak model_domyślny_2, inna dekompozycja).

Przebieg kalibracji i weryfikacja: case_study/generator_calibration/raport.md
"""

MODEL_DOMYSLNY = {
    "bgen_gen_kwargs": {},
    "egen_gen_kwargs": {},
    "eps_kwargs": {},
}

MODEL_DOMYSLNY_2 = {
    "bgen_gen_kwargs": {
        "min_y": 0.0093,
        "max_y": 0.0113,
        "seasonality_amp": 0.0008,
        "n_harmonics": 2,
    },
    "egen_gen_kwargs": {
        "p_spike": 0.015,
        "min_gamma_spike": 0.05,
        "max_gamma_spike": 0.20,
        "p_wave": 0.010,
        "min_gamma_wave": 0.10,
        "max_gamma_wave": 0.24,
        "min_k": 5.0,
        "max_k": 15.0,
        "min_theta": 0.6,
        "max_theta": 1.4,
        "p_pandemic": 0.8,
        "min_pandemic_waves": 2,
        "max_pandemic_waves": 4,
        "min_gamma_pandemic": 0.55,
        "max_gamma_pandemic": 0.85,
        "min_pandemic_gap": 20.0,
        "max_pandemic_gap": 36.0,
    },
    "eps_kwargs": {"sigma": 0.035, "phi": 0.48},
}

MODEL_DOMYSLNY_3 = {
    "bgen_gen_kwargs": {
        "min_y": 0.0092,
        "max_y": 0.0113,
        "seasonality_amp": 0.0009,
        "n_harmonics": 3,
    },
    "egen_gen_kwargs": {
        "p_spike": 0.03,
        "min_gamma_spike": 0.05,
        "max_gamma_spike": 0.20,
        "p_wave": 0.010,
        "min_gamma_wave": 0.10,
        "max_gamma_wave": 0.22,
        "min_k": 5.0,
        "max_k": 15.0,
        "min_theta": 0.6,
        "max_theta": 1.4,
        "p_pandemic": 0.8,
        "min_pandemic_waves": 2,
        "max_pandemic_waves": 4,
        "min_gamma_pandemic": 0.55,
        "max_gamma_pandemic": 0.85,
        "min_pandemic_gap": 20.0,
        "max_pandemic_gap": 36.0,
    },
    "eps_kwargs": {"sigma": 0.032, "phi": 0.46},
}

# Klucze: nazwy z polskimi znakami (do wyświetlania) i ASCII (do zmiennych środowiskowych, plików)
PRESETS = {
    "model_domyślny": MODEL_DOMYSLNY,
    "model_domyślny_2": MODEL_DOMYSLNY_2,
    "model_domyślny_3": MODEL_DOMYSLNY_3,
}
PRESETS_ASCII = {name.replace("ś", "s"): preset for name, preset in PRESETS.items()}
