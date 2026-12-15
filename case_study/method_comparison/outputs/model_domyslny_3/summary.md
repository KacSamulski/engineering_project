# Porównanie metod – wyniki Monte Carlo

Model generatora: `model_domyslny_3`.

Ziarno: 2027. Kryterium wyboru najlepszej metody: ranking wielokryterialny (średnia z rang w czterech metrykach: RMSE bazy, |błąd skumulowanej nadwyżki| w oknie anomalii, RMSE w spokojnych tygodniach, RMSE na brzegach). Tabele w sekcjach scenariuszy szeregują metody według samego RMSE bazy. Metod: 28 (pipeline iteracyjny, 3 iteracje). Wartości bezwzględne na 100 tys. osób (roczny współczynnik zgonów). Kolumny |…| to średnia wartości bezwzględnej metryk ze znakiem. „≈ najlepsza”: średnia ranga różni się od najlepszej o mniej niż różnica krytyczna Nemenyiego (α = 0,05). Czas na trajektorię zmierzony przy obliczeniach równoległych – orientacyjny.

## Ranking wielokryterialny

Najlepsze metody w każdej grupie trajektorii:

| grupa | najlepsza (wielokryterialnie) | ≈ najlepsza (Nemenyi) | najlepsza wg RMSE |
|---|---|---|---|
| S0_domyslny | OLS \| Histereza | OLS \| MAD jednostronny, OLS \| MRS | OLS \| Histereza |
| S0_domyslny / z pandemią | OLS \| Histereza | OLS \| MAD jednostronny, OLS \| MRS | OLS \| Histereza |
| S0_domyslny / bez pandemii | OLS \| MAD jednostronny | OLS \| Histereza, OLS \| MRS, OLS \| MAD | OLS \| MAD jednostronny |
| S1_bez_pandemii | OLS \| MAD jednostronny | OLS \| Histereza, OLS \| MRS | OLS \| MAD jednostronny |
| S2_krotka_historia | Wavelet 6 + RSC \| Histereza | OLS \| Histereza, OLS \| MAD jednostronny, Wavelet 6 + RSC \| MRS | Wavelet 6 + RSC \| Histereza |


W każdej symulacji metody są szeregowane osobno według każdej z czterech metryk, a wynikiem symulacji jest średnia tych rang. „średnia rang (kryterium)” to średnia tego wyniku po symulacjach, „ranga wyniku” – średnie miejsce metody według niego (na tej wielkości liczone są test Friedmana i różnica krytyczna Nemenyiego). Kolumny „ranga: …” pokazują średnie miejsce w poszczególnych metrykach (1 = najlepsza z 28).

### S0_domyslny

Trajektorii z kompletem metryk: 500. Test Friedmana: χ² = 9911, p = 0.0e+00. Różnica krytyczna Nemenyiego: 1.93. Najlepsza metoda: **OLS | Histereza**.

| metoda | miejsce | średnia rang (kryterium) | ranga wyniku | ≈ najlepsza (Nemenyi) | ranga: RMSE bazy | ranga: \|błąd skum. nadwyżki\| | ranga: RMSE spokojne | ranga: RMSE brzegi | miejsce wg RMSE |
|---|---|---|---|---|---|---|---|---|---|
| OLS \| Histereza | 1 | 3.88 | 2.85 | tak | 3.53 | 3.31 | 3.92 | 4.75 | 1 |
| OLS \| MAD jednostronny | 2 | 3.99 | 2.94 | tak | 3.65 | 4.13 | 3.94 | 4.24 | 2 |
| OLS \| MRS | 3 | 4.96 | 3.87 | tak | 4.65 | 5.61 | 4.90 | 4.67 | 3 |
| OLS \| MAD | 4 | 7.33 | 6.11 |  | 7.09 | 8.42 | 7.21 | 6.60 | 4 |
| Wavelet 6 + RSC \| Histereza | 5 | 10.60 | 9.57 |  | 8.65 | 8.16 | 8.52 | 17.05 | 5 |
| sin-EWMA \| MAD jednostronny | 6 | 10.47 | 10.16 |  | 10.67 | 4.79 | 11.36 | 15.08 | 8 |
| Robust OLS \| Histereza | 7 | 10.94 | 10.29 |  | 10.95 | 12.59 | 11.08 | 9.13 | 9 |
| Robust OLS \| MAD jednostronny | 8 | 11.19 | 10.66 |  | 11.29 | 12.94 | 11.42 | 9.11 | 11 |
| Robust OLS \| MRS | 9 | 11.17 | 10.68 |  | 11.26 | 12.92 | 11.43 | 9.09 | 10 |
| sin-EWMA \| Histereza | 10 | 11.09 | 11.04 |  | 11.33 | 4.78 | 12.30 | 15.96 | 12 |

### S0_domyslny / z pandemią

Trajektorii z kompletem metryk: 395. Test Friedmana: χ² = 8232, p = 0.0e+00. Różnica krytyczna Nemenyiego: 2.17. Najlepsza metoda: **OLS | Histereza**.

| metoda | miejsce | średnia rang (kryterium) | ranga wyniku | ≈ najlepsza (Nemenyi) | ranga: RMSE bazy | ranga: \|błąd skum. nadwyżki\| | ranga: RMSE spokojne | ranga: RMSE brzegi | miejsce wg RMSE |
|---|---|---|---|---|---|---|---|---|---|
| OLS \| Histereza | 1 | 3.46 | 2.44 | tak | 3.17 | 2.75 | 3.57 | 4.34 | 1 |
| OLS \| MAD jednostronny | 2 | 3.77 | 2.74 | tak | 3.45 | 3.85 | 3.76 | 4.02 | 2 |
| OLS \| MRS | 3 | 4.59 | 3.50 | tak | 4.26 | 5.36 | 4.51 | 4.23 | 3 |
| OLS \| MAD | 4 | 7.40 | 6.25 |  | 7.19 | 8.42 | 7.33 | 6.68 | 4 |
| Wavelet 6 + RSC \| Histereza | 5 | 10.32 | 9.28 |  | 8.37 | 8.10 | 8.19 | 16.60 | 5 |
| sin-EWMA \| MAD jednostronny | 6 | 10.06 | 9.68 |  | 10.14 | 4.52 | 10.83 | 14.76 | 7 |
| sin-EWMA \| Histereza | 7 | 10.36 | 10.17 |  | 10.48 | 3.92 | 11.54 | 15.49 | 9 |
| sin-EWMA \| MRS | 8 | 10.67 | 10.35 |  | 10.81 | 5.86 | 11.18 | 14.84 | 10 |
| Robust OLS \| Histereza | 9 | 11.00 | 10.41 |  | 10.98 | 12.65 | 11.15 | 9.23 | 11 |
| Robust OLS \| MAD jednostronny | 10 | 11.25 | 10.78 |  | 11.35 | 12.98 | 11.48 | 9.19 | 13 |

### S0_domyslny / bez pandemii

Trajektorii z kompletem metryk: 105. Test Friedmana: χ² = 1790, p = 0.0e+00. Różnica krytyczna Nemenyiego: 4.22. Najlepsza metoda: **OLS | MAD jednostronny**.

| metoda | miejsce | średnia rang (kryterium) | ranga wyniku | ≈ najlepsza (Nemenyi) | ranga: RMSE bazy | ranga: \|błąd skum. nadwyżki\| | ranga: RMSE spokojne | ranga: RMSE brzegi | miejsce wg RMSE |
|---|---|---|---|---|---|---|---|---|---|
| OLS \| MAD jednostronny | 1 | 4.81 | 3.66 | tak | 4.39 | 5.16 | 4.58 | 5.10 | 1 |
| OLS \| Histereza | 2 | 5.46 | 4.40 | tak | 4.90 | 5.41 | 5.27 | 6.27 | 2 |
| OLS \| MRS | 3 | 6.34 | 5.28 | tak | 6.09 | 6.57 | 6.39 | 6.32 | 3 |
| OLS \| MAD | 4 | 7.05 | 5.58 | tak | 6.70 | 8.46 | 6.74 | 6.29 | 4 |
| Robust OLS \| Histereza | 5 | 10.69 | 9.87 |  | 10.82 | 12.40 | 10.82 | 8.73 | 6 |
| Robust OLS \| MAD jednostronny | 6 | 10.96 | 10.21 |  | 11.09 | 12.78 | 11.16 | 8.81 | 10 |
| Robust OLS \| MRS | 7 | 10.85 | 10.23 |  | 11.08 | 12.68 | 11.07 | 8.58 | 9 |
| Wavelet 6 + RSC \| Histereza | 8 | 11.65 | 10.68 |  | 9.70 | 8.39 | 9.77 | 18.73 | 5 |
| OLS \| VPT1 | 9 | 11.61 | 11.11 |  | 11.68 | 14.11 | 11.83 | 8.82 | 11 |
| Robust OLS \| VPT1 | 10 | 11.62 | 11.28 |  | 11.84 | 13.70 | 11.95 | 9.00 | 12 |

### S1_bez_pandemii

Trajektorii z kompletem metryk: 500. Test Friedmana: χ² = 8817, p = 0.0e+00. Różnica krytyczna Nemenyiego: 1.93. Najlepsza metoda: **OLS | MAD jednostronny**.

| metoda | miejsce | średnia rang (kryterium) | ranga wyniku | ≈ najlepsza (Nemenyi) | ranga: RMSE bazy | ranga: \|błąd skum. nadwyżki\| | ranga: RMSE spokojne | ranga: RMSE brzegi | miejsce wg RMSE |
|---|---|---|---|---|---|---|---|---|---|
| OLS \| MAD jednostronny | 1 | 4.62 | 3.24 | tak | 4.45 | 4.83 | 4.64 | 4.56 | 1 |
| OLS \| Histereza | 2 | 4.96 | 3.80 | tak | 4.90 | 4.78 | 5.19 | 4.97 | 2 |
| OLS \| MRS | 3 | 5.87 | 4.77 | tak | 5.68 | 5.85 | 6.00 | 5.94 | 3 |
| OLS \| MAD | 4 | 7.23 | 5.81 |  | 7.07 | 8.35 | 7.21 | 6.28 | 4 |
| Robust OLS \| Histereza | 5 | 10.76 | 10.02 |  | 10.75 | 12.67 | 10.96 | 8.69 | 8 |
| Robust OLS \| MRS | 6 | 10.95 | 10.26 |  | 10.90 | 12.91 | 11.14 | 8.84 | 9 |
| Robust OLS \| MAD jednostronny | 7 | 10.98 | 10.33 |  | 10.95 | 12.97 | 11.19 | 8.83 | 10 |
| Wavelet 6 + RSC \| Histereza | 8 | 11.55 | 10.52 |  | 9.63 | 8.49 | 9.70 | 18.38 | 5 |
| OLS \| VPT1 | 9 | 11.95 | 11.60 |  | 12.17 | 13.93 | 12.36 | 9.35 | 12 |
| Robust OLS \| VPT1 | 10 | 11.85 | 11.61 |  | 11.89 | 14.10 | 12.12 | 9.29 | 11 |

### S2_krotka_historia

Trajektorii z kompletem metryk: 500. Test Friedmana: χ² = 10048, p = 0.0e+00. Różnica krytyczna Nemenyiego: 1.93. Najlepsza metoda: **Wavelet 6 + RSC | Histereza**.

| metoda | miejsce | średnia rang (kryterium) | ranga wyniku | ≈ najlepsza (Nemenyi) | ranga: RMSE bazy | ranga: \|błąd skum. nadwyżki\| | ranga: RMSE spokojne | ranga: RMSE brzegi | miejsce wg RMSE |
|---|---|---|---|---|---|---|---|---|---|
| Wavelet 6 + RSC \| Histereza | 1 | 5.97 | 4.70 | tak | 4.42 | 4.86 | 4.86 | 9.73 | 1 |
| OLS \| Histereza | 2 | 5.91 | 4.92 | tak | 5.61 | 5.16 | 5.59 | 7.27 | 2 |
| OLS \| MAD jednostronny | 3 | 6.14 | 5.10 | tak | 5.94 | 7.16 | 5.40 | 6.06 | 4 |
| Wavelet 6 + RSC \| MRS | 4 | 7.29 | 6.26 | tak | 5.79 | 7.82 | 5.74 | 9.84 | 3 |
| Wavelet 6 + RSC \| MAD jednostronny | 5 | 7.63 | 6.86 |  | 6.27 | 6.93 | 6.60 | 10.72 | 5 |
| OLS \| MRS | 6 | 7.81 | 6.99 |  | 7.60 | 8.93 | 7.15 | 7.56 | 6 |
| sin-EWMA \| MAD jednostronny | 7 | 9.16 | 8.73 |  | 8.05 | 4.13 | 9.72 | 14.76 | 7 |
| sin-EWMA \| Histereza | 8 | 9.46 | 9.16 |  | 8.49 | 3.57 | 10.36 | 15.43 | 8 |
| sin-EWMA \| MRS | 9 | 10.00 | 9.78 |  | 8.97 | 5.25 | 10.55 | 15.22 | 9 |
| OLS \| MAD | 10 | 10.71 | 10.14 |  | 10.86 | 12.23 | 10.14 | 9.59 | 10 |

## Rankingi według RMSE bazy

### S0_domyslny (RMSE)

Trajektorii: 500. Test Friedmana: χ² = 9479, p = 0.0e+00. Różnica krytyczna Nemenyiego: 1.93. Najlepsza metoda: **OLS | Histereza**.

| metoda | średnia ranga | % wygranych | ≈ najlepsza (Nemenyi) | p Holm vs najlepsza | RMSE bazy /100k | Δ RMSE vs najlepsza /100k | Δ 95% CI ± | bias /100k | wzgl. RMSE % | błąd skum. nadwyżki % | skill vs OLS | RMSE pandemia /100k | RMSE spokojne /100k | RMSE brzegi /100k | ms / trajektorię |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OLS \| Histereza | 3.53 | 40.00 | tak | — | 15.58 | 0.00 | 0.00 | 0.23 | 1.53 | -0.78 | 0.78 | 16.33 | 15.45 | 16.62 | 13.48 |
| OLS \| MAD jednostronny | 3.65 | 17.40 | tak | 0.00 | 15.85 | 0.27 | 0.06 | 1.87 | 1.56 | -2.19 | 0.78 | 17.30 | 15.64 | 16.83 | 12.62 |
| OLS \| MRS | 4.65 | 8.40 | tak | 0.00 | 16.25 | 0.67 | 0.12 | 3.81 | 1.60 | -3.01 | 0.77 | 17.80 | 16.02 | 17.14 | 59.20 |
| OLS \| MAD | 7.09 | 1.20 |  | 0.00 | 17.79 | 2.21 | 0.21 | 6.90 | 1.76 | -5.67 | 0.74 | 21.42 | 17.30 | 19.10 | 12.65 |
| Wavelet 6 + RSC \| Histereza | 8.65 | 21.00 |  | 0.00 | 17.91 | 2.33 | 0.44 | 4.42 | 1.76 | -5.29 | 0.73 | 24.67 | 17.14 | 25.41 | 7.57 |
| Wavelet 6 + RSC \| MRS | 10.16 | 5.20 |  | 0.00 | 18.39 | 2.81 | 0.45 | 6.23 | 1.81 | -6.60 | 0.72 | 25.96 | 17.43 | 25.28 | 54.92 |
| Wavelet 6 + RSC \| MAD jednostronny | 10.52 | 2.60 |  | 0.00 | 18.48 | 2.90 | 0.46 | 5.37 | 1.82 | -6.56 | 0.72 | 26.91 | 17.47 | 25.29 | 6.13 |
| sin-EWMA \| MAD jednostronny | 10.67 | 0.00 |  | 0.00 | 19.06 | 3.49 | 0.29 | 1.20 | 1.87 | -1.86 | 0.68 | 20.09 | 18.74 | 26.03 | 5.97 |
| Robust OLS \| Histereza | 10.95 | 0.00 |  | 0.00 | 19.22 | 3.64 | 0.22 | 8.80 | 1.90 | -7.41 | 0.71 | 25.00 | 18.56 | 20.06 | 100.83 |
| Robust OLS \| MRS | 11.26 | 0.00 |  | 0.00 | 19.24 | 3.67 | 0.22 | 8.88 | 1.90 | -7.44 | 0.70 | 25.01 | 18.58 | 20.05 | 144.47 |
| Robust OLS \| MAD jednostronny | 11.29 | 0.00 |  | 0.00 | 19.25 | 3.67 | 0.22 | 8.83 | 1.90 | -7.44 | 0.70 | 25.05 | 18.58 | 20.07 | 93.50 |
| sin-EWMA \| Histereza | 11.33 | 1.20 |  | 0.00 | 19.31 | 3.73 | 0.33 | -0.74 | 1.89 | 0.14 | 0.66 | 19.19 | 19.09 | 26.77 | 6.96 |
| sin-EWMA \| MRS | 11.64 | 0.00 |  | 0.00 | 19.51 | 3.93 | 0.32 | 2.94 | 1.92 | -2.63 | 0.65 | 20.47 | 19.11 | 26.39 | 56.12 |
| Robust OLS \| VPT1 | 12.30 | 0.00 |  | 0.00 | 19.31 | 3.74 | 0.22 | 9.01 | 1.91 | -7.52 | 0.70 | 25.07 | 18.64 | 20.10 | 74.51 |
| Robust OLS \| MAD | 13.06 | 0.00 |  | 0.00 | 19.37 | 3.79 | 0.22 | 9.06 | 1.92 | -7.58 | 0.70 | 25.24 | 18.69 | 20.17 | 88.57 |
| Wavelet 6 + RSC \| VPT1 | 14.66 | 1.60 |  | 0.00 | 20.65 | 5.07 | 0.53 | 8.62 | 2.03 | -10.07 | 0.66 | 30.92 | 18.87 | 26.24 | 6.40 |
| OLS \| VPT1 | 14.73 | 0.80 |  | 0.00 | 20.63 | 5.06 | 0.36 | 11.05 | 2.04 | -8.50 | 0.68 | 24.34 | 19.93 | 21.11 | 12.39 |
| sin-EWMA \| MAD | 15.06 | 0.00 |  | 0.00 | 20.93 | 5.35 | 0.38 | 6.56 | 2.06 | -5.94 | 0.63 | 23.01 | 20.23 | 26.95 | 5.69 |
| Wavelet 6 + RSC \| MAD | 15.16 | 0.60 |  | 0.00 | 21.42 | 5.85 | 0.59 | 8.66 | 2.11 | -10.06 | 0.65 | 41.49 | 19.30 | 27.43 | 6.32 |
| Robust OLS \| Brak | 15.21 | 0.00 |  | 0.00 | 19.60 | 4.02 | 0.23 | 9.47 | 1.94 | -7.85 | 0.69 | 25.65 | 18.90 | 20.34 | 25.28 |
| sin-EWMA \| VPT1 | 19.16 | 0.00 |  | 0.00 | 22.92 | 7.34 | 0.40 | 9.86 | 2.26 | -9.34 | 0.59 | 27.62 | 21.49 | 26.95 | 5.73 |
| Robust OLS \| RFD | 20.74 | 0.00 |  | 0.00 | 29.13 | 13.55 | 1.06 | 16.65 | 2.88 | -13.84 | 0.34 | 51.78 | 27.46 | 33.05 | 91.20 |
| Wavelet 6 + RSC \| Brak | 22.54 | 0.00 |  | 0.00 | 37.28 | 21.71 | 1.15 | 15.11 | 3.66 | -23.36 | 0.08 | 130.67 | 28.98 | 31.29 | 4.39 |
| OLS \| Brak | 23.89 | 0.00 |  | 0.00 | 38.84 | 23.27 | 0.99 | 25.71 | 3.83 | -21.70 | 0.00 | 80.75 | 35.93 | 36.24 | 6.30 |
| sin-EWMA \| Brak | 25.17 | 0.00 |  | 0.00 | 41.18 | 25.61 | 1.02 | 22.45 | 4.05 | -26.17 | -0.15 | 120.65 | 33.32 | 33.50 | 4.94 |
| OLS \| RFD | 25.57 | 0.00 |  | 0.00 | 50.27 | 34.69 | 1.74 | 33.83 | 4.95 | -27.24 | -0.89 | 99.69 | 47.02 | 48.38 | 15.47 |
| Wavelet 6 + RSC \| RFD | 25.66 | 0.00 |  | 0.00 | 55.19 | 39.61 | 2.21 | 26.13 | 5.42 | -31.72 | -1.32 | 167.53 | 45.87 | 40.41 | 9.80 |
| sin-EWMA \| RFD | 27.72 | 0.00 |  | 0.00 | 76.91 | 61.33 | 2.83 | 41.37 | 7.53 | -34.83 | -3.61 | 145.76 | 71.32 | 48.66 | 9.43 |

### S0_domyslny / z pandemią (RMSE)

Trajektorii: 395. Test Friedmana: χ² = 7929, p = 0.0e+00. Różnica krytyczna Nemenyiego: 2.17. Najlepsza metoda: **OLS | Histereza**.

| metoda | średnia ranga | % wygranych | ≈ najlepsza (Nemenyi) | p Holm vs najlepsza | RMSE bazy /100k | Δ RMSE vs najlepsza /100k | Δ 95% CI ± | bias /100k | wzgl. RMSE % | błąd skum. nadwyżki % | skill vs OLS | RMSE pandemia /100k | RMSE spokojne /100k | RMSE brzegi /100k | ms / trajektorię |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OLS \| Histereza | 3.17 | 43.54 | tak | — | 15.60 | 0.00 | 0.00 | 0.52 | 1.54 | -1.12 | 0.84 | 16.33 | 15.46 | 16.60 | 17.07 |
| OLS \| MAD jednostronny | 3.45 | 17.72 | tak | 0.00 | 15.92 | 0.32 | 0.07 | 2.23 | 1.57 | -2.45 | 0.84 | 17.30 | 15.69 | 16.85 | 15.98 |
| OLS \| MRS | 4.26 | 6.33 | tak | 0.00 | 16.28 | 0.68 | 0.08 | 4.73 | 1.61 | -3.54 | 0.83 | 17.80 | 16.02 | 17.11 | 74.94 |
| OLS \| MAD | 7.19 | 0.51 |  | 0.00 | 18.04 | 2.43 | 0.25 | 7.27 | 1.79 | -5.70 | 0.80 | 21.42 | 17.48 | 19.41 | 16.01 |
| Wavelet 6 + RSC \| Histereza | 8.37 | 21.77 |  | 0.00 | 18.14 | 2.53 | 0.50 | 4.61 | 1.78 | -5.33 | 0.80 | 24.67 | 17.25 | 25.46 | 9.58 |
| Wavelet 6 + RSC \| MRS | 9.97 | 5.57 |  | 0.00 | 18.64 | 3.04 | 0.51 | 6.69 | 1.83 | -6.69 | 0.79 | 25.96 | 17.55 | 25.27 | 69.51 |
| sin-EWMA \| MAD jednostronny | 10.14 | 0.00 |  | 0.00 | 19.17 | 3.57 | 0.33 | 1.62 | 1.88 | -2.24 | 0.76 | 20.09 | 18.80 | 26.02 | 7.55 |
| Wavelet 6 + RSC \| MAD jednostronny | 10.38 | 2.28 |  | 0.00 | 18.77 | 3.16 | 0.52 | 5.61 | 1.84 | -6.57 | 0.79 | 26.91 | 17.62 | 25.41 | 7.76 |
| sin-EWMA \| Histereza | 10.48 | 1.52 |  | 0.00 | 19.34 | 3.74 | 0.39 | -0.37 | 1.89 | -0.36 | 0.75 | 19.19 | 19.10 | 26.65 | 8.80 |
| sin-EWMA \| MRS | 10.81 | 0.00 |  | 0.00 | 19.38 | 3.77 | 0.33 | 3.98 | 1.91 | -3.37 | 0.76 | 20.47 | 18.93 | 26.03 | 71.04 |
| Robust OLS \| Histereza | 10.98 | 0.00 |  | 0.00 | 19.58 | 3.98 | 0.25 | 9.30 | 1.94 | -7.44 | 0.77 | 25.00 | 18.83 | 20.33 | 127.63 |
| Robust OLS \| MRS | 11.30 | 0.00 |  | 0.00 | 19.61 | 4.00 | 0.25 | 9.39 | 1.94 | -7.46 | 0.77 | 25.01 | 18.86 | 20.32 | 182.88 |
| Robust OLS \| MAD jednostronny | 11.35 | 0.00 |  | 0.00 | 19.61 | 4.01 | 0.25 | 9.33 | 1.94 | -7.46 | 0.77 | 25.05 | 18.86 | 20.34 | 118.36 |
| Robust OLS \| VPT1 | 12.42 | 0.00 |  | 0.00 | 19.68 | 4.08 | 0.25 | 9.52 | 1.95 | -7.54 | 0.77 | 25.07 | 18.93 | 20.38 | 94.31 |
| Robust OLS \| MAD | 13.09 | 0.00 |  | 0.00 | 19.74 | 4.13 | 0.25 | 9.55 | 1.95 | -7.59 | 0.77 | 25.24 | 18.97 | 20.44 | 112.12 |
| Wavelet 6 + RSC \| VPT1 | 14.81 | 0.51 |  | 0.00 | 21.18 | 5.57 | 0.59 | 9.17 | 2.08 | -10.15 | 0.74 | 30.92 | 19.18 | 26.48 | 8.10 |
| sin-EWMA \| MAD | 14.93 | 0.00 |  | 0.00 | 21.25 | 5.65 | 0.43 | 7.02 | 2.10 | -6.01 | 0.72 | 23.01 | 20.48 | 27.10 | 7.21 |
| Robust OLS \| Brak | 15.25 | 0.00 |  | 0.00 | 19.98 | 4.37 | 0.26 | 9.97 | 1.98 | -7.85 | 0.76 | 25.65 | 19.19 | 20.62 | 32.00 |
| OLS \| VPT1 | 15.54 | 0.25 |  | 0.00 | 21.27 | 5.66 | 0.40 | 11.99 | 2.10 | -8.74 | 0.73 | 24.34 | 20.49 | 21.64 | 15.68 |
| Wavelet 6 + RSC \| MAD | 15.64 | 0.00 |  | 0.00 | 22.25 | 6.65 | 0.67 | 9.30 | 2.19 | -10.44 | 0.72 | 41.49 | 19.76 | 27.90 | 8.00 |
| sin-EWMA \| VPT1 | 19.35 | 0.00 |  | 0.00 | 23.54 | 7.94 | 0.46 | 10.78 | 2.32 | -9.68 | 0.67 | 27.62 | 21.94 | 27.32 | 7.25 |
| Robust OLS \| RFD | 20.84 | 0.00 |  | 0.00 | 30.64 | 15.04 | 1.25 | 17.69 | 3.03 | -14.24 | 0.41 | 51.78 | 28.67 | 34.40 | 115.45 |
| Wavelet 6 + RSC \| Brak | 23.67 | 0.00 |  | 0.00 | 41.53 | 25.92 | 1.09 | 16.82 | 4.07 | -25.53 | 0.04 | 130.67 | 31.46 | 32.48 | 5.56 |
| OLS \| Brak | 24.13 | 0.00 |  | 0.00 | 42.63 | 27.03 | 0.92 | 28.20 | 4.20 | -23.13 | 0.00 | 80.75 | 39.15 | 39.28 | 7.98 |
| sin-EWMA \| Brak | 25.22 | 0.00 |  | 0.00 | 45.09 | 29.49 | 0.94 | 24.59 | 4.43 | -27.96 | -0.14 | 120.65 | 35.70 | 34.88 | 6.25 |
| OLS \| RFD | 25.55 | 0.00 |  | 0.00 | 54.51 | 38.91 | 1.92 | 36.61 | 5.36 | -28.53 | -0.82 | 99.69 | 50.64 | 51.40 | 19.59 |
| Wavelet 6 + RSC \| RFD | 25.99 | 0.00 |  | 0.00 | 60.99 | 45.39 | 2.42 | 28.73 | 5.98 | -34.25 | -1.36 | 167.53 | 49.83 | 42.02 | 12.40 |
| sin-EWMA \| RFD | 27.69 | 0.00 |  | 0.00 | 83.63 | 68.02 | 3.14 | 44.70 | 8.18 | -36.28 | -3.47 | 145.76 | 76.95 | 50.76 | 11.94 |

### S0_domyslny / bez pandemii (RMSE)

Trajektorii: 105. Test Friedmana: χ² = 1678, p = 0.0e+00. Różnica krytyczna Nemenyiego: 4.22. Najlepsza metoda: **OLS | MAD jednostronny**.

| metoda | średnia ranga | % wygranych | ≈ najlepsza (Nemenyi) | p Holm vs najlepsza | RMSE bazy /100k | Δ RMSE vs najlepsza /100k | Δ 95% CI ± | bias /100k | wzgl. RMSE % | błąd skum. nadwyżki % | skill vs OLS | RMSE pandemia /100k | RMSE spokojne /100k | RMSE brzegi /100k | ms / trajektorię |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OLS \| MAD jednostronny | 4.39 | 16.19 | tak | — | 15.56 | 0.00 | 0.00 | 0.50 | 1.53 | -1.21 | 0.57 | — | 15.46 | 16.75 | 60.12 |
| OLS \| Histereza | 4.90 | 26.67 | tak | 0.49 | 15.48 | -0.09 | 0.13 | -0.88 | 1.52 | 0.50 | 0.57 | — | 15.42 | 16.70 | 64.21 |
| OLS \| MRS | 6.09 | 16.19 | tak | 0.46 | 16.13 | 0.56 | 0.44 | 0.34 | 1.58 | -1.02 | 0.54 | — | 16.01 | 17.25 | 281.91 |
| OLS \| MAD | 6.70 | 3.81 | tak | 0.00 | 16.87 | 1.30 | 0.25 | 5.50 | 1.66 | -5.59 | 0.52 | — | 16.60 | 17.93 | 60.24 |
| Wavelet 6 + RSC \| Histereza | 9.70 | 18.10 |  | 0.01 | 17.07 | 1.50 | 0.94 | 3.73 | 1.68 | -5.11 | 0.47 | — | 16.72 | 25.22 | 36.04 |
| Robust OLS \| Histereza | 10.82 | 0.00 |  | 0.00 | 17.86 | 2.30 | 0.33 | 6.93 | 1.76 | -7.30 | 0.46 | — | 17.51 | 19.03 | 480.14 |
| Wavelet 6 + RSC \| MRS | 10.88 | 3.81 |  | 0.00 | 17.41 | 1.85 | 0.93 | 4.51 | 1.71 | -6.25 | 0.45 | — | 16.97 | 25.29 | 261.51 |
| Wavelet 6 + RSC \| MAD jednostronny | 11.03 | 3.81 |  | 0.00 | 17.40 | 1.83 | 0.95 | 4.44 | 1.71 | -6.52 | 0.45 | — | 16.91 | 24.83 | 29.18 |
| Robust OLS \| MRS | 11.08 | 0.00 |  | 0.00 | 17.88 | 2.32 | 0.33 | 6.97 | 1.76 | -7.35 | 0.46 | — | 17.53 | 19.04 | 687.97 |
| Robust OLS \| MAD jednostronny | 11.09 | 0.00 |  | 0.00 | 17.88 | 2.31 | 0.32 | 6.96 | 1.76 | -7.34 | 0.46 | — | 17.52 | 19.05 | 445.26 |
| OLS \| VPT1 | 11.68 | 2.86 |  | 0.00 | 18.26 | 2.69 | 0.52 | 7.51 | 1.80 | -7.57 | 0.45 | — | 17.86 | 19.13 | 58.98 |
| Robust OLS \| VPT1 | 11.84 | 0.00 |  | 0.00 | 17.93 | 2.36 | 0.33 | 7.10 | 1.77 | -7.44 | 0.46 | — | 17.57 | 19.06 | 354.80 |
| sin-EWMA \| MAD jednostronny | 12.64 | 0.00 |  | 0.00 | 18.66 | 3.09 | 0.53 | -0.35 | 1.83 | -0.43 | 0.36 | — | 18.52 | 26.07 | 28.41 |
| Robust OLS \| MAD | 12.95 | 0.00 |  | 0.00 | 18.00 | 2.43 | 0.33 | 7.21 | 1.77 | -7.55 | 0.46 | — | 17.63 | 19.13 | 421.77 |
| Wavelet 6 + RSC \| MAD | 13.32 | 2.86 |  | 0.00 | 18.30 | 2.74 | 1.01 | 6.28 | 1.80 | -8.64 | 0.40 | — | 17.56 | 25.63 | 30.10 |
| Wavelet 6 + RSC \| VPT1 | 14.10 | 5.71 |  | 0.00 | 18.65 | 3.09 | 1.05 | 6.53 | 1.83 | -9.77 | 0.39 | — | 17.68 | 25.32 | 30.49 |
| sin-EWMA \| Histereza | 14.51 | 0.00 |  | 0.00 | 19.17 | 3.60 | 0.64 | -2.12 | 1.87 | 2.04 | 0.31 | — | 19.04 | 27.21 | 33.12 |
| sin-EWMA \| MRS | 14.77 | 0.00 |  | 0.00 | 20.02 | 4.46 | 0.87 | -0.98 | 1.96 | 0.15 | 0.23 | — | 19.78 | 27.73 | 267.23 |
| Robust OLS \| Brak | 15.03 | 0.00 |  | 0.00 | 18.17 | 2.60 | 0.35 | 7.57 | 1.79 | -7.87 | 0.45 | — | 17.79 | 19.25 | 120.36 |
| sin-EWMA \| MAD | 15.52 | 0.00 |  | 0.00 | 19.71 | 4.15 | 0.76 | 4.84 | 1.94 | -5.67 | 0.29 | — | 19.32 | 26.40 | 27.11 |
| Wavelet 6 + RSC \| Brak | 18.26 | 0.00 |  | 0.00 | 21.33 | 5.77 | 1.18 | 8.70 | 2.09 | -15.20 | 0.20 | — | 19.68 | 26.83 | 20.90 |
| sin-EWMA \| VPT1 | 18.44 | 0.00 |  | 0.00 | 20.55 | 4.99 | 0.59 | 6.39 | 2.02 | -8.04 | 0.28 | — | 19.79 | 25.57 | 27.29 |
| Robust OLS \| RFD | 20.39 | 0.00 |  | 0.00 | 23.43 | 7.87 | 1.38 | 12.74 | 2.32 | -12.34 | 0.04 | — | 22.92 | 27.96 | 434.31 |
| OLS \| Brak | 22.98 | 0.00 |  | 0.00 | 24.60 | 9.04 | 0.92 | 16.32 | 2.43 | -16.31 | 0.00 | — | 23.84 | 24.83 | 30.02 |
| Wavelet 6 + RSC \| RFD | 24.42 | 0.00 |  | 0.00 | 33.34 | 17.78 | 2.47 | 16.34 | 3.30 | -22.21 | -1.17 | — | 30.99 | 34.36 | 46.64 |
| sin-EWMA \| Brak | 24.99 | 0.00 |  | 0.00 | 26.48 | 10.92 | 0.91 | 14.39 | 2.61 | -19.42 | -0.18 | — | 24.38 | 28.32 | 23.51 |
| OLS \| RFD | 25.64 | 0.00 |  | 0.00 | 34.32 | 18.75 | 2.14 | 23.40 | 3.40 | -22.40 | -1.13 | — | 33.41 | 37.03 | 73.68 |
| sin-EWMA \| RFD | 27.84 | 0.00 |  | 0.00 | 51.64 | 36.08 | 3.58 | 28.86 | 5.10 | -29.40 | -4.12 | — | 50.13 | 40.77 | 44.91 |

### S1_bez_pandemii (RMSE)

Trajektorii: 500. Test Friedmana: χ² = 8060, p = 0.0e+00. Różnica krytyczna Nemenyiego: 1.93. Najlepsza metoda: **OLS | MAD jednostronny**.

| metoda | średnia ranga | % wygranych | ≈ najlepsza (Nemenyi) | p Holm vs najlepsza | RMSE bazy /100k | Δ RMSE vs najlepsza /100k | Δ 95% CI ± | bias /100k | wzgl. RMSE % | błąd skum. nadwyżki % | skill vs OLS | RMSE pandemia /100k | RMSE spokojne /100k | RMSE brzegi /100k | ms / trajektorię |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OLS \| MAD jednostronny | 4.45 | 19.00 | tak | — | 15.40 | 0.00 | 0.00 | 0.52 | 1.51 | -1.37 | 0.58 | — | 15.32 | 16.44 | 21.04 |
| OLS \| Histereza | 4.90 | 24.20 | tak | 0.52 | 15.37 | -0.03 | 0.05 | -0.78 | 1.51 | 0.17 | 0.58 | — | 15.32 | 16.32 | 21.07 |
| OLS \| MRS | 5.68 | 15.00 | tak | 0.00 | 15.79 | 0.39 | 0.17 | 0.48 | 1.55 | -1.17 | 0.56 | — | 15.71 | 16.98 | 108.94 |
| OLS \| MAD | 7.07 | 2.60 |  | 0.00 | 16.66 | 1.26 | 0.11 | 5.42 | 1.65 | -5.69 | 0.53 | — | 16.41 | 17.84 | 17.38 |
| Wavelet 6 + RSC \| Histereza | 9.63 | 21.20 |  | 0.00 | 17.04 | 1.64 | 0.42 | 3.73 | 1.68 | -5.22 | 0.46 | — | 16.65 | 25.26 | 9.71 |
| Wavelet 6 + RSC \| MRS | 10.49 | 5.20 |  | 0.00 | 17.28 | 1.89 | 0.42 | 4.46 | 1.70 | -6.18 | 0.45 | — | 16.83 | 25.34 | 90.12 |
| Wavelet 6 + RSC \| MAD jednostronny | 10.71 | 5.80 |  | 0.00 | 17.36 | 1.96 | 0.42 | 4.42 | 1.71 | -6.59 | 0.44 | — | 16.83 | 25.15 | 7.59 |
| Robust OLS \| Histereza | 10.75 | 0.00 |  | 0.00 | 17.69 | 2.29 | 0.15 | 6.97 | 1.75 | -7.44 | 0.48 | — | 17.35 | 19.02 | 115.65 |
| Robust OLS \| MRS | 10.90 | 0.00 |  | 0.00 | 17.71 | 2.31 | 0.15 | 7.00 | 1.75 | -7.46 | 0.48 | — | 17.37 | 19.03 | 185.98 |
| Robust OLS \| MAD jednostronny | 10.95 | 0.20 |  | 0.00 | 17.71 | 2.31 | 0.15 | 7.00 | 1.75 | -7.48 | 0.48 | — | 17.37 | 19.03 | 117.06 |
| Robust OLS \| VPT1 | 11.89 | 0.00 |  | 0.00 | 17.76 | 2.36 | 0.16 | 7.15 | 1.76 | -7.58 | 0.47 | — | 17.42 | 19.08 | 93.77 |
| OLS \| VPT1 | 12.17 | 0.80 |  | 0.00 | 18.12 | 2.72 | 0.24 | 7.59 | 1.79 | -7.79 | 0.46 | — | 17.74 | 19.27 | 20.17 |
| Robust OLS \| MAD | 12.83 | 0.00 |  | 0.00 | 17.82 | 2.42 | 0.16 | 7.23 | 1.76 | -7.66 | 0.47 | — | 17.47 | 19.12 | 105.63 |
| sin-EWMA \| MAD jednostronny | 13.00 | 0.40 |  | 0.00 | 18.61 | 3.21 | 0.30 | -0.02 | 1.83 | -1.10 | 0.37 | — | 18.44 | 25.76 | 8.08 |
| Wavelet 6 + RSC \| MAD | 13.31 | 1.80 |  | 0.00 | 18.18 | 2.78 | 0.44 | 6.20 | 1.79 | -8.65 | 0.40 | — | 17.42 | 25.80 | 8.13 |
| Wavelet 6 + RSC \| VPT1 | 13.93 | 2.80 |  | 0.00 | 18.57 | 3.18 | 0.46 | 6.49 | 1.83 | -9.76 | 0.38 | — | 17.58 | 25.58 | 8.13 |
| sin-EWMA \| Histereza | 14.26 | 0.40 |  | 0.00 | 19.01 | 3.62 | 0.34 | -1.64 | 1.86 | 1.08 | 0.33 | — | 18.88 | 26.59 | 9.64 |
| Robust OLS \| Brak | 14.84 | 0.00 |  | 0.00 | 17.99 | 2.59 | 0.16 | 7.59 | 1.78 | -7.97 | 0.46 | — | 17.63 | 19.26 | 30.12 |
| sin-EWMA \| MRS | 14.91 | 0.00 |  | 0.00 | 19.94 | 4.54 | 0.47 | -0.51 | 1.95 | -0.70 | 0.25 | — | 19.68 | 27.04 | 101.10 |
| sin-EWMA \| MAD | 15.94 | 0.20 |  | 0.00 | 19.78 | 4.38 | 0.46 | 5.02 | 1.96 | -6.19 | 0.27 | — | 19.31 | 26.75 | 8.00 |
| Wavelet 6 + RSC \| Brak | 18.46 | 0.00 |  | 0.00 | 21.34 | 5.94 | 0.52 | 8.65 | 2.10 | -15.15 | 0.20 | — | 19.63 | 27.66 | 5.88 |
| sin-EWMA \| VPT1 | 18.66 | 0.00 |  | 0.00 | 20.58 | 5.18 | 0.33 | 6.67 | 2.03 | -8.51 | 0.28 | — | 19.78 | 26.08 | 8.93 |
| Robust OLS \| RFD | 20.35 | 0.40 |  | 0.00 | 23.00 | 7.60 | 0.59 | 12.29 | 2.27 | -12.07 | 0.06 | — | 22.48 | 27.09 | 109.37 |
| OLS \| Brak | 23.08 | 0.00 |  | 0.00 | 24.67 | 9.27 | 0.43 | 16.49 | 2.44 | -16.59 | 0.00 | — | 23.86 | 25.65 | 9.40 |
| Wavelet 6 + RSC \| RFD | 24.75 | 0.00 |  | 0.00 | 34.98 | 19.58 | 1.19 | 16.90 | 3.43 | -22.92 | -1.45 | — | 32.69 | 38.04 | 11.21 |
| sin-EWMA \| Brak | 24.92 | 0.00 |  | 0.00 | 26.60 | 11.20 | 0.47 | 14.68 | 2.63 | -19.79 | -0.19 | — | 24.44 | 29.09 | 6.56 |
| OLS \| RFD | 25.44 | 0.00 |  | 0.00 | 34.07 | 18.67 | 0.98 | 23.18 | 3.36 | -22.23 | -1.13 | — | 33.13 | 35.79 | 20.11 |
| sin-EWMA \| RFD | 27.73 | 0.00 |  | 0.00 | 52.95 | 37.55 | 1.67 | 29.19 | 5.18 | -28.73 | -4.58 | — | 51.76 | 41.67 | 11.29 |

### S2_krotka_historia (RMSE)

Trajektorii: 500. Test Friedmana: χ² = 10199, p = 0.0e+00. Różnica krytyczna Nemenyiego: 1.93. Najlepsza metoda: **Wavelet 6 + RSC | Histereza**.

| metoda | średnia ranga | % wygranych | ≈ najlepsza (Nemenyi) | p Holm vs najlepsza | RMSE bazy /100k | Δ RMSE vs najlepsza /100k | Δ 95% CI ± | bias /100k | wzgl. RMSE % | błąd skum. nadwyżki % | skill vs OLS | RMSE pandemia /100k | RMSE spokojne /100k | RMSE brzegi /100k | ms / trajektorię |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Wavelet 6 + RSC \| Histereza | 4.42 | 31.00 | tak | — | 21.86 | 0.00 | 0.00 | 7.85 | 2.15 | -7.15 | 0.92 | 27.33 | 19.76 | 24.37 | 6.69 |
| OLS \| Histereza | 5.61 | 17.80 | tak | 0.00 | 23.90 | 2.03 | 0.52 | 6.40 | 2.35 | -7.24 | 0.91 | 33.04 | 20.96 | 22.64 | 12.70 |
| Wavelet 6 + RSC \| MRS | 5.79 | 6.40 | tak | 0.00 | 23.13 | 1.26 | 0.34 | 11.22 | 2.28 | -8.74 | 0.91 | 30.19 | 20.41 | 24.65 | 27.01 |
| OLS \| MAD jednostronny | 5.94 | 6.40 | tak | 0.00 | 24.54 | 2.67 | 0.51 | 8.79 | 2.42 | -8.75 | 0.90 | 35.71 | 21.06 | 21.89 | 11.91 |
| Wavelet 6 + RSC \| MAD jednostronny | 6.27 | 2.00 | tak | 0.00 | 23.18 | 1.32 | 0.11 | 9.38 | 2.28 | -8.30 | 0.91 | 30.25 | 20.64 | 24.88 | 6.40 |
| OLS \| MRS | 7.60 | 2.40 |  | 0.00 | 26.72 | 4.85 | 1.07 | 12.21 | 2.63 | -10.28 | 0.88 | 39.53 | 22.60 | 23.62 | 38.16 |
| sin-EWMA \| MAD jednostronny | 8.05 | 7.20 |  | 0.00 | 25.94 | 4.08 | 0.78 | 5.56 | 2.55 | -4.11 | 0.87 | 27.46 | 24.77 | 31.69 | 6.16 |
| sin-EWMA \| Histereza | 8.49 | 20.60 |  | 0.00 | 26.31 | 4.45 | 0.88 | 2.80 | 2.57 | -2.26 | 0.86 | 26.70 | 25.35 | 32.87 | 6.91 |
| sin-EWMA \| MRS | 8.97 | 4.20 |  | 0.00 | 26.52 | 4.65 | 0.78 | 8.07 | 2.61 | -5.17 | 0.87 | 28.15 | 25.12 | 32.01 | 29.13 |
| OLS \| MAD | 10.86 | 0.40 |  | 0.00 | 29.80 | 7.94 | 0.78 | 15.39 | 2.94 | -12.83 | 0.86 | 45.63 | 24.70 | 25.63 | 12.26 |
| sin-EWMA \| MAD | 11.00 | 0.80 |  | 0.00 | 28.54 | 6.67 | 0.79 | 11.13 | 2.82 | -7.42 | 0.85 | 31.04 | 26.70 | 33.53 | 6.57 |
| Wavelet 6 + RSC \| MAD | 12.03 | 0.00 |  | 0.00 | 29.21 | 7.35 | 0.59 | 15.10 | 2.88 | -12.40 | 0.86 | 42.77 | 24.79 | 29.94 | 6.18 |
| Wavelet 6 + RSC \| VPT1 | 12.70 | 0.40 |  | 0.00 | 29.81 | 7.95 | 0.54 | 16.11 | 2.92 | -14.31 | 0.86 | 45.57 | 24.06 | 27.12 | 6.06 |
| Robust OLS \| MRS | 13.33 | 0.40 |  | 0.00 | 31.50 | 9.63 | 0.69 | 16.90 | 3.10 | -14.17 | 0.84 | 50.41 | 25.94 | 25.59 | 103.70 |
| Robust OLS \| Histereza | 13.56 | 0.00 |  | 0.00 | 31.56 | 9.69 | 0.69 | 16.78 | 3.11 | -14.19 | 0.84 | 50.62 | 25.97 | 25.61 | 104.53 |
| Robust OLS \| MAD jednostronny | 14.07 | 0.00 |  | 0.00 | 31.66 | 9.79 | 0.69 | 16.80 | 3.12 | -14.26 | 0.84 | 50.84 | 26.04 | 25.66 | 105.73 |
| Robust OLS \| VPT1 | 14.54 | 0.00 |  | 0.00 | 31.76 | 9.90 | 0.69 | 17.34 | 3.13 | -14.38 | 0.84 | 50.65 | 26.17 | 25.81 | 80.29 |
| Robust OLS \| MAD | 15.02 | 0.00 |  | 0.00 | 31.90 | 10.03 | 0.70 | 17.14 | 3.14 | -14.42 | 0.84 | 51.23 | 26.23 | 25.83 | 104.24 |
| Robust OLS \| Brak | 17.52 | 0.00 |  | 0.00 | 32.55 | 10.68 | 0.71 | 17.88 | 3.21 | -14.90 | 0.83 | 52.51 | 26.71 | 26.19 | 31.08 |
| sin-EWMA \| VPT1 | 17.92 | 0.00 |  | 0.00 | 36.13 | 14.26 | 0.76 | 20.08 | 3.56 | -14.15 | 0.78 | 46.64 | 31.59 | 36.23 | 6.46 |
| OLS \| VPT1 | 19.11 | 0.00 |  | 0.00 | 37.82 | 15.95 | 0.89 | 23.93 | 3.72 | -18.13 | 0.78 | 58.06 | 30.95 | 30.45 | 11.93 |
| Wavelet 6 + RSC \| Brak | 22.78 | 0.00 |  | 0.00 | 60.46 | 38.59 | 1.26 | 29.92 | 5.90 | -31.56 | 0.45 | 127.64 | 43.77 | 38.47 | 4.82 |
| Robust OLS \| RFD | 23.43 | 0.00 |  | 0.00 | 85.74 | 63.88 | 4.89 | 48.86 | 8.47 | -38.16 | -0.63 | 149.96 | 71.02 | 61.92 | 117.42 |
| sin-EWMA \| Brak | 24.00 | 0.00 |  | 0.00 | 68.56 | 46.70 | 1.23 | 39.91 | 6.72 | -33.69 | 0.26 | 126.14 | 53.01 | 52.12 | 4.34 |
| Wavelet 6 + RSC \| RFD | 24.76 | 0.00 |  | 0.00 | 90.79 | 68.93 | 3.72 | 52.66 | 8.91 | -43.47 | -0.57 | 172.63 | 72.65 | 57.48 | 10.48 |
| OLS \| Brak | 25.55 | 0.00 |  | 0.00 | 81.14 | 59.27 | 1.56 | 47.60 | 7.95 | -41.42 | 0.00 | 155.18 | 62.68 | 53.85 | 7.42 |
| OLS \| RFD | 25.99 | 0.00 |  | 0.00 | 107.43 | 85.57 | 4.57 | 64.04 | 10.55 | -49.72 | -1.22 | 190.49 | 89.01 | 74.79 | 17.63 |
| sin-EWMA \| RFD | 26.71 | 0.00 |  | 0.00 | 118.83 | 96.96 | 4.98 | 70.71 | 11.64 | -41.90 | -1.71 | 153.85 | 107.84 | 81.52 | 10.17 |

## Wpływ filtra: zmiana średniego RMSE względem tej samej dekompozycji bez filtra [%]

Wartości ujemne: filtr poprawia bazę, dodatnie: pogarsza. S1 pokazuje koszt odporności, gdy dużych anomalii nie ma.

### S0_domyslny

| filtr | OLS | sin-EWMA | Wavelet 6 + RSC | Robust OLS |
|---|---|---|---|---|
| Brak | 0.0 | 0.0 | 0.0 | 0.0 |
| RFD | 29.4 | 86.8 | 48.0 | 48.6 |
| VPT1 | -46.9 | -44.4 | -44.6 | -1.4 |
| MAD | -54.2 | -49.2 | -42.5 | -1.2 |
| MAD jednostronny | -59.2 | -53.7 | -50.4 | -1.8 |
| Histereza | -59.9 | -53.1 | -52.0 | -1.9 |
| MRS | -58.2 | -52.6 | -50.7 | -1.8 |

### S1_bez_pandemii

| filtr | OLS | sin-EWMA | Wavelet 6 + RSC | Robust OLS |
|---|---|---|---|---|
| Brak | 0.0 | 0.0 | 0.0 | 0.0 |
| RFD | 38.1 | 99.1 | 63.9 | 27.8 |
| VPT1 | -26.5 | -22.6 | -13.0 | -1.3 |
| MAD | -32.5 | -25.6 | -14.8 | -1.0 |
| MAD jednostronny | -37.6 | -30.0 | -18.7 | -1.6 |
| Histereza | -37.7 | -28.5 | -20.1 | -1.7 |
| MRS | -36.0 | -25.0 | -19.0 | -1.6 |

### S2_krotka_historia

| filtr | OLS | sin-EWMA | Wavelet 6 + RSC | Robust OLS |
|---|---|---|---|---|
| Brak | 0.0 | 0.0 | 0.0 | 0.0 |
| RFD | 32.4 | 73.3 | 50.2 | 163.4 |
| VPT1 | -53.4 | -47.3 | -50.7 | -2.4 |
| MAD | -63.3 | -58.4 | -51.7 | -2.0 |
| MAD jednostronny | -69.8 | -62.2 | -61.7 | -2.7 |
| Histereza | -70.5 | -61.6 | -63.8 | -3.1 |
| MRS | -67.1 | -61.3 | -61.7 | -3.2 |

## Średnie RMSE bazy [na 100 tys.]: dekompozycja × filtr

### S0_domyslny

| dekompozycja | Brak | RFD | VPT1 | MAD | MAD jednostronny | Histereza | MRS | średnio |
|---|---|---|---|---|---|---|---|---|
| OLS | 38.8 | 50.3 | 20.6 | 17.8 | 15.8 | 15.6 | 16.2 | 25.0 |
| sin-EWMA | 41.2 | 76.9 | 22.9 | 20.9 | 19.1 | 19.3 | 19.5 | 31.4 |
| Wavelet 6 + RSC | 37.3 | 55.2 | 20.6 | 21.4 | 18.5 | 17.9 | 18.4 | 27.0 |
| Robust OLS | 19.6 | 29.1 | 19.3 | 19.4 | 19.2 | 19.2 | 19.2 | 20.7 |
| średnio | 34.2 | 52.9 | 20.9 | 19.9 | 18.2 | 18.0 | 18.3 | 26.1 |

### S1_bez_pandemii

| dekompozycja | Brak | RFD | VPT1 | MAD | MAD jednostronny | Histereza | MRS | średnio |
|---|---|---|---|---|---|---|---|---|
| OLS | 24.7 | 34.1 | 18.1 | 16.7 | 15.4 | 15.4 | 15.8 | 20.0 |
| sin-EWMA | 26.6 | 53.0 | 20.6 | 19.8 | 18.6 | 19.0 | 19.9 | 25.4 |
| Wavelet 6 + RSC | 21.3 | 35.0 | 18.6 | 18.2 | 17.4 | 17.0 | 17.3 | 20.7 |
| Robust OLS | 18.0 | 23.0 | 17.8 | 17.8 | 17.7 | 17.7 | 17.7 | 18.5 |
| średnio | 22.6 | 36.2 | 18.8 | 18.1 | 17.3 | 17.3 | 17.7 | 21.1 |

### S2_krotka_historia

| dekompozycja | Brak | RFD | VPT1 | MAD | MAD jednostronny | Histereza | MRS | średnio |
|---|---|---|---|---|---|---|---|---|
| OLS | 81.1 | 107.4 | 37.8 | 29.8 | 24.5 | 23.9 | 26.7 | 47.3 |
| sin-EWMA | 68.6 | 118.8 | 36.1 | 28.5 | 25.9 | 26.3 | 26.5 | 47.3 |
| Wavelet 6 + RSC | 60.5 | 90.8 | 29.8 | 29.2 | 23.2 | 21.9 | 23.1 | 39.8 |
| Robust OLS | 32.5 | 85.7 | 31.8 | 31.9 | 31.7 | 31.6 | 31.5 | 39.5 |
| średnio | 60.7 | 100.7 | 33.9 | 29.9 | 26.3 | 25.9 | 27.0 | 43.5 |

## Stabilność rankingu między scenariuszami

### Ranking wielokryterialny

Tau Kendalla między rankingami metod (1 = ten sam porządek).

| scenariusz | S0_domyslny | S1_bez_pandemii | S2_krotka_historia |
|---|---|---|---|
| S0_domyslny | 1.00 | 0.85 | 0.71 |
| S1_bez_pandemii | 0.85 | 1.00 | 0.63 |
| S2_krotka_historia | 0.71 | 0.63 | 1.00 |

Pięć najlepszych metod w każdym scenariuszu:

| miejsce | S0_domyslny | S1_bez_pandemii | S2_krotka_historia |
|---|---|---|---|
| 1 | OLS \| Histereza | OLS \| MAD jednostronny | Wavelet 6 + RSC \| Histereza |
| 2 | OLS \| MAD jednostronny | OLS \| Histereza | OLS \| Histereza |
| 3 | OLS \| MRS | OLS \| MRS | OLS \| MAD jednostronny |
| 4 | OLS \| MAD | OLS \| MAD | Wavelet 6 + RSC \| MRS |
| 5 | Wavelet 6 + RSC \| Histereza | Robust OLS \| Histereza | Wavelet 6 + RSC \| MAD jednostronny |

### Ranking według RMSE bazy

| scenariusz | S0_domyslny | S1_bez_pandemii | S2_krotka_historia |
|---|---|---|---|
| S0_domyslny | 1.00 | 0.86 | 0.77 |
| S1_bez_pandemii | 0.86 | 1.00 | 0.66 |
| S2_krotka_historia | 0.77 | 0.66 | 1.00 |

| miejsce | S0_domyslny | S1_bez_pandemii | S2_krotka_historia |
|---|---|---|---|
| 1 | OLS \| Histereza | OLS \| MAD jednostronny | Wavelet 6 + RSC \| Histereza |
| 2 | OLS \| MAD jednostronny | OLS \| Histereza | OLS \| Histereza |
| 3 | OLS \| MRS | OLS \| MRS | Wavelet 6 + RSC \| MRS |
| 4 | OLS \| MAD | OLS \| MAD | OLS \| MAD jednostronny |
| 5 | Wavelet 6 + RSC \| Histereza | Wavelet 6 + RSC \| Histereza | Wavelet 6 + RSC \| MAD jednostronny |
