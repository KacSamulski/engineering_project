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
