# RFD – rekurencyjny filtr na różnicach (*Recursive Filter on Differences*)

Implementacja: `scr/estim_methods/outlier_filters.py` (`filter_rfd`) oraz `scr/estim_methods/baselines.py` (`_clean_residuals_rfd_iterative`).  
W aplikacji: filtr **RFD** w kreatorze pipeline'ów (krok 2 pipeline'u iteracyjnego, [pipeline_iteracyjny.md](pipeline_iteracyjny.md)).  
Przykład użycia na danych syntetycznych: `notebooks/RFD_filtr.ipynb`.

---

## 1. Cel i idea metody

**RFD** (*Recursive Filter on Differences*) jest iteracyjnym **filtrem outlierów** analizującym dynamikę zmian szeregu między kolejnymi punktami w czasie. W przeciwieństwie do filtrów progowych działających na poziomie reszt (takich jak VPT1, MAD czy histereza), RFD nie sprawdza, jak daleko obserwacja $r_t$ leży od zera, lecz bada wielkość **pierwszych przyrostów**:

$$
\Delta r_t = r_t - r_{t-1}.
$$

Metoda została pierwotnie opracowana do analizy cen na rynkach energii elektrycznej (Janczura i in., 2013), gdzie skoki mają zazwyczaj postać krótkich, odosobnionych impulsów – cena gwałtownie rośnie, a w kolejnym kroku natychmiast wraca do poziomu równowagi. W takich warunkach pierwszy przyrost $|\Delta r_t|$ jest bardzo duży w chwili wybuchu anomalii, co pozwala ją wykryć nawet bez znajomości rozkładu poziomu reszt.

---

## 2. Specyfikacja matematyczna i algorytm

Niech $r^{(0)} = (r_1, \dots, r_N)$ oznacza wektor reszt wejściowych po wstępnym usunięciu trendu i sezonowości. W kolejnych iteracjach $m = 0, 1, \dots, M_{\max} - 1$ algorytm wykonuje następujące kroki:

1. **Obliczenie pierwszych różnic:**
   $$
   \Delta r_t^{(m)} = r_t^{(m)} - r_{t-1}^{(m)}, \qquad t = 2, \dots, N.
   $$
2. **Wyznaczenie progu detekcji:** na podstawie empirycznego odchylenia standardowego wektora różnic $\sigma_{\Delta}^{(m)} = \mathrm{std}\big(\Delta r^{(m)}\big)$ definiuje się próg:
   $$
   T_{\mathrm{RFD}}^{(m)} = k \cdot \sigma_{\Delta}^{(m)},
   $$
   gdzie domyślnie $k = 3{,}0$ (reguła trzech sigm).
3. **Identyfikacja punktów skokowych:** zbiór indeksów wykrytych anomalii tworzą punkty, w których moduł przyrostu przekracza próg:
   $$
   \mathcal{I}^{(m)} = \lbrace t \in \lbrace 2, \dots, N \rbrace : |\Delta r_t^{(m)}| > T_{\mathrm{RFD}}^{(m)} \rbrace.
   $$
4. **Zastąpienie i warunek stopu:** jeśli $\mathcal{I}^{(m)} = \emptyset$, procedura kończy działanie. W przeciwnym razie dla kolejnych indeksów $t \in \mathcal{I}^{(m)}$ wartość reszty zastępuje się wartością z tygodnia poprzedzającego:
   $$
   r_t^{(m+1)} \leftarrow r_{t-1}^{(m+1)} \quad \text{dla } t \in \mathcal{I}^{(m)},
   $$
   a następnie przechodzi się do kolejnej iteracji (maksymalnie `max_iter = 50` razy).

---

## 3. Miejsce w pipeline'ie iteracyjnym

W `IterativePipeline` (`scr/estim_methods/iterative.py`) `filter_rfd` stanowi jedną z opcji w Kroku 2:

* w odróżnieniu od pozostałych filtrów w projekcie (`VPT1`, `MAD`, `MAD jednostronny`, `Histereza`, `MRS`), które zerują reszty w wykrytych tygodniach, RFD pozostaje w swojej oryginalnej postaci z literatury i **zastępuje resztę wartością z poprzedniego tygodnia** ($r_t \leftarrow r_{t-1}$);
* w Kroku 3 szereg jest odbudowywany jako $y_t^{\mathrm{clean}} = B_t(1 + \tilde{r}_t)$; jeżeli poprzedni tydzień $t-1$ miał podwyższoną resztę, zastąpienie $r_t \leftarrow r_{t-1}$ przenosi ten podwyższony poziom również na tydzień $t$.

---

## 4. Parametry i ich dobór

| Parametr | Wartość domyślna | Znaczenie |
|---|---|---|
| `threshold` ($k$) | `3.0` | Mnożnik odchylenia standardowego pierwszych różnic $\sigma_{\Delta}$ wyznaczający próg skoku $k \cdot \sigma_{\Delta}$ |
| `max_iter` | `50` | Maksymalna liczba przejść rekurencyjnych po wektorze reszt (pętla przerywana jest wcześniej, gdy w danym przejściu nie zostanie wykryty żaden skok) |

---

## 5. Właściwości i ograniczenia w danych o umieralności

Na danych z izolowanymi, jednopunktowymi pikami filtr RFD skutecznie wygładza pojedyncze skoki. W analizie tygodniowej śmiertelności ujawniają się jednak trzy fundamentalne ograniczenia tej metody:

1. **Efekt maskowania na wielotygodniowych falach:** fale epidemiczne (np. grypa, COVID-19) są silnie dodatnio autokorelowane i trwają od kilku do kilkunastu tygodni. W pobliżu szczytu fali przyrosty między kolejnymi tygodniami są niewielkie ($\Delta r_t \approx 0$), więc filtr nie rozpoznaje ich jako anomalii i pozostawia cały trzon fali nienaruszony.
2. **Brak kaskadowego wycięcia i powstawanie „schodków”:** zastąpienie wartości na zboczu rosnącym przez $r_{t-1}$ często redukuje kolejne różnice poniżej progu $3\sigma_{\Delta}$, zatrzymując proces czyszczenia. Co więcej, ponieważ warunek $|\Delta r_t| > T_{\mathrm{RFD}}$ jest **dwustronny**, gwałtowny spadek po szczycie fali ($\Delta r_t < -T_{\mathrm{RFD}}$) również bywa klasyfikowany jako skok i nadpisywany poprzednią, wysoką wartością $r_{t-1}$ – zamiast zredukować falę do zera, filtr lokalnie utrwala zawyżony poziom.
3. **Wpływ na ponowną estymację bazy:** nieusunięte fale nadumieralności podciągają krzywą trendu (zwłaszcza lokalne funkcje sklejane w końcówce próby), przez co w kolejnych przebiegach RFD wypacza linię bazową silniej niż filtry progowe i reżimowe (VPT1, histereza, MRS).

---

## 6. Literatura

* Janczura, J., Trück, S., Weron, R., Wolff, R. C. (2013). Identifying spikes and seasonal components in electricity spot price data: A guide to robust modeling. *Energy Economics*, 38, 96–110.
* Weron, R. (2006). *Modeling and Forecasting Electricity Loads and Prices: A Statistical Approach*. Wiley.
