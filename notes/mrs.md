# MRS – filtr outlierów oparty na modelu przełączania reżimów Markowa

Implementacja: `scr/estim_methods/outlier_filters.py` (`mrs_fit`, `filter_mrs`). W aplikacji: filtr **MRS** w kreatorze pipeline'ów (KROK 2 pipeline'u iteracyjnego, patrz [pipeline_iteracyjny.md](pipeline_iteracyjny.md)).

---

## 1. Idea

Pozostałe filtry (VPT1, MAD, histereza) oznaczają outliery **regułą z ręcznie ustawionym progiem** (95. percentyl, 3 odchylenia itd.). MRS zamiast reguły dopasowuje do reszt **model statystyczny**: zakłada, że każdy tydzień jest w jednym z dwóch ukrytych stanów – **spokoju** albo **epidemii** – i sam szacuje z danych:

* o ile epidemia podnosi śmiertelność i jak bardzo zwiększa jej zmienność,
* jak długo przeciętnie trwa epidemia i jak często się zaczyna,
* dla każdego tygodnia – **prawdopodobieństwo, że był to tydzień epidemii**.

Ponieważ stan epidemii z założenia trwa (łańcuch Markowa), model rozpoznaje **całe fale**, a nie pojedyncze skoki. Jak piszą Janczura i Weron (2010), reżimy w modelu MRS są ukryte, więc model nie potrzebuje z góry ustalonej zmiennej ani poziomu progu, co zmniejsza ryzyko modelowe.

---

## 2. Model

Wejście – względne reszty z kroku 1 pipeline'u: $r_t = y_t / B_t - 1$, $t = 1, \dots, N$.

Ukryty stan $S_t \in \{0, 1\}$ (0 – spokój, 1 – epidemia):

$$r_t \mid S_t = k \;\sim\; \mathcal{N}(\mu_k,\ \sigma_k^2), \qquad
P(S_t = j \mid S_{t-1} = i) = p_{ij}, \qquad
\mathbf{P} = \begin{pmatrix} p_{00} & 1 - p_{00} \\ 1 - p_{11} & p_{11} \end{pmatrix}.$$

Parametry: $\theta = (\mu_0, \mu_1, \sigma_0, \sigma_1, p_{00}, p_{11})$. Średnia długość epidemii: $1 / (1 - p_{11})$ tygodni. Rozkład stanu w pierwszym tygodniu to rozkład stacjonarny łańcucha.

---

## 3. Estymacja – algorytm EM

1. **Filtr Hamiltona** (w przód): $\boldsymbol{\xi}_{t|t-1} = \mathbf{P}^\top \boldsymbol{\xi}_{t-1|t-1}$, $\ \boldsymbol{\xi}_{t|t} \propto \boldsymbol{\xi}_{t|t-1} \odot \boldsymbol{\eta}_t$, gdzie $\boldsymbol{\eta}_t$ to gęstości $\mathcal N(\mu_k, \sigma_k^2)$ w punkcie $r_t$. Suma logarytmów stałych normujących to log-wiarygodność.
2. **Wygładzanie** (wstecz): $\pi_t = P(S_t = 1 \mid r_1, \dots, r_N)$ – prawdopodobieństwo epidemii z uwzględnieniem całej historii.
3. **Krok M**: $\mu_k, \sigma_k$ jako średnie i odchylenia ważone prawdopodobieństwami stanów, $p_{ij}$ z oczekiwanej liczby przejść $i \to j$.
4. Powtarzamy 1–3 do zbieżności log-wiarygodności.

Stan „epidemii” to stan o większej średniej. Implementacja w czystym numpy; wyniki zgodne z `statsmodels.tsa.MarkovRegression` (log-wiarygodność zgodna co do setnych, oznaczenia tygodni zgodne w 99,8–100%).

---

## 4. Reguła filtra

$$\tilde r_t = \begin{cases} 0, & \pi_t > 0{,}5 \ \text{ i } \ r_t > \operatorname{med}(r) \\ r_t, & \text{w przeciwnym razie} \end{cases}$$

Filtr jest jednostronny (usuwa tylko nadwyżki), jak VPT1, MAD jednostronny i histereza.

**Zabezpieczenie.** Model zawsze znajdzie dwa stany, ale drugi nie zawsze jest epidemią. W grupie 0–14 (mało zgonów, rosnący z latami szum) potrafi znaleźć „okres większego szumu” albo pojedyncze skoki o tej samej zmienności. Dlatego filtr usuwa tygodnie tylko wtedy, gdy stan 1 jest jednocześnie:

* **wyżej**: $(\mu_1 - \mu_0) / \sigma_0 \ge 1$,
* **bardziej zmienny**: $\sigma_1 / \sigma_0 \ge 1{,}5$,
* **rzadszy niż spokój**: stacjonarny udział stanu 1 $< 50\%$.

W przeciwnym razie filtr nic nie usuwa (model nie znalazł epidemii). Na danych z Polski prawdziwe fale mają przesunięcie 1,3–5,6 odchylenia i zmienność 2–4,7 razy większą; w grupie 0–14 zmienność „drugiego stanu” jest 0,8–1,5 razy większa.

---

## 5. Wyniki

**Dane rzeczywiste (Polska, 2000–2023, 18 szeregów × 3 dekompozytory):** tam, gdzie są epidemie, MRS daje praktycznie tę samą linię bazową co histereza (np. nadumieralność w 2021 r., obie płcie, ogółem, OLS: 24,4% vs 24,3%), bez progu na wielkość reszty. Przeciętna fala trwa ok. 7 tygodni. W grupie 0–14 MRS nic nie usuwa.

**Monte Carlo** (dawny generator z aplikacji – dziś scenariusz „Stres-test”, por. [generator_kalibracja.md](generator_kalibracja.md); 100 symulacji, $n = 2000$, seed 42, dekompozytor OLS; szczegóły i kod: `notebooks/MRS.ipynb`):

* **scenariusz domyślny** (ówczesne ustawienia porównywarki): MRS najlepszy we wszystkich 15 metrykach (średnio i w medianie), lepszy od histerezy w 60–71% symulacji, różnice istotne statystycznie (test Wilcoxona dla par, p < 0,01);
* **scenariusz z częstymi falami** (`p_wave = 0.01`, `p_spike = 0.01`): brak jednoznacznego zwycięzcy – MRS ma stabilniejsze błędy, histereza mniejsze obciążenie bazy i błąd skumulowanej nadwyżki; różnica w RMSE nieistotna (p ≈ 0,58).

---

## 6. Możliwe rozszerzenia

* trzy stany (spokój, krótki szok – np. upał, długi szok – epidemia), jak u Robbena i in.,
* sezonowe prawdopodobieństwa przejścia (zimą łatwiej o początek epidemii),
* wykres $\pi_t$ (prawdopodobieństwa epidemii) w aplikacji.

---

## Źródła

* Hamilton, J. D. (1989). A New Approach to the Economic Analysis of Nonstationary Time Series and the Business Cycle. *Econometrica*, 57(2), 357–384.
* Janczura, J., Weron, R. (2010). An empirical comparison of alternate regime-switching models for electricity spot prices. *Energy Economics*, 32(5), 1059–1073.
* Robben, J., Barigou, K., Kleinow, T. (2026). Granular mortality modeling with temperature and epidemic shocks: A three-state regime-switching approach. *Insurance: Mathematics and Economics*.
