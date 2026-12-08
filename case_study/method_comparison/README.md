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

Opcje `run.py`: `--n-sim`, `--seed`, `--scenarios`, `--workers`.

Wrażliwość na liczbę iteracji pipeline'u (24 metody z filtrem, `n_iter` = 1, 3, 6, 10,
te same trajektorie co `run.py`; zapisuje też liczbę wykonanych przebiegów i zbieżność pętli):

```bash
.venv/bin/python case_study/method_comparison/iterations.py                 # obliczenia + analiza
.venv/bin/python case_study/method_comparison/iterations.py --analyze-only  # sama analiza
```

Wyniki: `outputs/iterations_<scenariusz>.csv.gz`, `outputs/iterations_summary.md`,
`outputs/iterations_<scenariusz>.png`.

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
