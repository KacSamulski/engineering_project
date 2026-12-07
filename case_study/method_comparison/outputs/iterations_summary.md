# Wrażliwość na liczbę iteracji pipeline'u

n_iter = [1, 3, 6, 10] (maksymalna liczba przebiegów; pętla kończy się wcześniej, gdy zbiór outlierów się nie zmienia). Odniesienie: n_iter = 3, jak w run.py i w aplikacji. RMSE na 100 tys. Δ to sparowana zmiana średniego RMSE względem n_iter = 3 (ujemna = więcej/mniej iteracji poprawia bazę), z półszerokością 95% przedziału ufności.

## S0_domyslny

Trajektorii: 500.

### RMSE bazy i zmiana względem n_iter = 3

| metoda | RMSE n_iter=1 | RMSE n_iter=3 | RMSE n_iter=6 | RMSE n_iter=10 | Δ n_iter=1 | ± 95% CI (1) | Δ n_iter=6 | ± 95% CI (6) | Δ n_iter=10 | ± 95% CI (10) |
|---|---|---|---|---|---|---|---|---|---|---|
| OLS \| RFD | 50.63 | 51.28 | 51.51 | 51.39 | -0.64 | 0.46 | 0.24 | 0.43 | 0.11 | 0.41 |
| OLS \| VPT1 | 22.38 | 19.85 | 19.75 | 19.75 | 2.52 | 0.18 | -0.10 | 0.02 | -0.10 | 0.02 |
| OLS \| MAD | 21.71 | 15.93 | 15.13 | 15.06 | 5.78 | 0.40 | -0.80 | 0.18 | -0.87 | 0.21 |
| OLS \| MAD jednostronny | 18.95 | 14.14 | 13.77 | 13.76 | 4.81 | 0.34 | -0.36 | 0.05 | -0.38 | 0.06 |
| OLS \| Histereza | 18.62 | 13.80 | 13.58 | 13.59 | 4.82 | 0.36 | -0.22 | 0.05 | -0.22 | 0.05 |
| OLS \| MRS | 19.04 | 14.32 | 13.99 | 13.99 | 4.72 | 0.33 | -0.33 | 0.05 | -0.33 | 0.05 |
| sin-EWMA \| RFD | 63.88 | 78.26 | 79.72 | 79.86 | -14.39 | 1.33 | 1.46 | 0.59 | 1.60 | 0.64 |
| sin-EWMA \| VPT1 | 25.38 | 21.69 | 21.54 | 21.54 | 3.69 | 0.24 | -0.15 | 0.02 | -0.15 | 0.02 |
| sin-EWMA \| MAD | 27.83 | 18.66 | 17.49 | 17.53 | 9.17 | 0.58 | -1.18 | 0.22 | -1.14 | 0.26 |
| sin-EWMA \| MAD jednostronny | 22.23 | 16.60 | 16.25 | 16.24 | 5.63 | 0.38 | -0.35 | 0.06 | -0.36 | 0.06 |
| sin-EWMA \| Histereza | 21.85 | 16.56 | 16.53 | 16.61 | 5.30 | 0.41 | -0.03 | 0.10 | 0.06 | 0.16 |
| sin-EWMA \| MRS | 22.25 | 16.67 | 16.40 | 16.46 | 5.58 | 0.38 | -0.27 | 0.08 | -0.21 | 0.15 |
| Wavelet 6 + RSC \| RFD | 52.33 | 57.84 | 57.71 | 58.09 | -5.51 | 1.16 | -0.14 | 0.64 | 0.25 | 0.72 |
| Wavelet 6 + RSC \| VPT1 | 23.50 | 19.66 | 19.29 | 19.29 | 3.84 | 0.28 | -0.37 | 0.04 | -0.37 | 0.05 |
| Wavelet 6 + RSC \| MAD | 29.88 | 20.95 | 17.63 | 17.10 | 8.93 | 0.52 | -3.32 | 0.35 | -3.85 | 0.44 |
| Wavelet 6 + RSC \| MAD jednostronny | 22.29 | 16.96 | 16.20 | 16.13 | 5.32 | 0.34 | -0.77 | 0.07 | -0.83 | 0.08 |
| Wavelet 6 + RSC \| Histereza | 21.76 | 16.35 | 15.63 | 15.59 | 5.42 | 0.36 | -0.72 | 0.08 | -0.76 | 0.09 |
| Wavelet 6 + RSC \| MRS | 21.88 | 16.80 | 16.11 | 16.06 | 5.08 | 0.33 | -0.69 | 0.07 | -0.74 | 0.08 |
| Robust OLS \| RFD | 26.48 | 26.90 | 26.46 | 26.47 | -0.43 | 0.45 | -0.44 | 0.37 | -0.44 | 0.36 |
| Robust OLS \| VPT1 | 17.69 | 17.60 | 17.60 | 17.60 | 0.09 | 0.01 | -0.00 | 0.00 | -0.00 | 0.00 |
| Robust OLS \| MAD | 17.74 | 17.65 | 17.64 | 17.64 | 0.09 | 0.01 | -0.01 | 0.00 | -0.01 | 0.00 |
| Robust OLS \| MAD jednostronny | 17.67 | 17.54 | 17.52 | 17.52 | 0.13 | 0.01 | -0.02 | 0.00 | -0.02 | 0.00 |
| Robust OLS \| Histereza | 17.65 | 17.51 | 17.50 | 17.50 | 0.14 | 0.01 | -0.01 | 0.00 | -0.01 | 0.00 |
| Robust OLS \| MRS | 17.65 | 17.53 | 17.52 | 17.52 | 0.12 | 0.01 | -0.01 | 0.00 | -0.01 | 0.00 |

### Błąd skumulowanej nadwyżki [%]

| metoda | n_iter=1 | n_iter=3 | n_iter=6 | n_iter=10 |
|---|---|---|---|---|
| OLS \| RFD | -25.98 | -26.24 | -26.32 | -26.28 |
| OLS \| VPT1 | -10.22 | -8.15 | -8.04 | -8.04 |
| OLS \| MAD | -9.24 | -4.67 | -3.91 | -3.84 |
| OLS \| MAD jednostronny | -6.62 | -1.83 | -1.13 | -1.09 |
| OLS \| Histereza | -6.25 | -0.79 | 0.09 | 0.15 |
| OLS \| MRS | -7.10 | -2.66 | -2.12 | -2.10 |
| sin-EWMA \| RFD | -30.22 | -33.15 | -33.43 | -33.51 |
| sin-EWMA \| VPT1 | -12.27 | -9.14 | -9.01 | -9.01 |
| sin-EWMA \| MAD | -11.25 | -4.84 | -4.00 | -4.00 |
| sin-EWMA \| MAD jednostronny | -7.92 | -1.56 | -0.89 | -0.87 |
| sin-EWMA \| Histereza | -7.26 | -0.07 | 0.84 | 0.89 |
| sin-EWMA \| MRS | -8.38 | -2.42 | -1.81 | -1.79 |
| Wavelet 6 + RSC \| RFD | -29.25 | -31.66 | -31.63 | -31.86 |
| Wavelet 6 + RSC \| VPT1 | -13.04 | -9.55 | -9.10 | -9.09 |
| Wavelet 6 + RSC \| MAD | -16.46 | -9.71 | -6.69 | -6.11 |
| Wavelet 6 + RSC \| MAD jednostronny | -11.14 | -5.79 | -4.61 | -4.49 |
| Wavelet 6 + RSC \| Histereza | -10.49 | -4.72 | -3.32 | -3.18 |
| Wavelet 6 + RSC \| MRS | -11.01 | -5.92 | -4.85 | -4.77 |
| Robust OLS \| RFD | -11.75 | -11.91 | -11.75 | -11.75 |
| Robust OLS \| VPT1 | -6.67 | -6.58 | -6.58 | -6.58 |
| Robust OLS \| MAD | -6.73 | -6.63 | -6.62 | -6.62 |
| Robust OLS \| MAD jednostronny | -6.65 | -6.51 | -6.49 | -6.48 |
| Robust OLS \| Histereza | -6.64 | -6.48 | -6.47 | -6.47 |
| Robust OLS \| MRS | -6.64 | -6.51 | -6.50 | -6.50 |

### Zbieżność pętli

Średnia liczba wykonanych przebiegów i odsetek trajektorii, w których zbiór outlierów przestał się zmieniać przed osiągnięciem limitu.

| metoda | śr. iteracji (limit 1) | śr. iteracji (limit 3) | śr. iteracji (limit 6) | śr. iteracji (limit 10) | % zbieżnych (limit 1) | % zbieżnych (limit 3) | % zbieżnych (limit 6) | % zbieżnych (limit 10) |
|---|---|---|---|---|---|---|---|---|
| OLS \| RFD | 1.0 | 2.9 | 3.9 | 4.7 | 0.0 | 50.8 | 77.8 | 80.4 |
| OLS \| VPT1 | 1.0 | 3.0 | 4.1 | 4.2 | 0.0 | 20.0 | 99.2 | 100.0 |
| OLS \| MAD | 1.0 | 3.0 | 5.5 | 6.0 | 0.0 | 1.4 | 68.4 | 98.4 |
| OLS \| MAD jednostronny | 1.0 | 3.0 | 5.8 | 6.8 | 0.0 | 0.4 | 45.6 | 98.6 |
| OLS \| Histereza | 1.0 | 3.0 | 5.6 | 6.4 | 0.0 | 0.4 | 54.0 | 99.6 |
| OLS \| MRS | 1.0 | 3.0 | 5.3 | 5.7 | 0.0 | 2.6 | 76.4 | 99.2 |
| sin-EWMA \| RFD | 1.0 | 3.0 | 4.6 | 5.4 | 0.0 | 24.6 | 75.2 | 85.8 |
| sin-EWMA \| VPT1 | 1.0 | 3.0 | 4.4 | 4.4 | 0.0 | 13.6 | 98.8 | 100.0 |
| sin-EWMA \| MAD | 1.0 | 3.0 | 5.7 | 6.3 | 0.0 | 0.6 | 56.4 | 98.6 |
| sin-EWMA \| MAD jednostronny | 1.0 | 3.0 | 5.9 | 6.9 | 0.0 | 0.0 | 43.8 | 99.2 |
| sin-EWMA \| Histereza | 1.0 | 3.0 | 5.8 | 6.9 | 0.0 | 0.0 | 41.2 | 96.4 |
| sin-EWMA \| MRS | 1.0 | 3.0 | 5.6 | 6.2 | 0.4 | 1.2 | 66.8 | 96.0 |
| Wavelet 6 + RSC \| RFD | 1.0 | 3.0 | 5.1 | 7.0 | 0.0 | 13.4 | 48.6 | 55.8 |
| Wavelet 6 + RSC \| VPT1 | 1.0 | 3.0 | 4.4 | 4.4 | 0.0 | 16.0 | 97.6 | 100.0 |
| Wavelet 6 + RSC \| MAD | 1.0 | 3.0 | 5.8 | 7.5 | 0.0 | 1.4 | 30.6 | 88.0 |
| Wavelet 6 + RSC \| MAD jednostronny | 1.0 | 3.0 | 5.8 | 6.8 | 0.0 | 0.0 | 43.8 | 98.4 |
| Wavelet 6 + RSC \| Histereza | 1.0 | 3.0 | 5.7 | 6.6 | 0.0 | 0.2 | 49.8 | 98.4 |
| Wavelet 6 + RSC \| MRS | 1.0 | 3.0 | 5.5 | 6.0 | 0.0 | 2.4 | 66.0 | 99.0 |
| Robust OLS \| RFD | 1.0 | 2.7 | 3.2 | 3.5 | 0.0 | 73.6 | 90.8 | 92.8 |
| Robust OLS \| VPT1 | 1.0 | 2.1 | 2.1 | 2.1 | 0.0 | 99.0 | 100.0 | 100.0 |
| Robust OLS \| MAD | 1.0 | 2.4 | 2.6 | 2.6 | 0.0 | 86.6 | 99.4 | 100.0 |
| Robust OLS \| MAD jednostronny | 1.0 | 2.6 | 3.0 | 3.0 | 0.0 | 76.0 | 98.0 | 100.0 |
| Robust OLS \| Histereza | 1.0 | 2.4 | 2.6 | 2.6 | 0.0 | 86.0 | 99.2 | 100.0 |
| Robust OLS \| MRS | 1.0 | 2.3 | 2.4 | 2.4 | 0.0 | 91.6 | 99.8 | 100.0 |

### Ranking metod (średnie RMSE)

Tau Kendalla względem rankingu przy n_iter = 3: n_iter=1: 0.57, n_iter=6: 0.88, n_iter=10: 0.86.

| miejsce | n_iter=1 | n_iter=3 | n_iter=6 | n_iter=10 |
|---|---|---|---|---|
| 1 | Robust OLS \| Histereza | OLS \| Histereza | OLS \| Histereza | OLS \| Histereza |
| 2 | Robust OLS \| MRS | OLS \| MAD jednostronny | OLS \| MAD jednostronny | OLS \| MAD jednostronny |
| 3 | Robust OLS \| MAD jednostronny | OLS \| MRS | OLS \| MRS | OLS \| MRS |
| 4 | Robust OLS \| VPT1 | OLS \| MAD | OLS \| MAD | OLS \| MAD |
| 5 | Robust OLS \| MAD | Wavelet 6 + RSC \| Histereza | Wavelet 6 + RSC \| Histereza | Wavelet 6 + RSC \| Histereza |

Łączny czas wszystkich 24 metod na trajektorię [ms] (orientacyjnie, obliczenia równoległe): n_iter=1: 547, n_iter=3: 925, n_iter=6: 1116, n_iter=10: 1147.

## S1_bez_pandemii

Trajektorii: 500.

### RMSE bazy i zmiana względem n_iter = 3

| metoda | RMSE n_iter=1 | RMSE n_iter=3 | RMSE n_iter=6 | RMSE n_iter=10 | Δ n_iter=1 | ± 95% CI (1) | Δ n_iter=6 | ± 95% CI (6) | Δ n_iter=10 | ± 95% CI (10) |
|---|---|---|---|---|---|---|---|---|---|---|
| OLS \| RFD | 34.95 | 35.30 | 35.01 | 35.00 | -0.35 | 0.25 | -0.29 | 0.26 | -0.31 | 0.26 |
| OLS \| VPT1 | 17.50 | 16.88 | 16.86 | 16.86 | 0.63 | 0.04 | -0.01 | 0.00 | -0.01 | 0.00 |
| OLS \| MAD | 16.09 | 14.65 | 14.54 | 14.54 | 1.44 | 0.12 | -0.11 | 0.02 | -0.11 | 0.03 |
| OLS \| MAD jednostronny | 14.94 | 13.67 | 13.60 | 13.60 | 1.27 | 0.13 | -0.08 | 0.02 | -0.08 | 0.02 |
| OLS \| Histereza | 14.67 | 13.58 | 13.60 | 13.61 | 1.10 | 0.14 | 0.03 | 0.02 | 0.03 | 0.02 |
| OLS \| MRS | 14.98 | 13.70 | 13.64 | 13.65 | 1.27 | 0.13 | -0.06 | 0.02 | -0.05 | 0.03 |
| sin-EWMA \| RFD | 40.96 | 55.61 | 57.60 | 57.58 | -14.65 | 0.89 | 1.99 | 0.40 | 1.97 | 0.43 |
| sin-EWMA \| VPT1 | 19.60 | 18.76 | 18.75 | 18.75 | 0.84 | 0.06 | -0.01 | 0.01 | -0.01 | 0.00 |
| sin-EWMA \| MAD | 18.81 | 17.07 | 17.08 | 17.12 | 1.74 | 0.21 | 0.01 | 0.11 | 0.05 | 0.15 |
| sin-EWMA \| MAD jednostronny | 17.50 | 16.10 | 16.05 | 16.05 | 1.40 | 0.16 | -0.05 | 0.03 | -0.05 | 0.03 |
| sin-EWMA \| Histereza | 17.20 | 16.22 | 16.44 | 16.54 | 0.98 | 0.18 | 0.21 | 0.08 | 0.31 | 0.14 |
| sin-EWMA \| MRS | 17.65 | 16.32 | 16.38 | 16.57 | 1.34 | 0.17 | 0.07 | 0.09 | 0.25 | 0.20 |
| Wavelet 6 + RSC \| RFD | 35.59 | 36.82 | 36.67 | 36.49 | -1.23 | 0.62 | -0.15 | 0.53 | -0.33 | 0.54 |
| Wavelet 6 + RSC \| VPT1 | 17.83 | 17.26 | 17.21 | 17.21 | 0.57 | 0.04 | -0.05 | 0.01 | -0.05 | 0.01 |
| Wavelet 6 + RSC \| MAD | 17.69 | 16.53 | 16.29 | 16.27 | 1.16 | 0.10 | -0.24 | 0.04 | -0.26 | 0.04 |
| Wavelet 6 + RSC \| MAD jednostronny | 16.82 | 15.75 | 15.58 | 15.57 | 1.07 | 0.09 | -0.17 | 0.02 | -0.18 | 0.02 |
| Wavelet 6 + RSC \| Histereza | 16.42 | 15.41 | 15.30 | 15.30 | 1.01 | 0.10 | -0.11 | 0.02 | -0.11 | 0.03 |
| Wavelet 6 + RSC \| MRS | 16.71 | 15.68 | 15.52 | 15.52 | 1.04 | 0.09 | -0.15 | 0.02 | -0.16 | 0.02 |
| Robust OLS \| RFD | 20.91 | 20.92 | 20.44 | 20.45 | -0.01 | 0.12 | -0.48 | 0.43 | -0.47 | 0.42 |
| Robust OLS \| VPT1 | 16.12 | 16.04 | 16.04 | 16.04 | 0.08 | 0.01 | -0.00 | 0.00 | -0.00 | 0.00 |
| Robust OLS \| MAD | 16.16 | 16.09 | 16.09 | 16.09 | 0.07 | 0.01 | -0.01 | 0.00 | -0.01 | 0.00 |
| Robust OLS \| MAD jednostronny | 16.11 | 16.00 | 15.99 | 15.98 | 0.11 | 0.01 | -0.02 | 0.00 | -0.02 | 0.00 |
| Robust OLS \| Histereza | 16.09 | 15.98 | 15.97 | 15.97 | 0.11 | 0.01 | -0.01 | 0.00 | -0.01 | 0.00 |
| Robust OLS \| MRS | 16.09 | 15.99 | 15.99 | 15.99 | 0.10 | 0.01 | -0.01 | 0.00 | -0.01 | 0.00 |

### Błąd skumulowanej nadwyżki [%]

| metoda | n_iter=1 | n_iter=3 | n_iter=6 | n_iter=10 |
|---|---|---|---|---|
| OLS \| RFD | -21.94 | -22.00 | -21.82 | -21.82 |
| OLS \| VPT1 | -8.23 | -7.23 | -7.21 | -7.21 |
| OLS \| MAD | -6.68 | -4.39 | -4.19 | -4.18 |
| OLS \| MAD jednostronny | -4.19 | -0.99 | -0.62 | -0.60 |
| OLS \| Histereza | -3.85 | 0.00 | 0.50 | 0.53 |
| OLS \| MRS | -4.65 | -1.84 | -1.55 | -1.53 |
| sin-EWMA \| RFD | -23.59 | -27.96 | -28.72 | -28.74 |
| sin-EWMA \| VPT1 | -9.51 | -8.01 | -7.99 | -7.99 |
| sin-EWMA \| MAD | -7.85 | -4.64 | -4.48 | -4.49 |
| sin-EWMA \| MAD jednostronny | -4.88 | -0.70 | -0.39 | -0.38 |
| sin-EWMA \| Histereza | -4.22 | 0.78 | 1.27 | 1.30 |
| sin-EWMA \| MRS | -5.46 | -1.63 | -1.34 | -1.21 |
| Wavelet 6 + RSC \| RFD | -22.85 | -23.32 | -23.16 | -23.05 |
| Wavelet 6 + RSC \| VPT1 | -10.20 | -8.92 | -8.81 | -8.81 |
| Wavelet 6 + RSC \| MAD | -9.74 | -7.36 | -6.81 | -6.77 |
| Wavelet 6 + RSC \| MAD jednostronny | -8.15 | -5.55 | -5.02 | -4.99 |
| Wavelet 6 + RSC \| Histereza | -7.43 | -4.48 | -3.91 | -3.89 |
| Wavelet 6 + RSC \| MRS | -8.15 | -5.62 | -5.13 | -5.09 |
| Robust OLS \| RFD | -10.29 | -10.26 | -10.05 | -10.05 |
| Robust OLS \| VPT1 | -6.69 | -6.57 | -6.57 | -6.57 |
| Robust OLS \| MAD | -6.75 | -6.64 | -6.63 | -6.63 |
| Robust OLS \| MAD jednostronny | -6.67 | -6.50 | -6.47 | -6.46 |
| Robust OLS \| Histereza | -6.64 | -6.46 | -6.44 | -6.44 |
| Robust OLS \| MRS | -6.65 | -6.49 | -6.48 | -6.48 |

### Zbieżność pętli

Średnia liczba wykonanych przebiegów i odsetek trajektorii, w których zbiór outlierów przestał się zmieniać przed osiągnięciem limitu.

| metoda | śr. iteracji (limit 1) | śr. iteracji (limit 3) | śr. iteracji (limit 6) | śr. iteracji (limit 10) | % zbieżnych (limit 1) | % zbieżnych (limit 3) | % zbieżnych (limit 6) | % zbieżnych (limit 10) |
|---|---|---|---|---|---|---|---|---|
| OLS \| RFD | 1.0 | 2.8 | 3.8 | 4.5 | 0.0 | 55.0 | 80.2 | 83.0 |
| OLS \| VPT1 | 1.0 | 3.0 | 3.5 | 3.5 | 0.0 | 52.8 | 99.8 | 100.0 |
| OLS \| MAD | 1.0 | 3.0 | 4.9 | 5.0 | 0.0 | 7.6 | 89.0 | 99.4 |
| OLS \| MAD jednostronny | 1.0 | 3.0 | 5.5 | 6.0 | 0.0 | 0.6 | 68.2 | 99.2 |
| OLS \| Histereza | 1.0 | 3.0 | 5.3 | 5.7 | 0.0 | 2.0 | 77.6 | 99.2 |
| OLS \| MRS | 1.0 | 3.0 | 5.0 | 5.4 | 0.2 | 6.8 | 79.8 | 97.8 |
| sin-EWMA \| RFD | 1.0 | 3.0 | 4.8 | 5.7 | 0.0 | 19.8 | 69.8 | 83.8 |
| sin-EWMA \| VPT1 | 1.0 | 3.0 | 3.8 | 3.8 | 0.0 | 40.4 | 99.6 | 100.0 |
| sin-EWMA \| MAD | 1.0 | 3.0 | 5.0 | 5.3 | 0.0 | 3.4 | 87.4 | 99.2 |
| sin-EWMA \| MAD jednostronny | 1.0 | 3.0 | 5.6 | 6.2 | 0.0 | 0.4 | 65.2 | 99.4 |
| sin-EWMA \| Histereza | 1.0 | 3.0 | 5.5 | 6.1 | 0.0 | 0.2 | 66.8 | 97.2 |
| sin-EWMA \| MRS | 1.0 | 3.0 | 5.3 | 5.9 | 1.8 | 3.8 | 69.6 | 96.4 |
| Wavelet 6 + RSC \| RFD | 1.0 | 3.0 | 5.1 | 7.2 | 0.0 | 15.2 | 45.0 | 52.4 |
| Wavelet 6 + RSC \| VPT1 | 1.0 | 3.0 | 3.6 | 3.6 | 0.0 | 51.8 | 99.6 | 100.0 |
| Wavelet 6 + RSC \| MAD | 1.0 | 3.0 | 5.2 | 5.6 | 0.0 | 5.8 | 75.4 | 99.4 |
| Wavelet 6 + RSC \| MAD jednostronny | 1.0 | 3.0 | 5.5 | 6.1 | 0.0 | 0.6 | 67.6 | 99.2 |
| Wavelet 6 + RSC \| Histereza | 1.0 | 3.0 | 5.2 | 5.4 | 0.0 | 2.4 | 83.8 | 100.0 |
| Wavelet 6 + RSC \| MRS | 1.0 | 3.0 | 5.0 | 5.4 | 0.2 | 6.6 | 77.2 | 99.6 |
| Robust OLS \| RFD | 1.0 | 2.7 | 3.4 | 3.8 | 0.0 | 67.2 | 86.8 | 89.8 |
| Robust OLS \| VPT1 | 1.0 | 2.1 | 2.2 | 2.2 | 0.0 | 97.8 | 100.0 | 100.0 |
| Robust OLS \| MAD | 1.0 | 2.4 | 2.6 | 2.6 | 0.0 | 86.6 | 98.2 | 100.0 |
| Robust OLS \| MAD jednostronny | 1.0 | 2.5 | 2.9 | 3.0 | 0.0 | 77.0 | 96.8 | 99.6 |
| Robust OLS \| Histereza | 1.0 | 2.4 | 2.6 | 2.6 | 0.0 | 88.2 | 98.6 | 99.8 |
| Robust OLS \| MRS | 1.0 | 2.3 | 2.5 | 2.5 | 0.0 | 89.2 | 99.6 | 99.8 |

### Ranking metod (średnie RMSE)

Tau Kendalla względem rankingu przy n_iter = 3: n_iter=1: 0.86, n_iter=6: 0.96, n_iter=10: 0.96.

| miejsce | n_iter=1 | n_iter=3 | n_iter=6 | n_iter=10 |
|---|---|---|---|---|
| 1 | OLS \| Histereza | OLS \| Histereza | OLS \| MAD jednostronny | OLS \| MAD jednostronny |
| 2 | OLS \| MAD jednostronny | OLS \| MAD jednostronny | OLS \| Histereza | OLS \| Histereza |
| 3 | OLS \| MRS | OLS \| MRS | OLS \| MRS | OLS \| MRS |
| 4 | OLS \| MAD | OLS \| MAD | OLS \| MAD | OLS \| MAD |
| 5 | Robust OLS \| Histereza | Wavelet 6 + RSC \| Histereza | Wavelet 6 + RSC \| Histereza | Wavelet 6 + RSC \| Histereza |

Łączny czas wszystkich 24 metod na trajektorię [ms] (orientacyjnie, obliczenia równoległe): n_iter=1: 536, n_iter=3: 943, n_iter=6: 1156, n_iter=10: 1137.

## S2_krotka_historia

Trajektorii: 500.

### RMSE bazy i zmiana względem n_iter = 3

| metoda | RMSE n_iter=1 | RMSE n_iter=3 | RMSE n_iter=6 | RMSE n_iter=10 | Δ n_iter=1 | ± 95% CI (1) | Δ n_iter=6 | ± 95% CI (6) | Δ n_iter=10 | ± 95% CI (10) |
|---|---|---|---|---|---|---|---|---|---|---|
| OLS \| RFD | 97.66 | 109.04 | 110.06 | 110.65 | -11.38 | 2.49 | 1.02 | 1.68 | 1.61 | 1.86 |
| OLS \| VPT1 | 49.95 | 39.51 | 39.10 | 39.10 | 10.44 | 0.40 | -0.41 | 0.06 | -0.41 | 0.06 |
| OLS \| MAD | 50.68 | 29.30 | 22.62 | 21.41 | 21.39 | 0.74 | -6.67 | 0.54 | -7.89 | 0.73 |
| OLS \| MAD jednostronny | 44.75 | 23.49 | 18.11 | 17.35 | 21.26 | 0.76 | -5.38 | 0.40 | -6.14 | 0.51 |
| OLS \| Histereza | 43.80 | 22.47 | 17.07 | 16.34 | 21.32 | 0.79 | -5.40 | 0.45 | -6.14 | 0.57 |
| OLS \| MRS | 45.58 | 25.27 | 20.11 | 19.42 | 20.31 | 0.78 | -5.17 | 0.43 | -5.86 | 0.54 |
| sin-EWMA \| RFD | 101.24 | 121.15 | 122.56 | 122.50 | -19.91 | 2.73 | 1.41 | 1.83 | 1.35 | 1.67 |
| sin-EWMA \| VPT1 | 42.42 | 35.94 | 35.85 | 35.85 | 6.47 | 0.26 | -0.09 | 0.02 | -0.09 | 0.02 |
| sin-EWMA \| MAD | 41.33 | 25.02 | 23.11 | 23.01 | 16.31 | 0.78 | -1.91 | 0.26 | -2.01 | 0.28 |
| sin-EWMA \| MAD jednostronny | 35.89 | 22.31 | 20.95 | 20.89 | 13.58 | 0.68 | -1.36 | 0.18 | -1.42 | 0.19 |
| sin-EWMA \| Histereza | 35.29 | 21.94 | 20.97 | 20.94 | 13.35 | 0.75 | -0.97 | 0.23 | -1.00 | 0.26 |
| sin-EWMA \| MRS | 36.13 | 22.43 | 21.08 | 21.04 | 13.70 | 0.68 | -1.35 | 0.19 | -1.39 | 0.20 |
| Wavelet 6 + RSC \| RFD | 84.79 | 94.28 | 93.68 | 95.35 | -9.49 | 2.57 | -0.59 | 1.97 | 1.07 | 2.13 |
| Wavelet 6 + RSC \| VPT1 | 35.83 | 30.10 | 29.85 | 29.85 | 5.73 | 0.25 | -0.25 | 0.04 | -0.25 | 0.04 |
| Wavelet 6 + RSC \| MAD | 44.12 | 28.82 | 23.90 | 22.76 | 15.30 | 0.69 | -4.92 | 0.41 | -6.07 | 0.59 |
| Wavelet 6 + RSC \| MAD jednostronny | 32.77 | 21.83 | 19.78 | 19.54 | 10.94 | 0.54 | -2.05 | 0.16 | -2.29 | 0.19 |
| Wavelet 6 + RSC \| Histereza | 31.85 | 20.43 | 18.54 | 18.40 | 11.42 | 0.56 | -1.89 | 0.17 | -2.03 | 0.19 |
| Wavelet 6 + RSC \| MRS | 32.42 | 21.58 | 19.69 | 19.55 | 10.85 | 0.54 | -1.89 | 0.16 | -2.03 | 0.19 |
| Robust OLS \| RFD | 80.56 | 88.29 | 83.00 | 83.31 | -7.74 | 3.15 | -5.30 | 2.47 | -4.98 | 2.80 |
| Robust OLS \| VPT1 | 30.80 | 30.59 | 30.59 | 30.59 | 0.21 | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 |
| Robust OLS \| MAD | 30.93 | 30.70 | 30.67 | 30.67 | 0.23 | 0.02 | -0.03 | 0.01 | -0.03 | 0.01 |
| Robust OLS \| MAD jednostronny | 30.76 | 30.48 | 30.45 | 30.45 | 0.28 | 0.02 | -0.03 | 0.01 | -0.03 | 0.01 |
| Robust OLS \| Histereza | 30.68 | 30.33 | 30.30 | 30.30 | 0.34 | 0.03 | -0.03 | 0.01 | -0.03 | 0.01 |
| Robust OLS \| MRS | 30.59 | 30.28 | 30.26 | 30.26 | 0.31 | 0.02 | -0.02 | 0.01 | -0.03 | 0.01 |

### Błąd skumulowanej nadwyżki [%]

| metoda | n_iter=1 | n_iter=3 | n_iter=6 | n_iter=10 |
|---|---|---|---|---|
| OLS \| RFD | -44.13 | -47.87 | -48.05 | -48.24 |
| OLS \| VPT1 | -24.13 | -18.42 | -18.11 | -18.11 |
| OLS \| MAD | -24.15 | -12.24 | -7.96 | -7.16 |
| OLS \| MAD jednostronny | -20.40 | -8.32 | -4.45 | -3.78 |
| OLS \| Histereza | -19.55 | -6.85 | -2.49 | -1.54 |
| OLS \| MRS | -20.67 | -9.38 | -5.82 | -5.24 |
| sin-EWMA \| RFD | -37.31 | -40.07 | -40.29 | -40.10 |
| sin-EWMA \| VPT1 | -17.89 | -14.31 | -14.26 | -14.26 |
| sin-EWMA \| MAD | -15.41 | -6.35 | -4.94 | -4.87 |
| sin-EWMA \| MAD jednostronny | -12.76 | -3.62 | -2.28 | -2.21 |
| sin-EWMA \| Histereza | -11.97 | -2.03 | -0.40 | -0.33 |
| sin-EWMA \| MRS | -13.26 | -4.26 | -2.93 | -2.88 |
| Wavelet 6 + RSC \| RFD | -39.04 | -42.73 | -42.19 | -43.05 |
| Wavelet 6 + RSC \| VPT1 | -17.54 | -13.99 | -13.78 | -13.78 |
| Wavelet 6 + RSC \| MAD | -20.88 | -11.82 | -8.37 | -7.53 |
| Wavelet 6 + RSC \| MAD jednostronny | -14.94 | -7.57 | -5.69 | -5.44 |
| Wavelet 6 + RSC \| Histereza | -14.39 | -6.57 | -4.62 | -4.42 |
| Wavelet 6 + RSC \| MRS | -15.06 | -7.81 | -6.14 | -6.01 |
| Robust OLS \| RFD | -34.46 | -36.99 | -35.00 | -35.10 |
| Robust OLS \| VPT1 | -13.50 | -13.37 | -13.37 | -13.37 |
| Robust OLS \| MAD | -13.54 | -13.39 | -13.37 | -13.37 |
| Robust OLS \| MAD jednostronny | -13.45 | -13.27 | -13.25 | -13.25 |
| Robust OLS \| Histereza | -13.39 | -13.16 | -13.14 | -13.14 |
| Robust OLS \| MRS | -13.35 | -13.16 | -13.14 | -13.14 |

### Zbieżność pętli

Średnia liczba wykonanych przebiegów i odsetek trajektorii, w których zbiór outlierów przestał się zmieniać przed osiągnięciem limitu.

| metoda | śr. iteracji (limit 1) | śr. iteracji (limit 3) | śr. iteracji (limit 6) | śr. iteracji (limit 10) | % zbieżnych (limit 1) | % zbieżnych (limit 3) | % zbieżnych (limit 6) | % zbieżnych (limit 10) |
|---|---|---|---|---|---|---|---|---|
| OLS \| RFD | 1.0 | 2.9 | 4.3 | 5.5 | 0.0 | 38.6 | 66.6 | 71.8 |
| OLS \| VPT1 | 1.0 | 3.0 | 3.7 | 3.7 | 0.0 | 44.8 | 100.0 | 100.0 |
| OLS \| MAD | 1.0 | 3.0 | 5.8 | 7.1 | 0.0 | 0.0 | 37.4 | 93.8 |
| OLS \| MAD jednostronny | 1.0 | 3.0 | 5.9 | 7.6 | 0.0 | 0.2 | 26.8 | 92.8 |
| OLS \| Histereza | 1.0 | 3.0 | 5.8 | 7.5 | 0.0 | 0.0 | 30.2 | 89.4 |
| OLS \| MRS | 1.0 | 3.0 | 5.6 | 6.6 | 1.6 | 2.4 | 51.0 | 94.4 |
| sin-EWMA \| RFD | 1.0 | 2.8 | 4.2 | 5.1 | 0.0 | 40.8 | 73.0 | 81.2 |
| sin-EWMA \| VPT1 | 1.0 | 3.0 | 3.5 | 3.5 | 0.0 | 55.0 | 100.0 | 100.0 |
| sin-EWMA \| MAD | 1.0 | 3.0 | 5.5 | 6.1 | 0.0 | 0.2 | 69.0 | 98.6 |
| sin-EWMA \| MAD jednostronny | 1.0 | 3.0 | 5.7 | 6.6 | 0.0 | 0.0 | 50.4 | 99.4 |
| sin-EWMA \| Histereza | 1.0 | 3.0 | 5.7 | 6.5 | 0.0 | 0.4 | 56.2 | 98.6 |
| sin-EWMA \| MRS | 1.0 | 3.0 | 5.4 | 5.9 | 0.0 | 1.6 | 70.6 | 99.2 |
| Wavelet 6 + RSC \| RFD | 1.0 | 2.9 | 4.8 | 6.4 | 0.0 | 26.0 | 54.2 | 63.8 |
| Wavelet 6 + RSC \| VPT1 | 1.0 | 2.9 | 3.3 | 3.3 | 0.0 | 64.4 | 100.0 | 100.0 |
| Wavelet 6 + RSC \| MAD | 1.0 | 3.0 | 5.9 | 7.8 | 0.0 | 0.0 | 25.4 | 85.4 |
| Wavelet 6 + RSC \| MAD jednostronny | 1.0 | 3.0 | 5.8 | 7.0 | 0.0 | 0.2 | 41.4 | 96.8 |
| Wavelet 6 + RSC \| Histereza | 1.0 | 3.0 | 5.6 | 6.5 | 0.0 | 0.6 | 53.8 | 99.0 |
| Wavelet 6 + RSC \| MRS | 1.0 | 3.0 | 5.2 | 5.6 | 0.2 | 4.8 | 74.8 | 98.6 |
| Robust OLS \| RFD | 1.0 | 2.8 | 3.8 | 4.6 | 0.0 | 51.8 | 78.4 | 81.0 |
| Robust OLS \| VPT1 | 1.0 | 2.1 | 2.1 | 2.1 | 0.0 | 99.8 | 100.0 | 100.0 |
| Robust OLS \| MAD | 1.0 | 2.4 | 2.6 | 2.6 | 0.0 | 85.0 | 99.6 | 100.0 |
| Robust OLS \| MAD jednostronny | 1.0 | 2.4 | 2.7 | 2.7 | 0.0 | 84.0 | 98.8 | 100.0 |
| Robust OLS \| Histereza | 1.0 | 2.4 | 2.6 | 2.6 | 0.0 | 88.0 | 99.2 | 100.0 |
| Robust OLS \| MRS | 1.0 | 2.4 | 2.5 | 2.5 | 0.0 | 91.0 | 99.6 | 100.0 |

### Ranking metod (średnie RMSE)

Tau Kendalla względem rankingu przy n_iter = 3: n_iter=1: 0.40, n_iter=6: 0.86, n_iter=10: 0.83.

| miejsce | n_iter=1 | n_iter=3 | n_iter=6 | n_iter=10 |
|---|---|---|---|---|
| 1 | Robust OLS \| MRS | Wavelet 6 + RSC \| Histereza | OLS \| Histereza | OLS \| Histereza |
| 2 | Robust OLS \| Histereza | Wavelet 6 + RSC \| MRS | OLS \| MAD jednostronny | OLS \| MAD jednostronny |
| 3 | Robust OLS \| MAD jednostronny | Wavelet 6 + RSC \| MAD jednostronny | Wavelet 6 + RSC \| Histereza | Wavelet 6 + RSC \| Histereza |
| 4 | Robust OLS \| VPT1 | sin-EWMA \| Histereza | Wavelet 6 + RSC \| MRS | OLS \| MRS |
| 5 | Robust OLS \| MAD | sin-EWMA \| MAD jednostronny | Wavelet 6 + RSC \| MAD jednostronny | Wavelet 6 + RSC \| MAD jednostronny |

Łączny czas wszystkich 24 metod na trajektorię [ms] (orientacyjnie, obliczenia równoległe): n_iter=1: 467, n_iter=3: 768, n_iter=6: 898, n_iter=10: 902.

## S3_LC

Trajektorii: 500.

### RMSE bazy i zmiana względem n_iter = 3

| metoda | RMSE n_iter=1 | RMSE n_iter=3 | RMSE n_iter=6 | RMSE n_iter=10 | Δ n_iter=1 | ± 95% CI (1) | Δ n_iter=6 | ± 95% CI (6) | Δ n_iter=10 | ± 95% CI (10) |
|---|---|---|---|---|---|---|---|---|---|---|
| OLS \| RFD | 50.02 | 51.09 | 50.97 | 51.06 | -1.08 | 0.43 | -0.13 | 0.36 | -0.03 | 0.38 |
| OLS \| VPT1 | 25.63 | 23.26 | 23.18 | 23.18 | 2.37 | 0.16 | -0.09 | 0.01 | -0.09 | 0.01 |
| OLS \| MAD | 27.31 | 23.38 | 22.85 | 22.81 | 3.93 | 0.31 | -0.53 | 0.14 | -0.57 | 0.16 |
| OLS \| MAD jednostronny | 24.87 | 21.39 | 21.07 | 21.05 | 3.48 | 0.22 | -0.33 | 0.04 | -0.34 | 0.04 |
| OLS \| Histereza | 24.76 | 21.27 | 20.99 | 20.99 | 3.50 | 0.23 | -0.27 | 0.05 | -0.28 | 0.05 |
| OLS \| MRS | 26.01 | 23.28 | 23.12 | 23.12 | 2.72 | 0.20 | -0.16 | 0.03 | -0.16 | 0.03 |
| sin-EWMA \| RFD | 62.07 | 75.57 | 77.19 | 77.11 | -13.50 | 1.37 | 1.62 | 0.54 | 1.54 | 0.58 |
| sin-EWMA \| VPT1 | 27.87 | 24.49 | 24.35 | 24.35 | 3.38 | 0.23 | -0.13 | 0.02 | -0.13 | 0.02 |
| sin-EWMA \| MAD | 32.12 | 25.55 | 25.30 | 25.47 | 6.57 | 0.57 | -0.25 | 0.23 | -0.09 | 0.33 |
| sin-EWMA \| MAD jednostronny | 27.11 | 23.15 | 22.89 | 22.88 | 3.96 | 0.28 | -0.27 | 0.04 | -0.28 | 0.04 |
| sin-EWMA \| Histereza | 27.00 | 23.24 | 23.16 | 23.18 | 3.76 | 0.30 | -0.07 | 0.06 | -0.06 | 0.08 |
| sin-EWMA \| MRS | 28.34 | 24.87 | 24.69 | 24.70 | 3.47 | 0.26 | -0.19 | 0.05 | -0.17 | 0.07 |
| Wavelet 6 + RSC \| RFD | 51.87 | 57.67 | 57.94 | 57.85 | -5.80 | 1.03 | 0.27 | 0.71 | 0.18 | 0.76 |
| Wavelet 6 + RSC \| VPT1 | 27.67 | 24.35 | 24.03 | 24.03 | 3.32 | 0.26 | -0.32 | 0.04 | -0.32 | 0.04 |
| Wavelet 6 + RSC \| MAD | 33.74 | 26.55 | 24.65 | 24.34 | 7.19 | 0.50 | -1.90 | 0.24 | -2.20 | 0.30 |
| Wavelet 6 + RSC \| MAD jednostronny | 27.60 | 23.91 | 23.45 | 23.42 | 3.69 | 0.28 | -0.46 | 0.05 | -0.50 | 0.05 |
| Wavelet 6 + RSC \| Histereza | 27.42 | 23.73 | 23.33 | 23.30 | 3.69 | 0.29 | -0.40 | 0.05 | -0.43 | 0.06 |
| Wavelet 6 + RSC \| MRS | 29.09 | 26.33 | 26.05 | 26.04 | 2.76 | 0.25 | -0.28 | 0.04 | -0.29 | 0.04 |
| Robust OLS \| RFD | 30.91 | 31.09 | 30.85 | 30.88 | -0.17 | 0.36 | -0.24 | 0.26 | -0.21 | 0.26 |
| Robust OLS \| VPT1 | 24.12 | 24.04 | 24.04 | 24.04 | 0.08 | 0.01 | -0.00 | 0.00 | -0.00 | 0.00 |
| Robust OLS \| MAD | 24.19 | 24.12 | 24.11 | 24.11 | 0.07 | 0.01 | -0.01 | 0.00 | -0.01 | 0.00 |
| Robust OLS \| MAD jednostronny | 24.12 | 24.01 | 23.99 | 23.99 | 0.11 | 0.01 | -0.02 | 0.00 | -0.02 | 0.00 |
| Robust OLS \| Histereza | 24.09 | 23.96 | 23.95 | 23.95 | 0.12 | 0.01 | -0.01 | 0.00 | -0.01 | 0.00 |
| Robust OLS \| MRS | 24.11 | 24.02 | 24.02 | 24.02 | 0.09 | 0.01 | -0.00 | 0.00 | -0.00 | 0.00 |

### Błąd skumulowanej nadwyżki [%]

| metoda | n_iter=1 | n_iter=3 | n_iter=6 | n_iter=10 |
|---|---|---|---|---|
| OLS \| RFD | -29.41 | -29.78 | -29.73 | -29.78 |
| OLS \| VPT1 | -12.30 | -9.24 | -9.06 | -9.06 |
| OLS \| MAD | -13.98 | -9.64 | -8.94 | -8.88 |
| OLS \| MAD jednostronny | -10.64 | -5.66 | -4.83 | -4.77 |
| OLS \| Histereza | -10.50 | -4.86 | -3.77 | -3.65 |
| OLS \| MRS | -12.92 | -9.35 | -8.98 | -8.96 |
| sin-EWMA \| RFD | -32.46 | -35.10 | -35.58 | -35.62 |
| sin-EWMA \| VPT1 | -14.46 | -10.14 | -9.91 | -9.91 |
| sin-EWMA \| MAD | -16.46 | -10.49 | -9.95 | -10.02 |
| sin-EWMA \| MAD jednostronny | -12.46 | -6.18 | -5.45 | -5.43 |
| sin-EWMA \| Histereza | -12.21 | -5.14 | -4.12 | -4.05 |
| sin-EWMA \| MRS | -15.46 | -10.68 | -10.20 | -10.17 |
| Wavelet 6 + RSC \| RFD | -31.78 | -34.97 | -35.08 | -35.05 |
| Wavelet 6 + RSC \| VPT1 | -15.76 | -11.26 | -10.62 | -10.61 |
| Wavelet 6 + RSC \| MAD | -20.72 | -13.55 | -10.92 | -10.45 |
| Wavelet 6 + RSC \| MAD jednostronny | -15.27 | -9.96 | -8.78 | -8.67 |
| Wavelet 6 + RSC \| Histereza | -14.95 | -9.20 | -7.80 | -7.65 |
| Wavelet 6 + RSC \| MRS | -16.96 | -12.87 | -12.14 | -12.08 |
| Robust OLS \| RFD | -15.91 | -15.99 | -15.85 | -15.87 |
| Robust OLS \| VPT1 | -10.80 | -10.68 | -10.68 | -10.68 |
| Robust OLS \| MAD | -10.89 | -10.79 | -10.78 | -10.78 |
| Robust OLS \| MAD jednostronny | -10.80 | -10.63 | -10.60 | -10.60 |
| Robust OLS \| Histereza | -10.75 | -10.57 | -10.55 | -10.55 |
| Robust OLS \| MRS | -10.81 | -10.68 | -10.67 | -10.67 |

### Zbieżność pętli

Średnia liczba wykonanych przebiegów i odsetek trajektorii, w których zbiór outlierów przestał się zmieniać przed osiągnięciem limitu.

| metoda | śr. iteracji (limit 1) | śr. iteracji (limit 3) | śr. iteracji (limit 6) | śr. iteracji (limit 10) | % zbieżnych (limit 1) | % zbieżnych (limit 3) | % zbieżnych (limit 6) | % zbieżnych (limit 10) |
|---|---|---|---|---|---|---|---|---|
| OLS \| RFD | 1.0 | 2.7 | 3.4 | 4.0 | 0.0 | 67.6 | 85.0 | 85.6 |
| OLS \| VPT1 | 1.0 | 3.0 | 4.4 | 4.4 | 0.0 | 9.4 | 99.0 | 100.0 |
| OLS \| MAD | 1.0 | 3.0 | 5.3 | 5.8 | 0.0 | 2.6 | 74.4 | 98.8 |
| OLS \| MAD jednostronny | 1.0 | 3.0 | 5.9 | 7.0 | 0.0 | 0.0 | 40.0 | 98.0 |
| OLS \| Histereza | 1.0 | 3.0 | 5.7 | 6.6 | 0.0 | 0.8 | 51.4 | 96.8 |
| OLS \| MRS | 1.0 | 2.8 | 4.6 | 4.9 | 9.2 | 15.4 | 86.4 | 97.8 |
| sin-EWMA \| RFD | 1.0 | 2.8 | 3.9 | 4.2 | 0.0 | 46.6 | 86.6 | 93.4 |
| sin-EWMA \| VPT1 | 1.0 | 3.0 | 4.6 | 4.6 | 0.0 | 7.8 | 97.6 | 100.0 |
| sin-EWMA \| MAD | 1.0 | 3.0 | 5.5 | 6.1 | 0.0 | 2.0 | 68.0 | 96.4 |
| sin-EWMA \| MAD jednostronny | 1.0 | 3.0 | 5.8 | 7.0 | 0.0 | 0.0 | 36.6 | 98.2 |
| sin-EWMA \| Histereza | 1.0 | 3.0 | 5.7 | 6.8 | 0.0 | 0.0 | 45.2 | 96.2 |
| sin-EWMA \| MRS | 1.0 | 2.8 | 4.6 | 5.0 | 12.0 | 14.8 | 83.2 | 96.8 |
| Wavelet 6 + RSC \| RFD | 1.0 | 2.9 | 4.4 | 5.6 | 0.0 | 34.8 | 68.0 | 72.2 |
| Wavelet 6 + RSC \| VPT1 | 1.0 | 3.0 | 4.6 | 4.7 | 0.0 | 14.6 | 95.8 | 100.0 |
| Wavelet 6 + RSC \| MAD | 1.0 | 3.0 | 5.7 | 7.2 | 0.0 | 1.4 | 39.6 | 91.2 |
| Wavelet 6 + RSC \| MAD jednostronny | 1.0 | 3.0 | 5.7 | 6.8 | 0.0 | 0.6 | 42.2 | 97.6 |
| Wavelet 6 + RSC \| Histereza | 1.0 | 3.0 | 5.6 | 6.4 | 0.0 | 1.2 | 55.2 | 97.6 |
| Wavelet 6 + RSC \| MRS | 1.0 | 2.7 | 4.5 | 4.9 | 14.6 | 20.8 | 79.0 | 99.0 |
| Robust OLS \| RFD | 1.0 | 2.5 | 2.9 | 3.2 | 0.0 | 82.8 | 93.0 | 94.0 |
| Robust OLS \| VPT1 | 1.0 | 2.2 | 2.2 | 2.2 | 0.0 | 98.0 | 100.0 | 100.0 |
| Robust OLS \| MAD | 1.0 | 2.4 | 2.6 | 2.6 | 0.0 | 87.4 | 98.6 | 100.0 |
| Robust OLS \| MAD jednostronny | 1.0 | 2.6 | 3.1 | 3.1 | 0.0 | 70.4 | 98.2 | 100.0 |
| Robust OLS \| Histereza | 1.0 | 2.4 | 2.6 | 2.7 | 0.0 | 85.8 | 99.2 | 100.0 |
| Robust OLS \| MRS | 1.0 | 2.2 | 2.4 | 2.4 | 7.0 | 91.6 | 99.8 | 100.0 |

### Ranking metod (średnie RMSE)

Tau Kendalla względem rankingu przy n_iter = 3: n_iter=1: 0.60, n_iter=6: 0.92, n_iter=10: 0.91.

| miejsce | n_iter=1 | n_iter=3 | n_iter=6 | n_iter=10 |
|---|---|---|---|---|
| 1 | Robust OLS \| Histereza | OLS \| Histereza | OLS \| Histereza | OLS \| Histereza |
| 2 | Robust OLS \| MRS | OLS \| MAD jednostronny | OLS \| MAD jednostronny | OLS \| MAD jednostronny |
| 3 | Robust OLS \| VPT1 | sin-EWMA \| MAD jednostronny | OLS \| MAD | OLS \| MAD |
| 4 | Robust OLS \| MAD jednostronny | sin-EWMA \| Histereza | sin-EWMA \| MAD jednostronny | sin-EWMA \| MAD jednostronny |
| 5 | Robust OLS \| MAD | OLS \| VPT1 | OLS \| MRS | OLS \| MRS |

Łączny czas wszystkich 24 metod na trajektorię [ms] (orientacyjnie, obliczenia równoległe): n_iter=1: 719, n_iter=3: 1156, n_iter=6: 1317, n_iter=10: 1335.

## S4_LC_bez_pandemii

Trajektorii: 500.

### RMSE bazy i zmiana względem n_iter = 3

| metoda | RMSE n_iter=1 | RMSE n_iter=3 | RMSE n_iter=6 | RMSE n_iter=10 | Δ n_iter=1 | ± 95% CI (1) | Δ n_iter=6 | ± 95% CI (6) | Δ n_iter=10 | ± 95% CI (10) |
|---|---|---|---|---|---|---|---|---|---|---|
| OLS \| RFD | 31.35 | 31.50 | 31.38 | 31.38 | -0.16 | 0.10 | -0.12 | 0.16 | -0.12 | 0.16 |
| OLS \| VPT1 | 22.64 | 21.84 | 21.79 | 21.79 | 0.80 | 0.05 | -0.04 | 0.01 | -0.04 | 0.01 |
| OLS \| MAD | 23.39 | 22.48 | 22.41 | 22.40 | 0.91 | 0.06 | -0.07 | 0.01 | -0.08 | 0.01 |
| OLS \| MAD jednostronny | 22.08 | 21.05 | 20.91 | 20.90 | 1.04 | 0.07 | -0.14 | 0.01 | -0.15 | 0.02 |
| OLS \| Histereza | 22.01 | 21.02 | 20.95 | 20.95 | 0.99 | 0.09 | -0.07 | 0.02 | -0.07 | 0.02 |
| OLS \| MRS | 24.11 | 23.56 | 23.50 | 23.51 | 0.55 | 0.08 | -0.05 | 0.03 | -0.04 | 0.04 |
| sin-EWMA \| RFD | 34.59 | 42.70 | 43.81 | 43.90 | -8.12 | 0.80 | 1.10 | 0.35 | 1.19 | 0.40 |
| sin-EWMA \| VPT1 | 23.84 | 23.14 | 23.10 | 23.10 | 0.69 | 0.05 | -0.04 | 0.01 | -0.04 | 0.01 |
| sin-EWMA \| MAD | 24.88 | 24.63 | 24.99 | 25.20 | 0.25 | 0.26 | 0.36 | 0.24 | 0.57 | 0.40 |
| sin-EWMA \| MAD jednostronny | 23.49 | 22.78 | 22.70 | 22.69 | 0.71 | 0.07 | -0.09 | 0.01 | -0.09 | 0.02 |
| sin-EWMA \| Histereza | 23.49 | 23.02 | 23.06 | 23.06 | 0.47 | 0.09 | 0.04 | 0.04 | 0.05 | 0.05 |
| sin-EWMA \| MRS | 25.28 | 24.98 | 25.05 | 25.13 | 0.30 | 0.09 | 0.07 | 0.07 | 0.15 | 0.12 |
| Wavelet 6 + RSC \| RFD | 31.55 | 32.73 | 32.11 | 32.34 | -1.18 | 0.40 | -0.61 | 0.34 | -0.39 | 0.37 |
| Wavelet 6 + RSC \| VPT1 | 23.46 | 23.16 | 23.13 | 23.13 | 0.30 | 0.02 | -0.04 | 0.00 | -0.04 | 0.00 |
| Wavelet 6 + RSC \| MAD | 23.89 | 23.66 | 23.62 | 23.62 | 0.23 | 0.03 | -0.04 | 0.01 | -0.04 | 0.01 |
| Wavelet 6 + RSC \| MAD jednostronny | 23.31 | 23.03 | 22.98 | 22.98 | 0.28 | 0.02 | -0.05 | 0.01 | -0.06 | 0.01 |
| Wavelet 6 + RSC \| Histereza | 23.31 | 23.09 | 23.08 | 23.08 | 0.22 | 0.03 | -0.01 | 0.01 | -0.01 | 0.01 |
| Wavelet 6 + RSC \| MRS | 23.62 | 23.44 | 23.41 | 23.41 | 0.19 | 0.02 | -0.02 | 0.01 | -0.02 | 0.01 |
| Robust OLS \| RFD | 24.60 | 24.59 | 24.59 | 24.59 | 0.00 | 0.05 | -0.01 | 0.03 | -0.00 | 0.03 |
| Robust OLS \| VPT1 | 22.83 | 22.77 | 22.77 | 22.77 | 0.07 | 0.01 | -0.00 | 0.00 | -0.00 | 0.00 |
| Robust OLS \| MAD | 22.89 | 22.84 | 22.84 | 22.84 | 0.05 | 0.00 | -0.01 | 0.00 | -0.01 | 0.00 |
| Robust OLS \| MAD jednostronny | 22.83 | 22.73 | 22.71 | 22.71 | 0.10 | 0.01 | -0.02 | 0.00 | -0.02 | 0.00 |
| Robust OLS \| Histereza | 22.80 | 22.70 | 22.69 | 22.69 | 0.10 | 0.01 | -0.01 | 0.00 | -0.01 | 0.00 |
| Robust OLS \| MRS | 22.87 | 22.80 | 22.79 | 22.79 | 0.07 | 0.01 | -0.01 | 0.00 | -0.02 | 0.00 |

### Błąd skumulowanej nadwyżki [%]

| metoda | n_iter=1 | n_iter=3 | n_iter=6 | n_iter=10 |
|---|---|---|---|---|
| OLS \| RFD | -26.77 | -26.77 | -26.70 | -26.70 |
| OLS \| VPT1 | -14.20 | -12.03 | -11.90 | -11.90 |
| OLS \| MAD | -16.24 | -14.03 | -13.83 | -13.82 |
| OLS \| MAD jednostronny | -11.77 | -8.02 | -7.44 | -7.41 |
| OLS \| Histereza | -11.59 | -6.89 | -6.02 | -5.95 |
| OLS \| MRS | -16.90 | -14.67 | -14.28 | -14.22 |
| sin-EWMA \| RFD | -28.00 | -31.11 | -31.65 | -31.68 |
| sin-EWMA \| VPT1 | -15.56 | -13.28 | -13.15 | -13.15 |
| sin-EWMA \| MAD | -17.79 | -15.67 | -15.69 | -15.83 |
| sin-EWMA \| MAD jednostronny | -13.06 | -9.12 | -8.59 | -8.57 |
| sin-EWMA \| Histereza | -12.72 | -7.73 | -6.86 | -6.78 |
| sin-EWMA \| MRS | -19.18 | -16.94 | -16.51 | -16.40 |
| Wavelet 6 + RSC \| RFD | -23.66 | -24.07 | -23.52 | -23.60 |
| Wavelet 6 + RSC \| VPT1 | -15.95 | -14.68 | -14.54 | -14.53 |
| Wavelet 6 + RSC \| MAD | -16.78 | -15.56 | -15.32 | -15.31 |
| Wavelet 6 + RSC \| MAD jednostronny | -15.26 | -13.63 | -13.27 | -13.26 |
| Wavelet 6 + RSC \| Histereza | -14.92 | -12.92 | -12.47 | -12.45 |
| Wavelet 6 + RSC \| MRS | -16.63 | -15.52 | -15.26 | -15.23 |
| Robust OLS \| RFD | -17.05 | -17.03 | -17.03 | -17.03 |
| Robust OLS \| VPT1 | -14.82 | -14.65 | -14.64 | -14.64 |
| Robust OLS \| MAD | -14.96 | -14.82 | -14.80 | -14.80 |
| Robust OLS \| MAD jednostronny | -14.81 | -14.55 | -14.50 | -14.49 |
| Robust OLS \| Histereza | -14.74 | -14.46 | -14.43 | -14.43 |
| Robust OLS \| MRS | -14.93 | -14.76 | -14.72 | -14.71 |

### Zbieżność pętli

Średnia liczba wykonanych przebiegów i odsetek trajektorii, w których zbiór outlierów przestał się zmieniać przed osiągnięciem limitu.

| metoda | śr. iteracji (limit 1) | śr. iteracji (limit 3) | śr. iteracji (limit 6) | śr. iteracji (limit 10) | % zbieżnych (limit 1) | % zbieżnych (limit 3) | % zbieżnych (limit 6) | % zbieżnych (limit 10) |
|---|---|---|---|---|---|---|---|---|
| OLS \| RFD | 1.0 | 2.6 | 3.0 | 3.3 | 0.0 | 79.6 | 92.0 | 92.2 |
| OLS \| VPT1 | 1.0 | 3.0 | 4.2 | 4.2 | 0.0 | 18.2 | 99.4 | 100.0 |
| OLS \| MAD | 1.0 | 3.0 | 4.6 | 4.8 | 0.0 | 13.2 | 92.2 | 98.8 |
| OLS \| MAD jednostronny | 1.0 | 3.0 | 5.6 | 6.2 | 0.0 | 1.0 | 64.2 | 98.0 |
| OLS \| Histereza | 1.0 | 3.0 | 5.3 | 5.8 | 0.0 | 3.4 | 71.2 | 99.2 |
| OLS \| MRS | 1.0 | 2.1 | 3.5 | 4.3 | 45.4 | 47.8 | 68.8 | 90.4 |
| sin-EWMA \| RFD | 1.0 | 2.9 | 4.0 | 4.3 | 0.0 | 44.8 | 87.4 | 92.4 |
| sin-EWMA \| VPT1 | 1.0 | 3.0 | 4.2 | 4.2 | 0.0 | 18.8 | 99.0 | 100.0 |
| sin-EWMA \| MAD | 1.0 | 3.0 | 4.7 | 4.9 | 0.0 | 10.0 | 90.8 | 98.2 |
| sin-EWMA \| MAD jednostronny | 1.0 | 3.0 | 5.6 | 6.2 | 0.0 | 0.4 | 64.4 | 99.0 |
| sin-EWMA \| Histereza | 1.0 | 3.0 | 5.5 | 6.2 | 0.0 | 0.6 | 62.0 | 96.8 |
| sin-EWMA \| MRS | 1.0 | 2.0 | 3.3 | 4.2 | 50.0 | 51.6 | 69.6 | 87.6 |
| Wavelet 6 + RSC \| RFD | 1.0 | 2.9 | 4.4 | 5.5 | 0.0 | 36.0 | 68.8 | 72.0 |
| Wavelet 6 + RSC \| VPT1 | 1.0 | 3.0 | 3.8 | 3.8 | 0.0 | 43.2 | 99.0 | 100.0 |
| Wavelet 6 + RSC \| MAD | 1.0 | 3.0 | 4.7 | 4.9 | 0.0 | 10.8 | 88.0 | 100.0 |
| Wavelet 6 + RSC \| MAD jednostronny | 1.0 | 3.0 | 5.4 | 5.7 | 0.0 | 2.2 | 75.2 | 100.0 |
| Wavelet 6 + RSC \| Histereza | 1.0 | 3.0 | 5.2 | 5.4 | 0.0 | 2.6 | 82.6 | 100.0 |
| Wavelet 6 + RSC \| MRS | 1.0 | 2.3 | 3.7 | 4.1 | 37.2 | 41.8 | 76.8 | 97.8 |
| Robust OLS \| RFD | 1.0 | 2.5 | 2.8 | 2.9 | 0.0 | 84.6 | 95.6 | 96.0 |
| Robust OLS \| VPT1 | 1.0 | 2.2 | 2.3 | 2.3 | 0.0 | 96.0 | 100.0 | 100.0 |
| Robust OLS \| MAD | 1.0 | 2.5 | 2.7 | 2.7 | 0.0 | 81.0 | 99.0 | 100.0 |
| Robust OLS \| MAD jednostronny | 1.0 | 2.6 | 3.2 | 3.3 | 0.0 | 68.8 | 95.0 | 99.8 |
| Robust OLS \| Histereza | 1.0 | 2.5 | 2.8 | 2.8 | 0.0 | 81.0 | 98.4 | 100.0 |
| Robust OLS \| MRS | 1.0 | 2.0 | 2.4 | 2.5 | 36.4 | 78.2 | 96.2 | 99.6 |

### Ranking metod (średnie RMSE)

Tau Kendalla względem rankingu przy n_iter = 3: n_iter=1: 0.87, n_iter=6: 0.97, n_iter=10: 0.96.

| miejsce | n_iter=1 | n_iter=3 | n_iter=6 | n_iter=10 |
|---|---|---|---|---|
| 1 | OLS \| Histereza | OLS \| Histereza | OLS \| MAD jednostronny | OLS \| MAD jednostronny |
| 2 | OLS \| MAD jednostronny | OLS \| MAD jednostronny | OLS \| Histereza | OLS \| Histereza |
| 3 | OLS \| VPT1 | OLS \| VPT1 | OLS \| VPT1 | OLS \| VPT1 |
| 4 | Robust OLS \| Histereza | OLS \| MAD | OLS \| MAD | OLS \| MAD |
| 5 | Robust OLS \| MAD jednostronny | Robust OLS \| Histereza | Robust OLS \| Histereza | sin-EWMA \| MAD jednostronny |

Łączny czas wszystkich 24 metod na trajektorię [ms] (orientacyjnie, obliczenia równoległe): n_iter=1: 788, n_iter=3: 1230, n_iter=6: 1409, n_iter=10: 1501.
