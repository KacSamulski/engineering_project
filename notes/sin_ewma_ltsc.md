# sin-EWMA LTSC – opis metody w kontekście danych STMF (Polska)

---

## 1. Cel metody

LTSC (*Long-Term Seasonal Component*) to **wolnozmienna część szeregu**: długoterminowy trend + regularny cykl roczny. W naszym projekcie LTSC pełni rolę **linii bazowej śmiertelności** – tego, ile zgonów „powinno” być w danym tygodniu, gdyby nie działo się nic nadzwyczajnego. Wszystko powyżej tej linii to **nadwyżkowa śmiertelność** (epidemie grypy, fale upałów, COVID-19):

$$
\text{Excess}_t = \frac{P_t}{LTSC_t} - 1
$$

Metoda sin-EWMA rozkłada LTSC na dwie części:

$$
LTSC_t = \underbrace{S_t}_{\text{część parametryczna: trend + sezon}} + \underbrace{T_t}_{\text{część stochastyczna: powolny dryf}}
$$

- $S_t$ – deterministyczna funkcja czasu (regresja z sinusami i cosinusami),
- $T_t$ – wygładzone wykładniczo reszty, które łapią to, czego prosta funkcja nie opisze (np. zmiany tempa trendu).

W literaturze  część $S_t$ jest znana jako **model Serflinga** (Serfling, 1963) – standard używany m.in. przez CDC i EuroMOMO do szacowania nadwyżkowej śmiertelności.

---

## 2. Dane

Źródło: **Short-Term Mortality Fluctuations (STMF)**, Human Mortality Database, plik `data/POLstmfout.csv`.

| Cecha | Wartość |
|---|---|
| Kraj | Polska (`POL`) |
| Zakres | 2000, tydz. 1 – 2026, tydz. 27 |
| Częstotliwość | **tygodniowa** (ISO); lata z 53 tygodniami: 2004, 2009, 2015, 2020 |
| Liczba obserwacji | 1383 tygodnie **na każdą płeć** (`m`, `f`, `b` = obie) → 4149 wierszy |
| Kolumny liczbowe | `0-14`, `15-64`, `65-74`, `75-84`, `85+`, `Total` – liczby zgonów |
| Kolumny `*.1` | te same grupy, ale jako **współczynniki zgonów** (w ujęciu rocznym) |

Przykład: `Total.1` dla obu płci ma średnią ≈ 0.0103 (≈ 1,03% populacji rocznie), min ≈ 0.0082, max ≈ 0.0221 (jesień 2020).

### Konsekwencje dla metody

1. **Jeden szereg = jedna płeć × jedna grupa wiekowa.** Plik zawiera trzy wiersze na każdy tydzień (m, f, b). Przed estymacją trzeba wybrać jedną płeć i posortować po `(Year, Week)`. Inaczej indeks czasu $t$ traci sens.
2. **Okres roczny w tygodniach:** $\;p = 365.2425 / 7 \approx 52.18$. Używamy indeksu kolejnych tygodni $t = 0, 1, \dots, N-1$, a nie `Year + Week/52`. Dzięki temu tydzień 53 nie nakłada się na tydzień 1 kolejnego roku.
3. **Współczynniki (`*.1`) zamiast liczb zgonów.** Współczynniki są niezależne od zmian liczebności populacji. Na liczbach zgonów trend mieszałby demografię z ryzykiem.
4. **Skala logarytmiczna.** Sezonowość śmiertelności jest *multiplikatywna*: zimą umiera ~18% więcej osób niż latem, niezależnie od poziomu. Dlatego modelujemy $y_t = \log P_t$.

---

## 3. Krok 1 – część parametryczna $S_t$ (model Serflinga)

### 3.1. Model

$$
S_t = \beta_0 + \beta_1 \frac{t}{p} + \sum_{k=1}^{K} \Big[ a_k \sin\!\Big(\frac{2\pi k t}{p}\Big) + b_k \cos\!\Big(\frac{2\pi k t}{p}\Big) \Big]
$$

- $\beta_0$ – poziom bazowy (w skali log),
- $\beta_1$ – **trend liniowy na rok** (dzielimy $t$ przez $p$, żeby współczynnik był „na rok”, a macierz dobrze uwarunkowana),
- $k = 1$ – podstawowy cykl roczny,
- $k = 2$ – druga harmoniczna (okres ~26 tygodni). Pozwala zrobić zimowy szczyt **ostrzejszym**, a letni dołek **płaskim**, czego pojedyncza sinusoida nie potrafi.

### 3.2. Dlaczego sin + cos zamiast $A\sin(\omega t + \varphi)$

Z tożsamości trygonometrycznej:

$$
A \sin(\omega t + \varphi) = \underbrace{A\cos\varphi}_{a}\,\sin(\omega t) + \underbrace{A\sin\varphi}_{b}\,\cos(\omega t)
$$

Model staje się więc **liniowy w parametrach**. Zamiast nieliniowego dopasowania (`curve_fit`, które wymaga punktu startowego i może nie zbiec) wystarcza zwykła regresja metodą najmniejszych kwadratów. Amplitudę i fazę odzyskujemy jako:

$$
A_k = \sqrt{a_k^2 + b_k^2}, \qquad \varphi_k = \operatorname{atan2}(b_k, a_k)
$$

### 3.3. Odporność – IRLS z wagami Tukeya

Zwykłe MNK traktuje każdy tydzień tak samo, więc fale COVID **podciągają** linię bazową do góry i część nadwyżki „znika”. Dlatego stosujemy **iteracyjnie ważone MNK** (IRLS, *Iteratively Reweighted Least Squares*):

1. Dopasuj zwykłe MNK, policz reszty $r_t = y_t - \hat S_t$.
2. Oszacuj odporną skalę reszt (MAD):
   $$\hat\sigma = 1.4826 \cdot \operatorname{median}\big|r_t - \operatorname{median}(r)\big|$$
3. Policz wagi *bisquare* Tukeya, gdzie $u_t = r_t / (c\,\hat\sigma)$, $c = 4.685$:
   $$w_t = \begin{cases} (1 - u_t^2)^2 & |u_t| < 1 \\ 0 & |u_t| \ge 1 \end{cases}$$
4. Dopasuj ważone MNK z wagami $w_t$ i wróć do kroku 2, aż współczynniki przestaną się zmieniać.

Tygodnie z ekstremalną nadwyżką dostają **wagę 0**, czyli w ogóle nie wpływają na linię bazową. Tygodnie lekko odstające są tylko częściowo osłabione. Stała $c = 4.685$ to klasyczny wybór dający 95% efektywności przy danych normalnych.

### 3.4. Wyniki na naszych danych (`Total.1`, obie płcie, skala log, $K=2$)

| | MNK (nieodporne) | IRLS (odporne) |
|---|---|---|
| Poziom bazowy $e^{\beta_0}$ | 0.00908 | 0.00915 |
| Trend $\beta_1$ (log / rok) | +0.88% rocznie | **+0.70% rocznie** |
| Amplituda 1. harmonicznej $A_1$ | 0.096 | 0.080 |
| Amplituda 2. harmonicznej $A_2$ | 0.007 | 0.010 |
| Szczyt sezonu | tydzień 4 | **tydzień 5** (koniec stycznia / początek lutego) |
| Dołek sezonu | tydzień 30 | **tydzień 29** (koniec lipca) |
| Stosunek szczyt/dołek | 1.21 | **1.18** |

Interpretacja:
- **Zima vs lato:** w szczycie zimowym śmiertelność jest o ok. **18%** wyższa niż w dołku letnim.
- **Trend dodatni** (~0,7% rocznie) wynika ze **starzenia się populacji**. `Total.1` jest współczynnikiem surowym, niestandaryzowanym wiekiem. W grupach wiekowych (`65-74.1`, `85+.1` itd.) trend będzie inny, często ujemny (spadek ryzyka zgonu).
- Wersja nieodporna ma **zawyżoną amplitudę i trend**, bo „widzi” fale COVID (jesień 2020, wiosna 2021) jako część normalnej sezonowości i trendu.

**Które tygodnie IRLS całkowicie odrzucił (waga 0)?** 40 tygodni: 2020 – 12, **2021 – 22**, 2022 – 4, 2000 – 2. Średnia waga w 2021 r. wynosi tylko 0.34 (dla porównania w 2019 r. 0.93). Metoda **sama**, bez ręcznego wskazywania, zidentyfikowała okres pandemii jako anomalię.

Dopasowanie: $R^2$ samej części $S_t$ w latach 2010–2019 wynosi 0.61 dla $K=1$ i **0.63 dla $K=2$**. Resztę zmienności stanowią sezony grypowe o różnym nasileniu i szum. Tak ma być, bo to właśnie anomalie, które chcemy wykrywać.

---

## 4. Krok 2 – część stochastyczna $T_t$ (EWMA)

### 4.1. Po co?

$S_t$ zakłada trend **dokładnie liniowy** i sezon **identyczny co roku** przez 26 lat. W rzeczywistości tempo zmian śmiertelności się zmienia (np. inne w latach 2000–2010 niż 2010–2019). EWMA reszt pozwala linii bazowej powoli „dryfować” za danymi.

### 4.2. Reszty i ich przycięcie (winsoryzacja)

$$
R_t = y_t - S_t, \qquad \tilde R_t = \operatorname{clip}\big(R_t,\; m - 2.5\hat\sigma,\; m + 2.5\hat\sigma\big)
$$

gdzie $m$ to mediana, a $\hat\sigma$ to MAD reszt. Przycięcie jest kluczowe, bo bez niego tydzień 45/2020 (reszta ≈ +0.67 w skali log, czyli prawie dwukrotność normy) przesunąłby trend na wiele miesięcy.

### 4.3. Wygładzanie wykładnicze

Klasyczna EWMA:

$$
T_t = \lambda \tilde R_t + (1 - \lambda) T_{t-1}, \qquad \lambda = \frac{2}{\text{span} + 1}
$$

Waga obserwacji sprzed $j$ tygodni maleje jak $(1-\lambda)^j$. **Okres półtrwania** wag to $h = \ln 0.5 / \ln(1-\lambda)$:

| `span` | $\lambda$ | półtrwanie | komentarz |
|---|---|---|---|
| 30 (obecnie) | 0.065 | ~10 tygodni | za krótko: EWMA podąża za sezonem grypowym i częściowo za cyklem rocznym |
| **104** (propozycja) | 0.019 | **~36 tygodni** | ~2 lata danych, gładki trend, nie reaguje na pojedyncze sezony |

### 4.4. EWMA dwustronna

Zwykła EWMA patrzy tylko wstecz, więc trend jest **opóźniony** (przy span = 104 o kilkadziesiąt tygodni). Do prognozy w czasie rzeczywistym to nieuniknione, ale my robimy **analizę retrospektywną**: znamy cały szereg. Dlatego liczymy EWMA w przód i w tył i uśredniamy:

$$
T_t = \tfrac12\big(T_t^{\rightarrow} + T_t^{\leftarrow}\big)
$$

Daje to filtr symetryczny bez przesunięcia fazowego. Używamy `adjust=True` (pandas normalizuje wagi na początku szeregu), co ogranicza efekt brzegowy.

---

## 5. Krok 3 – złożenie

$$
\log LTSC_t = S_t + T_t \quad\Longrightarrow\quad LTSC_t = \exp(S_t + T_t)
$$

Nadwyżkowa śmiertelność (względna i w liczbach zgonów):

$$
\text{Excess}_t = \frac{P_t}{LTSC_t} - 1, \qquad
D^{\text{excess}}_t = D_t \Big(1 - \frac{1}{1 + \text{Excess}_t}\Big) = D_t - \hat D_t
$$

gdzie $D_t$ to kolumna `Total` (liczba zgonów).

---

## 6. Wyniki – nadwyżkowa śmiertelność w Polsce

### 6.1. Średnia roczna nadwyżka (odporna vs nieodporna wersja metody)

| Rok | odporna (IRLS + winsoryzacja) | nieodporna (MNK, bez przycięcia) |
|---|---|---|
| 2019 | −1.0% | −3.1% |
| 2020 | **+12.0%** | +5.2% |
| 2021 | **+19.2%** | +10.5% |
| 2022 | +4.6% | +0.1% |
| 2023 | −1.6% | −3.3% |

Wersja nieodporna **zaniża nadwyżkę pandemiczną mniej więcej o połowę**, a lata „normalne” (2019, 2023) wychodzą jej sztucznie poniżej zera. To najlepszy argument za odpornymi metodami w tej pracy.

### 6.2. Tygodnie z największą nadwyżką

| Rok | Tydzień | Nadwyżka | Kontekst |
|---|---|---|---|
| 2020 | 45 | **+96%** | szczyt jesiennej fali COVID-19 |
| 2020 | 46 | +87% | |
| 2020 | 44 | +80% | |
| 2020 | 47 | +76% | |
| 2021 | 14 | +62% | wiosenna fala (wariant Alfa) |

### 6.3. Największe nadwyżki przed pandemią

| Rok | Tydzień | Nadwyżka | Prawdopodobna przyczyna |
|---|---|---|---|
| 2017 | 2 | +24% | sezon grypowy 2016/17 |
| 2010 | 28 | +23% | lipcowa fala upałów |
| 2018 | 10 | +21% | sezon grypowy 2017/18 |
| 2017 | 5 | +21% | sezon grypowy 2016/17 |

Metoda wykrywa więc nie tylko COVID, ale też **epidemie grypy i fale upałów**. To dokładnie te zdarzenia, które w `notes/pomysły_dalszego_kierunku.md` wskazaliśmy jako potencjalny przedmiot analizy (rozkłady szoków śmiertelności).

### 6.4. Łączna nadwyżka

Dla okresu 2020 tydz. 10 – 2022 tydz. 26 metoda szacuje ok. **157 tys. zgonów ponad linię bazową**. Wartość zależy od przyjętej linii bazowej. Porównanie tej liczby między metodami (sin-EWMA vs Wavelet LTSC vs inne) jest naturalnym eksperymentem do pracy.

---

## 7. Różnice względem obecnej implementacji w repozytorium

| Element | `baselines.py` (obecnie) | Propozycja | Skutek obecnej wersji |
|---|---|---|---|
| Okres | 365.25 | 52.18 | sinusoida ma okres ~7 lat zamiast roku, $R^2$ = 0.02 |
| Dane wejściowe | przeplatane płcie m/f/b | jedna płeć | szereg nie jest szeregiem czasowym |
| Sezonowość | NLS, 1 sinusoida, stała | MNK: trend + 2 harmoniczne | brak trendu, wrażliwość na `p0` |
| Odporność | brak | IRLS (Tukey) + winsoryzacja | COVID zawyża linię bazową |
| Skala | liniowa | log | sezonowość addytywna zamiast multiplikatywnej |
| EWMA | jednostronna, span 30 | dwustronna, span 104 | trend opóźniony i „falujący” z sezonem |

---

## 8. Parametry i ich dobór

| Parametr | Domyślnie | Wpływ |
|---|---|---|
| `period` | 52.18 | długość roku w tygodniach – nie zmieniać |
| `n_harmonics` | 2 | 1 = klasyczny Serfling; 2 = lepszy kształt szczytu zimowego; >3 grozi dopasowaniem do szumu |
| `trend` | `True` | trend liniowy w $S_t$ |
| `log` | `True` | model multiplikatywny |
| `robust` | `True` | IRLS z wagami Tukeya |
| `c` (w IRLS) | 4.685 | mniejsze = agresywniejsze odrzucanie anomalii |
| `clip` | 2.5 | próg winsoryzacji reszt przed EWMA (w jednostkach MAD) |
| `span` | 104 | gładkość dryfu: większy = sztywniejsza linia bazowa |

---

## 9. Ograniczenia

- **Sezon identyczny co roku.** Amplituda i faza $S_t$ są stałe przez 26 lat. EWMA koryguje tylko poziom, nie kształt sezonu.
- **Efekty brzegowe.** Na początku i końcu szeregu (2000, 2026) EWMA ma mniej danych. Ostatnie miesiące interpretować ostrożnie.
- **Trend liniowy na 26 latach** to mocne założenie. Część krzywizny łapie EWMA.
- **Wybór parametrów** (`span`, `c`, `clip`) wpływa na szacowaną nadwyżkę. Warto pokazać analizę wrażliwości.
- **Długie anomalie.** Gdy anomalia trwa bardzo długo (2021: ponad połowa tygodni odrzucona), odporność ma granice. Przy jeszcze dłuższym kryzysie metoda zaczęłaby go traktować jako „nową normę”.

---

## 10. Literatura

- Serfling, R. E. (1963). *Methods for current statistical analysis of excess pneumonia-influenza deaths.* Public Health Reports, 78(6), 494–506.
- Weron, R. (2006). *Modeling and Forecasting Electricity Loads and Prices.* Wiley – źródło podziału na LTSC/STSC i metod filtrowania.
- Huber, P. J., Ronchetti, E. M. (2009). *Robust Statistics.* Wiley – estymatory M, IRLS, wagi Tukeya.
- Human Mortality Database – *STMF: Methods Protocol* (`data/STMFNote.pdf`, `data/STMFmetadata.pdf`).
- EuroMOMO – metodologia szacowania nadwyżkowej śmiertelności (euromomo.eu).
