# Regresja harmoniczno-splajnowa (OLS) – estymacja trendu i sezonowości 
Przykład użycia: `notebooks/OLS.ipynb`.

---

## 1. Cel i idea metody

Regresja harmoniczno-splajnowa estymowana klasyczną metodą najmniejszych kwadratów (ang. *Ordinary Least Squares*, **OLS**) służy do wyodrębnienia deterministycznej linii bazowej szeregu czasowego współczynników umieralności:

$$
\hat{y}_t = T_t + S_t, \qquad t = 1, \dots, N,
$$

gdzie:

* $T_t$ to **długookresowy trend wieloletni**, odzwierciedlający powolne zmiany demograficzne, medyczne i populacyjne na przestrzeni kilkudziesięciu lat,
* $S_t$ to **sezonowość roczna**, opisująca powtarzalny cykl zmian intensywności zgonów w ciągu roku.

Metoda stanowi **nieodporny dekompozytor**. Oznacza to, że wszystkie obserwacje – zarówno z okresów normalnych, jak i z okresów gwałtownych anomalii epidemicznych – są traktowane równoprawnie z kwadratową funkcją kary za błąd dopasowania. Z tego powodu w potoku iteracyjnym OLS pełni rolę pierwszego etapu dekompozycji (wyznacza wstępną bazę i reszty dla filtru outlierów) oraz etapu końcowego (ponowna estymacja na oczyszczonym szeregu), a w zastosowaniu samodzielnym stanowi klasyczny punkt odniesienia dla metod odpornych.

---

## 2. Specyfikacja modelu

Dla każdego tygodnia $t \in \lbrace 0, 1, \dots, N - 1 \rbrace$ wartość oczekiwaną szeregu $y_t$ modeluje się jako addytywną kombinację wyrazu wolnego, naturalnych funkcji sklejanych dla trendu oraz pary harmonicznych Fouriera dla sezonowości:

$$
\hat{y}_t = \beta_0 + \sum_{j=1}^{p} \beta_j B_j(t) + \sum_{k=1}^{K} \left[ \alpha_k \cos\!\left(\frac{2\pi k t}{P}\right) + \gamma_k \sin\!\left(\frac{2\pi k t}{P}\right) \right],
$$

gdzie w implementacji przyjęto $p = 6$ stopni swobody funkcji sklejanej, $K = 2$ harmoniczne oraz długość roku w tygodniach $P = 52{,}1775$.

### 2.1. Składnik trendu – naturalne kubiczne funkcje sklejane

Zamiast globalnego wielomianu wysokiego stopnia lub sztywnego trendu liniowego, trend $T_t$ aproksymowany jest za pomocą naturalnych kubicznych funkcji sklejanych:

* oś czasu dzielona jest węzłami na podprzedziały, w których dopasowywane są wielomiany trzeciego stopnia sklejone z zachowaniem ciągłości funkcji oraz pierwszej i drugiej pochodnej,
* ograniczona liczba stopni swobody zapobiega nadmiernemu dopasowaniu do pojedynczych sezonów grypowych, pozwalając krzywej podążać wyłącznie za zmianami wieloletnimi.

Wraz z wyrazem wolnym $\beta_0$ składowa trendu ma postać:

$$
T_t = \beta_0 + \sum_{j=1}^{6} \beta_j B_j(t).
$$

### 2.2. Składnik sezonowy – harmoniczne Fouriera

Cykl roczny modelowany jest globalnie na całej próbie za pomocą dwóch pierwszych par harmonicznych Fouriera:

$$
S_t = \alpha_1 \cos\!\left(\frac{2\pi t}{P}\right) + \gamma_1 \sin\!\left(\frac{2\pi t}{P}\right) + \alpha_2 \cos\!\left(\frac{4\pi t}{P}\right) + \gamma_2 \sin\!\left(\frac{4\pi t}{P}\right).
$$

* Pierwsza harmoniczna ($k = 1$, okres $P \approx 52{,}18$ tyg.) opisuje podstawową falę roczną; połączenie $\cos$ i $\sin$ umożliwia liniowe dopasowanie zarówno amplitudy, jak i przesunięcia fazowego cyklu.
* Druga harmoniczna ($k = 2$, okres $P / 2 \approx 26{,}09$ tyg.) pozwala oddać asymetrię przebiegu rocznego (ostrzejszy szczyt zimowy i łagodniejsze, szersze minimum letnie).
* Wartość $P = 52{,}1775$ uwzględnia lata przestępne ($365{,}2425 / 7$), co zapobiega narastającemu przesunięciu fazy w szeregach obejmujących ponad dwie dekady.

---

## 3. Sformułowanie macierzowe i estymacja OLS

### 3.1. Macierz planu

Zbierając wszystkie funkcje bazowe dla $t = 0, \dots, N-1$, tworzymy macierz planu $\mathbf{M} \in \mathbb{R}^{N \times (1 + p + 4)}$:

$$
\mathbf{M} = \begin{bmatrix}
1 & B_1(0) & \dots & B_p(0) & \cos(0) & \sin(0) & \cos(0) & \sin(0) \\
1 & B_1(1) & \dots & B_p(1) & \cos\!\left(\frac{2\pi \cdot 1}{P}\right) & \sin\!\left(\frac{2\pi \cdot 1}{P}\right) & \cos\!\left(\frac{4\pi \cdot 1}{P}\right) & \sin\!\left(\frac{4\pi \cdot 1}{P}\right) \\
\vdots & \vdots & \ddots & \vdots & \vdots & \vdots & \vdots & \vdots \\
1 & B_1(N-1) & \dots & B_p(N-1) & \cos\!\left(\frac{2\pi (N-1)}{P}\right) & \sin\!\left(\frac{2\pi (N-1)}{P}\right) & \cos\!\left(\frac{4\pi (N-1)}{P}\right) & \sin\!\left(\frac{4\pi (N-1)}{P}\right)
\end{bmatrix}.
$$

Wektor parametrów ma postać $\boldsymbol{\beta} = (\beta_0, \beta_1, \dots, \beta_p, \alpha_1, \gamma_1, \alpha_2, \gamma_2)^\top \in \mathbb{R}^{1 + p + 4}$, a równanie modelu przyjmuje formę:

$$
\mathbf{y} = \mathbf{M}\boldsymbol{\beta} + \mathbf{e}.
$$

### 3.2. Kryterium najmniejszych kwadratów ($L_2$)

Estymator OLS minimalizuje sumę kwadratów reszt:

$$
\hat{\boldsymbol{\beta}} = \arg\min_{\boldsymbol{\beta}} \|\mathbf{y} - \mathbf{M}\boldsymbol{\beta}\|_2^2 = \arg\min_{\boldsymbol{\beta}} \sum_{t=0}^{N-1} \big(y_t - \mathbf{m}_t^\top \boldsymbol{\beta}\big)^2.
$$

Gdy macierz $\mathbf{M}$ ma pełny rząd kolumnowy, rozwiązanie jest jednoznaczne i dane równaniami normalnymi Gaussa:

$$
\hat{\boldsymbol{\beta}} = (\mathbf{M}^\top \mathbf{M})^{-1} \mathbf{M}^\top \mathbf{y}.
$$

W implementacji zamiast jawnego odwracania macierzy $\mathbf{M}^\top \mathbf{M}$ wykorzystuje się dekompozycję SVD realizowaną przez funkcję `np.linalg.lstsq`, co zapewnia wyższą stabilność numeryczną.

### 3.3. Wyznaczenie składowych i reszt

Po wyestymowaniu $\hat{\boldsymbol{\beta}}$ otrzymujemy:

* dopasowaną linię bazową,
* składową trendu,
* składową sezonową,
* wektor reszt.


---

## 4. Parametry i ich dobór

| Parametr | Wartość domyślna | Znaczenie i uzasadnienie |
|---|---|---|
| `df_trend` | `6` | Liczba stopni swobody naturalnego splajnu trendu; wystarczająca do oddania zmian wieloletnich w okresie ~24 lat, a jednocześnie zbyt mała, by wchłaniać kilkutygodniowe fale epidemiczne |
| `period` | `52.1775` | Średnia liczba tygodni w roku ($365{,}2425 / 7$), zapewniająca brak dryfu fazy sezonowej |
| `K` | `2`  | Para harmonicznych ($2\pi t / P$ oraz $4\pi t / P$), pozwalająca modelować niesymetryczny kształt sezonu zimowo-letniego |
| `return_components` | `False` | Gdy `True`, zwraca krotkę `(Y_hat, trend, seasonality)` zamiast samego wektora `Y_hat` |

---

## 5. Właściwości i ograniczenia

* **Szybkość i jednoznaczność:** problem ma rozwiązanie w postaci zamkniętej, dzięki czemu obliczenia są niemal natychmiastowe i w pełni powtarzalne.
* **Brak odporności na anomalie:** kwadratowa funkcja straty przypisuje skrajnym obserwacjom nieproporcjonalnie dużą wagę. Silne fale nadmiarowej umieralności lokalnie podciągają końcowe funkcje bazowe splajnu w górę, zawyżając linię bazową i zaniżając szacowaną nadwyżkę zgonów.
* **Zróżnicowana podatność składowych:** składowa sezonowa szacowana jest globalnie na całym okresie, dzięki czemu jest znacznie bardziej stabilna niż lokalnie dopasowywany splajn trendu.

---

## 6. Literatura

* Hastie, T., Tibshirani, R., Friedman, J. (2009). *The Elements of Statistical Learning* (wyd. 2). Springer.
