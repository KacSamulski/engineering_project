# Odporne Wavelet LTSC – estymacja długoterminowego trendu i sezonowości za pomocą algorytmu „à trous” i filtracji MAD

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

W standardowej, liniowej metodzie falkowej silne wstrząsy i anomalie (np. masowe zgony w okresie pandemii) potrafią „zagiąć” i pociągnąć za sobą krzywą gładkiego trendu. Dlatego wprowadzamy **odporną wersję (Robust Wavelet LTSC)**, która iteracyjnie neutralizuje outliery przed wyznaczeniem ostatecznej bazy.

---

## 2. Dlaczego wersja klasiczna nie występuje bez odporności?

* **Minimalizacja błędu średniokwadratowego (L2):** Standardowy splot opiera się na optymalizacji L2, w której każda wartość ekstremalna ma ogromną wagę i wyciąga filtr dolnoprzepustowy w stronę anomalii.
* **Brak mechanizmu odrzucenia wstrząsów:** Klasyczny algorytm traktuje nagłe kryzysy jako autentyczną część dynamiki sygnału, przez co LTSC traci charakter stabilnej bazy referencyjnej.

---

## 3. Odporny algorytm Wavelet LTSC (Robust à trous z MAD)

Aby uodpornić metodę, stosujemy **iteracyjną filtrację odporną**:
1. **Wstępna dekompozycja:** Wyznacza się standardowy trend LTSC metodą à trous na bieżącej (roboczej) kopii sygnału.
2. **Analiza reszt i MAD:** Oblicza się reszty $r_t = X_t - \text{LTSC}_t$ oraz wyznacza ich medianę i odporne odchylenie standardowe oparte na **MAD** (*Median Absolute Deviation*):
   $$\text{MAD} = \text{median}(|r_t - \text{median}(r)|)$$
   $$\sigma_{\text{MAD}} = 1.4826 \times \text{MAD}$$
3. **Detekcja i winsoryzacja outlierów:** Punkty przekraczające próg (np. $|r_t - \text{median}(r)| > k \cdot \sigma_{\text{MAD}}$, gdzie $k = 3.0$) są uznawane za wstrząsy i korygowane w sygnale roboczym do wartości oczekiwanej.
4. **Iteracja:** Procedura à trous powtarza się kilkukrotnie (np. `max_iter = 3`), aż trend LTSC całkowicie zignoruje skoki kryzysowe.

---

## 4. Implementacja w Pythonie (NumPy / SciPy)

Poniższy kod realizuje odporną ekstrakcję trendu LTSC z iteracyjnym usuwaniem outlierów metodą MAD:

```python
import numpy as np
import pandas as pd

def wavelet_ltsc(signal: np.ndarray, levels: int = 6, max_iter: int = 3, threshold_k: float = 3.0):
    """
    Odporna wersja algorytmu Wavelet LTSC (Robust à trous) z iteracyjnym usuwaniem outlierów (MAD).
    """
    h0 = np.array([1/16, 1/4, 3/8, 1/4, 1/16], dtype=float)
    signal_clean = signal.astype(float).copy()
    ltsc = None
    
    for iteration in range(max_iter):
        current_approx = signal_clean.copy()
        for j in range(levels):
            step = 2**j
            dilated_h = np.zeros(len(h0) + (len(h0) - 1) * (step - 1))
            dilated_h[::step] = h0
            pad_len = len(dilated_h) // 2
            padded = np.pad(current_approx, pad_len, mode='reflect')
            current_approx = np.convolve(padded, dilated_h, mode='valid')
        
        ltsc = current_approx
        residuals = signal - ltsc
        
        median_res = np.median(residuals)
        mad = np.median(np.abs(residuals - median_res))
        sigma_mad = 1.4826 * mad if mad > 0 else 1e-8
        
        outlier_mask = np.abs(residuals - median_res) > (threshold_k * sigma_mad)
        if not np.any(outlier_mask):
            break
            
        signal_clean[outlier_mask] = ltsc[outlier_mask] + median_res
        
    return ltsc, signal_clean
```

---

## 5. Dobór parametru `levels` (Głębokość dekompozycji)

Dla danych tygodniowych ($p = 52.18$):
* **$J = 4$ ($2^4 = 16$ tyg.):** Odcina wahania kwartalne.
* **$J = 5$ ($2^5 = 32$ tyg.):** Wygładza większość sezonowości zimowej.
* **$J = 6$ ($2^6 = 64$ tyg. / ~1,2 roku):** **Kluczowy próg** odcinający cykl roczny; LTSC staje się czystym trendem wieloletnim.
* **$J = 7$ ($2^7 = 128$ tyg. / ~2,5 roku):** Izoluje sztywny trend demograficzny.

---

## 6. Ograniczenia i zagrożenia

* **Zniekształcenia brzegowe (*Boundary Effects*):** Ekstrapolacja brzegów na krańcach szeregu (`mode='reflect'`) może obarczać najświeższe obserwacje błędem adaptacji.
* **Wybór progu $k$:** Zbyt niski próg MAD może odrzucić autentyczne, długotrwałe zmiany trendu jako outliery; zbyt wysoki przepuści wstrząsy do bazy.
* **Koszt obliczeniowy:** Iteracyjna pętla wymaga wielokrotnego splotu, co wydłuża czas wykonania przy masowej analizie wielu grup wiekowych.

---

## 7. Literatura

* D.L. Donoho, J.M. Johnstone (1994). *Ideal spatial adaptation by wavelet shrinkage.* Biometrika, 81(3), 425–455.
* P. J. Huber, E. M. Ronchetti (2009). *Robust Statistics.* Wiley – teoria estymatorów odpornych i miar MAD.