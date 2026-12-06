# Dokumentacja metryk ewaluacyjnych (`metrics.py`)

Poniższe zestawienie opisuje wszystkie metryki zaimplementowane w module `metrics.py`, podzielone na trzy główne kategorie. W opisach przyjęto oznaczenia:
* $y_i$ (`true`) – wartości rzeczywiste (np. rzeczywisty *baseline* lub *excess*),
* $\hat{y}_i$ (`pred`) – wartości predykowane przez model,
* $e_i = \hat{y}_i - y_i$ – błąd predykcji w punkcie $i$,
* $n$ – liczba obserwacji.

---

## 1. Rekonstrukcja baseline'u (`baseline_estim_metrics`)

Metryki służące do ogólnej oceny dokładności odwzorowania linii bazowej (*baseline*).

### `mse` – Błąd średniokwadratowy (Mean Squared Error)
* **Wzór:** $\text{MSE} = \frac{1}{n} \sum_{i=1}^{n} (y_i - \hat{y}_i)^2$
* **Cel:** minimalizacja (`min`)
* **Opis:** Średnia z kwadratów błędów. Ze względu na podnoszenie różnic do kwadratu silnie karze duże odchylenia (wartości odstające).

### `rmse` – Pierwiastek błędu średniokwadratowego (Root Mean Squared Error)
* **Wzór:** $\text{RMSE} = \sqrt{\frac{1}{n} \sum_{i=1}^{n} (y_i - \hat{y}_i)^2}$
* **Cel:** minimalizacja (`min`)
* **Opis:** Pierwiastek z `mse`. Ma tę samą jednostkę co analizowane dane, co ułatwia interpretację skali typowego błędu, przy zachowaniu wrażliwości na duże błędy.

### `mae` – Średni błąd bezwzględny (Mean Absolute Error)
* **Wzór:** $\text{MAE} = \frac{1}{n} \sum_{i=1}^{n} |y_i - \hat{y}_i|$
* **Cel:** minimalizacja (`min`)
* **Opis:** Średnia z wartości bezwzględnych błędów. W przeciwieństwie do `mse` i `rmse` traktuje wszystkie błędy liniowo, dzięki czemu jest bardziej odporna na pojedyncze wartości odstające.

### `bias` – Średni bias kierunkowy (Obciążenie)
* **Wzór:** $\text{Bias} = \frac{1}{n} \sum_{i=1}^{n} (\hat{y}_i - y_i)$
* **Cel:** jak najbliżej $0$ (`zero`)
* **Opis:** Informuje o systematycznym przesunięciu predykcji. Wartość dodatnia oznacza tendencję modelu do zawyżania wyników, a ujemna – do ich zaniżania.

---

## 2. Estymacja nadwyżki / anomalii (`excess_estim_metrics`)

Metryki oceniające jakość estymacji w oknie występowania anomalii, definiowanym przez maskę $M = \{i : y_i > \text{anomaly\_threshold}\}$. Jeśli w danych nie ma punktów spełniających warunek maski, funkcje zwracają `NaN`.

### `cum_excess_error` – Błąd skumulowanego excessu
* **Wzór:** $\sum_{i \in M} (\hat{y}_i - y_i)$
* **Cel:** jak najbliżej $0$ (`zero`)
* **Opis:** Suma błędów predykcji w całym oknie anomalii. Pokazuje łączną bezwzględną różnicę (niedoszacowanie lub przeszacowanie) całkowitej objętości nadwyżki.

### `cum_excess_rel_error` – Względny błąd skumulowanego excessu (%)
* **Wzór:** $\frac{\sum_{i \in M} (\hat{y}_i - y_i)}{\sum_{i \in M} y_i} \cdot 100\%$
* **Cel:** jak najbliżej $0$ (`zero`)
* **Opis:** Procentowy odpowiednik `cum_excess_error`. Pozwala porównywać jakość estymacji między anomaliami o różnej skali.

### `peak_error` – Błąd w szczycie fali (Peak Error)
* **Wzór:** $\hat{y}_{t_{\text{peak}}} - y_{t_{\text{peak}}}$, gdzie $t_{\text{peak}} = \arg\max_i y_i$
* **Cel:** jak najbliżej $0$ (`zero`)
* **Opis:** Różnica między predykcją a wartością rzeczywistą dokładnie w punkcie maksymalnym (szczycie) rzeczywistej fali anomalii.

---

## 3. Porównanie z baseline'em i charakterystyka błędu (`base_comp_metrics`)

Metryki badające rozkład, stabilność oraz względną jakość błędów predykcji.

### `skill_score` – Wskaźnik jakości (Skill Score, SS)
* **Wzór:** $\text{SS} = 1 - \frac{\text{MSE}(\hat{y}, y)}{\text{MSE}(0, y)}$
* **Cel:** maksymalizacja (`max`, wartość idealna to $1$)
* **Opis:** Porównuje błąd średniokwadratowy modelu z błędem trywialnego modelu odniesienia przewidującego same zera. Wartość $1$ oznacza idealne dopasowanie, $0$ oznacza jakość równą modelowi zerowemu, a wartości ujemne – wynik gorszy od niego.

### `points_over_baseline` – Odsetek punktów powyżej baseline'u
* **Wzór:** $\frac{1}{n} \sum_{i=1}^{n} \mathbb{I}(\hat{y}_i > y_i)$
* **Cel:** jak najbliżej $0.5$ (`('target', 0.5)`)
* **Opis:** Ułamek obserwacji (w skali od $0$ do $1$), dla których predykcja jest wyższa niż wartość rzeczywista. Dla nieobciążonego modelu idealnie połowa punktów ($0.5$) powinna znajdować się powyżej linii bazowej.

### `error_std` – Odchylenie standardowe błędu
* **Wzór:** $\sigma(e) = \sqrt{\frac{1}{n} \sum_{i=1}^{n} (e_i - \bar{e})^2}$
* **Cel:** minimalizacja (`min`)
* **Opis:** Mierzy rozrzut błędów wokół ich średniej. Niska wartość świadczy o dużej powtarzalności (precyzji) błędów modelu, niezależnie od jego obciążenia (`bias`).

### `error_iqr` – Rozstęp międzykwartylowy błędu (IQR)
* **Wzór:** $\text{IQR}(e) = Q_3(e) - Q_1(e)$
* **Cel:** minimalizacja (`min`)
* **Opis:** Różnica między 75. a 25. percentylem błędów. Jest to odporna na wartości odstające miara rozrzutu środkowych 50% błędów predykcji.

### `error_stability` – Stabilność błędu w oknie ruchomym
* **Wzór:** $\frac{1}{n} \sum_{t=1}^{n} \sigma_{\text{window}}(e, t)$ (domyślnie `window=4`)
* **Cel:** minimalizacja (`min`)
* **Opis:** Średnia z odchyleń standardowych błędu obliczanych w przesuwnym oknie czasowym. Mierzy lokalną zmienność błędu – niskie wartości oznaczają, że błąd nie ulega gwałtownym wahaniom z kroku na krok.

### `roughness_ratio` – Wskaźnik szorstkości (Roughness Ratio)
* **Wzór:** $\frac{\sigma(\hat{y} - y)}{\sigma(y)}$
* **Cel:** minimalizacja (`min`)
* **Opis:** Stosunek odchylenia standardowego błędu do odchylenia standardowego samego baseline'u. Pozwala ocenić, jak duży jest szum (rozrzut błędu) modelu w porównaniu z naturalną zmiennością danych rzeczywistych. Zwraca `NaN`, jeśli odchylenie standardowe baseline'u wynosi $0$.

---
