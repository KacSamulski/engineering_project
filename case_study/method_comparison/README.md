# Porównanie metod na danych syntetycznych

Pełna siatka 4 dekompozycje × 7 opcji filtra (6 filtrów i „Brak”) = 28 metod, każda jako
pipeline iteracyjny z 3 iteracjami (`scr/estim_methods/iterative.py`), oceniona w trzech
scenariuszach generatora.

| Scenariusz | Zmiana względem wartości domyślnych | Pytanie |
|---|---|---|
| `S0_domyslny` | brak (pandemia w ok. 80% trajektorii) | która metoda jest najlepsza na danych podobnych do POL; wyniki także osobno z pandemią i bez |
| `S1_bez_pandemii` | `p_pandemic = 0` | ile kosztuje odporność, gdy dużych anomalii nie ma |
| `S2_krotka_historia` | `n = 520` (10 lat), `p_pandemic = 1` | co się dzieje, gdy anomalie zajmują większą część szeregu |

Ziarno: 2027, inne niż ziarno 2026, na którym w case study dobrano progi MAD i histerezy
oraz `span` sin-EWMA. W każdym scenariuszu wszystkie metody dostają te same trajektorie.

## Uruchomienie

Z katalogu głównego repozytorium:

```bash
.venv/bin/python case_study/method_comparison/run.py        # obliczenia (domyślnie 500 trajektorii)
.venv/bin/python case_study/method_comparison/analyze.py    # tabele, testy, mapy
```

Opcje `run.py`: `--n-sim`, `--seed`, `--scenarios`, `--workers`, `--model`, `--out-dir`.

## Model generatora

`--model` wybiera parametry generatora (`scr/automated_analysis/presets.py`); scenariusze nakładają swoje zmiany
(`n`, `p_pandemic`) na parametry wybranego modelu.

| `--model` | Kalibracja względem bazy | `n_harmonics` | Wyniki |
|---|---|---|---|
| `model_domyslny` (domyślnie) | odporny OLS (wartości domyślne generatora w kodzie) | 3 | `outputs/` |
| `model_domyslny_2` | sin-EWMA z histerezą | 2 | `outputs/model_domyslny_2/` |
| `model_domyslny_3` | Wavelet 6 + RSC z histerezą | 3 | `outputs/model_domyslny_3/` |

Szczegóły kalibracji: `../generator_calibration/raport.md`.

```bash
.venv/bin/python case_study/method_comparison/run.py --model model_domyslny_3
.venv/bin/python case_study/method_comparison/analyze.py --model model_domyslny_3
```

Progi MAD i histerezy oraz `span` sin-EWMA dobrano na generatorze `model_domyślny` i dla pozostałych nie były dobierane od nowa.
`iterations.py` działa tylko dla `model_domyślny`.

### Porównanie modeli (500 trajektorii, ziarno 2027)

Średnie RMSE bazy na 100 tys. osób; w nawiasie miejsce wśród 28 metod. Modele: M1 = `model_domyślny`, M2 = `_2`, M3 = `_3`.

| Scenariusz | Metoda | M1 | M2 | M3 |
|---|---|---|---|---|
| S0 | OLS \| Histereza | 13,80 (1) | 6,53 (1) | 15,58 (1) |
| S0 | Wavelet 6 + RSC \| Histereza | 16,35 (5) | 16,80 (16) | 17,91 (5) |
| S0 | sin-EWMA \| Histereza | 16,56 (6) | 12,52 (10) | 19,31 (12) |
| S1 | OLS \| Histereza | 13,58 (1) | 6,26 (1) | 15,37 (1) |
| S1 | OLS \| MAD jednostronny | 13,67 (2) | 6,43 (2) | 15,40 (2) |
| S2 | Wavelet 6 + RSC \| Histereza | 20,43 (1) | 22,48 (7) | 21,86 (1) |
| S2 | OLS \| Histereza | 22,47 (7) | 17,64 (1) | 23,90 (4) |
| S2 | sin-EWMA \| Histereza | 21,94 (4) | 21,16 (4) | 26,31 (7) |

Zgodność rankingów 28 metod (tau Kendalla według RMSE): M1–M3 0,90–0,96, M1–M2 0,70–0,78, M2–M3 0,69–0,81.
W S0 i S1 cztery najlepsze metody (OLS z histerezą, MAD jednostronnym, MRS i MAD) są te same w trzech modelach;
w S2 wygrywa Wavelet 6 + RSC \| Histereza w M1 i M3, a OLS \| Histereza w M2.

`model_domyślny_2` wyróżnia się zarówno bazą, jak i `n_harmonics = 2`. Test z `n_harmonics = 3` na jego parametrach
(S1, 150 trajektorii) dał dla OLS \| Histereza RMSE 14,7 zamiast 6,3, a `model_domyślny_3` (inna baza, ale 3 harmoniczne)
daje RMSE i ranking zbliżone do M1. Różnice w M2 pochodzą więc głównie z liczby harmonicznych, a nie z samej bazy referencyjnej.
W żadnym modelu metoda, na której oparto bazę, nie zyskuje przewagi: sin-EWMA \| Histereza jest 10. i 12. w S0 w M2 i M3,
a Wavelet 6 + RSC \| Histereza jest 16. w S0 w M2 i 5. w M3.

## Pliki wynikowe (`outputs/`)

| Plik | Zawartość |
|---|---|
| `<scenariusz>.csv.gz` | surowe wyniki: wiersz na parę symulacja × metoda, wszystkie metryki porównywarki i metryki okien |
| `summary.md` | rankingi, testy, wpływ filtra, tabele dekompozycja × filtr, stabilność rankingu |
| `ranking_<grupa>.csv` | pełne tabele rankingu (także mediany i średnie wartości bezwzględnych) |
| `heatmap_<scenariusz>.png` | mapy 4 × 7: RMSE bazy i błąd skumulowanej nadwyżki |
| `run_log.txt` | przebieg ostatniego uruchomienia |

## Metryki

Metryka główna rankingu to RMSE linii bazowej. Pozostałe:

- metryki porównywarki (`scr/automated_analysis/metrics.py`): bias, błąd skumulowanej nadwyżki
  w oknie $E_t > 5\% \cdot B_t$, `skill_score` względem OLS bez filtra i inne,
- metryki okien (zdefiniowane w `run.py`): względny RMSE w % (kryterium z case study),
  RMSE w okresie pandemii, w tygodniach spokojnych ($E_t < 1\% \cdot B_t$) i w pierwszym
  oraz ostatnim roku szeregu.

## Analiza statystyczna

**Kryterium wyboru najlepszej metody jest wielokryterialne.** W każdej symulacji metody są
szeregowane osobno według czterech metryk: RMSE bazy, |błąd skumulowanej nadwyżki| w oknie
anomalii, RMSE w spokojnych tygodniach i RMSE na brzegach szeregu. Wynikiem symulacji jest
średnia tych rang, a najlepsza metoda ma najmniejszy średni wynik. Sekcja „Ranking
wielokryterialny” w `summary.md` podaje też miejsca w poszczególnych metrykach, więc widać,
gdzie metoda zyskuje, a gdzie traci. Rankingi według samego RMSE zostają jako tabele szczegółowe.

Porównanie jest sparowane, więc w każdej symulacji metody są szeregowane według wybranej wielkości.
Raport podaje średnią rangę i odsetek wygranych. Test Friedmana sprawdza, czy metody się różnią.
Różnica krytyczna Nemenyiego (Demšar, 2006) wskazuje metody nierozróżnialne od najlepszej.
Dodatkowo każda metoda jest porównana z najlepszą testem Wilcoxona z poprawką Holma.
