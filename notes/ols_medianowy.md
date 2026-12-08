# Regresja harmoniczno-splajnowa w normie $L_1$ (OLS medianowy / Robust OLS)
  Przykład użycia: `notebooks/OLS_medianowy.ipynb`.

---

## 1. Cel i idea metody

Metoda stanowi **autorską modyfikację regresji harmoniczno-splajnowej**, której celem jest uzyskanie odporności na obserwacje odstające bezpośrednio na etapie estymacji parametrów modelu, bez konieczności wcześniejszego wykrywania i usuwania pików w osobnym kroku filtracji.

W klasycznej regresji OLS minimalizujemy sumę kwadratów reszt. Kwadratowa funkcja kary sprawia, że duże dodatnie odchylenia – takie jak fale epidemii grypy czy pandemii COVID-19 – mają nieproporcjonalnie duży wpływ na położenie krzywej dopasowania. W regresji medianowej zastępujemy kryterium $L_2$ minimalizacją **sumy wartości bezwzględnych reszt** (norma $L_1$):

* w klasycznym OLS duża reszta $e_t$ wchodzi do funkcji kosztu z wagą rosnącą kwadratowo ($e_t^2$),
* w regresji $L_1$ funkcja straty rośnie liniowo ($|e_t|$).

Dzięki temu model zachowuje strukturę parametryczną regresji harmoniczno-splajnowej, a jednocześnie traktuje ekstremalne fale nadmiarowej umieralności podobnie jak zwykłe obserwacje powyżej linii bazowej.

---

## 2. Model i macierz planu

Struktura modelu jest identyczna jak w klasycznej regresji harmoniczno-splajnowej:

$$
\hat{y}_t = \beta_0 + \sum_{j=1}^{p} \beta_j B_j(t) + \sum_{k=1}^{2} \left[ \alpha_k \cos\!\left(\frac{2\pi k t}{P}\right) + \gamma_k \sin\!\left(\frac{2\pi k t}{P}\right) \right],
$$

gdzie $t \in \lbrace 0, 1, \dots, N-1 \rbrace$, $p = 6$ stopni swobody naturalnego splajnu kubicznego, a $P = 52{,}1775$ to średnia liczba tygodni w roku.

W zapisie macierzowym:

$$
\mathbf{M} = \big[\, \mathbf{X}_{\mathrm{trend}}, \; \mathbf{X}_{\mathrm{season}} \,\big] \in \mathbb{R}^{N \times (1 + p + 4)},
$$

gdzie $\mathbf{X}_{\mathrm{trend}}$ składa się z kolumny jedynek i 6 funkcji bazowych naturalnego splajnu, a $\mathbf{X}_{\mathrm{season}}$ zawiera 4 kolumny harmonicznych.

---

## 3. Kryterium estymacji w normie $L_1$

Wektor parametrów $\hat{\boldsymbol{\beta}}_{L_1}$ wyznacza się jako rozwiązanie problemu minimalizacji błędu absolutnego:

$$
\hat{\boldsymbol{\beta}}_{L_1} = \arg\min_{\boldsymbol{\beta}} \sum_{t=0}^{N-1} \big| y_t - \mathbf{m}_t^\top \boldsymbol{\beta} \big|.
$$


---

## 3. Algorytm optymalizacji numerycznej

W przeciwieństwie do klasycznego OLS, minimalizacja normy $L_1$ nie ma gotowego rozwiązania w postaci wzoru macierzowego, dlatego optymalne parametry wyznaczamy numerycznie:

1. Jako punkt startowy przyjmujemy rozwiązanie klasycznego OLS (`np.linalg.lstsq`).
2. Minimum funkcji kosztu $\sum_t |y_t - \mathbf{m}_t^\top \boldsymbol{\beta}|$ szukamy numerycznie bezgradientową metodą Powella (`scipy.optimize.minimize(..., method='Powell')`).
3. Z wyznaczonych parametrów odtwarzamy trend, sezonowość oraz linię bazową tak samo jak w OLS.

---

---

## 4. Parametry i ich dobór

| Parametr | Wartość domyślna | Znaczenie |
|---|---|---|
| `df_trend` | `6` | Liczba stopni swobody naturalnego splajnu trendu |
| `period` | `52.1775` | Średnia liczba tygodni w roku |
| `method` | `'Powell'` | Bezgradientowy algorytm optymalizacji numerycznej w `scipy.optimize.minimize` |
| `return_components` | `False` | Gdy `True`, zwraca krotkę `(baseline, trend, seasonality)` |

---

## 7. Zalety i ograniczenia

* **Odporność jednoetapowa:** tłumi wpływ ekstremalnych pików i fal epidemicznych bez wprowadzania arbitralnych progów odcięcia.
* **Spójność parametryczna z OLS:** wykorzystuje dokładnie tę samą macierz planu $\mathbf{M}$, więc różnice względem OLS wynikają wyłącznie z przejścia z normy $L_2$ na $L_1$.
* **Lekkie obciążenie przy asymetrii szoków:** regresja medianowa estymuje medianę warunkową całego szeregu, włącznie z tygodniami epidemii. Gdy w szeregu występują wyłącznie dodatnie fale nadmiarowej śmiertelności, mediana próby nadal lekko przesuwa się w górę – choć znacznie słabiej niż średnia $L_2$.
* **Wyższy koszt obliczeniowy i brak ścisłej gwarancji globalnego optimum:** iteracyjna optymalizacja metodą Powella jest istotnie wolniejsza od analitycznego OLS i w porównaniu z programowaniem liniowym może zatrzymać się na przybliżonym rozwiązaniu w pobliżu minimum.
