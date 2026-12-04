# MRS – filtr outlierów oparty na modelu przełączania reżimów Markowa

Implementacja: `scr/estim_methods/outlier_filters.py` (`mrs_fit`, `mrs_has_epidemic_state`, `filter_mrs`).
W aplikacji: filtr **MRS** w kreatorze pipeline'ów (krok 2 pipeline'u iteracyjnego, [pipeline_iteracyjny.md](pipeline_iteracyjny.md)).
Przykład na danych syntetycznych: `notebooks/MRS.ipynb` (numeracja sekcji zgodna z niniejszą notatką).

---

## 1. Cel i idea metody

MRS jest **filtrem outlierów**: dostaje reszty po wstępnym usunięciu trendu i sezonowości i wskazuje tygodnie nadwyżkowej śmiertelności, które trzeba pominąć przy ponownej estymacji linii bazowej.

Pozostałe filtry (VPT1, MAD, histereza) oznaczają outliery **regułą z ręcznie ustawionym progiem** (95. percentyl, 3 odchylenia itd.). MRS zamiast reguły dopasowuje do reszt **model statystyczny**: zakłada, że każdy tydzień jest w jednym z dwóch ukrytych stanów – **spokoju** albo **epidemii** – i sam szacuje z danych:

* o ile epidemia podnosi śmiertelność i jak bardzo zwiększa jej zmienność,
* jak długo przeciętnie trwa epidemia i jak często się zaczyna,
* dla każdego tygodnia – **prawdopodobieństwo, że był to tydzień epidemii**.

Ponieważ stan epidemii z założenia trwa (łańcuch Markowa), model rozpoznaje **całe fale**, a nie pojedyncze skoki – także ich narastające i opadające zbocza, na których odchylenie od linii bazowej jest jeszcze niewielkie. Reżimy w modelu MRS są ukryte, więc model nie potrzebuje z góry ustalonej zmiennej ani poziomu progu, co zmniejsza ryzyko modelowe.

---

## 2. Model

Wejście – względne reszty z kroku 1 pipeline'u:

$$
r_t = \frac{y_t}{B_t} - 1, \qquad t = 1, \dots, N,
$$

gdzie $y_t$ to współczynnik zgonów, a $B_t$ wstępna linia bazowa (trend + sezonowość).

### 2.1. Stany i rozkłady

Ukryty stan $S_t \in \lbrace 0, 1 \rbrace$ (0 – spokój, 1 – epidemia). W każdym stanie reszta ma rozkład normalny o własnej średniej i wariancji:

$$
r_t \mid S_t = k \sim \mathcal{N}(\mu_k, \sigma_k^2), \qquad k \in \lbrace 0, 1 \rbrace.
$$

Rozkład reszt jako całość jest więc **mieszaniną dwóch rozkładów normalnych**, w której składowa zmienia się w czasie według łańcucha Markowa.

### 2.2. Przejścia między stanami

$$
P(S_t = j \mid S_{t-1} = i) = p_{ij}, \qquad
\mathbf{P} = \begin{pmatrix} p_{00} & 1 - p_{00} \\ 1 - p_{11} & p_{11} \end{pmatrix}.
$$

Interpretacja:

| Wielkość | Wzór | Znaczenie |
|---|---|---|
| średnia długość epidemii | $1 / (1 - p_{11})$ | ile tygodni przeciętnie trwa fala |
| średnia długość spokoju | $1 / (1 - p_{00})$ | ile tygodni mija między falami |
| długookresowy udział epidemii | $\pi_1 = \dfrac{p_{01}}{p_{01} + p_{10}}$ | rozkład stacjonarny łańcucha |

Rozkład stanu w pierwszym tygodniu to rozkład stacjonarny $(\pi_0, \pi_1) = \big(p_{10}, p_{01}\big) / (p_{01} + p_{10})$.

Parametry modelu: $\theta = (\mu_0, \mu_1, \sigma_0, \sigma_1, p_{00}, p_{11})$.

---

## 3. Estymacja – algorytm EM

Parametrów nie da się wyznaczyć wzorem, bo stany są nieobserwowane. Algorytm EM na zmianę:
(E) szacuje prawdopodobieństwa stanów przy bieżących parametrach,
(M) poprawia parametry przy tych prawdopodobieństwach. Log-wiarygodność rośnie w każdej iteracji.

### 3.1. Przygotowanie danych

Dla stabilności numerycznej reszty są standaryzowane odpornie:

$$
x_t = \frac{r_t - \mathrm{med}(r)}{s}, \qquad s = 1{,}4826 \cdot \mathrm{med}\big|r - \mathrm{med}(r)\big|.
$$

Wszystkie obliczenia są wykonywane na $x_t$; na końcu $\mu_k$ i $\sigma_k$ są przeliczane z powrotem na skalę reszt ($\mu_k \cdot s + \mathrm{med}(r)$, $\sigma_k \cdot s$).

### 3.2. Krok E, część 1 – filtr Hamiltona (w przód)

Gęstość obserwacji w stanie $k$: $\eta_t(k) = \varphi(x_t; \mu_k, \sigma_k)$. Rekurencja:

$$
\tilde\alpha_1(k) = \pi_k\, \eta_1(k), \qquad
\tilde\alpha_t(j) = \Big[\sum_i \alpha_{t-1}(i)\, p_{ij}\Big]\, \eta_t(j),
$$

$$
c_t = \sum_j \tilde\alpha_t(j), \qquad
\alpha_t(j) = \frac{\tilde\alpha_t(j)}{c_t}.
$$

$\alpha_t(j) = P(S_t = j \mid x_1, \dots, x_t)$ – prawdopodobieństwo stanu na podstawie danych **do** tygodnia $t$. Log-wiarygodność: $\ell(\theta) = \sum_t \log c_t$.

### 3.3. Krok E, część 2 – wygładzanie (wstecz)

$$
\beta_N(k) = 1, \qquad
\beta_t(i) = \frac{1}{c_{t+1}} \sum_j p_{ij}\, \eta_{t+1}(j)\, \beta_{t+1}(j).
$$

Prawdopodobieństwa wygładzone – z uwzględnieniem **całego** szeregu, także tygodni po $t$:

$$
\gamma_t(k) = P(S_t = k \mid x_1, \dots, x_N) \propto \alpha_t(k)\, \beta_t(k),
$$

$$
\xi_t(i, j) = P(S_{t-1} = i, S_t = j \mid x_1, \dots, x_N) = \frac{\alpha_{t-1}(i)\, p_{ij}\, \eta_t(j)\, \beta_t(j)}{c_t}.
$$

Prawdopodobieństwo epidemii używane przez filtr to $\pi_t = \gamma_t(1)$.

### 3.4. Krok M

Średnie i odchylenia ważone prawdopodobieństwami stanów, prawdopodobieństwa przejść z oczekiwanej liczby przejść:

$$
\mu_k = \frac{\sum_t \gamma_t(k)\, x_t}{\sum_t \gamma_t(k)}, \qquad
\sigma_k^2 = \frac{\sum_t \gamma_t(k)\, (x_t - \mu_k)^2}{\sum_t \gamma_t(k)}, \qquad
p_{ij} = \frac{\sum_{t \ge 2} \xi_t(i, j)}{\sum_{t \ge 2} \sum_{j'} \xi_t(i, j')}.
$$

Odchylenia są ograniczone z dołu ($\sigma_k \ge 10^{-3}$ w skali $x$), aby wariancja żadnego ze stanów nie zdegenerowała się do zera.

### 3.5. Start i zbieżność

* **Start:** 10% największych reszt traktujemy jako epidemię, resztę jako spokój – z tego podziału liczymy startowe $\mu_k, \sigma_k$. Startowe prawdopodobieństwa pozostania w stanie: $p_{00} = 0{,}97$ (spokój) i $p_{11} = 0{,}85$ (epidemia).
* **Koniec:** gdy względna zmiana log-wiarygodności spadnie poniżej $10^{-6}$ albo po 200 iteracjach.
* **Oznaczenie stanów:** po dopasowaniu za stan epidemii przyjmuje się stan o **większej średniej** (algorytm EM nie rozróżnia etykiet stanów).

Implementacja w czystym numpy (rekurencje na skalarach Pythona – szybciej niż małe operacje numpy w każdym kroku). Wyniki zgodne z `statsmodels.tsa.MarkovRegression` (log-wiarygodność zgodna co do setnych, oznaczenia tygodni zgodne w 99,8–100%).

---

## 4. Reguła filtra

$$
\tilde r_t =
\begin{cases}
0, & \text{gdy } \pi_t > 0{,}5 \text{ oraz } r_t > \mathrm{med}(r), \\
r_t, & \text{w przeciwnym razie}.
\end{cases}
$$

* Wyzerowanie reszty oznacza, że w kroku 3 pipeline'u tydzień przyjmuje wartość wstępnej linii bazowej: $B_t(1 + 0) = B_t$.
* Filtr jest **jednostronny** (usuwa tylko nadwyżki), jak VPT1, MAD jednostronny i histereza – warunek $r_t > \mathrm{med}(r)$ zapobiega usuwaniu tygodni poniżej typowego poziomu, które ze względu na dużą wariancję stanu epidemii mogłyby zostać do niego przypisane.
* Próg 0,5 (parametr `p_threshold`) odpowiada regule: tydzień jest outlierem, jeżeli epidemia jest bardziej prawdopodobna niż spokój. Na danych z Polski (OLS, grupy 15+, obie płcie i osobno) $\pi_t$ jest poniżej 0,1 albo powyżej 0,9 w 84–99% tygodni, a między 0,3 a 0,7 w najwyżej 7%, więc wynik słabo zależy od progu.

---

## 5. Zabezpieczenie – czy drugi stan to naprawdę epidemia

Model **zawsze** wyodrębnia dwa stany, ale drugi z nich nie musi odpowiadać epidemii. Na czystym szumie lub w grupie 0–14 (mała liczba zgonów, rosnąca z czasem wariancja) stan 1 może opisywać okres podwyższonej zmienności albo pojedyncze skoki. Dlatego filtr usuwa tygodnie tylko wtedy, gdy stan 1 jest jednocześnie:

| Warunek | Wzór | Próg |
|---|---|---|
| wyżej | $(\mu_1 - \mu_0) / \sigma_0$ | $\ge 1$ |
| bardziej zmienny | $\sigma_1 / \sigma_0$ | $\ge 1{,}5$ |
| rzadszy niż spokój | $\pi_1 = p_{01} / (p_{01} + p_{10})$ | $< 0{,}5$ |

W przeciwnym razie filtr nie usuwa żadnego tygodnia. Na danych z Polski prawdziwe fale mają przesunięcie 1,3–5,6 odchylenia i zmienność 2–4,7 razy większą; w grupie 0–14 zmienność „drugiego stanu” jest 0,8–1,5 razy większa.

---

## 6. Miejsce w pipeline'ie iteracyjnym

MRS stanowi krok 2 pipeline'u iteracyjnego:

1. dekompozytor (OLS, sin-EWMA lub Wavelet + RSC) wyznacza wstępną linię bazową $B_t$ oraz reszty względne $r_t$;
2. filtr MRS dopasowuje model do reszt i zeruje reszty tygodni epidemii;
3. szereg jest odbudowywany z wyzerowanymi resztami tygodni epidemii i ponownie dekomponowany.

Kroki 1–3 są powtarzane najwyżej trzy razy (parametr `n_iter`) lub do chwili, gdy zbiór outlierów przestaje się zmieniać. Model MRS jest dopasowywany od nowa w każdej iteracji.

---

## 7. Parametry i ich dobór

| Parametr | Wartość | Wpływ |
|---|---|---|
| liczba stanów | 2 | spokój i epidemia; więcej stanów – rozszerzenie (sekcja 11) |
| `p_threshold` | 0,5 | próg prawdopodobieństwa epidemii; słaby wpływ, bo $\pi_t$ jest zwykle bliskie 0 albo 1 (sekcja 4) |
| `min_shift` | 1 | minimalne przesunięcie stanu epidemii (w odchyleniach spokoju) |
| `min_vol_ratio` | 1,5 | minimalny stosunek zmienności epidemii do spokoju |
| udział epidemii | $< 0{,}5$ | epidemia musi być rzadsza niż spokój |
| `max_iter`, `tol` | 200, $10^{-6}$ | zbieżność EM |
| start | górne 10% reszt, $p_{00} = 0{,}97$, $p_{11} = 0{,}85$ | punkt startowy EM |

Pozostałe wielkości ($\mu_k$, $\sigma_k$, $p_{ij}$) **nie są parametrami do ustawienia** – model szacuje je z danych.

---

## 8. Przykład na danych syntetycznych

Notatnik `notebooks/MRS.ipynb` przedstawia działanie filtra na szeregu, w którym reszty są sumą dwóch szumów gaussowskich: szumu stanu spokoju oraz – w tygodniach fal o długości 4–12 tygodni – szumu o dodatniej średniej i większej wariancji. Znajomość prawdziwych stanów pozwala ocenić zarówno oszacowania parametrów, jak i klasyfikację tygodni. Notatnik zawiera również porównanie z filtrem MAD jednostronnym, który przy progu trzech odchyleń pomija zbocza fal, oraz kontrolę na szeregu bez epidemii, na którym zabezpieczenie z sekcji 5 zapobiega usuwaniu tygodni.

---

## 9. Wyniki

**Dane rzeczywiste (Polska, 2000–2023, 18 szeregów × 3 dekompozytory):** tam, gdzie są epidemie, MRS daje praktycznie tę samą linię bazową co histereza (np. nadumieralność w 2021 r., obie płcie, ogółem, OLS: 24,4% wobec 24,3%), bez progu na wielkość reszty. Przeciętna fala trwa ok. 7 tygodni. W grupie 0–14 MRS nie usuwa żadnego tygodnia.

**Monte Carlo** (generator z aplikacji, 100 symulacji, $n = 2000$, seed 42, dekompozytor OLS):

* **scenariusz domyślny** (jak w porównywarce): MRS najlepszy we wszystkich 15 metrykach (średnio i w medianie), lepszy od histerezy w 60–71% symulacji, różnice istotne statystycznie (test Wilcoxona dla par, p < 0,01);
* **scenariusz z częstymi falami** (`p_wave = 0.01`, `p_spike = 0.01`): brak jednoznacznego zwycięzcy – MRS ma stabilniejsze błędy, histereza mniejsze obciążenie bazy i błąd skumulowanej nadwyżki; różnica w RMSE nieistotna (p ≈ 0,58).

---

## 10. Ograniczenia

* **Rozkłady normalne w obu stanach.** Nadwyżki są zwykle prawoskośne (duże fale zdarzają się rzadziej niż małe), a bardzo duże szczyty (COVID) zawyżają $\sigma_1$.
* **Tylko dwa stany.** Krótkie szoki (upały) i długie fale (grypa, COVID-19) są przypisywane do jednego stanu epidemii.
* **Stałe prawdopodobieństwa przejść.** Model nie wie, że epidemia zaczyna się zwykle zimą.
* **EM znajduje maksimum lokalne.** Wynik może zależeć od punktu startowego (sekcja 3.5).
* **Model zawsze wyodrębnia dwa stany** – stąd zabezpieczenie z sekcji 5, którego progi ustalono na podstawie danych z Polski.
* **Wymaga kilku epizodów.** Przy jednej krótkiej fali w całym szeregu parametry stanu epidemii są szacowane z kilku tygodni.
* **Czas obliczeń.** Rekurencje są sekwencyjne (pętla po $N$ tygodniach w każdej iteracji EM), więc MRS jest wolniejszy od filtrów progowych.

---

## 11. Możliwe rozszerzenia

* trzy stany (spokój, krótki szok – np. upał, długi szok – epidemia), jak u Robbena i in.,
* sezonowe prawdopodobieństwa przejścia (zimą łatwiej o początek epidemii),
* rozkład prawoskośny (np. log-normalny) w stanie epidemii,
* wykres $\pi_t$ (prawdopodobieństwa epidemii) w aplikacji.

---

## 12. Literatura

* Hamilton, J. D. (1989). A New Approach to the Economic Analysis of Nonstationary Time Series and the Business Cycle. *Econometrica*, 57(2), 357–384.
* Janczura, J., Weron, R. (2010). An empirical comparison of alternate regime-switching models for electricity spot prices. *Energy Economics*, 32(5), 1059–1073.
* Robben, J., Barigou, K., Kleinow, T. (2026). Granular mortality modeling with temperature and epidemic shocks: A three-state regime-switching approach. *Insurance: Mathematics and Economics*.
* Dempster, A. P., Laird, N. M., Rubin, D. B. (1977). Maximum Likelihood from Incomplete Data via the EM Algorithm. *Journal of the Royal Statistical Society B*, 39(1), 1–38.
