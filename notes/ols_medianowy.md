# Regresja harmoniczno-splajnowa w normie $L_1$ (OLS medianowy / Robust OLS)

Implementacja: `scr/estim_methods/baselines.py` (`baseline_median_l1`).  
W aplikacji: metoda **OLS + Median (L1) - Regresja medianowa (Autorska)** (`robust OLS`) oraz dekompozytor **Robust OLS** w kreatorze pipeline'ów ([pipeline_iteracyjny.md](pipeline_iteracyjny.md)).  
Przykład użycia na danych z Polski: `notebooks/OLS_medianowy.ipynb`.

---

## 1. Cel i idea metody

Metoda stanowi **autorską modyfikację regresji harmoniczno-splajnowej** ([ols.md](ols.md)), której celem jest uzyskanie odporności na obserwacje odstające bezpośrednio na etapie estymacji parametrów modelu, bez konieczności wcześniejszego wykrywania i usuwania pików w osobnym kroku filtracji.

W klasycznej regresji OLS minimalizujemy sumę kwadratów reszt (norma $L_2$). Kwadratowa funkcja kary sprawia, że duże dodatnie odchylenia – takie jak fale epidemii grypy czy pandemii COVID-19 – mają nieproporcjonalnie duży wpływ na położenie krzywej dopasowania. W regresji medianowej zastępujemy kryterium $L_2$ minimalizacją **sumy wartości bezwzględnych reszt** (norma $L_1$):

* w klasycznym OLS duża reszta $e_t$ wchodzi do funkcji kosztu z wagą rosnącą kwadratowo ($e_t^2$),
* w regresji $L_1$ funkcja straty rośnie liniowo ($|e_t|$), a na warunek optymalności wpływa wyłącznie **znak** reszty, nie jej wielkość.

Dzięki temu model zachowuje strukturę parametryczną regresji harmoniczno-splajnowej (trend splajnowy + sezonowość Fouriera), a jednocześnie traktuje ekstremalne fale nadmiarowej umieralności podobnie jak zwykłe obserwacje powyżej linii bazowej.

---

## 2. Model i macierz planu

Struktura modelu jest identyczna jak w klasycznej regresji harmoniczno-splajnowej ([ols.md](ols.md)):

$$
\hat{y}_t = \beta_0 + \sum_{j=1}^{p} \beta_j B_j(t) + \sum_{k=1}^{2} \left[ \alpha_k \cos\!\left(\frac{2\pi k t}{P}\right) + \gamma_k \sin\!\left(\frac{2\pi k t}{P}\right) \right],
$$

gdzie $t \in \lbrace 0, 1, \dots, N-1 \rbrace$, $p = 6$ stopni swobody naturalnego splajnu kubicznego `cr(t, df=6) - 1`, a $P = 52{,}1775$ to średnia liczba tygodni w roku.

W zapisie macierzowym:

$$
\mathbf{M} = \big[\, \mathbf{X}_{\mathrm{trend}}, \; \mathbf{X}_{\mathrm{season}} \,\big] \in \mathbb{R}^{N \times (1 + p + 4)},
$$

gdzie $\mathbf{X}_{\mathrm{trend}}$ składa się z kolumny jedynek i 6 funkcji bazowych naturalnego splajnu, a $\mathbf{X}_{\mathrm{season}}$ zawiera 4 kolumny harmonicznych ($\cos$ i $\sin$ dla $k=1, 2$).

---

## 3. Kryterium estymacji w normie $L_1$

Wektor parametrów $\hat{\boldsymbol{\beta}}_{L_1}$ wyznacza się jako rozwiązanie problemu minimalizacji błędu absolutnego (ang. *Least Absolute Deviations*, LAD):

$$
\hat{\boldsymbol{\beta}}_{L_1} = \arg\min_{\boldsymbol{\beta}} \sum_{t=0}^{N-1} \big| y_t - \mathbf{m}_t^\top \boldsymbol{\beta} \big|.
$$

### 3.1. Interpretacja statystyczna i własności odpornościowe

Estymacja $L_1$ jest szczególnym przypadkiem regresji kwantylowej dla kwantyla $\tau = 0{,}5$ (mediany warunkowej). W przeciwieństwie do średniej warunkowej (OLS):

* w punktach różniczkowalności (poza obserwacjami o zerowej reszcie) gradient funkcji celu ma postać:
  $$
  \nabla_{\boldsymbol{\beta}} \mathcal{L}_{L_1}(\boldsymbol{\beta}) = -\sum_{t=0}^{N-1} \mathrm{sign}\!\big(y_t - \mathbf{m}_t^\top \boldsymbol{\beta}\big) \, \mathbf{m}_t,
  $$
* wielkość dodatniej anomalii nie skaluje siły jej oddziaływania na parametry – liczy się jedynie to, że $y_t > \mathbf{m}_t^\top \boldsymbol{\beta}$,
* pojedyncze fale skrajnie wysokich zgonów nie powodują gwałtownego podbicia końcówki splajnu trendu, jak ma to miejsce przy karze kwadratowej.

---

## 4. Algorytm optymalizacji numerycznej

Funkcja kosztu $\mathcal{L}_{L_1}(\boldsymbol{\beta}) = \sum_t |y_t - \mathbf{m}_t^\top \boldsymbol{\beta}|$ jest ciągła i wypukła, ale **nieróżniczkowalna** w punktach, w których którakolwiek reszta zeruje się ($y_t = \mathbf{m}_t^\top \boldsymbol{\beta}$). Nie istnieje dla niej rozwiązanie w postaci zamkniętej (wzoru macierzowego), dlatego minimum wyznacza się numerycznie:

1. **Punkt startowy z klasycznego OLS:**
   $$
   \boldsymbol{\beta}^{(0)} = \arg\min_{\boldsymbol{\beta}} \|\mathbf{y} - \mathbf{M}\boldsymbol{\beta}\|_2^2
   $$
   obliczany przez `np.linalg.lstsq`. Dobre przybliżenie startowe skraca czas zbieżności optymalizatora.
2. **Minimalizacja bezgradientowa metodą Powella:**
   `scipy.optimize.minimize(l1_cost, initial_params, method='Powell')`.
   Metoda Powella przeszukuje przestrzeń parametrów wzdłuż kierunków sprzężonych bez wymagania ciągłości gradientu, dzięki czemu nie zatrzymuje się na załamaniach funkcji modułu $| \cdot |$.
3. **Wyznaczenie linii bazowej i składowych:**
   po znalezieniu $\hat{\boldsymbol{\beta}}_{L_1}$ trend, sezonowość oraz linia bazowa obliczane są liniowo tak samo jak w OLS:
   $$
   \hat{\mathbf{T}} = \mathbf{X}_{\mathrm{trend}} \hat{\boldsymbol{\beta}}_{\mathrm{trend}}, \qquad
   \hat{\mathbf{S}} = \mathbf{X}_{\mathrm{season}} \hat{\boldsymbol{\beta}}_{\mathrm{season}}, \qquad
   \hat{\mathbf{y}} = \hat{\mathbf{T}} + \hat{\mathbf{S}}.
   $$

---

## 5. Miejsce w projekcie i w pipeline'ie

W kodzie projektu funkcja `baseline_median_l1` pełni podwójną funkcję:

* jako **samodzielna metoda jednoetapowa** (`OLS + Median (L1)`, skrócona nazwa `robust OLS`), która w jednym przebiegu dostarcza odporną linię bazową bez konieczności stosowania osobnego filtru skoków,
* jako jeden z **dekompozytorów** w `IterativePipeline` (`DECOMPOSITIONS['Robust OLS']`), gdzie może dodatkowo współpracować z zewnętrznymi filtrami outlierów (np. VPT1 w wariancie hybrydowym).

---

## 6. Parametry i ich dobór

| Parametr | Wartość domyślna | Znaczenie |
|---|---|---|
| `df_trend` | `6` | Liczba stopni swobody naturalnego splajnu trendu (zgodna z klasycznym OLS) |
| `period` | `52.1775` | Średnia liczba tygodni w roku ($365{,}2425 / 7$) |
| `method` | `'Powell'` | Bezgradientowy algorytm optymalizacji numerycznej w `scipy.optimize.minimize` |
| `return_components` | `False` | Gdy `True`, zwraca krotkę `(baseline, trend, seasonality)` |

---

## 7. Zalety i ograniczenia

* **Odporność jednoetapowa:** tłumi wpływ ekstremalnych pików i fal epidemicznych bez wprowadzania arbitralnych progów odcięcia (percentyli czy krotności odchylenia standardowego).
* **Spójność parametryczna z OLS:** wykorzystuje dokładnie tę samą macierz planu $\mathbf{M}$, więc różnice względem OLS wynikają wyłącznie z przejścia z normy $L_2$ na $L_1$.
* **Lekkie obciążenie przy asymetrii szoków:** regresja medianowa estymuje medianę warunkową całego szeregu (włącznie z tygodniami epidemii). Gdy w szeregu występują wyłącznie dodatnie fale nadmiarowej śmiertelności (np. długie fale COVID-19), mediana próby nadal lekko przesuwa się w górę – choć znacznie słabiej niż średnia $L_2$.
* **Wyższy koszt obliczeniowy i brak ścisłej gwarancji globalnego optimum:** iteracyjna optymalizacja metodą Powella jest istotnie wolniejsza od analitycznego OLS i w porównaniu z programowaniem liniowym może zatrzymać się na przybliżonym rozwiązaniu w pobliżu minimum.
