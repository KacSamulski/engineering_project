# sin-EWMA LTSC – nieodporna estymacja długoterminowego trendu i sezonowości

---

## 1. Cel metody - idea

LTSC (*Long-Term Seasonal Component*) to **wolnozmienna część szeregu**:
 $$ 
\log{\text{LTSC}} = \text{długoterminowy trend} + \text{regularny cykl roczny}
$$

W naszym projekcie LTSC pełni rolę **bazowej śmiertelności**  - bez anomalii

Wszystko powyżej tego to **nadwyżkowa śmiertelność** - nasze anomalie:

$$
\text{Excess}_t = \frac{P_t - LTSC_t}{LTSC_t}
$$
, gdzie $P_{t}$ to oryginalny szereg czasowy 


Do tego samego służy metoda z wykorzystaniem waveletów.

## 2. Metoda sin-EWMA

Metoda sin-EWMA rozkłada LTSC na dwie części:

$$
\log{LTSC_t} = \underbrace{S_t}_{\text{część parametryczna: trend + sezon}} + \underbrace{T_t}_{\text{część stochastyczna: powolny dryf}}
$$

- $S_t$ – deterministyczna funkcja czasu (regresja z sinusami i cosinusami),
- $T_t$ – wygładzone wykładniczo reszty (np. zmiany tempa trendu).

Do opisu $S_t$ wykorzystamy  **model Serflinga**

UWAGA:
Zamiast samych wskaźników śmiertelności będziemy operować na logartymach. Ma to sens, bo np. sezonowość nie jest stałym "narzutem" na bazową śmiertelność tylko skaluje się z nią. Stąd multiplikatywność z logarytmu.


## 3. Pierwszy element – część parametryczna $S_t$ (model Serflinga)

Ten artykuł dobrze to tłumaczy: https://kmcconeghy.github.io/flumodelr/articles/04-serfling.html

Poniżej jednak macie konretnie dla naszego przypadku.

### 3.1. Model Serflinga

$$
S_t = \beta_0 + \beta_1 \frac{t}{p} + \sum_{k=1}^{K} \Big[ a_k \sin\!\Big(\frac{2\pi k t}{p}\Big) + b_k \cos\!\Big(\frac{2\pi k t}{p}\Big) \Big]
$$

- $\beta_0$ – poziom bazowy (w skali log),
- $\beta_1$ – **trend liniowy na rok** (dzielimy $t$ przez $p$, żeby współczynnik był „na rok”, a macierz dobrze uwarunkowana),

Wybór K definiuje ilu "harmonicznych" chcemy się doszukać w danych.
-  $K = 1$ – podstawowy cykl roczny,
- $K = 2$ – druga harmoniczna.

Wybierzemy $K=2$ tzw. "With semi-annual Fourier term" bo pozwala osobno modelować intensywność sezonowości letniej i zimowej, które nie są sobie równe.

Czyli model nasz wygląda:
$$
S_t = \beta_0 + \beta_1 \frac{t}{p} + a_1 \sin\!\Big(\frac{2\pi t}{p}\Big) + b_1 \cos\!\Big(\frac{2\pi t}{p}\Big)+ a_2 \sin\!\Big(\frac{4\pi t}{p}\Big) + b_2 \cos\!\Big(\frac{4\pi t}{p}\Big)
$$


### 3.2. Estymacja współczynników (nieodporna)


Cel: Szukamy współczynników
$$ 
\theta = (\beta_0, \beta_1, a_1, b_1, a_2, b_2)^\top 
$$
tak, aby $S_t$ opisywało typowy poziom i sezonowość śmiertelności. W tej najprostszej wersji epidemie też wpływają na dopasowanie.
Model zapisujemy jako

 $$
 y_t = \log P_t = x_t^\top \theta + r_t,
$$
gdzie
$
  x_t = \left(1,\ \frac{t}{p},\ \sin\frac{2\pi t}{p},\ \cos\frac{2\pi t}{p},\
  \sin\frac{4\pi t}{p},\ \cos\frac{4\pi t}{p}\right)^{\!\top},
$
a $r_t$ to reszta z tygodnia $t$.

Zadanie: wyznaczenie dopowiednich współczynników.

W tej metodzie będziemy w tym miejscu wykorzystywać wagi tukeya i inne sposoby, aby zrobić ją odporną. Na ten moment i dla zrozumienia samego sin-ewma wykorzystamy do wyznaczenia współczynników metodę najmniejszych kwadratów.

Zatem rozwiązujemy taki problem: 
$$
\hat\theta = \arg\min_\theta \sum_t \big(y_t - x_t\theta\big)^2 .
$$

A z tego możemy obliczyć 

- $\hat{S_t} = x_t \hat\theta$  <-- wartości z modelu
- $r_t = y_t - \hat{S_t}$ <-- reszty

Te wartości przydadzą się do drugiego elemntu.

---

## 4. Drugi element – część stochastyczna $T_t$ (EWMA)

### 4.1. Po co?

$S_t$ zakłada trend **dokładnie liniowy** i sezon **identyczny co roku**. W rzeczywistości tempo zmian śmiertelności się zmienia (np. inne w latach 2000–2010 niż 2010–2019). 

EWMA (Exponentially weighted moving average) reszt opisuje tę dynamikę i pozwala linii bazowej powoli „dryfować” za danymi.

### 4.2. Wygładzanie wykładnicze

Punktem wyjścia są reszty z części parametrycznej (sekcja 3.2):

$$
r_t = y_t - \hat{S_t}
$$

Wygładzamy je wykładniczo ważoną średnią kroczącą (EWMA), liczoną rekurencyjnie od pierwszego tygodnia:

$$
T_1 = r_1, \qquad T_t = \lambda r_t + (1 - \lambda) T_{t-1}, \qquad \lambda = \frac{2}{\text{span} + 1}
$$

Wartość $T_t$ zależy tylko od bieżącego i wcześniejszych tygodni. Waga obserwacji sprzed $j$ tygodni maleje jak $(1-\lambda)^j$, więc nowsze reszty liczą się bardziej niż starsze.

### 4.3. Wybór parametru `span`

Parametr `span` określa, jak szybko linia bazowa reaguje na zmiany. Decyzję tej wartości oprzemy na dwóch wartościach:

**Okres półtrwania** wag to liczba tygodni, po której waga obserwacji spada o połowę

$$
(1-\lambda)^h = 0{,}5 \quad\Longrightarrow\quad h = \frac{\ln 0{,}5}{\ln(1-\lambda)}
$$
Mówi to o tym, jak szybko maleją wagi w czasie.

**Średnie opóźnienie** $T_t$ względem reszt to średni wiek reszt użytych w $T_t$, czyli średnia z $j$ ważona wagami EWMA:
$$
\sum_{j=0}^{\infty} j\,\lambda(1-\lambda)^j = \frac{1-\lambda}{\lambda} = \frac{\text{span} - 1}{2}
$$
| `span` | $\lambda$ | półtrwanie | średnie opóźnienie | komentarz |
|---|---|---|---|---|
| 30 | 0.065 | ~10 tygodni | ~15 tygodni | szybka reakcja, ale EWMA podąża za sezonami grypowymi i częściowo za cyklem rocznym |
| 104 | 0.019 | ~36 tygodni | ~52 tygodnie | gładszy dryf, ale wolniejsza reakcja na zmiany trendu |

### 4.4. Ograniczenia tej wersji

- **Reszty nie są przycinane.** Epidemie i fale COVID-19 w pełni wchodzą do $T_t$ i podnoszą linię bazową także przez kolejne tygodnie.
- **Trend jest opóźniony.** EWMA patrzy tylko wstecz, więc zmiany poziomu pojawiają się w $T_t$ z opóźnieniem.
- **Początek szeregu.** Start $T_1 = r_1$ daje pierwszej reszcie duży wpływ na pierwsze tygodnie.


## 5. Złożenie

Część parametryczną i dryf dodajemy w skali log, a potem wracamy do skali współczynników:

$$
\log LTSC_t = \hat{S_t} + T_t \quad\Longrightarrow\quad LTSC_t = \exp(\hat{S_t} + T_t)
$$

Nadwyżkowa śmiertelność (względna i w liczbach zgonów):

$$
\text{Excess}_t = \frac{P_t}{LTSC_t} - 1
$$


## 8. Parametry i ich dobór

| Parametr | Wartość | Wpływ |
|---|---|---|
| $p$ | 52.18 | długość roku w tygodniach; wynika z danych |
| $K$ | 2 | 1 = jeden cykl roczny; 2 = dodatkowa harmoniczna półroczna |
| `span` | 104 | większy = gładsza linia bazowa, ale większe opóźnienie; mniejszy = szybsza reakcja, ale silniejsze wchłanianie epidemii |


## 9. Ograniczenia

- **Brak odporności.** MNK i EWMA traktują anomalie jak zwykłe dane. Epidemie i fale COVID-19 podnoszą linię bazową, więc nadwyżka jest zaniżona.
- **Opóźnienie.** Jednostronna EWMA reaguje z opóźnieniem. Na początku szoku nadwyżka jest duża, a po jego końcu linia bazowa długo pozostaje podwyższona i pojawia się pozorny niedobór zgonów.
- **Zależność od `span`.** Łączna nadwyżka zmienia się wyraźnie zależnie od tego parametru, więc warto pokazywać analizę wrażliwości.
- **Sezon identyczny co roku.** Amplituda i faza $\hat{S_t}$ są stałe przez cały okres. EWMA koryguje poziom, ale nie kształt sezonu.
- **Trend liniowy na 26 latach** to mocne założenie. Część krzywizny przechodzi do $T_t$.
- **Początek szeregu.** Start $T_1 = r_1$ daje pierwszej reszcie duży wpływ na pierwsze tygodnie.
- **Współczynnik surowy.** `Total.1` nie jest standaryzowany wiekiem, więc trend miesza zmiany ryzyka zgonu ze starzeniem się populacji.

---

## 10. Literatura

- Serfling, R. E. (1963). *Methods for current statistical analysis of excess pneumonia-influenza deaths.* Public Health Reports, 78(6), 494–506.
- Weron, R. (2006). *Modeling and Forecasting Electricity Loads and Prices.* Wiley – źródło podziału na LTSC/STSC i metod filtrowania.
- Huber, P. J., Ronchetti, E. M. (2009). *Robust Statistics.* Wiley – estymatory M, IRLS, wagi Tukeya.
- Human Mortality Database – *STMF: Methods Protocol* (`data/STMFNote.pdf`, `data/STMFmetadata.pdf`).
- EuroMOMO – metodologia szacowania nadwyżkowej śmiertelności (euromomo.eu).
