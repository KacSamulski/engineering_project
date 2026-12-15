# Porównanie metod – wyniki Monte Carlo

Model generatora: `model_domyslny_2`.

Ziarno: 2027. Kryterium wyboru najlepszej metody: ranking wielokryterialny (średnia z rang w czterech metrykach: RMSE bazy, |błąd skumulowanej nadwyżki| w oknie anomalii, RMSE w spokojnych tygodniach, RMSE na brzegach). Tabele w sekcjach scenariuszy szeregują metody według samego RMSE bazy. Metod: 28 (pipeline iteracyjny, 3 iteracje). Wartości bezwzględne na 100 tys. osób (roczny współczynnik zgonów). Kolumny |…| to średnia wartości bezwzględnej metryk ze znakiem. „≈ najlepsza”: średnia ranga różni się od najlepszej o mniej niż różnica krytyczna Nemenyiego (α = 0,05). Czas na trajektorię zmierzony przy obliczeniach równoległych – orientacyjny.

## Ranking wielokryterialny

Najlepsze metody w każdej grupie trajektorii:

| grupa | najlepsza (wielokryterialnie) | ≈ najlepsza (Nemenyi) | najlepsza wg RMSE |
|---|---|---|---|
| S0_domyslny | OLS \| Histereza | OLS \| MAD jednostronny, OLS \| MRS | OLS \| Histereza |
| S0_domyslny / z pandemią | OLS \| Histereza | OLS \| MAD jednostronny, OLS \| MRS | OLS \| Histereza |
| S0_domyslny / bez pandemii | OLS \| Histereza | OLS \| MRS, OLS \| MAD jednostronny, OLS \| MAD | OLS \| Histereza |
| S1_bez_pandemii | OLS \| MAD jednostronny | OLS \| Histereza, OLS \| MRS, OLS \| MAD | OLS \| MAD jednostronny |
| S2_krotka_historia | OLS \| Histereza | OLS \| MAD jednostronny, OLS \| MRS | OLS \| Histereza |


W każdej symulacji metody są szeregowane osobno według każdej z czterech metryk, a wynikiem symulacji jest średnia tych rang. „średnia rang (kryterium)” to średnia tego wyniku po symulacjach, „ranga wyniku” – średnie miejsce metody według niego (na tej wielkości liczone są test Friedmana i różnica krytyczna Nemenyiego). Kolumny „ranga: …” pokazują średnie miejsce w poszczególnych metrykach (1 = najlepsza z 28).

### S0_domyslny

Trajektorii z kompletem metryk: 500. Test Friedmana: χ² = 11254, p = 0.0e+00. Różnica krytyczna Nemenyiego: 1.93. Najlepsza metoda: **OLS | Histereza**.

| metoda | miejsce | średnia rang (kryterium) | ranga wyniku | ≈ najlepsza (Nemenyi) | ranga: RMSE bazy | ranga: \|błąd skum. nadwyżki\| | ranga: RMSE spokojne | ranga: RMSE brzegi | miejsce wg RMSE |
|---|---|---|---|---|---|---|---|---|---|
| OLS \| Histereza | 1 | 2.89 | 2.16 | tak | 2.02 | 2.81 | 2.11 | 4.63 | 1 |
| OLS \| MAD jednostronny | 2 | 3.33 | 2.59 | tak | 2.49 | 3.86 | 2.54 | 4.43 | 2 |
| OLS \| MRS | 3 | 3.77 | 2.98 | tak | 2.93 | 5.05 | 2.84 | 4.24 | 3 |
| OLS \| MAD | 4 | 6.22 | 5.21 |  | 5.25 | 8.19 | 5.12 | 6.30 | 4 |
| Robust OLS \| Histereza | 5 | 9.45 | 8.39 |  | 8.56 | 12.50 | 8.41 | 8.33 | 5 |
| Robust OLS \| MRS | 6 | 9.61 | 8.60 |  | 8.73 | 12.77 | 8.59 | 8.33 | 6 |
| Robust OLS \| MAD jednostronny | 7 | 9.89 | 9.04 |  | 9.05 | 12.96 | 8.87 | 8.68 | 7 |
| sin-EWMA \| MAD jednostronny | 8 | 10.04 | 9.75 |  | 9.92 | 4.73 | 10.40 | 15.10 | 10 |
| Robust OLS \| VPT1 | 9 | 10.46 | 9.81 |  | 9.67 | 13.80 | 9.57 | 8.81 | 8 |
| sin-EWMA \| Histereza | 10 | 10.11 | 9.84 |  | 9.90 | 4.51 | 10.58 | 15.43 | 9 |

### S0_domyslny / z pandemią

Trajektorii z kompletem metryk: 395. Test Friedmana: χ² = 9140, p = 0.0e+00. Różnica krytyczna Nemenyiego: 2.17. Najlepsza metoda: **OLS | Histereza**.

| metoda | miejsce | średnia rang (kryterium) | ranga wyniku | ≈ najlepsza (Nemenyi) | ranga: RMSE bazy | ranga: \|błąd skum. nadwyżki\| | ranga: RMSE spokojne | ranga: RMSE brzegi | miejsce wg RMSE |
|---|---|---|---|---|---|---|---|---|---|
| OLS \| Histereza | 1 | 2.60 | 1.90 | tak | 1.77 | 2.43 | 1.88 | 4.32 | 1 |
| OLS \| MAD jednostronny | 2 | 3.09 | 2.39 | tak | 2.29 | 3.63 | 2.32 | 4.11 | 2 |
| OLS \| MRS | 3 | 3.66 | 2.91 | tak | 2.84 | 5.10 | 2.74 | 3.96 | 3 |
| OLS \| MAD | 4 | 6.29 | 5.35 |  | 5.38 | 8.21 | 5.24 | 6.35 | 4 |
| Robust OLS \| Histereza | 5 | 9.55 | 8.52 |  | 8.73 | 12.43 | 8.56 | 8.46 | 5 |
| Robust OLS \| MRS | 6 | 9.68 | 8.73 |  | 8.85 | 12.66 | 8.70 | 8.50 | 6 |
| sin-EWMA \| Histereza | 7 | 9.40 | 9.03 |  | 9.10 | 3.87 | 9.79 | 14.86 | 7 |
| Robust OLS \| MAD jednostronny | 8 | 9.98 | 9.20 |  | 9.21 | 12.93 | 9.01 | 8.77 | 8 |
| sin-EWMA \| MAD jednostronny | 9 | 9.54 | 9.21 |  | 9.30 | 4.43 | 9.76 | 14.68 | 9 |
| sin-EWMA \| MRS | 10 | 9.89 | 9.51 |  | 9.44 | 6.04 | 9.81 | 14.28 | 10 |

### S0_domyslny / bez pandemii

Trajektorii z kompletem metryk: 105. Test Friedmana: χ² = 2233, p = 0.0e+00. Różnica krytyczna Nemenyiego: 4.22. Najlepsza metoda: **OLS | Histereza**.

| metoda | miejsce | średnia rang (kryterium) | ranga wyniku | ≈ najlepsza (Nemenyi) | ranga: RMSE bazy | ranga: \|błąd skum. nadwyżki\| | ranga: RMSE spokojne | ranga: RMSE brzegi | miejsce wg RMSE |
|---|---|---|---|---|---|---|---|---|---|
| OLS \| Histereza | 1 | 4.00 | 3.13 | tak | 2.96 | 4.23 | 2.98 | 5.83 | 1 |
| OLS \| MRS | 2 | 4.17 | 3.26 | tak | 3.27 | 4.86 | 3.23 | 5.32 | 3 |
| OLS \| MAD jednostronny | 3 | 4.24 | 3.35 | tak | 3.25 | 4.72 | 3.33 | 5.67 | 2 |
| OLS \| MAD | 4 | 5.92 | 4.70 | tak | 4.74 | 8.10 | 4.69 | 6.14 | 4 |
| Robust OLS \| Histereza | 5 | 9.08 | 7.88 |  | 7.90 | 12.75 | 7.84 | 7.83 | 5 |
| Robust OLS \| MRS | 6 | 9.34 | 8.13 |  | 8.25 | 13.19 | 8.20 | 7.71 | 6 |
| Robust OLS \| MAD jednostronny | 7 | 9.55 | 8.45 |  | 8.44 | 13.10 | 8.31 | 8.33 | 7 |
| OLS \| VPT1 | 8 | 9.71 | 9.07 |  | 8.76 | 12.74 | 8.70 | 8.63 | 8 |
| Robust OLS \| VPT1 | 9 | 10.02 | 9.12 |  | 9.06 | 14.20 | 8.90 | 7.91 | 9 |
| Robust OLS \| MAD | 10 | 10.89 | 10.18 |  | 9.96 | 15.02 | 9.79 | 8.77 | 10 |

### S1_bez_pandemii

Trajektorii z kompletem metryk: 500. Test Friedmana: χ² = 10640, p = 0.0e+00. Różnica krytyczna Nemenyiego: 1.93. Najlepsza metoda: **OLS | MAD jednostronny**.

| metoda | miejsce | średnia rang (kryterium) | ranga wyniku | ≈ najlepsza (Nemenyi) | ranga: RMSE bazy | ranga: \|błąd skum. nadwyżki\| | ranga: RMSE spokojne | ranga: RMSE brzegi | miejsce wg RMSE |
|---|---|---|---|---|---|---|---|---|---|
| OLS \| MAD jednostronny | 1 | 3.89 | 3.08 | tak | 3.00 | 4.43 | 3.10 | 5.01 | 1 |
| OLS \| Histereza | 2 | 3.84 | 3.11 | tak | 3.06 | 4.21 | 3.21 | 4.88 | 2 |
| OLS \| MRS | 3 | 4.19 | 3.38 | tak | 3.25 | 5.01 | 3.31 | 5.18 | 3 |
| OLS \| MAD | 4 | 5.77 | 4.58 | tak | 4.62 | 8.21 | 4.51 | 5.76 | 4 |
| Robust OLS \| Histereza | 5 | 9.27 | 8.08 |  | 7.95 | 12.86 | 7.82 | 8.45 | 5 |
| Robust OLS \| MRS | 6 | 9.38 | 8.21 |  | 8.09 | 13.00 | 7.99 | 8.43 | 6 |
| Robust OLS \| MAD jednostronny | 7 | 9.59 | 8.46 |  | 8.31 | 13.21 | 8.17 | 8.66 | 7 |
| OLS \| VPT1 | 8 | 9.43 | 8.81 |  | 8.42 | 12.80 | 8.34 | 8.18 | 8 |
| Robust OLS \| VPT1 | 9 | 10.13 | 9.27 |  | 8.89 | 14.10 | 8.80 | 8.73 | 9 |
| Robust OLS \| MAD | 10 | 11.12 | 10.60 |  | 10.05 | 15.16 | 9.90 | 9.37 | 10 |

### S2_krotka_historia

Trajektorii z kompletem metryk: 500. Test Friedmana: χ² = 9921, p = 0.0e+00. Różnica krytyczna Nemenyiego: 1.93. Najlepsza metoda: **OLS | Histereza**.

| metoda | miejsce | średnia rang (kryterium) | ranga wyniku | ≈ najlepsza (Nemenyi) | ranga: RMSE bazy | ranga: \|błąd skum. nadwyżki\| | ranga: RMSE spokojne | ranga: RMSE brzegi | miejsce wg RMSE |
|---|---|---|---|---|---|---|---|---|---|
| OLS \| Histereza | 1 | 4.57 | 3.65 | tak | 3.95 | 4.95 | 3.66 | 5.73 | 1 |
| OLS \| MAD jednostronny | 2 | 5.22 | 4.14 | tak | 4.64 | 7.20 | 3.92 | 5.10 | 2 |
| OLS \| MRS | 3 | 5.98 | 4.93 | tak | 5.46 | 8.24 | 4.63 | 5.58 | 3 |
| sin-EWMA \| Histereza | 4 | 8.68 | 8.29 |  | 7.61 | 3.78 | 8.98 | 14.34 | 5 |
| sin-EWMA \| MAD jednostronny | 5 | 8.69 | 8.29 |  | 7.53 | 4.25 | 8.79 | 14.20 | 4 |
| OLS \| MAD | 6 | 9.29 | 8.38 |  | 9.01 | 12.10 | 7.90 | 8.13 | 8 |
| sin-EWMA \| MRS | 7 | 8.89 | 8.52 |  | 7.78 | 4.80 | 8.92 | 14.07 | 6 |
| Wavelet 6 + RSC \| Histereza | 8 | 9.64 | 8.86 |  | 8.87 | 5.10 | 10.91 | 13.69 | 7 |
| Robust OLS \| MRS | 9 | 11.34 | 10.59 |  | 11.69 | 14.68 | 10.38 | 8.63 | 12 |
| sin-EWMA \| MAD | 10 | 10.69 | 10.68 |  | 9.70 | 6.91 | 10.98 | 15.17 | 9 |

## Rankingi według RMSE bazy

### S0_domyslny (RMSE)

Trajektorii: 500. Test Friedmana: χ² = 11390, p = 0.0e+00. Różnica krytyczna Nemenyiego: 1.93. Najlepsza metoda: **OLS | Histereza**.

| metoda | średnia ranga | % wygranych | ≈ najlepsza (Nemenyi) | p Holm vs najlepsza | RMSE bazy /100k | Δ RMSE vs najlepsza /100k | Δ 95% CI ± | bias /100k | wzgl. RMSE % | błąd skum. nadwyżki % | skill vs OLS | RMSE pandemia /100k | RMSE spokojne /100k | RMSE brzegi /100k | ms / trajektorię |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OLS \| Histereza | 2.02 | 56.60 | tak | — | 6.53 | 0.00 | 0.00 | 0.32 | 0.64 | -0.81 | 0.94 | 7.21 | 6.39 | 8.42 | 13.82 |
| OLS \| MAD jednostronny | 2.49 | 23.80 | tak | 0.00 | 7.09 | 0.56 | 0.10 | 1.36 | 0.69 | -1.89 | 0.93 | 8.81 | 6.82 | 8.85 | 13.22 |
| OLS \| MRS | 2.93 | 15.00 | tak | 0.00 | 7.53 | 0.99 | 0.19 | 3.67 | 0.73 | -2.93 | 0.93 | 9.36 | 7.22 | 9.02 | 57.26 |
| OLS \| MAD | 5.25 | 1.80 |  | 0.00 | 10.03 | 3.49 | 0.32 | 6.28 | 0.97 | -5.23 | 0.89 | 14.59 | 9.37 | 11.93 | 13.77 |
| Robust OLS \| Histereza | 8.56 | 0.00 |  | 0.00 | 12.08 | 5.54 | 0.29 | 8.10 | 1.17 | -6.92 | 0.85 | 18.89 | 11.23 | 13.04 | 105.02 |
| Robust OLS \| MRS | 8.73 | 0.40 |  | 0.00 | 12.10 | 5.56 | 0.29 | 8.20 | 1.17 | -6.94 | 0.85 | 18.86 | 11.25 | 13.02 | 134.92 |
| Robust OLS \| MAD jednostronny | 9.05 | 0.20 |  | 0.00 | 12.14 | 5.60 | 0.29 | 8.14 | 1.18 | -6.97 | 0.85 | 19.00 | 11.29 | 13.09 | 93.24 |
| Robust OLS \| VPT1 | 9.67 | 0.00 |  | 0.00 | 12.20 | 5.67 | 0.29 | 8.33 | 1.18 | -7.03 | 0.85 | 18.95 | 11.35 | 13.11 | 73.15 |
| sin-EWMA \| Histereza | 9.90 | 1.00 |  | 0.00 | 12.52 | 5.99 | 0.43 | -0.49 | 1.21 | -0.10 | 0.68 | 11.68 | 12.32 | 21.41 | 7.81 |
| sin-EWMA \| MAD jednostronny | 9.92 | 0.20 |  | 0.00 | 12.58 | 6.05 | 0.38 | 0.81 | 1.22 | -1.71 | 0.71 | 13.00 | 12.23 | 20.93 | 6.62 |
| sin-EWMA \| MRS | 10.26 | 0.00 |  | 0.00 | 12.88 | 6.34 | 0.41 | 2.95 | 1.25 | -2.81 | 0.65 | 13.52 | 12.43 | 20.99 | 50.13 |
| Robust OLS \| MAD | 10.45 | 0.00 |  | 0.00 | 12.29 | 5.75 | 0.29 | 8.37 | 1.19 | -7.09 | 0.84 | 19.19 | 11.43 | 13.17 | 88.08 |
| OLS \| VPT1 | 11.70 | 1.00 |  | 0.00 | 13.50 | 6.97 | 0.44 | 9.98 | 1.31 | -7.73 | 0.83 | 17.73 | 12.63 | 14.14 | 13.29 |
| Robust OLS \| Brak | 12.59 | 0.00 |  | 0.00 | 12.60 | 6.06 | 0.30 | 8.74 | 1.22 | -7.35 | 0.84 | 19.72 | 11.72 | 13.40 | 26.24 |
| sin-EWMA \| MAD | 13.58 | 0.00 |  | 0.00 | 14.87 | 8.34 | 0.47 | 6.02 | 1.44 | -5.52 | 0.56 | 16.76 | 14.07 | 21.93 | 6.93 |
| Wavelet 6 + RSC \| Histereza | 16.19 | 0.00 |  | 0.00 | 16.80 | 10.26 | 0.17 | 4.44 | 1.64 | -5.32 | 0.62 | 23.64 | 16.01 | 22.52 | 8.85 |
| sin-EWMA \| VPT1 | 17.29 | 0.00 |  | 0.00 | 17.22 | 10.68 | 0.45 | 8.95 | 1.67 | -8.74 | 0.63 | 22.15 | 15.54 | 21.95 | 6.20 |
| Wavelet 6 + RSC \| MRS | 17.57 | 0.00 |  | 0.00 | 17.54 | 11.01 | 0.26 | 6.37 | 1.72 | -6.92 | 0.60 | 25.85 | 16.46 | 22.67 | 53.98 |
| Wavelet 6 + RSC \| MAD jednostronny | 17.90 | 0.00 |  | 0.00 | 17.51 | 10.98 | 0.19 | 5.12 | 1.71 | -6.62 | 0.60 | 26.32 | 16.47 | 22.77 | 6.66 |
| Robust OLS \| RFD | 17.93 | 0.00 |  | 0.00 | 21.97 | 15.43 | 1.22 | 13.99 | 2.13 | -11.98 | 0.50 | 46.16 | 20.18 | 25.76 | 85.65 |
| Wavelet 6 + RSC \| VPT1 | 20.22 | 0.00 |  | 0.00 | 19.58 | 13.05 | 0.30 | 8.27 | 1.91 | -9.95 | 0.55 | 30.43 | 17.73 | 23.74 | 7.47 |
| Wavelet 6 + RSC \| MAD | 20.61 | 0.00 |  | 0.00 | 20.53 | 13.99 | 0.40 | 8.54 | 2.00 | -10.16 | 0.52 | 40.76 | 18.34 | 24.89 | 6.92 |
| OLS \| Brak | 23.18 | 0.00 |  | 0.00 | 35.11 | 28.58 | 1.07 | 24.73 | 3.41 | -21.24 | 0.00 | 78.68 | 31.92 | 32.34 | 7.15 |
| Wavelet 6 + RSC \| Brak | 24.46 | 0.00 |  | 0.00 | 36.99 | 30.45 | 1.07 | 14.80 | 3.60 | -24.19 | -0.19 | 130.87 | 28.50 | 29.48 | 5.08 |
| OLS \| RFD | 24.83 | 0.00 |  | 0.00 | 45.13 | 38.59 | 1.93 | 30.70 | 4.38 | -25.38 | -0.95 | 98.52 | 41.63 | 42.87 | 16.71 |
| sin-EWMA \| Brak | 24.98 | 0.00 |  | 0.00 | 38.20 | 31.67 | 1.05 | 21.63 | 3.70 | -26.46 | -0.29 | 119.40 | 29.61 | 29.88 | 5.62 |
| Wavelet 6 + RSC \| RFD | 26.31 | 0.00 |  | 0.00 | 53.71 | 47.17 | 2.28 | 23.94 | 5.22 | -31.59 | -1.90 | 172.01 | 44.03 | 37.27 | 10.48 |
| sin-EWMA \| RFD | 27.44 | 0.00 |  | 0.00 | 70.33 | 63.79 | 2.89 | 36.08 | 6.81 | -32.45 | -4.23 | 146.22 | 63.80 | 41.62 | 9.17 |

### S0_domyslny / z pandemią (RMSE)

Trajektorii: 395. Test Friedmana: χ² = 9287, p = 0.0e+00. Różnica krytyczna Nemenyiego: 2.17. Najlepsza metoda: **OLS | Histereza**.

| metoda | średnia ranga | % wygranych | ≈ najlepsza (Nemenyi) | p Holm vs najlepsza | RMSE bazy /100k | Δ RMSE vs najlepsza /100k | Δ 95% CI ± | bias /100k | wzgl. RMSE % | błąd skum. nadwyżki % | skill vs OLS | RMSE pandemia /100k | RMSE spokojne /100k | RMSE brzegi /100k | ms / trajektorię |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OLS \| Histereza | 1.77 | 62.28 | tak | — | 6.59 | 0.00 | 0.00 | 0.56 | 0.64 | -1.04 | 0.97 | 7.21 | 6.43 | 8.40 | 17.49 |
| OLS \| MAD jednostronny | 2.29 | 23.29 | tak | 0.00 | 7.22 | 0.63 | 0.11 | 1.70 | 0.70 | -2.11 | 0.96 | 8.81 | 6.91 | 8.87 | 16.73 |
| OLS \| MRS | 2.84 | 11.39 | tak | 0.00 | 7.69 | 1.09 | 0.14 | 4.15 | 0.75 | -3.10 | 0.96 | 9.36 | 7.35 | 9.09 | 72.48 |
| OLS \| MAD | 5.38 | 1.01 |  | 0.00 | 10.44 | 3.85 | 0.37 | 6.65 | 1.01 | -5.23 | 0.92 | 14.59 | 9.70 | 12.42 | 17.43 |
| Robust OLS \| Histereza | 8.73 | 0.00 |  | 0.00 | 12.65 | 6.05 | 0.31 | 8.58 | 1.23 | -6.90 | 0.89 | 18.89 | 11.70 | 13.50 | 132.94 |
| Robust OLS \| MRS | 8.85 | 0.25 |  | 0.00 | 12.66 | 6.07 | 0.31 | 8.68 | 1.23 | -6.92 | 0.89 | 18.86 | 11.71 | 13.50 | 170.78 |
| sin-EWMA \| Histereza | 9.10 | 1.27 |  | 0.00 | 12.45 | 5.86 | 0.47 | -0.14 | 1.20 | -0.46 | 0.86 | 11.68 | 12.23 | 21.12 | 9.89 |
| Robust OLS \| MAD jednostronny | 9.21 | 0.00 |  | 0.00 | 12.71 | 6.11 | 0.31 | 8.62 | 1.23 | -6.94 | 0.89 | 19.00 | 11.75 | 13.56 | 118.03 |
| sin-EWMA \| MAD jednostronny | 9.30 | 0.00 |  | 0.00 | 12.62 | 6.02 | 0.42 | 1.23 | 1.22 | -2.02 | 0.86 | 13.00 | 12.21 | 20.77 | 8.38 |
| sin-EWMA \| MRS | 9.44 | 0.00 |  | 0.00 | 12.70 | 6.10 | 0.40 | 3.58 | 1.23 | -3.08 | 0.86 | 13.52 | 12.22 | 20.50 | 63.46 |
| Robust OLS \| VPT1 | 9.83 | 0.00 |  | 0.00 | 12.78 | 6.19 | 0.31 | 8.82 | 1.24 | -7.00 | 0.89 | 18.95 | 11.83 | 13.59 | 92.59 |
| Robust OLS \| MAD | 10.58 | 0.00 |  | 0.00 | 12.86 | 6.27 | 0.31 | 8.84 | 1.25 | -7.05 | 0.89 | 19.19 | 11.90 | 13.64 | 111.49 |
| OLS \| VPT1 | 12.48 | 0.51 |  | 0.00 | 14.39 | 7.80 | 0.48 | 10.91 | 1.40 | -7.96 | 0.86 | 17.73 | 13.43 | 14.81 | 16.82 |
| Robust OLS \| Brak | 12.72 | 0.00 |  | 0.00 | 13.19 | 6.59 | 0.32 | 9.23 | 1.28 | -7.30 | 0.88 | 19.72 | 12.20 | 13.88 | 33.22 |
| sin-EWMA \| MAD | 13.30 | 0.00 |  | 0.00 | 15.17 | 8.58 | 0.49 | 6.48 | 1.47 | -5.51 | 0.82 | 16.76 | 14.30 | 21.95 | 8.78 |
| Wavelet 6 + RSC \| Histereza | 15.77 | 0.00 |  | 0.00 | 17.03 | 10.44 | 0.19 | 4.67 | 1.66 | -5.36 | 0.79 | 23.64 | 16.12 | 22.50 | 11.21 |
| Wavelet 6 + RSC \| MRS | 17.17 | 0.00 |  | 0.00 | 17.79 | 11.20 | 0.30 | 6.81 | 1.74 | -6.91 | 0.77 | 25.85 | 16.58 | 22.55 | 68.32 |
| sin-EWMA \| VPT1 | 17.52 | 0.00 |  | 0.00 | 17.93 | 11.33 | 0.49 | 9.87 | 1.74 | -9.05 | 0.77 | 22.15 | 16.05 | 22.15 | 7.84 |
| Wavelet 6 + RSC \| MAD jednostronny | 17.62 | 0.00 |  | 0.00 | 17.83 | 11.23 | 0.21 | 5.42 | 1.74 | -6.65 | 0.77 | 26.32 | 16.64 | 22.78 | 8.43 |
| Robust OLS \| RFD | 18.87 | 0.00 |  | 0.00 | 24.21 | 17.62 | 1.44 | 15.31 | 2.34 | -12.69 | 0.54 | 46.16 | 22.09 | 28.15 | 108.42 |
| Wavelet 6 + RSC \| VPT1 | 20.11 | 0.00 |  | 0.00 | 20.14 | 13.55 | 0.34 | 8.86 | 1.97 | -10.07 | 0.71 | 30.43 | 18.06 | 23.91 | 9.45 |
| Wavelet 6 + RSC \| MAD | 20.55 | 0.00 |  | 0.00 | 21.38 | 14.79 | 0.46 | 9.21 | 2.09 | -10.53 | 0.69 | 40.76 | 18.82 | 25.34 | 8.76 |
| OLS \| Brak | 23.80 | 0.00 |  | 0.00 | 39.46 | 32.86 | 0.94 | 27.26 | 3.83 | -22.64 | 0.00 | 78.68 | 35.69 | 35.96 | 9.05 |
| Wavelet 6 + RSC \| Brak | 24.54 | 0.00 |  | 0.00 | 41.32 | 34.73 | 0.97 | 16.53 | 4.02 | -26.34 | -0.12 | 130.87 | 31.06 | 30.75 | 6.43 |
| sin-EWMA \| Brak | 25.05 | 0.00 |  | 0.00 | 42.48 | 35.88 | 0.93 | 23.81 | 4.12 | -28.16 | -0.19 | 119.40 | 32.31 | 31.37 | 7.12 |
| OLS \| RFD | 25.30 | 0.00 |  | 0.00 | 50.38 | 43.79 | 2.09 | 33.81 | 4.89 | -27.10 | -0.87 | 98.52 | 46.21 | 47.02 | 21.15 |
| Wavelet 6 + RSC \| RFD | 26.34 | 0.00 |  | 0.00 | 60.03 | 53.43 | 2.47 | 26.73 | 5.83 | -34.40 | -1.76 | 172.01 | 48.37 | 39.40 | 13.26 |
| sin-EWMA \| RFD | 27.53 | 0.00 |  | 0.00 | 78.05 | 71.46 | 3.11 | 39.79 | 7.55 | -34.39 | -3.81 | 146.22 | 70.31 | 43.67 | 11.60 |

### S0_domyslny / bez pandemii (RMSE)

Trajektorii: 105. Test Friedmana: χ² = 2232, p = 0.0e+00. Różnica krytyczna Nemenyiego: 4.22. Najlepsza metoda: **OLS | Histereza**.

| metoda | średnia ranga | % wygranych | ≈ najlepsza (Nemenyi) | p Holm vs najlepsza | RMSE bazy /100k | Δ RMSE vs najlepsza /100k | Δ 95% CI ± | bias /100k | wzgl. RMSE % | błąd skum. nadwyżki % | skill vs OLS | RMSE pandemia /100k | RMSE spokojne /100k | RMSE brzegi /100k | ms / trajektorię |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OLS \| Histereza | 2.96 | 35.24 | tak | — | 6.31 | 0.00 | 0.00 | -0.57 | 0.62 | 0.03 | 0.84 | — | 6.26 | 8.51 | 65.81 |
| OLS \| MAD jednostronny | 3.25 | 25.71 | tak | 0.09 | 6.60 | 0.29 | 0.23 | 0.07 | 0.64 | -1.06 | 0.83 | — | 6.48 | 8.77 | 62.95 |
| OLS \| MRS | 3.27 | 28.57 | tak | 0.64 | 6.93 | 0.61 | 0.74 | 1.87 | 0.67 | -2.31 | 0.82 | — | 6.75 | 8.78 | 272.66 |
| OLS \| MAD | 4.74 | 4.76 | tak | 0.00 | 8.48 | 2.17 | 0.56 | 4.89 | 0.83 | -5.22 | 0.78 | — | 8.12 | 10.10 | 65.57 |
| Robust OLS \| Histereza | 7.90 | 0.00 |  | 0.00 | 9.95 | 3.63 | 0.64 | 6.30 | 0.97 | -7.00 | 0.70 | — | 9.49 | 11.27 | 500.09 |
| Robust OLS \| MRS | 8.25 | 0.95 |  | 0.00 | 9.97 | 3.66 | 0.65 | 6.37 | 0.97 | -7.04 | 0.70 | — | 9.52 | 11.26 | 642.47 |
| Robust OLS \| MAD jednostronny | 8.44 | 0.95 |  | 0.00 | 10.00 | 3.68 | 0.65 | 6.32 | 0.97 | -7.05 | 0.70 | — | 9.54 | 11.33 | 444.00 |
| OLS \| VPT1 | 8.76 | 2.86 |  | 0.00 | 10.14 | 3.82 | 0.85 | 6.48 | 0.98 | -6.85 | 0.71 | — | 9.63 | 11.60 | 63.28 |
| Robust OLS \| VPT1 | 9.06 | 0.00 |  | 0.00 | 10.03 | 3.72 | 0.65 | 6.47 | 0.98 | -7.13 | 0.70 | — | 9.57 | 11.29 | 348.32 |
| Robust OLS \| MAD | 9.96 | 0.00 |  | 0.00 | 10.14 | 3.82 | 0.65 | 6.57 | 0.99 | -7.22 | 0.69 | — | 9.67 | 11.40 | 419.42 |
| Robust OLS \| Brak | 12.07 | 0.00 |  | 0.00 | 10.39 | 4.08 | 0.66 | 6.90 | 1.01 | -7.54 | 0.67 | — | 9.91 | 11.58 | 124.96 |
| sin-EWMA \| MAD jednostronny | 12.25 | 0.95 |  | 0.00 | 12.44 | 6.12 | 0.90 | -0.77 | 1.21 | -0.54 | 0.13 | — | 12.29 | 21.55 | 31.52 |
| sin-EWMA \| Histereza | 12.93 | 0.00 |  | 0.00 | 12.78 | 6.46 | 1.02 | -1.79 | 1.24 | 1.26 | 0.03 | — | 12.68 | 22.50 | 37.20 |
| sin-EWMA \| MRS | 13.37 | 0.00 |  | 0.00 | 13.56 | 7.24 | 1.21 | 0.58 | 1.31 | -1.82 | -0.17 | — | 13.23 | 22.83 | 238.72 |
| Robust OLS \| RFD | 14.36 | 0.00 |  | 0.00 | 13.52 | 7.20 | 1.14 | 9.04 | 1.32 | -9.28 | 0.35 | — | 12.99 | 16.77 | 407.87 |
| sin-EWMA \| MAD | 14.62 | 0.00 |  | 0.00 | 13.73 | 7.41 | 1.26 | 4.28 | 1.33 | -5.54 | -0.41 | — | 13.22 | 21.86 | 33.02 |
| sin-EWMA \| VPT1 | 16.42 | 0.00 |  | 0.00 | 14.54 | 8.23 | 0.93 | 5.47 | 1.41 | -7.56 | 0.10 | — | 13.61 | 21.17 | 29.51 |
| Wavelet 6 + RSC \| Histereza | 17.79 | 0.00 |  | 0.00 | 15.93 | 9.61 | 0.34 | 3.58 | 1.56 | -5.15 | 0.01 | — | 15.57 | 22.61 | 42.16 |
| Wavelet 6 + RSC \| MAD jednostronny | 18.93 | 0.00 |  | 0.00 | 16.34 | 10.02 | 0.38 | 4.03 | 1.60 | -6.52 | -0.02 | — | 15.83 | 22.73 | 31.71 |
| Wavelet 6 + RSC \| MRS | 19.07 | 0.00 |  | 0.00 | 16.61 | 10.29 | 0.53 | 4.70 | 1.63 | -6.95 | -0.05 | — | 16.04 | 23.09 | 257.03 |
| Wavelet 6 + RSC \| VPT1 | 20.67 | 0.00 |  | 0.00 | 17.48 | 11.16 | 0.58 | 6.07 | 1.71 | -9.48 | -0.09 | — | 16.51 | 23.09 | 35.56 |
| Wavelet 6 + RSC \| MAD | 20.81 | 0.00 |  | 0.00 | 17.31 | 11.00 | 0.52 | 6.00 | 1.70 | -8.75 | -0.09 | — | 16.53 | 23.22 | 32.96 |
| OLS \| Brak | 20.87 | 0.00 |  | 0.00 | 18.75 | 12.44 | 1.18 | 15.21 | 1.83 | -15.98 | 0.00 | — | 17.78 | 18.73 | 34.03 |
| OLS \| RFD | 23.06 | 0.00 |  | 0.00 | 25.35 | 19.04 | 2.19 | 19.01 | 2.46 | -18.92 | -1.26 | — | 24.41 | 27.26 | 79.55 |
| Wavelet 6 + RSC \| Brak | 24.15 | 0.00 |  | 0.00 | 20.67 | 14.35 | 0.80 | 8.33 | 2.02 | -16.10 | -0.44 | — | 18.86 | 24.71 | 24.21 |
| sin-EWMA \| Brak | 24.73 | 0.00 |  | 0.00 | 22.13 | 15.81 | 1.13 | 13.41 | 2.15 | -20.08 | -0.67 | — | 19.47 | 24.24 | 26.78 |
| Wavelet 6 + RSC \| RFD | 26.22 | 0.00 |  | 0.00 | 29.94 | 23.62 | 2.53 | 13.44 | 2.94 | -21.02 | -2.41 | — | 27.71 | 29.25 | 49.89 |
| sin-EWMA \| RFD | 27.09 | 0.00 |  | 0.00 | 41.26 | 34.94 | 3.84 | 22.10 | 4.00 | -25.16 | -5.82 | — | 39.33 | 33.88 | 43.65 |

### S1_bez_pandemii (RMSE)

Trajektorii: 500. Test Friedmana: χ² = 10826, p = 0.0e+00. Różnica krytyczna Nemenyiego: 1.93. Najlepsza metoda: **OLS | MAD jednostronny**.

| metoda | średnia ranga | % wygranych | ≈ najlepsza (Nemenyi) | p Holm vs najlepsza | RMSE bazy /100k | Δ RMSE vs najlepsza /100k | Δ 95% CI ± | bias /100k | wzgl. RMSE % | błąd skum. nadwyżki % | skill vs OLS | RMSE pandemia /100k | RMSE spokojne /100k | RMSE brzegi /100k | ms / trajektorię |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OLS \| MAD jednostronny | 3.00 | 25.20 | tak | — | 6.43 | 0.00 | 0.00 | 0.05 | 0.63 | -1.03 | 0.85 | — | 6.33 | 8.44 | 13.14 |
| OLS \| Histereza | 3.06 | 37.60 | tak | 0.01 | 6.26 | -0.18 | 0.09 | -0.59 | 0.61 | 0.03 | 0.84 | — | 6.21 | 8.05 | 14.61 |
| OLS \| MRS | 3.25 | 25.00 | tak | 0.17 | 6.88 | 0.45 | 0.29 | 1.84 | 0.67 | -2.23 | 0.82 | — | 6.74 | 8.87 | 82.30 |
| OLS \| MAD | 4.62 | 5.40 | tak | 0.00 | 8.30 | 1.87 | 0.18 | 4.87 | 0.81 | -5.16 | 0.80 | — | 7.98 | 10.13 | 13.29 |
| Robust OLS \| Histereza | 7.95 | 0.20 |  | 0.00 | 9.93 | 3.50 | 0.23 | 6.36 | 0.97 | -6.96 | 0.72 | — | 9.48 | 11.91 | 102.28 |
| Robust OLS \| MRS | 8.09 | 1.00 |  | 0.00 | 9.95 | 3.52 | 0.23 | 6.40 | 0.97 | -6.99 | 0.72 | — | 9.50 | 11.90 | 140.11 |
| Robust OLS \| MAD jednostronny | 8.31 | 0.80 |  | 0.00 | 9.96 | 3.53 | 0.23 | 6.36 | 0.97 | -7.00 | 0.72 | — | 9.51 | 11.94 | 101.71 |
| OLS \| VPT1 | 8.42 | 3.80 |  | 0.00 | 10.02 | 3.59 | 0.32 | 6.57 | 0.97 | -6.82 | 0.73 | — | 9.56 | 11.76 | 12.93 |
| Robust OLS \| VPT1 | 8.89 | 0.20 |  | 0.00 | 10.02 | 3.59 | 0.23 | 6.51 | 0.98 | -7.08 | 0.71 | — | 9.57 | 11.94 | 83.49 |
| Robust OLS \| MAD | 10.05 | 0.20 |  | 0.00 | 10.12 | 3.69 | 0.23 | 6.61 | 0.99 | -7.18 | 0.71 | — | 9.66 | 12.02 | 94.25 |
| Robust OLS \| Brak | 11.99 | 0.40 |  | 0.00 | 10.37 | 3.94 | 0.24 | 6.94 | 1.01 | -7.48 | 0.69 | — | 9.90 | 12.20 | 31.21 |
| sin-EWMA \| MAD jednostronny | 12.25 | 0.00 |  | 0.00 | 12.04 | 5.61 | 0.37 | -0.48 | 1.17 | -0.73 | 0.42 | — | 11.86 | 20.58 | 7.03 |
| sin-EWMA \| Histereza | 12.91 | 0.00 |  | 0.00 | 12.32 | 5.89 | 0.41 | -1.41 | 1.19 | 0.98 | 0.37 | — | 12.17 | 21.25 | 8.83 |
| sin-EWMA \| MRS | 13.58 | 0.00 |  | 0.00 | 13.24 | 6.81 | 0.52 | 1.37 | 1.29 | -2.53 | 0.30 | — | 12.81 | 21.50 | 78.80 |
| sin-EWMA \| MAD | 14.25 | 0.00 |  | 0.00 | 13.15 | 6.71 | 0.43 | 4.45 | 1.28 | -5.54 | 0.36 | — | 12.64 | 20.98 | 6.80 |
| Robust OLS \| RFD | 15.04 | 0.20 |  | 0.00 | 13.80 | 7.37 | 0.48 | 9.18 | 1.34 | -9.58 | 0.36 | — | 13.22 | 16.57 | 94.96 |
| sin-EWMA \| VPT1 | 16.15 | 0.00 |  | 0.00 | 14.15 | 7.71 | 0.39 | 5.76 | 1.38 | -7.58 | 0.36 | — | 13.26 | 20.55 | 6.20 |
| Wavelet 6 + RSC \| Histereza | 17.89 | 0.00 |  | 0.00 | 15.92 | 9.49 | 0.15 | 3.65 | 1.56 | -5.12 | 0.11 | — | 15.55 | 22.44 | 12.07 |
| Wavelet 6 + RSC \| MAD jednostronny | 18.85 | 0.00 |  | 0.00 | 16.26 | 9.82 | 0.16 | 4.05 | 1.59 | -6.45 | 0.09 | — | 15.74 | 22.44 | 10.34 |
| Wavelet 6 + RSC \| MRS | 18.98 | 0.00 |  | 0.00 | 16.50 | 10.06 | 0.21 | 4.68 | 1.61 | -6.82 | 0.06 | — | 15.93 | 22.68 | 75.59 |
| Wavelet 6 + RSC \| VPT1 | 20.66 | 0.00 |  | 0.00 | 17.32 | 10.89 | 0.22 | 6.05 | 1.69 | -9.33 | 0.02 | — | 16.39 | 22.82 | 11.62 |
| Wavelet 6 + RSC \| MAD | 20.84 | 0.00 |  | 0.00 | 17.16 | 10.73 | 0.19 | 6.03 | 1.68 | -8.65 | 0.01 | — | 16.41 | 23.06 | 11.30 |
| OLS \| Brak | 21.28 | 0.00 |  | 0.00 | 19.14 | 12.71 | 0.49 | 15.48 | 1.86 | -16.12 | 0.00 | — | 18.13 | 20.28 | 7.69 |
| OLS \| RFD | 23.61 | 0.00 |  | 0.00 | 26.72 | 20.29 | 1.03 | 19.80 | 2.60 | -19.89 | -1.49 | — | 25.64 | 27.15 | 15.78 |
| Wavelet 6 + RSC \| Brak | 24.11 | 0.00 |  | 0.00 | 20.66 | 14.23 | 0.34 | 8.32 | 2.02 | -15.87 | -0.32 | — | 18.83 | 25.57 | 8.57 |
| sin-EWMA \| Brak | 24.55 | 0.00 |  | 0.00 | 22.10 | 15.67 | 0.51 | 13.78 | 2.15 | -20.08 | -0.42 | — | 19.43 | 24.53 | 4.83 |
| Wavelet 6 + RSC \| RFD | 26.31 | 0.00 |  | 0.00 | 31.48 | 25.04 | 1.16 | 13.91 | 3.07 | -21.43 | -2.70 | — | 29.12 | 32.48 | 15.42 |
| sin-EWMA \| RFD | 27.12 | 0.00 |  | 0.00 | 44.15 | 37.72 | 1.90 | 23.87 | 4.28 | -25.59 | -6.65 | — | 42.56 | 33.41 | 8.79 |

### S2_krotka_historia (RMSE)

Trajektorii: 500. Test Friedmana: χ² = 9827, p = 0.0e+00. Różnica krytyczna Nemenyiego: 1.93. Najlepsza metoda: **OLS | Histereza**.

| metoda | średnia ranga | % wygranych | ≈ najlepsza (Nemenyi) | p Holm vs najlepsza | RMSE bazy /100k | Δ RMSE vs najlepsza /100k | Δ 95% CI ± | bias /100k | wzgl. RMSE % | błąd skum. nadwyżki % | skill vs OLS | RMSE pandemia /100k | RMSE spokojne /100k | RMSE brzegi /100k | ms / trajektorię |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OLS \| Histereza | 3.95 | 32.80 | tak | — | 17.64 | 0.00 | 0.00 | 6.11 | 1.72 | -6.85 | 0.95 | 26.97 | 14.47 | 16.44 | 11.78 |
| OLS \| MAD jednostronny | 4.64 | 8.60 | tak | 0.00 | 19.05 | 1.41 | 0.24 | 8.24 | 1.85 | -8.52 | 0.94 | 30.80 | 15.13 | 16.15 | 10.93 |
| OLS \| MRS | 5.46 | 7.00 | tak | 0.00 | 20.20 | 2.56 | 0.70 | 10.71 | 1.96 | -9.32 | 0.93 | 32.68 | 16.01 | 16.86 | 32.27 |
| sin-EWMA \| MAD jednostronny | 7.53 | 8.60 |  | 0.00 | 21.21 | 3.57 | 1.03 | 5.15 | 2.07 | -3.79 | 0.90 | 21.69 | 19.92 | 27.79 | 5.25 |
| sin-EWMA \| Histereza | 7.61 | 32.60 |  | 0.00 | 21.16 | 3.51 | 1.15 | 2.70 | 2.06 | -1.94 | 0.89 | 20.72 | 20.12 | 28.42 | 5.37 |
| sin-EWMA \| MRS | 7.78 | 3.60 |  | 0.00 | 21.61 | 3.97 | 1.07 | 7.11 | 2.11 | -4.54 | 0.90 | 22.15 | 20.10 | 27.77 | 23.22 |
| Wavelet 6 + RSC \| Histereza | 8.87 | 2.80 |  | 0.00 | 22.48 | 4.84 | 0.50 | 8.05 | 2.20 | -7.11 | 0.91 | 27.84 | 20.54 | 24.48 | 5.69 |
| OLS \| MAD | 9.01 | 0.80 |  | 0.00 | 24.82 | 7.18 | 0.66 | 14.58 | 2.42 | -12.42 | 0.90 | 41.22 | 19.26 | 20.08 | 10.92 |
| sin-EWMA \| MAD | 9.70 | 1.20 |  | 0.00 | 23.89 | 6.25 | 1.00 | 10.43 | 2.34 | -6.84 | 0.88 | 25.48 | 21.95 | 29.30 | 5.14 |
| Wavelet 6 + RSC \| MRS | 10.32 | 0.60 |  | 0.00 | 23.55 | 5.91 | 0.51 | 11.06 | 2.31 | -8.61 | 0.90 | 30.51 | 21.02 | 24.39 | 22.88 |
| Wavelet 6 + RSC \| MAD jednostronny | 11.30 | 0.00 |  | 0.00 | 23.99 | 6.35 | 0.47 | 9.20 | 2.35 | -8.36 | 0.90 | 31.04 | 21.59 | 25.30 | 5.29 |
| Robust OLS \| MRS | 11.69 | 0.20 |  | 0.00 | 26.97 | 9.33 | 0.53 | 16.13 | 2.62 | -13.82 | 0.88 | 46.43 | 20.95 | 20.44 | 84.18 |
| Robust OLS \| Histereza | 11.84 | 0.00 |  | 0.00 | 27.04 | 9.40 | 0.53 | 16.01 | 2.63 | -13.86 | 0.88 | 46.65 | 20.98 | 20.49 | 84.31 |
| Robust OLS \| MAD jednostronny | 12.67 | 0.00 |  | 0.00 | 27.20 | 9.56 | 0.53 | 16.01 | 2.65 | -13.95 | 0.88 | 46.97 | 21.10 | 20.58 | 87.82 |
| Robust OLS \| VPT1 | 13.08 | 0.00 |  | 0.00 | 27.35 | 9.71 | 0.54 | 16.54 | 2.66 | -14.07 | 0.88 | 46.83 | 21.27 | 20.71 | 72.19 |
| Robust OLS \| MAD | 13.48 | 0.20 |  | 0.00 | 27.46 | 9.82 | 0.55 | 16.39 | 2.67 | -14.10 | 0.88 | 47.37 | 21.32 | 20.73 | 84.51 |
| Robust OLS \| Brak | 16.08 | 0.00 |  | 0.00 | 28.19 | 10.55 | 0.55 | 17.06 | 2.74 | -14.57 | 0.87 | 48.70 | 21.87 | 21.13 | 28.49 |
| Wavelet 6 + RSC \| MAD | 16.15 | 0.00 |  | 0.00 | 29.45 | 11.81 | 0.58 | 14.97 | 2.89 | -12.26 | 0.85 | 42.72 | 25.29 | 29.40 | 5.09 |
| Wavelet 6 + RSC \| VPT1 | 17.05 | 0.00 |  | 0.00 | 30.35 | 12.71 | 0.47 | 15.87 | 2.96 | -14.30 | 0.85 | 46.16 | 24.72 | 27.40 | 5.16 |
| sin-EWMA \| VPT1 | 17.11 | 0.00 |  | 0.00 | 32.74 | 15.10 | 0.81 | 19.32 | 3.19 | -13.75 | 0.81 | 42.59 | 27.80 | 32.61 | 4.97 |
| OLS \| VPT1 | 18.23 | 0.00 |  | 0.00 | 34.07 | 16.43 | 0.78 | 22.94 | 3.31 | -17.84 | 0.82 | 54.75 | 26.67 | 26.03 | 11.27 |
| Robust OLS \| RFD | 22.60 | 1.00 |  | 0.00 | 81.23 | 63.59 | 5.14 | 46.02 | 7.91 | -36.69 | -0.58 | 145.62 | 66.49 | 55.33 | 93.71 |
| Wavelet 6 + RSC \| Brak | 23.03 | 0.00 |  | 0.00 | 60.61 | 42.96 | 1.04 | 29.31 | 5.90 | -31.75 | 0.42 | 127.41 | 44.11 | 39.11 | 3.99 |
| sin-EWMA \| Brak | 23.98 | 0.00 |  | 0.00 | 66.48 | 48.83 | 1.09 | 39.22 | 6.46 | -33.67 | 0.28 | 124.07 | 50.42 | 49.20 | 3.66 |
| Wavelet 6 + RSC \| RFD | 25.03 | 0.00 |  | 0.00 | 92.47 | 74.83 | 3.95 | 52.12 | 9.02 | -44.14 | -0.73 | 177.60 | 73.53 | 56.97 | 8.84 |
| OLS \| Brak | 25.54 | 0.00 |  | 0.00 | 79.32 | 61.68 | 1.34 | 46.64 | 7.72 | -41.48 | 0.00 | 153.56 | 60.53 | 51.50 | 6.25 |
| OLS \| RFD | 25.73 | 0.00 |  | 0.00 | 102.42 | 84.78 | 4.60 | 59.89 | 9.99 | -48.00 | -1.13 | 184.43 | 83.77 | 68.94 | 15.09 |
| sin-EWMA \| RFD | 26.53 | 0.00 |  | 0.00 | 113.91 | 96.27 | 4.74 | 66.77 | 11.05 | -39.82 | -1.62 | 147.11 | 102.87 | 75.89 | 8.48 |

## Wpływ filtra: zmiana średniego RMSE względem tej samej dekompozycji bez filtra [%]

Wartości ujemne: filtr poprawia bazę, dodatnie: pogarsza. S1 pokazuje koszt odporności, gdy dużych anomalii nie ma.

### S0_domyslny

| filtr | OLS | sin-EWMA | Wavelet 6 + RSC | Robust OLS |
|---|---|---|---|---|
| Brak | 0.0 | 0.0 | 0.0 | 0.0 |
| RFD | 28.5 | 84.1 | 45.2 | 74.4 |
| VPT1 | -61.5 | -54.9 | -47.1 | -3.1 |
| MAD | -71.4 | -61.1 | -44.5 | -2.5 |
| MAD jednostronny | -79.8 | -67.1 | -52.7 | -3.6 |
| Histereza | -81.4 | -67.2 | -54.6 | -4.1 |
| MRS | -78.6 | -66.3 | -52.6 | -4.0 |

### S1_bez_pandemii

| filtr | OLS | sin-EWMA | Wavelet 6 + RSC | Robust OLS |
|---|---|---|---|---|
| Brak | 0.0 | 0.0 | 0.0 | 0.0 |
| RFD | 39.6 | 99.8 | 52.3 | 33.0 |
| VPT1 | -47.7 | -36.0 | -16.2 | -3.4 |
| MAD | -56.6 | -40.5 | -16.9 | -2.4 |
| MAD jednostronny | -66.4 | -45.5 | -21.3 | -4.0 |
| Histereza | -67.3 | -44.2 | -23.0 | -4.2 |
| MRS | -64.1 | -40.1 | -20.2 | -4.1 |

### S2_krotka_historia

| filtr | OLS | sin-EWMA | Wavelet 6 + RSC | Robust OLS |
|---|---|---|---|---|
| Brak | 0.0 | 0.0 | 0.0 | 0.0 |
| RFD | 29.1 | 71.4 | 52.6 | 188.2 |
| VPT1 | -57.1 | -50.8 | -49.9 | -3.0 |
| MAD | -68.7 | -64.1 | -51.4 | -2.6 |
| MAD jednostronny | -76.0 | -68.1 | -60.4 | -3.5 |
| Histereza | -77.8 | -68.2 | -62.9 | -4.1 |
| MRS | -74.5 | -67.5 | -61.1 | -4.3 |

## Średnie RMSE bazy [na 100 tys.]: dekompozycja × filtr

### S0_domyslny

| dekompozycja | Brak | RFD | VPT1 | MAD | MAD jednostronny | Histereza | MRS | średnio |
|---|---|---|---|---|---|---|---|---|
| OLS | 35.1 | 45.1 | 13.5 | 10.0 | 7.1 | 6.5 | 7.5 | 17.8 |
| sin-EWMA | 38.2 | 70.3 | 17.2 | 14.9 | 12.6 | 12.5 | 12.9 | 25.5 |
| Wavelet 6 + RSC | 37.0 | 53.7 | 19.6 | 20.5 | 17.5 | 16.8 | 17.5 | 26.1 |
| Robust OLS | 12.6 | 22.0 | 12.2 | 12.3 | 12.1 | 12.1 | 12.1 | 13.6 |
| średnio | 30.7 | 47.8 | 15.6 | 14.4 | 12.3 | 12.0 | 12.5 | 20.8 |

### S1_bez_pandemii

| dekompozycja | Brak | RFD | VPT1 | MAD | MAD jednostronny | Histereza | MRS | średnio |
|---|---|---|---|---|---|---|---|---|
| OLS | 19.1 | 26.7 | 10.0 | 8.3 | 6.4 | 6.3 | 6.9 | 12.0 |
| sin-EWMA | 22.1 | 44.1 | 14.1 | 13.1 | 12.0 | 12.3 | 13.2 | 18.7 |
| Wavelet 6 + RSC | 20.7 | 31.5 | 17.3 | 17.2 | 16.3 | 15.9 | 16.5 | 19.3 |
| Robust OLS | 10.4 | 13.8 | 10.0 | 10.1 | 10.0 | 9.9 | 10.0 | 10.6 |
| średnio | 18.1 | 29.0 | 12.9 | 12.2 | 11.2 | 11.1 | 11.6 | 15.2 |

### S2_krotka_historia

| dekompozycja | Brak | RFD | VPT1 | MAD | MAD jednostronny | Histereza | MRS | średnio |
|---|---|---|---|---|---|---|---|---|
| OLS | 79.3 | 102.4 | 34.1 | 24.8 | 19.1 | 17.6 | 20.2 | 42.5 |
| sin-EWMA | 66.5 | 113.9 | 32.7 | 23.9 | 21.2 | 21.2 | 21.6 | 43.0 |
| Wavelet 6 + RSC | 60.6 | 92.5 | 30.3 | 29.5 | 24.0 | 22.5 | 23.5 | 40.4 |
| Robust OLS | 28.2 | 81.2 | 27.3 | 27.5 | 27.2 | 27.0 | 27.0 | 35.1 |
| średnio | 58.6 | 97.5 | 31.1 | 26.4 | 22.9 | 22.1 | 23.1 | 40.2 |

## Stabilność rankingu między scenariuszami

### Ranking wielokryterialny

Tau Kendalla między rankingami metod (1 = ten sam porządek).

| scenariusz | S0_domyslny | S1_bez_pandemii | S2_krotka_historia |
|---|---|---|---|
| S0_domyslny | 1.00 | 0.89 | 0.72 |
| S1_bez_pandemii | 0.89 | 1.00 | 0.61 |
| S2_krotka_historia | 0.72 | 0.61 | 1.00 |

Pięć najlepszych metod w każdym scenariuszu:

| miejsce | S0_domyslny | S1_bez_pandemii | S2_krotka_historia |
|---|---|---|---|
| 1 | OLS \| Histereza | OLS \| MAD jednostronny | OLS \| Histereza |
| 2 | OLS \| MAD jednostronny | OLS \| Histereza | OLS \| MAD jednostronny |
| 3 | OLS \| MRS | OLS \| MRS | OLS \| MRS |
| 4 | OLS \| MAD | OLS \| MAD | sin-EWMA \| Histereza |
| 5 | Robust OLS \| Histereza | Robust OLS \| Histereza | sin-EWMA \| MAD jednostronny |

### Ranking według RMSE bazy

| scenariusz | S0_domyslny | S1_bez_pandemii | S2_krotka_historia |
|---|---|---|---|
| S0_domyslny | 1.00 | 0.89 | 0.67 |
| S1_bez_pandemii | 0.89 | 1.00 | 0.57 |
| S2_krotka_historia | 0.67 | 0.57 | 1.00 |

| miejsce | S0_domyslny | S1_bez_pandemii | S2_krotka_historia |
|---|---|---|---|
| 1 | OLS \| Histereza | OLS \| MAD jednostronny | OLS \| Histereza |
| 2 | OLS \| MAD jednostronny | OLS \| Histereza | OLS \| MAD jednostronny |
| 3 | OLS \| MRS | OLS \| MRS | OLS \| MRS |
| 4 | OLS \| MAD | OLS \| MAD | sin-EWMA \| MAD jednostronny |
| 5 | Robust OLS \| Histereza | Robust OLS \| Histereza | sin-EWMA \| Histereza |
