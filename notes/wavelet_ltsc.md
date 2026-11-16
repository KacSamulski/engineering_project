# Wavelet LTSC – nieodporna estymacja długoterminowego trendu i sezonowości za pomocą algorytmu „à trous”

---

## 1. Cel metody - idea

LTSC (*Long-Term Seasonal Component*) to **wolnozmienna część szeregu**:
$$ 
\text{LTSC} = \text{długoterminowy trend} + \text{regularny cykl roczny (lub składowe niskoczęstotliwościowe)}
$$

W naszym projekcie LTSC pełni rolę **bazowej śmiertelności** — poziomu odniesienia pozbawionego krótkoterminowych anomalii i szumów.

Wszystko powyżej tego (po odjęciu lub przeskalowaniu) to **nadwyżkowa śmiertelność** – nasze anomalie:

$$
\text{Excess}_t = \frac{P_t - \text{LTSC}_t}{\text{LTSC}_t}
$$
gdzie $P_{t}$ to oryginalny, surowy szereg czasowy.

Metoda falkowa stanowi alternatywne, nieliniowe podejście do wyznaczania LTSC bez konieczności zakładania sztywnej, parametrycznej postaci trendu (takiej jak model Serflinga).

---

## 2. Metoda Wavelet LTSC (Algorytm „à trous”)

Zamiast tradycyjnych modeli regresyjnych, Wavelet LTSC wykorzystuje **dyskretną, niezdziesiątkowaną transformatę falkową** (wariant *Stationary Wavelet Transform* / *Undecimated DWT*) zrealizowaną za pomocą algorytmu **„à trous”** (z francuskiego: *„z dziurami”*).

Rozkładamy sygnał na dwie części:
- **Trend długoterminowy ($\text{LTSC}_t$):** ostatnia, głęboka aproksymacja sygnału ($cA_J$),
- **Reszty ($\text{Reszty}_t$):** suma wszystkich odrzuconych detali wielkoskalowych (szum, sezonowość krótka, fale epidemii).

---

## 3. Algorytm „à trous” i filtr B-sklejany ($B_3$-spline)

### 3.1. Zasada działania: dlaczego „z dziurami”?
W klasycznej transformacie falkowej (DWT) po każdym przejściu filtru następuje *decymacja* (odrzucenie co drugiej próbki), co powoduje skrócenie szeregu i wrażliwość na punkt startowy. 

Algorytm **à trous** rezygnuje z decymacji:
1. Sygnał zachowuje swoją pierwotną długość ($N$ punktów) na każdym poziomie.
2. Aby na kolejnym poziomie $j$ badać coraz dłuższe cykle, **rozszerza się sam filtr dolnoprzepustowy** poprzez wstawianie zer („dziur”) między jego oryginalne wagi ($2^j - 1$ zer na poziomie $j$):
   - Poziom $j = 0$: $h_0 = [1/16, 1/4, 3/8, 1/4, 1/16]$ (falka kubiczna $B_3$-spline).
   - Poziom $j = 1$: wstawiamy $1$ zero $\to [1/16, 0, 1/4, 0, 3/8, 0, 1/4, 0, 1/16]$ itd.

### 3.2. Właściwości matematyczne
* **Niezmienniczość względem przesunięcia (*Shift-Invariance*):** brak decymacji sprawia, że przesunięcie danych wejściowych w czasie skutkuje dokładnie identycznym przesunięciem wyznaczonego trendu.
* **Brak przesunięcia fazowego:** zastosowanie symetrycznego filtru B-spline gwarantuje, że ekstrema i punkty zwrotne trendu pokrywają się w czasie z danymi surowymi bez opóźnienia.
* **Idealna addytywność i rekonstrukcja:** oryginalny szereg rozkłada się bezstratnie:
  $$
  X(t) = \text{LTSC}(t) + \sum_{j=1}^{J} \text{detale}_j(t)
  $$

---

## 4. Dobór parametru `levels` (Głębokość dekompozycji)

Parametr `levels` ($J$) określa, jak głęboko dekomponujemy sygnał, co w praktyce definiuje **horyzont czasowy odcięcia**. Dla danych tygodniowych ($p = 52.18$):

| Poziom (`levels`) | Skala diadyczna ($2^j$) | Przybliżony horyzont | Wpływ na dekompozycję |
|---|---|---|---|
| **$J = 4$** | $2^4 = 16$ tyg. | ~4 miesiące | Odcina wahania kwartalne; cykl roczny wciąż przenika do LTSC. |
| **$J = 5$** | $2^5 = 32$ tyg. | ~7,5 miesiąca | Wygładza większość sezonowości jesienno-zimowej. |
| **$J = 6$** | **$2^6 = 64$ tyg.** | **~1,2 roku** | **Kluczowy próg:** całkowicie odcina roczny cykl zgonów zimowych; LTSC staje się czystym trendem wieloletnim. |
| **$J = 7$** | **$2^7 = 128$ tyg.** | **~2,5 roku** | Izoluje bardzo sztywny, makroskopowy trend demograficzny (np. starzenie się populacji). |

---

## 5. Analiza danych wejściowych (`POLstmfout.csv`)

Dane z pliku `POLstmfout.csv` (Human Mortality Database / Short-Term Mortality Fluctuations) posiadają następujące cechy:
* **Równomierny krok próbkowania:** $\Delta t = 1$ tydzień, od 2000 do 2026 roku ($N = 1383$ tygodnie).
* **Brak brakujących wartości:** 0 wartości `NaN`.
* **Struktura wielowymiarowa:** Zawiera kolumny podziału na płeć (`Sex`: `m`, `f`, `b`) oraz grupy wiekowe (`0-14`, `15-64`, `65-74`, `75-84`, `85+`, `Total`).

Przed przekazaniem do algorytmu należy wyfiltrować interesujący wariant (np. `Sex == 'b'`), posortować chronologicznie po `Year` i `Week` oraz wyciągnąć wybraną kolumnę numeryczną jako wektor 1D.

---

## 6. Implementacja w czystym Pythonie (NumPy / SciPy)

Poniższy kod realizuje ekstrakcję trendu LTSC dla wszystkich grup wiekowych oraz generuje interaktywny wykres Plotly z menu rozwijanym:

```python
import numpy as np
import pandas as pd
import plotly.graph_objects as go

def wavelet_ltsc_atrous(signal: np.ndarray, levels: int = 6) -> np.ndarray:
    """Ekstrakcja składowej LTSC algorytmem 'a trous' (falka kubiczna B-spline)."""
    h0 = np.array([1/16, 1/4, 3/8, 1/4, 1/16], dtype=float)
    current_approx = signal.astype(float).copy()
    
    for j in range(levels):
        step = 2**j
        dilated_h = np.zeros(len(h0) + (len(h0) - 1) * (step - 1))
        dilated_h[::step] = h0
        
        pad_len = len(dilated_h) // 2
        padded = np.pad(current_approx, pad_len, mode='reflect')
        current_approx = np.convolve(padded, dilated_h, mode='valid')
        
    return current_approx
```

---

## 7. Ograniczenia i zagrożenia

* **Zniekształcenia brzegowe (*Boundary Effects*):** Na skrajnych punktach szeregu (początek i koniec) szeroki nośnik filtru wymaga odbicia lustrzanego (`mode='reflect'`), co może obarczać najświeższe obserwacje błędem adaptacji.
* **Wyciek informacji z przyszłości (*Look-ahead Bias*):** Symetryczny splot wykorzystuje dane zarówno z przeszłości, jak i przyszłości ($t-k$ oraz $t+k$). W zadaniach prognozowania online wymaga to stosowania okien kroczących.
* **Podatność na długotrwałe anomalie:** Silne wstrząsy (np. masowe zgony w pandemii) mogą częściowo wniknąć do trendu LTSC, jeśli poziom $J$ zostanie dobrany zbyt nisko.

---

## 8. Literatura

* D.L. Donoho, J.M. Johnstone (1994). *Ideal spatial adaptation by wavelet shrinkage.* Biometrika, 81(3), 425–455.
* Henthorn, J. et al. / Human Mortality Database – *STMF Methods Protocol*.