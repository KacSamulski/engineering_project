# Pipeline iteracyjny – odporna estymacja bazy przez nieodporną dekompozycję i filtr outlierów

---

## 1. Idea

Metody dekompozycji z kroku 1 (OLS, sin-EWMA, Wavelet) same w sobie są **nieodporne** – fale nadmiarowych zgonów (np. COVID) podnoszą wyznaczoną bazę. Zamiast budować odporność w każdą z nich osobno, pipeline robi to „z zewnątrz”:

1. wyznacza wstępną bazę metodą nieodporną,
2. w resztach wykrywa outliery i je neutralizuje,
3. z oczyszczonych reszt odbudowuje szereg bez anomalii,
4. powtarza kroki 1–3, a na końcu liczy bazę jeszcze raz tą samą metodą.

Odporność wynika więc z **filtra** i **pętli**, a nie z samej dekompozycji. Dzięki temu każdy dekompozytor można łączyć z każdym filtrem.

Wyjątkiem jest czwarty dekompozytor, **Robust OLS** (regresja medianowa). Ma odporność wbudowaną w kryterium dopasowania, więc nie spełnia założenia o nieodpornym kroku 1. Jest w pipeline'ie jako punkt porównania: odporność „od środka” zamiast „z zewnątrz” (p. 3 i 6).

---

## 2. Schemat

Niech $y_t$ – oryginalny szereg (tygodniowy), $D(\cdot)$ – wybrany dekompozytor, $F(\cdot)$ – wybrany filtr, $y^{(0)} = y$.

Dla $i = 1, \dots, n_{\text{iter}}$:

* **KROK 1 – wstępna dekompozycja:** $B^{(i)}_t = D\big(y^{(i-1)}\big)_t$ (trend + sezonowość),
* **KROK 2 – filtr outlierów** na resztach **względnych**, liczonych względem **oryginalnych** danych:
  $$r_t = \frac{y_t - B^{(i)}_t}{B^{(i)}_t} , \qquad \tilde r = F(r)$$
* **KROK 3 – dodanie z powrotem trendu i sezonowości:** $y^{(i)}_t = B^{(i)}_t\,(1 + \tilde r_t)$,
* **warunek stopu:** jeśli zbiór tygodni oznaczonych jako outliery jest taki sam jak w poprzednim przebiegu – koniec pętli.

**KROK 4 – ostateczna estymacja:** $\hat B = D\big(y^{(i)}\big)$ – ta sama metoda co w kroku 1.

Szczegóły, które mają znaczenie:

* **Reszty względne** ($\frac{y-B}{B}$) mają podobny rozrzut w całym szeregu: wahania są w przybliżeniu proporcjonalne do poziomu, więc w wartościach bezwzględnych są większe zimą i przy wyższym trendzie. Jeden próg filtra pasuje dzięki temu do całego szeregu. Excess raportujemy natomiast bezwzględnie ($y - B$, w Analyzerze i w porównywarce).
* **Reszty zawsze względem oryginału.** Tydzień, który w jednej iteracji był outlierem, a w następnej już nie jest (bo baza się przesunęła), wraca do swojej prawdziwej wartości – nie zostaje „naprawiony” na zawsze.
* **Outlier → reszta 0**, czyli w kroku 3 tydzień dostaje wartość bazy $B_t$. Wyjątek: RFD (patrz niżej).
* Filtr **„Brak”** = sam krok 1, bez pętli – punkt odniesienia (wersja nieodporna).

---

## 3. KROK 1 / 4 – dekompozytory

| Nazwa | Funkcja | Opis |
|---|---|---|
| Regresja harmoniczno-splajnowa (OLS) | `baselines.baseline_ols_raw` | MNK: stała + naturalny splajn trendu (`df=6`) + 2 harmoniczne o okresie 52,18 tyg. |
| sin-EWMA (nieodporny) | `baselines.sin_ewma` | Na $\log y$: trend liniowy + 2 harmoniczne (MNK), potem EWMA reszt (`span=91`); $B = \exp(S + T)$. Opis: [sin_ewma_ltsc.md](../notes/sin_ewma_ltsc.md). |
| Wavelet 6 (nieodporny) + RSC | `iterative.decomp_wavelet6_rsc` | Trend: à trous z filtrem $B_3$-spline, 6 poziomów (~64 tyg.), jedna dekompozycja bez korekty MAD. Sezonowość: RSC – mediana dla każdej pozycji w 52-tygodniowym cyklu, liczona na $y - \text{LTSC}$. $B = \text{LTSC} + \text{RSC}$. Opis falek: [wavelet_ltsc.md](../notes/wavelet_ltsc.md). |
| Regresja medianowa (Robust OLS) – **odporna** | `baselines.baseline_median_l1` | Ten sam model co OLS (stała + splajn `df=6` + 2 harmoniczne o okresie 52,18 tyg.), ale parametry minimalizują sumę $\lvert e_t \rvert$ (norma $L_1$) zamiast $e_t^2$. Start z rozwiązania MNK, optymalizacja metodą Powella. Opis: [ols_medianowy.md](../notes/ols_medianowy.md). |

Nazwy w kodzie (`iterative.DECOMPOSITIONS`): `OLS`, `sin-EWMA`, `Wavelet 6 + RSC`, `Robust OLS`.

**Robust OLS w pętli.** Regresja $L_1$ i tak prawie nie reaguje na pojedyncze nadwyżki, więc filtr niewiele zmienia. Wynik „Robust OLS | filtr” poprawia RMSE względem „Robust OLS | Brak” tylko o 1–4% (wyjątkiem jest RFD, który wynik pogarsza). Jest to też najwolniejszy dekompozytor (iteracyjna optymalizacja zamiast jednego rozwiązania MNK).

---

## 4. KROK 2 – filtry outlierów

Oznaczenia: $\operatorname{med}(r)$ – mediana reszt, $\sigma_{\text{MAD}} = 1{,}4826 \cdot \operatorname{med}\big(|r - \operatorname{med}(r)|\big)$, $z_t = \dfrac{r_t - \operatorname{med}(r)}{\sigma_{\text{MAD}}}$.

| Filtr | Reguła wykrycia | Zastąpienie | Strony |
|---|---|---|---|
| **RFD** | $\lvert \Delta \tilde r_t \rvert > 3 \cdot \operatorname{std}(\Delta \tilde r)$, iteracyjnie (do 50 razy) | wartość z poprzedniego tygodnia | obie |
| **VPT1** | $r_t$ powyżej 95. percentyla $r$ | 0 | tylko nadwyżki |
| **MAD** | $\lvert z_t \rvert > 2{,}25$ | 0 | obie |
| **MAD jednostronny** | $z_t > 1{,}5$ | 0 | tylko nadwyżki |
| **Histereza** | każdy ciągły odcinek z $z_t > 0{,}25$, w którym choć jeden tydzień ma $z_t > 2{,}25$ | 0 | tylko nadwyżki |
| **MRS** | $P(\text{epidemia}_t) > 0{,}5$ w 2-stanowym modelu przełączania reżimów Markowa (EM) i $r_t > \operatorname{med}(r)$ | 0 | tylko nadwyżki |

Uwagi:

* **RFD** został w oryginalnej postaci (jak w OLS + RFD). Reaguje na skoki w różnicach, więc na wielotygodniowej fali oznacza głównie jej początek, a zastępowanie wartością z poprzedniego tygodnia przenosi podwyższony poziom dalej. W praktyce **pogarsza** wynik względem samego kroku 1 (tabela w p. 6).
* **MAD** i **MAD jednostronny** oceniają każdy tydzień osobno, na podstawie odpornego z-score. Szczegóły: [mad.md](../notes/mad.md).
* **Histereza** łapie całą falę – narastające i opadające zbocze – a nie tylko szczyt, jak MAD z jednym progiem. Odpowiada to uwadze, że skoki w naszych danych prawie nigdy nie są odosobnione. Szczegóły: [histereza.md](../notes/histereza.md).
* **MRS** nie ma progu na wielkość reszty: model sam szacuje z danych, jak wygląda i jak długo trwa epidemia, i podaje prawdopodobieństwo epidemii dla każdego tygodnia. Szczegóły: [mrs.md](../notes/mrs.md).
* Progi są obecnie **wpisane na sztywno** – w aplikacji nie da się ich zmienić. Progi MAD (2,25 dwustronny, 1,5 jednostronny) i histerezy (2,25; 0,25) dobrano na trajektoriach z generatora w `case_study/MAD_dobor_progu.ipynb` i `case_study/Histereza_dobor_progow.ipynb`; RFD (3) i VPT1 (95. percentyl) mają wartości klasyczne.

---

## 5. Implementacja i użycie

Kod: [`scr/estim_methods/iterative.py`](../scr/estim_methods/iterative.py) (pętla, dekompozytory) i [`scr/estim_methods/outlier_filters.py`](../scr/estim_methods/outlier_filters.py) (filtry).

**Klasa `IterativePipeline(decomposition, outlier_filter=None, n_iter=3, name=None)`**

| Element | Opis |
|---|---|
| `run(y)` | zwraca `(B, mask)`: ostateczną bazę z kroku 4 i maskę tygodni, które w ostatnim przebiegu pętli filtr uznał za outliery |
| `get_B_pred(y)`, `__call__(y)` | sama baza – interfejs wspólny z resztą metod (Analyzer, MonteCarloTester) |
| `last_run_info` | diagnostyka ostatniego wywołania: `{"iterations": liczba przebiegów, "converged": czy zbiór outlierów przestał się zmieniać przed limitem}` |
| `tags` | `['robust', ...]`, gdy jest filtr; bez filtra metoda jest oznaczana w aplikacji jako nieodporna (Robust OLS \| Brak też – tag wynika tylko z obecności filtra) |

```python
from scr.estim_methods.iterative import DECOMPOSITIONS, IterativePipeline
from scr.estim_methods.outlier_filters import OUTLIER_FILTERS

p = IterativePipeline(DECOMPOSITIONS['OLS'], OUTLIER_FILTERS['Histereza'], n_iter=3, name='OLS | Histereza')
B, mask = p.run(y)          # y – tygodniowy szereg (np. get_series(...).to_numpy())
excess = y - B               # nadwyżka bezwzględna (jak w Analyzerze)
```

**Gdzie jest używany**

* **Aplikacja** (`scr/app/pipeline_creator.py`): kreator w pasku bocznym – dekompozytor, filtr („Brak” = bez pętli), liczba iteracji 1–10, nazwa. Lista pipeline'ów jest w `session_state`, więc jest wspólna dla obu stron. `Analyzer` wywołuje `run()` i rysuje maskę outlierów nad wykresem nadwyżki.
* **Notebooki**: import `scr.estim_methods.custom` rejestruje wszystkie 24 kombinacje dekompozytor × filtr w `CUSTOM_ESTIMATION_METHODS` pod nazwami `Iteracyjny - <dekompozytor> + <filtr>`, z `n_iter = 3`.
* **Monte Carlo** (`scr/automated_analysis/monte_carlo_tester.py`): pipeline jest zwykłą metodą z `get_B_pred`. Pełne porównanie wszystkich kombinacji jest w [`case_study/method_comparison`](../case_study/method_comparison/README.md) – wyniki w p. 6.

---

## 6. Wyniki na danych syntetycznych

Źródło: [`case_study/method_comparison/outputs`](../case_study/method_comparison/outputs/summary.md) – 500 trajektorii z generatora na scenariusz, ziarno 2027 (inne niż ziarno 2026, na którym dobrano progi), wszystkie metody na tych samych trajektoriach, `n_iter = 3`. Scenariusze:

* **S0** – ustawienia domyślne generatora, pandemia w ok. 80% trajektorii,
* **S1** – bez pandemii,
* **S2** – krótka historia (10 lat) i pandemia w każdej trajektorii, więc anomalie zajmują dużą część szeregu.

Wartości na 100 tys. osób (roczny współczynnik zgonów).

### 6.1. Średni RMSE linii bazowej – S0

| dekompozytor \ filtr | Brak | RFD | VPT1 | MAD | MAD jedn. | Histereza | MRS |
|---|---|---|---|---|---|---|---|
| OLS | 40,60 | 51,28 | 19,85 | 15,93 | 14,14 | **13,80** | 14,32 |
| sin-EWMA | 42,82 | 78,26 | 21,69 | 18,66 | 16,60 | 16,56 | 16,67 |
| Wavelet 6 + RSC | 38,92 | 57,84 | 19,66 | 20,95 | 16,96 | 16,35 | 16,80 |
| Robust OLS | 17,88 | 26,90 | 17,60 | 17,65 | 17,54 | 17,51 | 17,53 |

### 6.2. Błąd skumulowanej nadwyżki w oknie anomalii [%] – S0

Ujemny = nadwyżka niedoszacowana (baza za wysoko).

| dekompozytor \ filtr | Brak | RFD | VPT1 | MAD | MAD jedn. | Histereza | MRS |
|---|---|---|---|---|---|---|---|
| OLS | −21,70 | −26,24 | −8,15 | −4,67 | −1,83 | −0,79 | −2,66 |
| sin-EWMA | −26,68 | −33,15 | −9,14 | −4,84 | −1,56 | **−0,07** | −2,42 |
| Wavelet 6 + RSC | −23,73 | −31,66 | −9,55 | −9,71 | −5,79 | −4,72 | −5,92 |
| Robust OLS | −6,87 | −11,91 | −6,58 | −6,63 | −6,51 | −6,48 | −6,51 |

### 6.3. Najlepsze metody w scenariuszach

Kryterium główne: ranking wielokryterialny – w każdej symulacji średnia z rang w czterech metrykach (RMSE bazy, |błąd skumulowanej nadwyżki|, RMSE w spokojnych tygodniach, RMSE na brzegach szeregu). „≈ najlepsza” – różnica średnich rang mniejsza niż różnica krytyczna Nemenyiego (α = 0,05).

| scenariusz | najlepsza | ≈ najlepsza | RMSE: OLS \| Brak | RMSE: Robust OLS \| Brak | RMSE najlepszej |
|---|---|---|---|---|---|
| S0 | OLS \| Histereza | OLS \| MAD jedn., OLS \| MRS | 40,60 | 17,88 | 13,80 |
| S1 | OLS \| MRS | OLS \| MAD jedn., OLS \| Histereza | 25,04 | 16,27 | 13,70 |
| S2 | Wavelet 6 + RSC \| Histereza | OLS \| Histereza, OLS \| MAD jedn., Wavelet 6 + RSC \| MRS | 86,42 | 31,37 | 20,43 |

### 6.4. Wnioski

* **Pipeline działa:** każdy z filtrów MAD jedn., Histereza i MRS zmniejsza RMSE nieodpornej dekompozycji 2,3–3 razy (S0) i usuwa prawie całe niedoszacowanie nadwyżki (z ok. −22–27% do −0,1 – −6%).
* **Filtry jednostronne i falowe są lepsze od dwustronnego MAD.** Usuwanie niedoborów (MAD dwustronny) podnosi bazę. Histereza, która wycina całą falę, a nie tylko jej szczyt, wygrywa w S0 i S2.
* **RFD pogarsza wynik** względem samego kroku 1 we wszystkich dekompozycjach i scenariuszach (np. OLS: 40,60 → 51,28 w S0), co potwierdza uwagę z p. 4.
* **OLS jest najlepszym dekompozytorem** przy długiej historii (S0, S1). sin-EWMA ma najmniejszy błąd skumulowanej nadwyżki, ale traci na brzegach szeregu. Wavelet 6 + RSC wygrywa, gdy anomalie zajmują dużą część krótkiego szeregu (S2).
* **Robust OLS** sam w sobie jest dużo lepszy od nieodpornych dekompozycji bez filtra, ale przegrywa z każdą z nich połączoną z dobrym filtrem (np. 17,51 vs 13,80 w S0). Ma systematycznie zawyżoną bazę: błąd skumulowanej nadwyżki ok. −6,5% niezależnie od filtra. Pętla prawie nic mu nie daje – odporność „z zewnątrz” (filtr) okazuje się skuteczniejsza niż odporność „od środka” (norma $L_1$).
* **Uwaga metodologiczna:** progi MAD i histerezy dobrano na dekompozycji OLS, co może częściowo sprzyjać OLS w rankingu.

### 6.5. Liczba iteracji

Źródło: [`iterations_summary.md`](../case_study/method_comparison/outputs/iterations_summary.md) (`n_iter` = 1, 3, 6, 10, te same trajektorie).

* **1 → 3 iteracje** to duża poprawa: RMSE spada o 4–9 na 100 tys. dla MAD, MAD jedn., Histerezy i MRS (np. OLS | Histereza 18,62 → 13,80 w S0).
* **3 → 6 lub 10** to już niewielka zmiana: zwykle mniej niż 1,2 na 100 tys. Wyjątkiem jest Wavelet 6 + RSC | MAD (−3,3 przy 6 i −3,9 przy 10 iteracjach).
* Przy limicie 3 pętla z nieodpornym dekompozytorem prawie nigdy nie jest zbieżna: dla filtrów MAD, MAD jedn., Histereza i MRS zbiór outlierów zmienia się jeszcze w 97–100% trajektorii. Przy limicie 10 zbieżnych jest 88–100% trajektorii. Domyślne `n_iter = 3` jest więc kompromisem między czasem a dokładnością, a nie punktem zbieżności.
* **RFD** pogarsza się z liczbą iteracji (sin-EWMA | RFD: 63,88 → 78,26 przy 1 → 3).
* **Robust OLS** z filtrem innym niż RFD praktycznie nie zależy od liczby iteracji (zmiany < 0,15 na 100 tys.), a pętla kończy się zwykle po 2–3 przebiegach (zbieżność w 76–92% trajektorii już przy limicie 3).
