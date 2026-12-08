# Jak działa symulacja Monte Carlo

Dokument opisuje schemat działania porównywarki metod: od wygenerowania znanej linii bazowej, przez wstrzyknięcie nadwyżek (pików i fal) oraz szumu, aż po ocenę, jak dokładnie poszczególne pipeline’y odtwarzają bazę i *excess*.

Implementacja znajduje się w plikach `scr/automated_analysis/baseline_gen.py`, `excess_gen.py` oraz `monte_carlo_tester.py`, a konfiguracja interfejsu i przekazywanie parametrów — w `scr/app/views/pipelines.py`.

## Oznaczenia

Niech $n$ oznacza długość szeregu, a $t = 0, 1, \dots, n-1$ indeks kolejnej obserwacji (indeksowanie od zera, tak jak w kodzie). Przyjmujemy następujące symbole:

* $B_t$ — prawdziwa linia bazowa,
* $E_t$ — prawdziwy *excess* (nadwyżka),
* $\varepsilon_t$ — szum losowy,
* $Y_t$ — szereg obserwowany, przekazywany jako wejście do pipeline’ów,
* $\hat{B}_t$, $\hat{E}_t$ — estymaty linii bazowej oraz *excessu* wyznaczone przez dany pipeline.

---

## 1. Generator linii bazowej

### Siatka czasu i losowanie trendu

Generator buduje równomierną siatkę na odcinku $[0, 1]$:

$$x_i = \frac{i}{n - 1}, \qquad i = 0, 1, \dots, n-1$$

(odpowiednik `np.linspace(0, 1, n)`). W każdej symulacji losuje z jednakowym prawdopodobieństwem jedną z dostępnych funkcji trendu, a następnie dobiera jej współczynniki z zadanych rozkładów jednostajnych.

| Funkcja | Wzór surowego trendu | Domyślne przedziały współczynników |
|---|---|---|
| Liniowa (`linear`) | $f(x) = a x$ | $a \sim \mathcal{U}(-1, 1)$ |
| Kwadratowa (`quadratic`) | $f(x) = a x^2 + b x$ | $a, b \sim \mathcal{U}(-1, 1)$ |
| Sinusoidalna (`sine`) | $f(x) = \sin(2\pi a x + b)$ | $a \sim \mathcal{U}(0{,}25,\, 0{,}5)$, $b \sim \mathcal{U}(0, 2\pi)$ |

W aplikacji można zaznaczyć dowolny podzbiór tych funkcji i zmienić granice losowania każdego współczynnika. Wszystkie włączone typy trendu mają równą szansę wylosowania — ustawiane przedziały dotyczą wyłącznie wartości parametrów, nie wag losowania.

Surowy wektor wartości $f_i$ jest następnie przeskalowywany do docelowego przedziału $[\text{min\_y},\, \text{max\_y}]$:

$$T_i = \text{min\_y} + \frac{f_i - \min(f)}{\max(f) - \min(f)} \cdot (\text{max\_y} - \text{min\_y})$$

Jeżeli rozpiętość $\max(f) - \min(f) < 10^{-12}$, generator zwraca stały wektor o wartości $\frac{\text{min\_y} + \text{max\_y}}{2}$. Skalowanie ma na celu zapewnienie sensowności wyników (tj. współczynnik umieralności $<1.0$)

### Sezonowość

Jeśli w konfiguracji włączono opcję sezonowości (`use_seasonality`), generator buduje dodatkowo okresowy składnik $S_t$, który na końcu zostanie dodany do przeskalowanego trendu $T_t$.

Składnik sezonowy powstaje jako suma $H$ **harmonicznych**, czyli fal sinusoidalnych o częstotliwościach będących kolejnymi wielokrotnościami podstawowego okresu $P$ (wyrażonego w liczbie obserwacji, np. $P \approx 52{,}18$ dla cyklu rocznego w danych tygodniowych). Pierwsza harmoniczna ($h = 1$) odpowiada za główny cykl (jeden pełny okres co $P$ kroków), a kolejne ($h = 2, \dots, H$) nakładają na niego szybsze, drobniejsze wahania — dzięki temu profil sezonowy może być asymetryczny i bogatszy niż pojedyncza sinusoida.

Dla każdej harmonicznej $h = 1, \dots, H$ losowane są niezależnie waga $u_h \sim \mathcal{U}(0{,}2,\, 1{,}0)$ oraz przesunięcie fazowe $\varphi_h \sim \mathcal{U}(0, 2\pi)$. Wpływ wyższych harmonicznych jest tłumiony czynnikiem $1/h$, więc kształt nadal dominuje cykl podstawowy:

$$S'_t = \sum_{h=1}^{H} \frac{u_h}{h} \sin\left(\frac{2\pi h t}{P} + \varphi_h\right)$$

Otrzymany przebieg $S'_t$ jest następnie normalizowany tak, aby jego maksymalna wartość bezwzględna wynosiła dokładnie $A$:

$$S_t = A \cdot \frac{S'_t}{\max_j |S'_j|}$$

Gdy $\max_j |S'_j| < 10^{-12}$ (np. dla $H = 0$), składnik sezonowy jest zerowy. Na końcu sezonowość jest dodawana do trendu, a wynik obcinany od dołu do $10^{-6}$:

$$B_t = \max\left(T_t + S_t,\; 10^{-6}\right)$$

Obcinanie działa wyłącznie przy włączonej sezonowości (chroni przed wartościami niedodatnimi, gdy amplituda sezonowości przekracza lokalny poziom trendu). Przy wyłączonej sezonowości linia bazowa to po prostu przeskalowany trend $B_t = T_t$, bez obcinania.

| Parametr | Znaczenie |
|---|---|
| `n` | Długość każdej trajektorii (w aplikacji: „Długość szeregu (n)”). |
| `min_y`, `max_y` | Dolna i górna granica, do których skalowany jest sam trend przed dodaniem sezonowości. |
| `trend_functions` | Zbiór dopuszczalnych funkcji trendu wraz z przedziałami losowania ich współczynników. |
| `use_seasonality` | Flaga decydująca, czy dodać składnik sezonowy. |
| `period` ($P$) | Okres sezonowości w liczbie obserwacji. Wartość domyślna $365{,}2425 / 7 \approx 52{,}18$ odpowiada rokowi w danych tygodniowych. |
| `n_harmonics` ($H$) | Liczba składowych sinusoidalnych. Wartość `0` wyłącza sezonowość. |
| `seasonality_amp` ($A$) | Maksymalna wartość bezwzględna znormalizowanej sezonowości. |

---

## 2. Generator *excessu*

Generator przyjmuje gotową bazę $B_t$ i tworzy nadwyżkę jako sumę pojedynczych pików, asymetrycznych fal (epidemie sezonowe, np. grypa) oraz opcjonalnego epizodu pandemicznego, którą można następnie ograniczyć wspólnym limitem:

$$E_{\text{raw}, t} = E_{\text{spike}, t} + E_{\text{wave}, t} + E_{\text{pand}, t}$$

### Piki

Dla każdego punktu $t$ losowana jest zmienna Bernoulliego $Z_t \sim \text{Bernoulli}(p_{\text{spike}})$ oraz — niezależnie — względna amplituda $\Gamma_t \sim \mathcal{U}(\text{min\_gamma\_spike},\, \text{max\_gamma\_spike})$. Wartość piku wynosi:

$$E_{\text{spike}, t} = Z_t \cdot \Gamma_t \cdot B_t$$

Oznacza to, że w każdym kroku pik pojawia się z prawdopodobieństwem $p_{\text{spike}}$, a jego wysokość jest proporcjonalna do lokalnej wartości linii bazowej. Dla punktów z $Z_t = 0$ wylosowana wartość $\Gamma_t$ jest zerowana.

### Fale

W każdej trajektorii losowane są parametry kształtu i skali czasu (o ile w API nie podano ich na sztywno):

$$k \sim \mathcal{U}(\text{min\_k},\, \text{max\_k}), \qquad \theta \sim \mathcal{U}(\text{min\_theta},\, \text{max\_theta})$$

Liczba fal pochodzi z rozkładu dwumianowego $M \sim \text{Binomial}(n, p_{\text{wave}})$, a ich momenty startu $t_0$ są losowane bez powtórzeń ze zbioru $\{0, 1, \dots, n-1\}$. Dla każdej fali osobno losowany jest mnożnik amplitudy $\gamma \sim \mathcal{U}(\text{min\_gamma\_wave},\, \text{max\_gamma\_wave})$, co wyznacza jej szczyt $A_0 = \gamma B_{t_0}$.

Pojedyncza fala przyjmuje wartość $0$ dla $t \le t_0$. Dla $t > t_0$, podstawiając $x = t - t_0$, jej przebieg zadaje wzór (zapisany w kodzie w dziedzinie logarytmicznej dla stabilności numerycznej):

$$W_t = A_0 \cdot \exp\left((k - 1)\ln\left(\frac{x}{(k - 1)\theta}\right) + (k - 1) - \frac{x}{\theta}\right)$$

Konstrukcja wymaga $k > 1$ oraz $\theta > 0$. Krzywa osiąga maksimum równe dokładnie $A_0$ po czasie $x = (k - 1)\theta$ od startu; parametr $k$ steruje kształtem (asymetrią), a $\theta$ rozciągnięciem w czasie. Fale sumują się punkt po punkcie:

$$E_{\text{wave}, t} = \sum_{j=1}^{M} W_{j, t}$$

Dla $M = 0$ składnik falowy jest równy zeru.

### Pandemia

Pandemia odróżnia się od epidemii sezonowej nie szerokością pojedynczej fali (w danych POL fale COVID miały szerokość w połowie wysokości 7–9 tygodni, tak jak fale grypy), lecz wysokością szczytów i tym, że przychodzi seriami. Dlatego jest osobnym składnikiem:

1. Z prawdopodobieństwem `p_pandemic` (raz na trajektorię) pandemia występuje. Przy `p_pandemic = 0` nie jest losowana żadna liczba, więc trajektorie dla danego seeda są takie same jak bez tego składnika.
2. Liczba fal $L \sim \mathcal{U}\{\text{min\_pandemic\_waves}, \dots, \text{max\_pandemic\_waves}\}$, a odstępy między startami kolejnych fal $\Delta_j \sim \mathcal{U}(\text{min\_pandemic\_gap},\, \text{max\_pandemic\_gap})$ tygodni.
3. Start serii jest losowany tak, aby cała seria zmieściła się w szeregu (jeśli to możliwe).
4. Każda fala ma kształt jak w sekcji *Fale*, z amplitudą $\gamma \sim \mathcal{U}(\text{min\_gamma\_pandemic},\, \text{max\_gamma\_pandemic})$. Parametry $k$ i $\theta$ są losowane **osobno dla każdej fali** z tych samych zakresów co fale sezonowe.

Okres pandemii to tygodnie, w których $E_{\text{pand}, t}$ przekracza 1% swojego maksimum. Wartości domyślne (2–4 fale, $\gamma$ 0,6–0,9, odstępy 20–36 tygodni) odpowiadają falom COVID w Polsce: trzy fale o szczytach 64–89% bazy, ze szczytami odległymi o 22 i 36 tygodni.

| Parametr | Znaczenie |
|---|---|
| `p_pandemic` | Prawdopodobieństwo wystąpienia pandemii w trajektorii (domyślnie 0,8). |
| `min_pandemic_waves`, `max_pandemic_waves` | Zakres liczby fal w serii pandemicznej. |
| `min_gamma_pandemic`, `max_gamma_pandemic` | Zakres względnej amplitudy fali pandemicznej. |
| `min_pandemic_gap`, `max_pandemic_gap` | Zakres odstępu (w tygodniach) między startami kolejnych fal. |

### Ograniczenie maksymalnego *excessu*

Jeżeli maksymalna wartość surowego *excessu* jest mniejsza niż $10^{-12}$, generator zwraca wektor zer. Gdy parametr `max_ratio` nie jest ustawiony (`None`), nadwyżka nie jest skalowana: $E_t = E_{\text{raw}, t}$.

Dla dodatniego `max_ratio` wyznaczany jest wspólny sufit proporcjonalny do maksimum bazy:

$$C = \text{max\_ratio} \cdot \max_t B_t$$

Jeśli $\max_t E_{\text{raw}, t} > C$, cały wektor *excessu* jest proporcjonalnie zmniejszany:

$$E_t = E_{\text{raw}, t} \cdot \frac{C}{\max_j E_{\text{raw}, j}}$$

W przeciwnym razie nadwyżka pozostaje bez zmian. Limit dotyczy łącznej sumy pików i fal, nie każdego zdarzenia osobno. W aplikacji wartość `max_ratio = 0` jest mapowana na `None` (brak limitu).

| Parametr | Znaczenie |
|---|---|
| `p_spike` | Prawdopodobieństwo wystąpienia piku w pojedynczym punkcie ($[0, 1]$). |
| `min_gamma_spike`, `max_gamma_spike` | Zakres losowania względnej amplitudy piku względem lokalnej bazy. |
| `p_wave` | Parametr rozkładu dwumianowego liczby fal (wartość oczekiwana to $n \cdot p_{\text{wave}}$). |
| `min_gamma_wave`, `max_gamma_wave` | Zakres losowania względnej amplitudy fali względem bazy w punkcie jej startu $t_0$. |
| `min_k`, `max_k` | Zakres losowania parametru kształtu $k$ (wymagane $k > 1$). |
| `min_theta`, `max_theta` | Zakres losowania parametru skali czasu $\theta$ (wymagane $\theta > 0$). |
| `k`, `theta` | Opcjonalne stałe wartości w API; ich podanie pomija losowanie z przedziałów (aplikacja webowa zawsze losuje je z zakresów). |
| `max_ratio` | Opcjonalny górny limit całego *excessu* jako wielokrotność $\max_t B_t$. |
| `B_true` | Prawdziwa linia bazowa, względem której skalowane są piki i fale. |

---

## 3. Szum i generowanie obserwacji

Szum $\varepsilon_t$ ma rozkład normalny o zerowej średniej i docelowym odchyleniu standardowym $\sigma$. Sposób jego generowania zależy od parametru autokorelacji $\phi$ (gdzie $-1 < \phi < 1$):

* **Brak autokorelacji ($\phi = 0$):** generator tworzy zwykły biały szum — każda kolejna wartość jest losowana niezależnie z rozkładu $\varepsilon_t \sim \mathcal{N}(0, \sigma^2)$.
* **Szum skorelowany ($\phi \ne 0$):** generator tworzy stacjonarny proces $\text{AR}(1)$, w którym bieżąca wartość zależy częściowo od poprzedniej:

$$\varepsilon_0 \sim \mathcal{N}(0, \sigma^2)$$

$$\varepsilon_t = \phi \varepsilon_{t-1} + \eta_t, \qquad \eta_t \sim \mathcal{N}\big(0,\; \sigma^2(1 - \phi^2)\big) \quad \text{dla } t \ge 1$$

W każdym kroku do części „odziedziczonej” z poprzedniego punktu ($\phi \varepsilon_{t-1}$) dokładany jest nowy, niezależny składnik losowy $\eta_t$ (tzw. innowacja). Ponieważ część wariancji przenosi się już z $\varepsilon_{t-1}$, wariancja samej innowacji $\eta_t$ jest zmniejszana czynnikiem $(1 - \phi^2)$ — dokładnie tyle potrzeba, aby łączne odchylenie standardowe całego procesu $\varepsilon_t$ wciąż wynosiło $\sigma$, a nie rosło wraz ze wzrostem $|\phi|$. Dodatnie $\phi$ sprawia, że sąsiednie odchylenia częściej mają ten sam znak (tworzą „serie” powyżej lub poniżej zera), a ujemne powoduje naprzemienne przeskoki znaku z kroku na krok.

Gotowy szereg obserwowany powstaje przez multiplikatywne nałożenie szumu na sumę bazy i *excessu*:

$$Y_t = (B_t + E_t) \exp(\varepsilon_t)$$

Szum działa więc addytywnie w skali logarytmicznej, co przy dodatnim $B_t + E_t$ gwarantuje dodatniość wszystkich obserwacji $Y_t$.

| Parametr | Znaczenie |
|---|---|
| `sigma` ($\sigma$) | Docelowe odchylenie standardowe szumu $\varepsilon_t$. Wartość `0` całkowicie wyłącza szum. |
| `phi` ($\phi$) | Współczynnik autokorelacji procesu $\text{AR}(1)$ z przedziału $-1 < \phi < 1$. Wartość `0` daje niezależny biały szum. |
---

## 4. Przebieg eksperymentu Monte Carlo

1. `MonteCarloTester` inicjalizuje główny generator liczb losowych (`rng`) ziarnem `seed`, z którego losuje też ziarno dla `BaselineGenerator`.
2. W każdej z `n_simulations` iteracji generowana jest nowa linia bazowa $B_t$.
3. Na podstawie $B_t$ powstają *excess* $E_t$ oraz szum $\varepsilon_t$, a następnie obserwacje $Y_t$.
4. Każdy wybrany pipeline otrzymuje w danej iteracji **dokładnie ten sam** szereg $Y_t$ i wyznacza estymatę bazy $\hat{B}_t$.
5. Estymowany *excess* obliczany jest jako reszta: $\hat{E}_t = Y_t - \hat{B}_t$.
6. Wybrane metryki oceniają jakość odtworzenia bazy ($\hat{B}_t$ vs $B_t$) oraz *excessu*. Wyniki zapisywane są osobno dla każdej pary `(simulation_id, pipeline)`.

Szczegóły metryk, które wymagają kontekstu symulacji (tester przekazuje go jako argumenty nazwane, jeśli metryka je przyjmuje):

* **Metryki *excessu*** porównują $\hat{E}_t$ z nadwyżką obserwowaną $Y_t - B_t$, a nie z $E_t$. Różnica $\hat{E}_t - (Y_t - B_t) = B_t - \hat{B}_t$ nie zawiera szumu, więc idealna baza daje błąd 0. Okno anomalii to tygodnie, w których prawdziwy *excess* generatora przekracza 5% bazy: $E_t > 0{,}05 \cdot B_t$. Szczyt w `peak_error` to $\arg\max_t E_t$. Gdy okno jest puste, metryka ma wartość `NaN`.
* **`skill_score`** $= 1 - \text{MSE}(\hat{B}) / \text{MSE}(\hat{B}^{\text{ref}})$, gdzie $\hat{B}^{\text{ref}}$ to regresja harmoniczno-splajnowa (OLS) bez filtra na tej samej trajektorii. Wartość 0 oznacza wynik jak metoda nieodporna, 1 – idealną bazę, wartość ujemna – wynik gorszy niż OLS bez filtra.

Ponieważ wszystkie porównywane pipeline’y pracują w ramach jednej iteracji na identycznych danych wejściowych, różnice między ich wynikami wynikają wyłącznie z właściwości samych metod, a nie z przypadkowego losowania trajektorii.

| Parametr | Znaczenie |
|---|---|
| `n_simulations` | Liczba niezależnie wygenerowanych trajektorii. Większa próba stabilizuje statystyki kosztem czasu obliczeń. |
| `n` | Długość każdej trajektorii; wpływa też na oczekiwaną liczbę fal ($n \cdot p_{\text{wave}}$). |
| `seed` | Ziarno generatora losowego. Przy niezmienionym kodzie, konfiguracji i kolejności wywołań zapewnia powtarzalność eksperymentu. |
| Pipeline’y | Zestawy metod estymujące bazę z obserwacji $Y_t$. |
| Metryki bazy | Funkcje porównujące $\hat{B}_t$ z prawdziwą bazą $B_t$ (prefiks `baseline_`). |
| Metryki *excessu* | Funkcje porównujące $\hat{E}_t$ z nadwyżką obserwowaną $Y_t - B_t$ w oknie $E_t > 0{,}05 \cdot B_t$ (prefiks `excess_`). |
| Metryki porównawcze bazy | Dodatkowy, niezależny zestaw metryk oceniających $\hat{B}_t$ względem $B_t$ (prefiks `baseline_comp_`). |

---

## 5. Różnice między aplikacją webową a API

Aplikacja w Streamlit udostępnia kontrolki dla wszystkich parametrów opisanych wyżej. Przy bezpośrednim wywołaniu klasy `MonteCarloTester` w Pythonie konfigurację przekazuje się przez słowniki argumentów:

| Argument API | Przeznaczenie |
|---|---|
| `bgen_kwargs` | Argumenty konstruktora `BaselineGenerator` (głównie `n` i `trend_functions`). |
| `egen_kwargs` | Dodatkowe argumenty konstruktora `ExcessGenerator` (bazę i współdzielony `rng` przekazuje sam tester). |
| `bgen_gen_kwargs` | Argumenty `create_baseline` (`min_y`, `max_y`, sezonowość, okres, liczba harmonicznych, amplituda). |
| `egen_gen_kwargs` | Argumenty `get_excess` (prawdopodobieństwa, zakresy amplitud, parametry fal, `max_ratio`). |
| `eps_kwargs` | Argumenty `generate_epsilon` (`sigma`, `phi`). |

Wartości domyślne zależą od warstwy wywołania. Aplikacja webowa zawsze jawnie przekazuje wartości ze swoich kontrolek. Przy bezpośrednim użyciu `MonteCarloTester.perform_test` bez podania słowników generowania:
* baza korzysta z domyślnych ustawień `BaselineGenerator` (`n=1383`, `min_y=0.0095`, `max_y=0.0110`, sezonowość włączona z amplitudą `0.0008`),
* *excess* przyjmuje domyślne wartości `get_excess`: `p_spike=0.02`, `min/max_gamma_spike=0.05/0.20`, `p_wave=0.010`, `min/max_gamma_wave=0.10/0.28`, `min/max_k=5/15`, `min/max_theta=0.6/1.4`,
* pandemia występuje z prawdopodobieństwem `p_pandemic=0.8` (2–4 fale, `gamma` 0,6–0,9, odstępy 20–36 tygodni),
* szum przyjmuje `sigma=0.03` oraz `phi=0.4`.

Te same wartości są domyślne w aplikacji. Zostały skalibrowane na danych STMF dla Polski (`rate_Total`, obie płcie):
* długość i poziom bazy odpowiadają danym 2000–2026 (1383 tygodnie, współczynnik ok. 0,01, wzrost trendu ok. 1,16 raza, sezonowość ok. ±8% poziomu),
* szum to odchylenie (0,029) i autokorelacja (0,44) log-reszt w tygodniach bez nadwyżki,
* piki i fale odtwarzają rozkład nadwyżki z lat 2000–2019: 99. percentyl ok. 24% bazy, ok. 8% tygodni powyżej 10% nadwyżki, najdłuższy epizod ok. 10–11 tygodni, szerokość fali grypy w połowie wysokości 4–9 tygodni.

Pandemia (fale COVID o szczycie 64–89% bazy) jest osobnym składnikiem generatora, opisanym w sekcji *Pandemia*. Aby testować tylko sezonowe epidemie, ustaw `p_pandemic=0`.

---

## 6. Wyniki i walidacja poprawności

Dla każdej symulacji tester zapisuje pełną trajektorię ($B_t$, $E_t$, $\varepsilon_t$, $Y_t$ oraz estymaty każdego pipeline’u), a także składowe *excessu* (`excess_components`: `spikes`, `waves`, `pandemic`, po zastosowaniu `max_ratio`) i okres pandemii (`pandemic_period`: `(start, koniec)` albo `None`). W trakcie działania sprawdza skończoność (brak `NaN` i `inf`) dla wygenerowanej bazy, *excessu*, szumu, estymat $\hat{B}_t$ oraz metryk z grup `baseline_` i `excess_` — w razie błędu przerywa test z komunikatem `ValueError`.

Zwracana tabela (`DataFrame`) zawiera jeden wiersz na parę `(simulation_id, pipeline)`, kolumnę `pandemic` (czy w trajektorii wystąpiła pandemia) oraz kolumny z prefiksami `baseline_`, `excess_` i `baseline_comp_`. W aplikacji wyniki są prezentowane w trzech formach:
* **Wybór grupy trajektorii** — gdy w teście wystąpiła choć jedna pandemia, tabelę i boxplot można ograniczyć do trajektorii z pandemią albo bez niej.
* **Tabela podsumowująca** — grupuje wyniki po nazwie pipeline’u i wylicza średnią, medianę oraz odchylenie standardowe; przy więcej niż jednym pipeline’ie podświetla na zielono najlepszy wynik w każdej kolumnie (dla `std` zawsze najmniejszy).
* **Wykres pudełkowy (boxplot)** — pokazuje rozkład wybranej metryki pomiędzy symulacjami wraz z poszczególnymi punktami.
* **Inspektor trajektorii** — pozwala wybrać konkretny numer symulacji i porównać na wspólnym wykresie $Y_t$, $B_t$, $E_t$ oraz estymaty wszystkich pipeline’ów wraz z ich metrykami dla tego jednego przebiegu.