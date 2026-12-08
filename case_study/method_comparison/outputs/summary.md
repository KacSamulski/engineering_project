# Porównanie metod – wyniki Monte Carlo

Ziarno: 2027. Kryterium wyboru najlepszej metody: ranking wielokryterialny (średnia z rang w czterech metrykach: RMSE bazy, |błąd skumulowanej nadwyżki| w oknie anomalii, RMSE w spokojnych tygodniach, RMSE na brzegach). Tabele w sekcjach scenariuszy szeregują metody według samego RMSE bazy. Metod: 28 (pipeline iteracyjny, 3 iteracje). Wartości bezwzględne na 100 tys. osób (roczny współczynnik zgonów). Kolumny |…| to średnia wartości bezwzględnej metryk ze znakiem. „≈ najlepsza”: średnia ranga różni się od najlepszej o mniej niż różnica krytyczna Nemenyiego (α = 0,05). Czas na trajektorię zmierzony przy obliczeniach równoległych – orientacyjny.

## Ranking wielokryterialny

Najlepsze metody w każdej grupie trajektorii:

| grupa | najlepsza (wielokryterialnie) | ≈ najlepsza (Nemenyi) | najlepsza wg RMSE |
|---|---|---|---|
| S0_domyslny | OLS \| Histereza | OLS \| MAD jednostronny, OLS \| MRS | OLS \| Histereza |
| S0_domyslny / z pandemią | OLS \| Histereza | OLS \| MAD jednostronny, OLS \| MRS | OLS \| Histereza |
| S0_domyslny / bez pandemii | OLS \| MRS | OLS \| MAD jednostronny, OLS \| Histereza, OLS \| MAD | OLS \| MRS |
| S1_bez_pandemii | OLS \| MRS | OLS \| MAD jednostronny, OLS \| Histereza | OLS \| MRS |
| S2_krotka_historia | Wavelet 6 + RSC \| Histereza | OLS \| Histereza, OLS \| MAD jednostronny, Wavelet 6 + RSC \| MRS | Wavelet 6 + RSC \| Histereza |


W każdej symulacji metody są szeregowane osobno według każdej z czterech metryk, a wynikiem symulacji jest średnia tych rang. „średnia rang (kryterium)” to średnia tego wyniku po symulacjach, „ranga wyniku” – średnie miejsce metody według niego (na tej wielkości liczone są test Friedmana i różnica krytyczna Nemenyiego). Kolumny „ranga: …” pokazują średnie miejsce w poszczególnych metrykach (1 = najlepsza z 28).

### S0_domyslny

Trajektorii z kompletem metryk: 500. Test Friedmana: χ² = 10308, p = 0.0e+00. Różnica krytyczna Nemenyiego: 1.93. Najlepsza metoda: **OLS | Histereza**.

| metoda | miejsce | średnia rang (kryterium) | ranga wyniku | ≈ najlepsza (Nemenyi) | ranga: RMSE bazy | ranga: \|błąd skum. nadwyżki\| | ranga: RMSE spokojne | ranga: RMSE brzegi | miejsce wg RMSE |
|---|---|---|---|---|---|---|---|---|---|
| OLS \| Histereza | 1 | 3.57 | 2.61 | tak | 3.16 | 3.17 | 3.51 | 4.44 | 1 |
| OLS \| MAD jednostronny | 2 | 4.12 | 3.16 | tak | 3.75 | 4.19 | 4.04 | 4.49 | 2 |
| OLS \| MRS | 3 | 4.47 | 3.43 | tak | 4.13 | 5.30 | 4.34 | 4.13 | 3 |
| OLS \| MAD | 4 | 7.20 | 6.12 |  | 6.99 | 8.25 | 7.14 | 6.42 | 4 |
| sin-EWMA \| MAD jednostronny | 5 | 9.92 | 9.63 |  | 9.89 | 4.75 | 10.53 | 14.52 | 7 |
| sin-EWMA \| Histereza | 6 | 9.91 | 9.68 |  | 9.82 | 4.37 | 10.61 | 14.82 | 6 |
| sin-EWMA \| MRS | 7 | 9.99 | 9.69 |  | 9.95 | 5.65 | 10.37 | 13.99 | 8 |
| Wavelet 6 + RSC \| Histereza | 8 | 10.66 | 9.71 |  | 8.81 | 8.55 | 8.62 | 16.63 | 5 |
| Robust OLS \| Histereza | 9 | 11.07 | 10.45 |  | 11.18 | 12.56 | 11.36 | 9.18 | 11 |
| Robust OLS \| MRS | 10 | 11.28 | 10.75 |  | 11.39 | 12.90 | 11.61 | 9.23 | 12 |

### S0_domyslny / z pandemią

Trajektorii z kompletem metryk: 395. Test Friedmana: χ² = 8498, p = 0.0e+00. Różnica krytyczna Nemenyiego: 2.17. Najlepsza metoda: **OLS | Histereza**.

| metoda | miejsce | średnia rang (kryterium) | ranga wyniku | ≈ najlepsza (Nemenyi) | ranga: RMSE bazy | ranga: \|błąd skum. nadwyżki\| | ranga: RMSE spokojne | ranga: RMSE brzegi | miejsce wg RMSE |
|---|---|---|---|---|---|---|---|---|---|
| OLS \| Histereza | 1 | 3.13 | 2.19 | tak | 2.80 | 2.57 | 3.16 | 3.97 | 1 |
| OLS \| MAD jednostronny | 2 | 3.84 | 2.88 | tak | 3.49 | 3.80 | 3.80 | 4.26 | 2 |
| OLS \| MRS | 3 | 4.44 | 3.44 | tak | 4.14 | 5.25 | 4.37 | 4.00 | 3 |
| OLS \| MAD | 4 | 7.30 | 6.29 |  | 7.12 | 8.28 | 7.28 | 6.51 | 4 |
| sin-EWMA \| Histereza | 5 | 9.18 | 8.79 |  | 8.99 | 3.55 | 9.83 | 14.33 | 6 |
| sin-EWMA \| MAD jednostronny | 6 | 9.46 | 9.03 |  | 9.35 | 4.44 | 9.93 | 14.14 | 7 |
| sin-EWMA \| MRS | 7 | 9.65 | 9.27 |  | 9.47 | 5.68 | 9.86 | 13.59 | 8 |
| Wavelet 6 + RSC \| Histereza | 8 | 10.36 | 9.43 |  | 8.56 | 8.45 | 8.31 | 16.13 | 5 |
| Robust OLS \| Histereza | 9 | 11.03 | 10.47 |  | 11.12 | 12.50 | 11.33 | 9.18 | 11 |
| Robust OLS \| MRS | 10 | 11.26 | 10.78 |  | 11.36 | 12.80 | 11.62 | 9.27 | 12 |

### S0_domyslny / bez pandemii

Trajektorii z kompletem metryk: 105. Test Friedmana: χ² = 1892, p = 0.0e+00. Różnica krytyczna Nemenyiego: 4.22. Najlepsza metoda: **OLS | MRS**.

| metoda | miejsce | średnia rang (kryterium) | ranga wyniku | ≈ najlepsza (Nemenyi) | ranga: RMSE bazy | ranga: \|błąd skum. nadwyżki\| | ranga: RMSE spokojne | ranga: RMSE brzegi | miejsce wg RMSE |
|---|---|---|---|---|---|---|---|---|---|
| OLS \| MRS | 1 | 4.60 | 3.40 | tak | 4.10 | 5.48 | 4.19 | 4.61 | 1 |
| OLS \| MAD jednostronny | 2 | 5.17 | 4.21 | tak | 4.72 | 5.65 | 4.94 | 5.38 | 3 |
| OLS \| Histereza | 3 | 5.25 | 4.22 | tak | 4.53 | 5.43 | 4.83 | 6.19 | 2 |
| OLS \| MAD | 4 | 6.82 | 5.48 | tak | 6.47 | 8.11 | 6.62 | 6.09 | 4 |
| Robust OLS \| MAD jednostronny | 5 | 11.15 | 10.35 |  | 11.30 | 12.97 | 11.33 | 8.99 | 7 |
| Robust OLS \| Histereza | 6 | 11.21 | 10.39 |  | 11.40 | 12.80 | 11.49 | 9.15 | 8 |
| Robust OLS \| MRS | 7 | 11.35 | 10.63 |  | 11.50 | 13.28 | 11.56 | 9.06 | 10 |
| Wavelet 6 + RSC \| Histereza | 8 | 11.76 | 10.75 |  | 9.77 | 8.95 | 9.82 | 18.50 | 5 |
| sin-EWMA \| MRS | 9 | 11.27 | 11.24 |  | 11.76 | 5.54 | 12.29 | 15.50 | 11 |
| Robust OLS \| VPT1 | 10 | 12.02 | 11.70 |  | 12.29 | 13.89 | 12.38 | 9.53 | 13 |

### S1_bez_pandemii

Trajektorii z kompletem metryk: 500. Test Friedmana: χ² = 9316, p = 0.0e+00. Różnica krytyczna Nemenyiego: 1.93. Najlepsza metoda: **OLS | MRS**.

| metoda | miejsce | średnia rang (kryterium) | ranga wyniku | ≈ najlepsza (Nemenyi) | ranga: RMSE bazy | ranga: \|błąd skum. nadwyżki\| | ranga: RMSE spokojne | ranga: RMSE brzegi | miejsce wg RMSE |
|---|---|---|---|---|---|---|---|---|---|
| OLS \| MRS | 1 | 4.56 | 3.30 | tak | 4.21 | 5.21 | 4.46 | 4.33 | 1 |
| OLS \| MAD jednostronny | 2 | 4.71 | 3.52 | tak | 4.46 | 4.87 | 4.72 | 4.80 | 3 |
| OLS \| Histereza | 3 | 4.66 | 3.58 | tak | 4.40 | 4.64 | 4.79 | 4.82 | 2 |
| OLS \| MAD | 4 | 6.81 | 5.55 |  | 6.65 | 7.95 | 6.82 | 5.81 | 4 |
| Robust OLS \| Histereza | 5 | 11.16 | 10.55 |  | 11.18 | 12.93 | 11.36 | 9.15 | 7 |
| Wavelet 6 + RSC \| Histereza | 6 | 11.57 | 10.66 |  | 9.74 | 8.72 | 9.96 | 17.88 | 5 |
| Robust OLS \| MRS | 7 | 11.37 | 10.90 |  | 11.46 | 13.21 | 11.63 | 9.19 | 9 |
| sin-EWMA \| MRS | 8 | 11.21 | 10.92 |  | 11.78 | 6.11 | 12.10 | 14.83 | 11 |
| Robust OLS \| MAD jednostronny | 9 | 11.52 | 11.08 |  | 11.61 | 13.28 | 11.82 | 9.37 | 10 |
| sin-EWMA \| MAD jednostronny | 10 | 11.41 | 11.35 |  | 12.08 | 5.87 | 12.57 | 15.14 | 12 |

### S2_krotka_historia

Trajektorii z kompletem metryk: 500. Test Friedmana: χ² = 10435, p = 0.0e+00. Różnica krytyczna Nemenyiego: 1.93. Najlepsza metoda: **Wavelet 6 + RSC | Histereza**.

| metoda | miejsce | średnia rang (kryterium) | ranga wyniku | ≈ najlepsza (Nemenyi) | ranga: RMSE bazy | ranga: \|błąd skum. nadwyżki\| | ranga: RMSE spokojne | ranga: RMSE brzegi | miejsce wg RMSE |
|---|---|---|---|---|---|---|---|---|---|
| Wavelet 6 + RSC \| Histereza | 1 | 5.80 | 4.64 | tak | 4.57 | 5.00 | 4.82 | 8.82 | 1 |
| OLS \| Histereza | 2 | 5.95 | 5.13 | tak | 5.79 | 5.43 | 5.67 | 6.92 | 2 |
| OLS \| MAD jednostronny | 3 | 6.72 | 5.90 | tak | 6.64 | 7.60 | 6.04 | 6.60 | 5 |
| Wavelet 6 + RSC \| MRS | 4 | 7.08 | 6.17 | tak | 5.95 | 7.61 | 5.69 | 9.09 | 3 |
| OLS \| MRS | 5 | 7.67 | 7.02 |  | 7.61 | 8.86 | 7.02 | 7.17 | 9 |
| Wavelet 6 + RSC \| MAD jednostronny | 6 | 7.76 | 7.22 |  | 6.74 | 7.11 | 6.89 | 10.29 | 6 |
| sin-EWMA \| Histereza | 7 | 7.75 | 7.26 |  | 6.55 | 2.91 | 8.14 | 13.41 | 4 |
| sin-EWMA \| MAD jednostronny | 8 | 8.07 | 7.61 |  | 6.85 | 3.63 | 8.37 | 13.44 | 7 |
| sin-EWMA \| MRS | 9 | 8.39 | 8.04 |  | 7.23 | 4.41 | 8.60 | 13.32 | 8 |
| sin-EWMA \| MAD | 10 | 10.68 | 10.78 |  | 9.70 | 6.60 | 11.34 | 15.09 | 10 |

## Rankingi według RMSE bazy

### S0_domyslny (RMSE)

Trajektorii: 500. Test Friedmana: χ² = 9933, p = 0.0e+00. Różnica krytyczna Nemenyiego: 1.93. Najlepsza metoda: **OLS | Histereza**.

| metoda | średnia ranga | % wygranych | ≈ najlepsza (Nemenyi) | p Holm vs najlepsza | RMSE bazy /100k | Δ RMSE vs najlepsza /100k | Δ 95% CI ± | bias /100k | wzgl. RMSE % | błąd skum. nadwyżki % | skill vs OLS | RMSE pandemia /100k | RMSE spokojne /100k | RMSE brzegi /100k | ms / trajektorię |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OLS \| Histereza | 3.16 | 47.00 | tak | — | 13.80 | 0.00 | 0.00 | 0.38 | 1.35 | -0.79 | 0.83 | 14.69 | 13.68 | 14.71 | 13.93 |
| OLS \| MAD jednostronny | 3.75 | 12.40 | tak | 0.00 | 14.14 | 0.33 | 0.05 | 1.56 | 1.39 | -1.83 | 0.83 | 15.71 | 13.93 | 15.07 | 12.46 |
| OLS \| MRS | 4.13 | 8.20 | tak | 0.00 | 14.32 | 0.52 | 0.06 | 3.64 | 1.41 | -2.66 | 0.83 | 16.08 | 14.10 | 15.07 | 48.52 |
| OLS \| MAD | 6.99 | 1.40 |  | 0.00 | 15.93 | 2.13 | 0.25 | 5.97 | 1.57 | -4.67 | 0.80 | 20.28 | 15.42 | 17.60 | 13.36 |
| Wavelet 6 + RSC \| Histereza | 8.81 | 20.80 |  | 0.00 | 16.35 | 2.54 | 0.40 | 4.21 | 1.60 | -4.72 | 0.79 | 23.67 | 15.54 | 22.69 | 7.38 |
| sin-EWMA \| Histereza | 9.82 | 1.80 |  | 0.00 | 16.56 | 2.75 | 0.26 | -0.36 | 1.62 | -0.07 | 0.76 | 16.60 | 16.38 | 23.43 | 6.85 |
| sin-EWMA \| MAD jednostronny | 9.89 | 0.00 |  | 0.00 | 16.60 | 2.80 | 0.23 | 1.04 | 1.62 | -1.56 | 0.76 | 17.66 | 16.32 | 22.96 | 5.76 |
| sin-EWMA \| MRS | 9.95 | 0.00 |  | 0.00 | 16.67 | 2.87 | 0.23 | 2.99 | 1.64 | -2.42 | 0.76 | 18.02 | 16.34 | 22.87 | 43.86 |
| Wavelet 6 + RSC \| MRS | 10.26 | 5.80 |  | 0.00 | 16.80 | 2.99 | 0.41 | 6.04 | 1.65 | -5.92 | 0.78 | 25.11 | 15.80 | 22.53 | 42.69 |
| Wavelet 6 + RSC \| MAD jednostronny | 10.98 | 1.00 |  | 0.00 | 16.96 | 3.16 | 0.41 | 4.94 | 1.66 | -5.79 | 0.78 | 25.91 | 15.92 | 22.75 | 6.68 |
| Robust OLS \| Histereza | 11.18 | 0.20 |  | 0.00 | 17.51 | 3.70 | 0.22 | 8.19 | 1.73 | -6.48 | 0.77 | 23.17 | 16.83 | 18.31 | 84.38 |
| Robust OLS \| MRS | 11.39 | 0.00 |  | 0.00 | 17.53 | 3.72 | 0.22 | 8.29 | 1.73 | -6.51 | 0.77 | 23.17 | 16.85 | 18.30 | 101.96 |
| Robust OLS \| MAD jednostronny | 11.50 | 0.00 |  | 0.00 | 17.54 | 3.73 | 0.22 | 8.22 | 1.73 | -6.51 | 0.77 | 23.23 | 16.85 | 18.33 | 81.11 |
| Robust OLS \| VPT1 | 12.32 | 0.00 |  | 0.00 | 17.60 | 3.79 | 0.22 | 8.41 | 1.74 | -6.58 | 0.77 | 23.20 | 16.92 | 18.36 | 62.11 |
| Robust OLS \| MAD | 13.19 | 0.00 |  | 0.00 | 17.65 | 3.85 | 0.22 | 8.43 | 1.74 | -6.63 | 0.76 | 23.40 | 16.96 | 18.42 | 75.13 |
| sin-EWMA \| MAD | 14.24 | 0.00 |  | 0.00 | 18.66 | 4.86 | 0.39 | 5.94 | 1.84 | -4.84 | 0.71 | 20.60 | 18.07 | 23.98 | 6.01 |
| Robust OLS \| Brak | 15.31 | 0.00 |  | 0.00 | 17.88 | 4.07 | 0.23 | 8.81 | 1.76 | -6.87 | 0.76 | 23.80 | 17.17 | 18.60 | 23.60 |
| Wavelet 6 + RSC \| VPT1 | 15.55 | 0.60 |  | 0.00 | 19.66 | 5.85 | 0.52 | 8.35 | 1.93 | -9.55 | 0.72 | 31.24 | 17.61 | 24.10 | 6.55 |
| OLS \| VPT1 | 16.02 | 0.60 |  | 0.00 | 19.85 | 6.05 | 0.43 | 11.36 | 1.96 | -8.15 | 0.72 | 24.10 | 19.03 | 20.22 | 12.67 |
| Wavelet 6 + RSC \| MAD | 16.09 | 0.00 |  | 0.00 | 20.95 | 7.14 | 0.64 | 8.73 | 2.06 | -9.71 | 0.70 | 46.52 | 18.35 | 25.46 | 6.31 |
| sin-EWMA \| VPT1 | 19.45 | 0.00 |  | 0.00 | 21.69 | 7.89 | 0.45 | 10.24 | 2.13 | -9.14 | 0.66 | 27.42 | 19.99 | 24.49 | 5.64 |
| Robust OLS \| RFD | 20.51 | 0.20 |  | 0.00 | 26.90 | 13.10 | 1.17 | 14.91 | 2.65 | -11.91 | 0.46 | 50.01 | 25.17 | 31.08 | 76.20 |
| Wavelet 6 + RSC \| Brak | 23.09 | 0.00 |  | 0.00 | 38.92 | 25.12 | 1.22 | 15.65 | 3.81 | -23.73 | 0.08 | 139.19 | 29.63 | 30.58 | 4.77 |
| OLS \| Brak | 24.14 | 0.00 |  | 0.00 | 40.60 | 26.80 | 1.08 | 27.28 | 3.99 | -21.70 | 0.00 | 85.78 | 37.31 | 37.77 | 6.88 |
| sin-EWMA \| Brak | 25.23 | 0.00 |  | 0.00 | 42.82 | 29.01 | 1.10 | 23.80 | 4.20 | -26.68 | -0.14 | 127.84 | 33.84 | 32.77 | 5.15 |
| OLS \| RFD | 25.52 | 0.00 |  | 0.00 | 51.28 | 37.47 | 1.82 | 34.22 | 5.04 | -26.24 | -0.78 | 104.22 | 47.65 | 48.81 | 15.75 |
| Wavelet 6 + RSC \| RFD | 25.93 | 0.00 |  | 0.00 | 57.84 | 44.04 | 2.31 | 26.31 | 5.67 | -31.66 | -1.34 | 180.67 | 47.35 | 39.75 | 9.89 |
| sin-EWMA \| RFD | 27.62 | 0.00 |  | 0.00 | 78.26 | 64.46 | 2.90 | 40.91 | 7.65 | -33.15 | -3.37 | 148.42 | 72.03 | 46.39 | 9.14 |

### S0_domyslny / z pandemią (RMSE)

Trajektorii: 395. Test Friedmana: χ² = 8221, p = 0.0e+00. Różnica krytyczna Nemenyiego: 2.17. Najlepsza metoda: **OLS | Histereza**.

| metoda | średnia ranga | % wygranych | ≈ najlepsza (Nemenyi) | p Holm vs najlepsza | RMSE bazy /100k | Δ RMSE vs najlepsza /100k | Δ 95% CI ± | bias /100k | wzgl. RMSE % | błąd skum. nadwyżki % | skill vs OLS | RMSE pandemia /100k | RMSE spokojne /100k | RMSE brzegi /100k | ms / trajektorię |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OLS \| Histereza | 2.80 | 49.87 | tak | — | 13.84 | 0.00 | 0.00 | 0.63 | 1.36 | -1.07 | 0.88 | 14.69 | 13.69 | 14.70 | 17.63 |
| OLS \| MAD jednostronny | 3.49 | 12.41 | tak | 0.00 | 14.22 | 0.38 | 0.06 | 1.91 | 1.40 | -2.09 | 0.88 | 15.71 | 13.98 | 15.10 | 15.78 |
| OLS \| MRS | 4.14 | 6.33 | tak | 0.00 | 14.47 | 0.63 | 0.07 | 4.17 | 1.43 | -2.97 | 0.88 | 16.08 | 14.21 | 15.19 | 61.42 |
| OLS \| MAD | 7.12 | 1.01 |  | 0.00 | 16.23 | 2.39 | 0.30 | 6.35 | 1.60 | -4.78 | 0.85 | 20.28 | 15.64 | 18.05 | 16.91 |
| Wavelet 6 + RSC \| Histereza | 8.56 | 21.27 |  | 0.00 | 16.59 | 2.75 | 0.45 | 4.43 | 1.63 | -4.81 | 0.85 | 23.67 | 15.65 | 22.76 | 9.34 |
| sin-EWMA \| Histereza | 8.99 | 2.28 |  | 0.00 | 16.61 | 2.77 | 0.30 | -0.01 | 1.62 | -0.50 | 0.83 | 16.60 | 16.41 | 23.37 | 8.67 |
| sin-EWMA \| MAD jednostronny | 9.35 | 0.00 |  | 0.00 | 16.72 | 2.88 | 0.27 | 1.46 | 1.64 | -1.93 | 0.83 | 17.66 | 16.39 | 22.99 | 7.29 |
| sin-EWMA \| MRS | 9.47 | 0.00 |  | 0.00 | 16.78 | 2.94 | 0.26 | 3.64 | 1.65 | -2.88 | 0.83 | 18.02 | 16.39 | 22.76 | 55.51 |
| Wavelet 6 + RSC \| MRS | 10.16 | 4.81 |  | 0.00 | 17.10 | 3.26 | 0.46 | 6.41 | 1.68 | -6.02 | 0.84 | 25.11 | 15.95 | 22.63 | 54.03 |
| Wavelet 6 + RSC \| MAD jednostronny | 10.85 | 1.01 |  | 0.00 | 17.27 | 3.44 | 0.47 | 5.22 | 1.69 | -5.86 | 0.84 | 25.91 | 16.08 | 22.86 | 8.46 |
| Robust OLS \| Histereza | 11.12 | 0.25 |  | 0.00 | 17.88 | 4.04 | 0.24 | 8.67 | 1.76 | -6.54 | 0.82 | 23.17 | 17.11 | 18.56 | 106.81 |
| Robust OLS \| MRS | 11.36 | 0.00 |  | 0.00 | 17.90 | 4.06 | 0.24 | 8.77 | 1.77 | -6.56 | 0.82 | 23.17 | 17.14 | 18.56 | 129.06 |
| Robust OLS \| MAD jednostronny | 11.55 | 0.00 |  | 0.00 | 17.91 | 4.07 | 0.24 | 8.70 | 1.77 | -6.57 | 0.82 | 23.23 | 17.14 | 18.59 | 102.68 |
| Robust OLS \| VPT1 | 12.32 | 0.00 |  | 0.00 | 17.97 | 4.14 | 0.24 | 8.91 | 1.77 | -6.63 | 0.82 | 23.20 | 17.21 | 18.62 | 78.62 |
| Robust OLS \| MAD | 13.16 | 0.00 |  | 0.00 | 18.02 | 4.19 | 0.24 | 8.92 | 1.78 | -6.67 | 0.82 | 23.40 | 17.25 | 18.68 | 95.10 |
| sin-EWMA \| MAD | 14.20 | 0.00 |  | 0.00 | 19.07 | 5.24 | 0.44 | 6.46 | 1.88 | -5.01 | 0.79 | 20.60 | 18.41 | 24.21 | 7.60 |
| Robust OLS \| Brak | 15.29 | 0.00 |  | 0.00 | 18.27 | 4.43 | 0.25 | 9.30 | 1.80 | -6.90 | 0.82 | 23.80 | 17.47 | 18.87 | 29.87 |
| Wavelet 6 + RSC \| VPT1 | 15.74 | 0.00 |  | 0.00 | 20.27 | 6.43 | 0.58 | 8.92 | 1.99 | -9.71 | 0.78 | 31.24 | 17.97 | 24.38 | 8.29 |
| Wavelet 6 + RSC \| MAD | 16.73 | 0.00 |  | 0.00 | 22.09 | 8.25 | 0.74 | 9.52 | 2.17 | -10.31 | 0.75 | 46.52 | 19.00 | 26.13 | 7.98 |
| OLS \| VPT1 | 16.82 | 0.51 |  | 0.00 | 20.59 | 6.76 | 0.48 | 12.36 | 2.03 | -8.45 | 0.77 | 24.10 | 19.68 | 20.81 | 16.04 |
| sin-EWMA \| VPT1 | 19.61 | 0.00 |  | 0.00 | 22.45 | 8.61 | 0.52 | 11.23 | 2.21 | -9.55 | 0.73 | 27.42 | 20.53 | 24.95 | 7.14 |
| Robust OLS \| RFD | 20.64 | 0.25 |  | 0.00 | 28.50 | 14.66 | 1.39 | 16.03 | 2.81 | -12.44 | 0.53 | 50.01 | 26.46 | 32.37 | 96.46 |
| Wavelet 6 + RSC \| Brak | 23.80 | 0.00 |  | 0.00 | 43.62 | 29.78 | 1.12 | 17.53 | 4.27 | -25.91 | 0.04 | 139.19 | 32.41 | 31.96 | 6.04 |
| OLS \| Brak | 24.21 | 0.00 |  | 0.00 | 44.77 | 30.94 | 0.99 | 29.95 | 4.40 | -23.14 | 0.00 | 85.78 | 40.86 | 41.15 | 8.71 |
| sin-EWMA \| Brak | 25.17 | 0.00 |  | 0.00 | 47.08 | 33.24 | 1.00 | 26.08 | 4.62 | -28.39 | -0.12 | 127.84 | 36.46 | 34.35 | 6.52 |
| OLS \| RFD | 25.49 | 0.00 |  | 0.00 | 55.91 | 42.08 | 1.97 | 37.24 | 5.49 | -27.67 | -0.72 | 104.22 | 51.61 | 51.79 | 19.93 |
| Wavelet 6 + RSC \| RFD | 26.26 | 0.00 |  | 0.00 | 64.20 | 50.36 | 2.47 | 29.10 | 6.29 | -34.28 | -1.37 | 180.67 | 51.66 | 41.30 | 12.52 |
| sin-EWMA \| RFD | 27.63 | 0.00 |  | 0.00 | 85.31 | 71.47 | 3.13 | 44.39 | 8.34 | -34.71 | -3.19 | 148.42 | 77.89 | 47.79 | 11.57 |

### S0_domyslny / bez pandemii (RMSE)

Trajektorii: 105. Test Friedmana: χ² = 1804, p = 0.0e+00. Różnica krytyczna Nemenyiego: 4.22. Najlepsza metoda: **OLS | MRS**.

| metoda | średnia ranga | % wygranych | ≈ najlepsza (Nemenyi) | p Holm vs najlepsza | RMSE bazy /100k | Δ RMSE vs najlepsza /100k | Δ 95% CI ± | bias /100k | wzgl. RMSE % | błąd skum. nadwyżki % | skill vs OLS | RMSE pandemia /100k | RMSE spokojne /100k | RMSE brzegi /100k | ms / trajektorię |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OLS \| MRS | 4.10 | 15.24 | tak | — | 13.75 | 0.00 | 0.00 | 1.63 | 1.35 | -1.51 | 0.65 | — | 13.67 | 14.63 | 231.04 |
| OLS \| Histereza | 4.53 | 36.19 | tak | 0.20 | 13.68 | -0.07 | 0.10 | -0.58 | 1.34 | 0.27 | 0.65 | — | 13.62 | 14.76 | 66.33 |
| OLS \| MAD jednostronny | 4.72 | 12.38 | tak | 0.20 | 13.83 | 0.08 | 0.09 | 0.25 | 1.35 | -0.83 | 0.65 | — | 13.74 | 14.93 | 59.35 |
| OLS \| MAD | 6.47 | 2.86 | tak | 0.00 | 14.82 | 1.07 | 0.25 | 4.56 | 1.46 | -4.24 | 0.62 | — | 14.59 | 15.92 | 63.61 |
| Wavelet 6 + RSC \| Histereza | 9.77 | 19.05 |  | 0.00 | 15.43 | 1.68 | 0.83 | 3.40 | 1.51 | -4.38 | 0.56 | — | 15.09 | 22.41 | 35.15 |
| Wavelet 6 + RSC \| MRS | 10.64 | 9.52 |  | 0.00 | 15.66 | 1.91 | 0.85 | 4.64 | 1.54 | -5.54 | 0.55 | — | 15.23 | 22.15 | 203.26 |
| Robust OLS \| MAD jednostronny | 11.30 | 0.00 |  | 0.00 | 16.13 | 2.38 | 0.37 | 6.38 | 1.59 | -6.29 | 0.56 | — | 15.76 | 17.34 | 386.26 |
| Robust OLS \| Histereza | 11.40 | 0.00 |  | 0.00 | 16.13 | 2.37 | 0.37 | 6.37 | 1.58 | -6.28 | 0.56 | — | 15.76 | 17.34 | 401.80 |
| Wavelet 6 + RSC \| MAD jednostronny | 11.47 | 0.95 |  | 0.00 | 15.80 | 2.05 | 0.84 | 3.88 | 1.55 | -5.54 | 0.55 | — | 15.32 | 22.31 | 31.83 |
| Robust OLS \| MRS | 11.50 | 0.00 |  | 0.00 | 16.14 | 2.39 | 0.37 | 6.45 | 1.59 | -6.31 | 0.56 | — | 15.77 | 17.32 | 485.51 |
| sin-EWMA \| MRS | 11.76 | 0.00 |  | 0.00 | 16.26 | 2.51 | 0.51 | 0.56 | 1.59 | -0.68 | 0.49 | — | 16.16 | 23.27 | 208.84 |
| sin-EWMA \| MAD jednostronny | 11.91 | 0.00 |  | 0.00 | 16.17 | 2.42 | 0.43 | -0.50 | 1.58 | -0.17 | 0.50 | — | 16.07 | 22.88 | 27.42 |
| Robust OLS \| VPT1 | 12.29 | 0.00 |  | 0.00 | 16.18 | 2.43 | 0.37 | 6.53 | 1.59 | -6.38 | 0.55 | — | 15.81 | 17.39 | 295.75 |
| sin-EWMA \| Histereza | 12.92 | 0.00 |  | 0.00 | 16.36 | 2.61 | 0.51 | -1.67 | 1.60 | 1.56 | 0.48 | — | 16.29 | 23.65 | 32.62 |
| OLS \| VPT1 | 13.01 | 0.95 |  | 0.00 | 17.06 | 3.31 | 0.67 | 7.57 | 1.68 | -7.02 | 0.53 | — | 16.61 | 18.00 | 60.35 |
| Robust OLS \| MAD | 13.30 | 0.00 |  | 0.00 | 16.24 | 2.48 | 0.37 | 6.61 | 1.60 | -6.46 | 0.55 | — | 15.86 | 17.42 | 357.77 |
| Wavelet 6 + RSC \| MAD | 13.68 | 0.00 |  | 0.00 | 16.66 | 2.90 | 0.90 | 5.78 | 1.63 | -7.43 | 0.51 | — | 15.92 | 22.93 | 30.03 |
| sin-EWMA \| MAD | 14.39 | 0.00 |  | 0.00 | 17.12 | 3.36 | 0.79 | 3.96 | 1.68 | -4.17 | 0.42 | — | 16.81 | 23.14 | 28.60 |
| Wavelet 6 + RSC \| VPT1 | 14.83 | 2.86 |  | 0.00 | 17.35 | 3.60 | 1.00 | 6.24 | 1.70 | -8.95 | 0.48 | — | 16.25 | 23.03 | 31.18 |
| Robust OLS \| Brak | 15.37 | 0.00 |  | 0.00 | 16.42 | 2.67 | 0.39 | 6.97 | 1.61 | -6.75 | 0.54 | — | 16.04 | 17.59 | 112.38 |
| sin-EWMA \| VPT1 | 18.87 | 0.00 |  | 0.00 | 18.85 | 5.09 | 0.68 | 6.52 | 1.85 | -7.61 | 0.40 | — | 17.95 | 22.73 | 26.87 |
| Robust OLS \| RFD | 20.05 | 0.00 |  | 0.00 | 20.90 | 7.15 | 1.41 | 10.69 | 2.06 | -9.93 | 0.23 | — | 20.30 | 26.24 | 362.87 |
| Wavelet 6 + RSC \| Brak | 20.42 | 0.00 |  | 0.00 | 21.24 | 7.48 | 1.20 | 8.59 | 2.08 | -15.51 | 0.23 | — | 19.17 | 25.37 | 22.72 |
| OLS \| Brak | 23.90 | 0.00 |  | 0.00 | 24.90 | 11.15 | 1.15 | 17.20 | 2.45 | -16.27 | 0.00 | — | 23.95 | 25.04 | 32.75 |
| Wavelet 6 + RSC \| RFD | 24.70 | 0.00 |  | 0.00 | 33.95 | 20.19 | 2.88 | 15.84 | 3.34 | -21.81 | -1.22 | — | 31.11 | 33.96 | 47.09 |
| sin-EWMA \| Brak | 25.45 | 0.00 |  | 0.00 | 26.77 | 13.02 | 1.15 | 15.19 | 2.63 | -20.21 | -0.18 | — | 23.98 | 26.82 | 24.52 |
| OLS \| RFD | 25.64 | 0.00 |  | 0.00 | 33.84 | 20.08 | 2.51 | 22.85 | 3.34 | -20.85 | -1.02 | — | 32.73 | 37.58 | 74.98 |
| sin-EWMA \| RFD | 27.61 | 0.00 |  | 0.00 | 51.76 | 38.01 | 4.43 | 27.82 | 5.08 | -27.25 | -4.08 | — | 50.02 | 41.11 | 43.52 |

### S1_bez_pandemii (RMSE)

Trajektorii: 500. Test Friedmana: χ² = 8677, p = 0.0e+00. Różnica krytyczna Nemenyiego: 1.93. Najlepsza metoda: **OLS | MRS**.

| metoda | średnia ranga | % wygranych | ≈ najlepsza (Nemenyi) | p Holm vs najlepsza | RMSE bazy /100k | Δ RMSE vs najlepsza /100k | Δ 95% CI ± | bias /100k | wzgl. RMSE % | błąd skum. nadwyżki % | skill vs OLS | RMSE pandemia /100k | RMSE spokojne /100k | RMSE brzegi /100k | ms / trajektorię |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OLS \| MRS | 4.21 | 16.20 | tak | — | 13.70 | 0.00 | 0.00 | 1.79 | 1.35 | -1.84 | 0.66 | — | 13.62 | 14.55 | 57.06 |
| OLS \| Histereza | 4.40 | 30.00 | tak | 0.00 | 13.58 | -0.13 | 0.09 | -0.53 | 1.33 | 0.00 | 0.66 | — | 13.53 | 14.38 | 13.37 |
| OLS \| MAD jednostronny | 4.46 | 15.40 | tak | 0.85 | 13.67 | -0.03 | 0.08 | 0.23 | 1.34 | -0.99 | 0.66 | — | 13.60 | 14.60 | 12.07 |
| OLS \| MAD | 6.65 | 2.20 |  | 0.00 | 14.65 | 0.95 | 0.12 | 4.50 | 1.44 | -4.39 | 0.63 | — | 14.43 | 15.69 | 11.78 |
| Wavelet 6 + RSC \| Histereza | 9.74 | 21.80 |  | 0.00 | 15.41 | 1.71 | 0.39 | 3.44 | 1.51 | -4.48 | 0.56 | — | 15.04 | 22.48 | 6.97 |
| Wavelet 6 + RSC \| MRS | 10.75 | 5.00 |  | 0.00 | 15.68 | 1.98 | 0.39 | 4.63 | 1.54 | -5.62 | 0.55 | — | 15.20 | 22.39 | 49.11 |
| Robust OLS \| Histereza | 11.18 | 0.00 |  | 0.00 | 15.98 | 2.28 | 0.17 | 6.41 | 1.58 | -6.46 | 0.57 | — | 15.62 | 17.24 | 90.16 |
| Wavelet 6 + RSC \| MAD jednostronny | 11.19 | 4.20 |  | 0.00 | 15.75 | 2.05 | 0.39 | 3.85 | 1.55 | -5.55 | 0.55 | — | 15.25 | 22.51 | 6.15 |
| Robust OLS \| MRS | 11.46 | 0.20 |  | 0.00 | 15.99 | 2.29 | 0.17 | 6.47 | 1.58 | -6.49 | 0.57 | — | 15.64 | 17.24 | 121.41 |
| Robust OLS \| MAD jednostronny | 11.61 | 0.20 |  | 0.00 | 16.00 | 2.30 | 0.17 | 6.44 | 1.58 | -6.50 | 0.57 | — | 15.65 | 17.27 | 86.30 |
| sin-EWMA \| MRS | 11.78 | 0.00 |  | 0.00 | 16.32 | 2.62 | 0.31 | 1.28 | 1.60 | -1.63 | 0.51 | — | 16.13 | 22.75 | 51.67 |
| sin-EWMA \| MAD jednostronny | 12.08 | 0.40 |  | 0.00 | 16.10 | 2.40 | 0.25 | -0.22 | 1.57 | -0.70 | 0.52 | — | 15.97 | 22.55 | 5.90 |
| Robust OLS \| VPT1 | 12.26 | 0.20 |  | 0.00 | 16.04 | 2.34 | 0.18 | 6.58 | 1.58 | -6.57 | 0.57 | — | 15.68 | 17.29 | 68.11 |
| sin-EWMA \| Histereza | 12.63 | 0.40 |  | 0.00 | 16.22 | 2.52 | 0.28 | -1.21 | 1.58 | 0.78 | 0.51 | — | 16.14 | 23.04 | 6.81 |
| Robust OLS \| MAD | 13.19 | 0.00 |  | 0.00 | 16.09 | 2.39 | 0.18 | 6.64 | 1.59 | -6.64 | 0.56 | — | 15.73 | 17.33 | 81.34 |
| OLS \| VPT1 | 13.28 | 0.60 |  | 0.00 | 16.88 | 3.18 | 0.30 | 7.62 | 1.66 | -7.23 | 0.54 | — | 16.44 | 17.98 | 11.47 |
| Wavelet 6 + RSC \| MAD | 13.66 | 0.40 |  | 0.00 | 16.53 | 2.83 | 0.41 | 5.70 | 1.63 | -7.36 | 0.51 | — | 15.80 | 23.19 | 5.83 |
| sin-EWMA \| MAD | 14.49 | 0.00 |  | 0.00 | 17.07 | 3.37 | 0.41 | 4.15 | 1.68 | -4.64 | 0.46 | — | 16.70 | 23.32 | 5.82 |
| Wavelet 6 + RSC \| VPT1 | 14.73 | 2.80 |  | 0.00 | 17.26 | 3.56 | 0.45 | 6.16 | 1.70 | -8.92 | 0.48 | — | 16.17 | 23.32 | 5.64 |
| Robust OLS \| Brak | 15.34 | 0.00 |  | 0.00 | 16.27 | 2.57 | 0.18 | 6.98 | 1.60 | -6.92 | 0.56 | — | 15.89 | 17.48 | 21.86 |
| sin-EWMA \| VPT1 | 18.83 | 0.00 |  | 0.00 | 18.76 | 5.06 | 0.37 | 6.77 | 1.85 | -8.01 | 0.42 | — | 17.85 | 23.20 | 5.70 |
| Robust OLS \| RFD | 19.84 | 0.00 |  | 0.00 | 20.92 | 7.22 | 0.71 | 10.85 | 2.06 | -10.26 | 0.15 | — | 20.34 | 25.06 | 79.66 |
| Wavelet 6 + RSC \| Brak | 20.41 | 0.00 |  | 0.00 | 21.32 | 7.62 | 0.55 | 8.57 | 2.09 | -15.45 | 0.23 | — | 19.17 | 26.51 | 4.36 |
| OLS \| Brak | 23.86 | 0.00 |  | 0.00 | 25.04 | 11.34 | 0.53 | 17.40 | 2.47 | -16.63 | 0.00 | — | 24.03 | 26.12 | 5.58 |
| sin-EWMA \| Brak | 25.30 | 0.00 |  | 0.00 | 26.86 | 13.16 | 0.57 | 15.50 | 2.64 | -20.55 | -0.17 | — | 24.02 | 27.71 | 4.30 |
| Wavelet 6 + RSC \| RFD | 25.38 | 0.00 |  | 0.00 | 36.82 | 23.12 | 1.39 | 17.07 | 3.60 | -23.32 | -1.69 | — | 33.88 | 35.85 | 9.35 |
| OLS \| RFD | 25.57 | 0.00 |  | 0.00 | 35.30 | 21.60 | 1.15 | 23.98 | 3.47 | -22.00 | -1.30 | — | 34.09 | 36.22 | 14.09 |
| sin-EWMA \| RFD | 27.70 | 0.00 |  | 0.00 | 55.61 | 41.90 | 1.90 | 29.79 | 5.43 | -27.96 | -5.07 | — | 54.02 | 38.60 | 8.58 |

### S2_krotka_historia (RMSE)

Trajektorii: 500. Test Friedmana: χ² = 10613, p = 0.0e+00. Różnica krytyczna Nemenyiego: 1.93. Najlepsza metoda: **Wavelet 6 + RSC | Histereza**.

| metoda | średnia ranga | % wygranych | ≈ najlepsza (Nemenyi) | p Holm vs najlepsza | RMSE bazy /100k | Δ RMSE vs najlepsza /100k | Δ 95% CI ± | bias /100k | wzgl. RMSE % | błąd skum. nadwyżki % | skill vs OLS | RMSE pandemia /100k | RMSE spokojne /100k | RMSE brzegi /100k | ms / trajektorię |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Wavelet 6 + RSC \| Histereza | 4.57 | 27.00 | tak | — | 20.43 | 0.00 | 0.00 | 7.91 | 2.00 | -6.57 | 0.94 | 26.65 | 18.20 | 21.65 | 4.82 |
| OLS \| Histereza | 5.79 | 16.00 | tak | 0.00 | 22.47 | 2.05 | 0.50 | 6.45 | 2.21 | -6.85 | 0.93 | 32.55 | 19.29 | 20.91 | 10.24 |
| Wavelet 6 + RSC \| MRS | 5.95 | 6.20 | tak | 0.00 | 21.58 | 1.15 | 0.34 | 10.65 | 2.11 | -7.81 | 0.93 | 29.23 | 18.81 | 22.19 | 20.64 |
| sin-EWMA \| Histereza | 6.55 | 29.20 |  | 0.04 | 21.94 | 1.52 | 0.72 | 2.90 | 2.15 | -2.03 | 0.92 | 22.49 | 21.11 | 27.35 | 4.66 |
| OLS \| MAD jednostronny | 6.64 | 5.00 |  | 0.00 | 23.49 | 3.06 | 0.50 | 8.72 | 2.31 | -8.32 | 0.92 | 35.52 | 19.67 | 20.50 | 9.29 |
| Wavelet 6 + RSC \| MAD jednostronny | 6.74 | 1.20 |  | 0.00 | 21.83 | 1.40 | 0.09 | 9.11 | 2.14 | -7.57 | 0.93 | 29.44 | 19.18 | 22.46 | 4.37 |
| sin-EWMA \| MAD jednostronny | 6.85 | 6.40 |  | 0.00 | 22.31 | 1.88 | 0.64 | 5.29 | 2.19 | -3.62 | 0.92 | 23.98 | 21.18 | 27.02 | 4.34 |
| sin-EWMA \| MRS | 7.23 | 4.00 |  | 0.00 | 22.43 | 2.00 | 0.64 | 7.12 | 2.20 | -4.26 | 0.92 | 24.17 | 21.20 | 26.91 | 20.43 |
| OLS \| MRS | 7.61 | 3.00 |  | 0.00 | 25.27 | 4.85 | 1.15 | 11.42 | 2.49 | -9.38 | 0.91 | 38.91 | 20.90 | 21.66 | 27.90 |
| sin-EWMA \| MAD | 9.70 | 1.40 |  | 0.00 | 25.02 | 4.59 | 0.68 | 10.26 | 2.46 | -6.35 | 0.90 | 27.61 | 23.23 | 29.02 | 4.33 |
| OLS \| MAD | 11.48 | 0.40 |  | 0.00 | 29.30 | 8.87 | 0.90 | 15.20 | 2.88 | -12.24 | 0.88 | 46.70 | 23.62 | 24.37 | 9.27 |
| Wavelet 6 + RSC \| MAD | 12.56 | 0.00 |  | 0.00 | 28.82 | 8.39 | 0.69 | 15.25 | 2.83 | -11.82 | 0.88 | 44.34 | 23.95 | 28.35 | 4.60 |
| Robust OLS \| MRS | 13.33 | 0.00 |  | 0.00 | 30.28 | 9.86 | 0.71 | 16.51 | 2.98 | -13.16 | 0.87 | 49.34 | 24.47 | 24.15 | 79.97 |
| Robust OLS \| Histereza | 13.57 | 0.00 |  | 0.00 | 30.33 | 9.90 | 0.71 | 16.37 | 2.98 | -13.16 | 0.87 | 49.47 | 24.50 | 24.19 | 78.65 |
| Wavelet 6 + RSC \| VPT1 | 13.89 | 0.20 |  | 0.00 | 30.10 | 9.67 | 0.60 | 16.29 | 2.94 | -13.99 | 0.88 | 47.32 | 23.69 | 26.23 | 4.25 |
| Robust OLS \| MAD jednostronny | 14.27 | 0.00 |  | 0.00 | 30.48 | 10.06 | 0.72 | 16.42 | 3.00 | -13.27 | 0.87 | 49.80 | 24.60 | 24.27 | 80.11 |
| Robust OLS \| VPT1 | 14.70 | 0.00 |  | 0.00 | 30.59 | 10.16 | 0.71 | 16.94 | 3.01 | -13.37 | 0.87 | 49.57 | 24.74 | 24.42 | 67.93 |
| Robust OLS \| MAD | 15.00 | 0.00 |  | 0.00 | 30.70 | 10.27 | 0.73 | 16.74 | 3.02 | -13.39 | 0.87 | 50.14 | 24.77 | 24.39 | 80.90 |
| Robust OLS \| Brak | 17.54 | 0.00 |  | 0.00 | 31.37 | 10.94 | 0.74 | 17.44 | 3.08 | -13.84 | 0.86 | 51.41 | 25.26 | 24.77 | 25.72 |
| sin-EWMA \| VPT1 | 18.60 | 0.00 |  | 0.00 | 35.94 | 15.52 | 0.77 | 21.30 | 3.53 | -14.31 | 0.82 | 48.01 | 30.51 | 34.05 | 4.27 |
| OLS \| VPT1 | 20.12 | 0.00 |  | 0.00 | 39.51 | 19.08 | 0.99 | 25.38 | 3.88 | -18.42 | 0.79 | 61.65 | 31.68 | 31.11 | 8.83 |
| Wavelet 6 + RSC \| Brak | 22.99 | 0.00 |  | 0.00 | 63.99 | 43.57 | 1.35 | 31.83 | 6.25 | -31.70 | 0.46 | 136.06 | 45.83 | 39.28 | 3.37 |
| Robust OLS \| RFD | 23.35 | 0.00 |  | 0.00 | 88.29 | 67.87 | 5.21 | 49.76 | 8.68 | -36.99 | -0.52 | 157.03 | 72.57 | 63.27 | 88.56 |
| sin-EWMA \| Brak | 24.04 | 0.00 |  | 0.00 | 71.67 | 51.24 | 1.27 | 42.36 | 7.01 | -33.90 | 0.30 | 133.57 | 54.36 | 52.12 | 3.50 |
| Wavelet 6 + RSC \| RFD | 24.64 | 0.00 |  | 0.00 | 94.28 | 73.85 | 3.95 | 54.12 | 9.23 | -42.73 | -0.48 | 181.37 | 74.61 | 56.65 | 7.60 |
| OLS \| Brak | 25.67 | 0.00 |  | 0.00 | 86.42 | 66.00 | 1.65 | 50.71 | 8.46 | -41.89 | 0.00 | 165.67 | 66.27 | 56.92 | 4.41 |
| OLS \| RFD | 25.92 | 0.00 |  | 0.00 | 109.04 | 88.61 | 4.87 | 64.40 | 10.69 | -47.87 | -1.07 | 194.37 | 89.70 | 75.68 | 12.24 |
| sin-EWMA \| RFD | 26.69 | 0.00 |  | 0.00 | 121.15 | 100.72 | 4.87 | 71.72 | 11.85 | -40.07 | -1.49 | 154.70 | 109.41 | 83.13 | 7.37 |

## Wpływ filtra: zmiana średniego RMSE względem tej samej dekompozycji bez filtra [%]

Wartości ujemne: filtr poprawia bazę, dodatnie: pogarsza. S1 pokazuje koszt odporności, gdy dużych anomalii nie ma.

### S0_domyslny

| filtr | OLS | sin-EWMA | Wavelet 6 + RSC | Robust OLS |
|---|---|---|---|---|
| Brak | 0.0 | 0.0 | 0.0 | 0.0 |
| RFD | 26.3 | 82.8 | 48.6 | 50.5 |
| VPT1 | -51.1 | -49.3 | -49.5 | -1.6 |
| MAD | -60.8 | -56.4 | -46.2 | -1.3 |
| MAD jednostronny | -65.2 | -61.2 | -56.4 | -1.9 |
| Histereza | -66.0 | -61.3 | -58.0 | -2.1 |
| MRS | -64.7 | -61.1 | -56.8 | -2.0 |

### S1_bez_pandemii

| filtr | OLS | sin-EWMA | Wavelet 6 + RSC | Robust OLS |
|---|---|---|---|---|
| Brak | 0.0 | 0.0 | 0.0 | 0.0 |
| RFD | 41.0 | 107.0 | 72.7 | 28.6 |
| VPT1 | -32.6 | -30.1 | -19.0 | -1.4 |
| MAD | -41.5 | -36.5 | -22.5 | -1.1 |
| MAD jednostronny | -45.4 | -40.1 | -26.1 | -1.6 |
| Histereza | -45.8 | -39.6 | -27.7 | -1.8 |
| MRS | -45.3 | -39.2 | -26.5 | -1.7 |

### S2_krotka_historia

| filtr | OLS | sin-EWMA | Wavelet 6 + RSC | Robust OLS |
|---|---|---|---|---|
| Brak | 0.0 | 0.0 | 0.0 | 0.0 |
| RFD | 26.2 | 69.0 | 47.3 | 181.5 |
| VPT1 | -54.3 | -49.8 | -53.0 | -2.5 |
| MAD | -66.1 | -65.1 | -55.0 | -2.1 |
| MAD jednostronny | -72.8 | -68.9 | -65.9 | -2.8 |
| Histereza | -74.0 | -69.4 | -68.1 | -3.3 |
| MRS | -70.8 | -68.7 | -66.3 | -3.5 |

## Średnie RMSE bazy [na 100 tys.]: dekompozycja × filtr

### S0_domyslny

| dekompozycja | Brak | RFD | VPT1 | MAD | MAD jednostronny | Histereza | MRS | średnio |
|---|---|---|---|---|---|---|---|---|
| OLS | 40.6 | 51.3 | 19.9 | 15.9 | 14.1 | 13.8 | 14.3 | 24.3 |
| sin-EWMA | 42.8 | 78.3 | 21.7 | 18.7 | 16.6 | 16.6 | 16.7 | 30.2 |
| Wavelet 6 + RSC | 38.9 | 57.8 | 19.7 | 20.9 | 17.0 | 16.3 | 16.8 | 26.8 |
| Robust OLS | 17.9 | 26.9 | 17.6 | 17.6 | 17.5 | 17.5 | 17.5 | 18.9 |
| średnio | 35.1 | 53.6 | 19.7 | 18.3 | 16.3 | 16.1 | 16.3 | 25.0 |

### S1_bez_pandemii

| dekompozycja | Brak | RFD | VPT1 | MAD | MAD jednostronny | Histereza | MRS | średnio |
|---|---|---|---|---|---|---|---|---|
| OLS | 25.0 | 35.3 | 16.9 | 14.7 | 13.7 | 13.6 | 13.7 | 19.0 |
| sin-EWMA | 26.9 | 55.6 | 18.8 | 17.1 | 16.1 | 16.2 | 16.3 | 23.8 |
| Wavelet 6 + RSC | 21.3 | 36.8 | 17.3 | 16.5 | 15.8 | 15.4 | 15.7 | 19.8 |
| Robust OLS | 16.3 | 20.9 | 16.0 | 16.1 | 16.0 | 16.0 | 16.0 | 16.8 |
| średnio | 22.4 | 37.2 | 17.2 | 16.1 | 15.4 | 15.3 | 15.4 | 19.9 |

### S2_krotka_historia

| dekompozycja | Brak | RFD | VPT1 | MAD | MAD jednostronny | Histereza | MRS | średnio |
|---|---|---|---|---|---|---|---|---|
| OLS | 86.4 | 109.0 | 39.5 | 29.3 | 23.5 | 22.5 | 25.3 | 47.9 |
| sin-EWMA | 71.7 | 121.2 | 35.9 | 25.0 | 22.3 | 21.9 | 22.4 | 45.8 |
| Wavelet 6 + RSC | 64.0 | 94.3 | 30.1 | 28.8 | 21.8 | 20.4 | 21.6 | 40.1 |
| Robust OLS | 31.4 | 88.3 | 30.6 | 30.7 | 30.5 | 30.3 | 30.3 | 38.9 |
| średnio | 63.4 | 103.2 | 34.0 | 28.5 | 24.5 | 23.8 | 24.9 | 43.2 |

## Stabilność rankingu między scenariuszami

### Ranking wielokryterialny

Tau Kendalla między rankingami metod (1 = ten sam porządek).

| scenariusz | S0_domyslny | S1_bez_pandemii | S2_krotka_historia |
|---|---|---|---|
| S0_domyslny | 1.00 | 0.87 | 0.74 |
| S1_bez_pandemii | 0.87 | 1.00 | 0.66 |
| S2_krotka_historia | 0.74 | 0.66 | 1.00 |

Pięć najlepszych metod w każdym scenariuszu:

| miejsce | S0_domyslny | S1_bez_pandemii | S2_krotka_historia |
|---|---|---|---|
| 1 | OLS \| Histereza | OLS \| MRS | Wavelet 6 + RSC \| Histereza |
| 2 | OLS \| MAD jednostronny | OLS \| MAD jednostronny | OLS \| Histereza |
| 3 | OLS \| MRS | OLS \| Histereza | OLS \| MAD jednostronny |
| 4 | OLS \| MAD | OLS \| MAD | Wavelet 6 + RSC \| MRS |
| 5 | sin-EWMA \| MAD jednostronny | Robust OLS \| Histereza | OLS \| MRS |

### Ranking według RMSE bazy

| scenariusz | S0_domyslny | S1_bez_pandemii | S2_krotka_historia |
|---|---|---|---|
| S0_domyslny | 1.00 | 0.84 | 0.76 |
| S1_bez_pandemii | 0.84 | 1.00 | 0.70 |
| S2_krotka_historia | 0.76 | 0.70 | 1.00 |

| miejsce | S0_domyslny | S1_bez_pandemii | S2_krotka_historia |
|---|---|---|---|
| 1 | OLS \| Histereza | OLS \| MRS | Wavelet 6 + RSC \| Histereza |
| 2 | OLS \| MAD jednostronny | OLS \| Histereza | OLS \| Histereza |
| 3 | OLS \| MRS | OLS \| MAD jednostronny | Wavelet 6 + RSC \| MRS |
| 4 | OLS \| MAD | OLS \| MAD | sin-EWMA \| Histereza |
| 5 | Wavelet 6 + RSC \| Histereza | Wavelet 6 + RSC \| Histereza | OLS \| MAD jednostronny |
