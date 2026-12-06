# Wavelet LTSC – estymacja długookresowej składowej sezonowej


## 1. Cel i idea metody

Metoda Wavelet LTSC służy do nieparametrycznego wyodrębnienia **długookresowej składowej sezonowej** (ang. *Long-Term Seasonal Component*, **LTSC**) szeregu tygodniowych współczynników lub liczb zgonów $P_t$, $t = 0, 1, \dots, N-1$. Podobnie jak w podejściu sin-EWMA, podział szeregu na składową długookresową (LTSC) i krótkookresową (STSC) wywodzi się z literatury dotyczącej modelowania cen energii elektrycznej (Weron, 2006). LTSC pełni rolę **linii bazowej** – poziomu umieralności oczekiwanego w nieobecności zdarzeń nadzwyczajnych – a względne odchylenie od niej definiuje **nadwyżkę umieralności**:

$$
\text{Excess}_t = \frac{P_t - LTSC_t}{LTSC_t} = \frac{P_t}{LTSC_t} - 1.
$$

W przeciwieństwie do metod parametrycznych (np. modelu Serflinga), które narzucają z góry globalną postać trendu i harmonicznych, metoda Wavelet LTSC wykorzystuje **wieloskalową dekompozycję falkową** w dziedzinie czasu i częstotliwości. Sygnał wejściowy rozkładany jest na gładką **aproksymację niskoczęstotliwościową** $c_J(t)$ (utożsamianą z LTSC) oraz zbiór pasm **detali** $w_1(t), \dots, w_J(t)$, skupiających wahania krótkookresowe, szum oraz cykle sezonowe o okresie krótszym niż przyjęty horyzont odcięcia:

$$
P_t = c_J(t) + \sum_{j=1}^{J} w_j(t).
$$

W implementacji zastosowano niezdziesiątkowaną dyskretną transformatę falkową w postaci **algorytmu *à trous*** z symetrycznym filtrem kubicznym $B_3$-spline. Zapewnia to niezmienniczość względem przesunięcia w czasie, brak przesunięcia fazowego oraz zachowanie dokładnej długości szeregu $N$ bez konieczności decymacji i interpolacji.

---

## 2. Specyfikacja modelu

### 2.1. Algorytm *à trous* i filtr $B_3$-spline

Klasyczna dyskretna transformata falkowa (DWT) po każdym etapie filtracji odrzuca co drugą próbkę (decymacja $2\downarrow$), co prowadzi do wrażliwości na wybór punktu początkowego (ang. *shift-variance*) oraz redukcji rozdzielczości czasowej aproksymacji. Algorytm ***à trous*** (fr. *„z dziurami”*) rezygnuje z decymacji sygnału – zamiast tego na każdym kolejnym poziomie skali $j = 0, 1, \dots, J-1$ rozszerza sam filtr dolnoprzepustowy poprzez wstawienie $2^j - 1$ zer pomiędzy jego sąsiednie współczynniki.

Jako filtr bazowy (funkcję skalującą na poziomie $j = 0$) przyjmuje się dyskretny, symetryczny filtr kubiczny $B_3$-spline o 5 wagach:

$$
h_0 = \left[\frac{1}{16},\ \frac{1}{4},\ \frac{3}{8},\ \frac{1}{4},\ \frac{1}{16}\right], \qquad \sum_{k=-2}^{2} h_0(k) = 1.
$$

Rozszerzony filtr $h^{(j)}$ na poziomie $j$ ma długość $L_j = 5 + 4(2^j - 1) = 4 \cdot 2^j + 1$ i przyjmuje niezerowe wartości wyłącznie w punktach oddalonych o krok $2^j$:

$$
h^{(j)}(m) = \begin{cases} h_0(k), & m = 2^j k,\quad k \in \{-2, -1, 0, 1, 2\}, \\ 0, & \text{w przeciwnym razie}. \end{cases}
$$

Wybór filtru $B_3$-spline wynika z czterech kluczowych własności:

* **Ścisła symetria:** $h_0(-k) = h_0(k)$, co gwarantuje **zerowe przesunięcie fazowe** – ekstrema i punkty zwrotne LTSC nie są opóźnione w czasie względem sygnału pierwotnego.
* **Gładkość ($C^2$):** kubiczna funkcja sklejana generuje gładką krzywą bazową bez ostrych załamań i oscylacji.
* **Zwarty nośnik:** zaledwie 5 niezerowych wag minimalizuje zasięg artefaktów brzegowych.
* **Zachowanie poziomu:** suma wag równa $1$ zapewnia brak systematycznego przesunięcia średniej szeregu.

### 2.2. Skala diadyczna i głębokość dekompozycji

Parametr głębokości dekompozycji $J$ (`levels`) określa liczbę kolejnych filtracji dolnoprzepustowych. Każde zwiększenie $J$ o $1$ podwaja zasięg czasowy filtru w skali diadycznej $2^J$ i obniża częstotliwość odcięcia o połowę. Dla danych tygodniowych (okres roku $p = 365{,}2425 / 7 \approx 52{,}18$ tyg.) dobór parametru $J$ decyduje o tym, czy cykl roczny pozostaje częścią LTSC, czy zostaje przeniesiony do detali:

| Poziom $J$ (`levels`) | Skala diadyczna $2^J$ [tyg.] | Przybliżony horyzont | Wpływ na dekompozycję |
|---|---|---|---|
| 3 | 8 | ~2 mies. | Odcina szum tygodniowy i wahania subkwartalne; silna sezonowość pozostaje w LTSC |
| 4 | 16 | ~4 mies. | Odcina wahania kwartalne; cykl roczny wciąż przenika do LTSC |
| 5 | 32 | ~7,5 mies. | Wygładza większość sezonowości jesienno-zimowej |
| 6 | 64 | ~1,2 roku | **Próg odcięcia cyklu rocznego:** całkowicie eliminuje sezonowość roczną; LTSC staje się gładkim trendem wieloletnim |
| 7 | 128 | ~2,5 roku | Izoluje sztywny, makroskopowy trend demograficzny |

Teoretyczne ograniczenie na głębokość dekompozycji wynika z długości szeregu $N$: $J \le \lfloor \log_2(N) \rfloor$. W praktyce, aby ograniczyć wpływ odbić brzegowych, przyjmuje się $4 \cdot 2^{J-1} \ll N$.

---

## 3. Wariant podstawowy (nieodporny)

### 3.1. Rekurencyjna dekompozycja wieloskalowa

Niech $c_0(t) = P_t$ dla $t = 0, 1, \dots, N-1$ oznacza wejściowy szereg czasowy (o równomiernym kroku próbkowania i bez braków danych). Dla kolejnych poziomów $j = 0, 1, \dots, J-1$ wyznacza się:

1. **Aproksymację (wygładzenie) na poziomie $j+1$:**
   $$
   c_{j+1}(t) = \sum_{k=-2}^{2} h_0(k)\, c_j\!\big(t + 2^j k\big), \qquad t = 0, \dots, N-1.
   $$
2. **Współczynniki detali na poziomie $j+1$:**
   $$
   w_{j+1}(t) = c_j(t) - c_{j+1}(t).
   $$

Na krańcach szeregu (gdy indeks $t + 2^j k$ wykracza poza przedział $[0, N-1]$) stosuje się **symetryczne odbicie lustrzane** (`mode='reflect'`), dopełniając wektor $c_j$ o $\lfloor L_j / 2 \rfloor = 2 \cdot 2^j$ próbek z każdej strony przed wykonaniem splotu (`np.convolve(..., mode='valid')`).

### 3.2. Złożenie i rekonstrukcja

W metodzie Wavelet LTSC wszystkie pasma detali $w_1, \dots, w_J$ są odrzucane, a estymatorem linii bazowej jest końcowa aproksymacja na poziomie $J$:

$$
LTSC_t = c_J(t), \qquad \text{Excess}_t = \frac{P_t}{LTSC_t} - 1, \qquad D^{\text{exc}}_t = D_t\left(1 - \frac{LTSC_t}{P_t}\right),
$$

gdzie $D_t$ oznacza liczbę zgonów, a $D^{\text{exc}}_t$ – nadwyżkową liczbę zgonów. W wariancie podstawowym zachodzi dokładna tożsamość rekonstrukcji:

$$
P_t = LTSC_t + \sum_{j=1}^{J} w_j(t),
$$

z błędem równym zeru maszynowemu.

### 3.3. Ograniczenia wariantu podstawowego

* **Brak odporności na anomalie.** Splot falkowy jest operacją liniową względem obserwacji $P_t$. Wielotygodniowe fale nadwyżkowej umieralności (np. fale pandemii) wchodzą do sumy bez ograniczenia, unosząc krzywą $c_J(t)$ w trakcie zdarzenia oraz w jego sąsiedztwie. Skutkuje to zaniżeniem estymowanej nadwyżki w szczycie fali oraz pozornym niedoborem zgonów przed i po jej zakończeniu.
* **Zniekształcenia brzegowe (ang. *boundary effects*).** Na początkowych i końcowych obserwacjach szeregu szeroki nośnik rozszerzonego filtru ($4 \cdot 2^{J-1} + 1$) opiera się w dużej mierze na odbiciu lustrzanym, przez co estymacja LTSC na krańcach jest bardziej wrażliwa na lokalne fluktuacje.
* **Wykorzystanie obserwacji przyszłych (ang. *look-ahead bias*).** Symetryczny filtr korzysta z wartości po obu stronach chwili $t$ ($t - 2^j k$ oraz $t + 2^j k$). Metoda jest przeznaczona do analizy retrospektywnej; w monitoringu bieżącym wymagałaby kroczącego okna jednostronnego.

---

## 4. Wariant odporny (iteracyjna winsoryzacja MAD)

Wariant odporny (*Robust à trous*) rozwiązuje problem wchłaniania anomalii przez liniowy filtr falkowy poprzez iteracyjne wykrywanie obserwacji odstających w resztach i ich zastępowanie (winsoryzację) w sygnale roboczym przed ponowną dekompozycją.

### 4.1. Odporna detekcja anomalii za pomocą MAD

Dla wektora reszt $r_t = P_t - LTSC_t$ wyznacza się odporną miarę położenia (medianę $\operatorname{med}(r)$) oraz odporną miarę skali opartą na medianie odchyleń bezwzględnych (ang. *Median Absolute Deviation*, **MAD**):

$$
\hat\sigma_{\text{MAD}} = 1{,}4826 \cdot \operatorname{med}_t \big|r_t - \operatorname{med}(r)\big|,
$$

gdzie stała $1{,}4826$ zapewnia zgodność estymatora $\hat\sigma_{\text{MAD}}$ z odchyleniem standardowym przy rozkładzie normalnym. Obserwację $t$ klasyfikuje się jako odstającą (anomalię), gdy jej odchylenie od mediany reszt przekracza próg $k \cdot \hat\sigma_{\text{MAD}}$:

$$
\mathcal{O} = \Big\{ t \in \{0, \dots, N-1\} : \big|r_t - \operatorname{med}(r)\big| > k \cdot \hat\sigma_{\text{MAD}} \Big\},
$$

gdzie $k$ (`threshold_k`) jest mnożnikiem progowym (domyślnie $k = 3{,}0$).

### 4.2. Algorytm iteracyjny (*Robust à trous*)

Procedura wyznaczania odpornej linii bazowej przebiega w co najwyżej $I$ (`max_iter`) iteracjach:

1. **Inicjalizacja:** utworzenie roboczej kopii sygnału $x^{(0)}_t = P_t$ dla $t = 0, \dots, N-1$.
2. **Dekompozycja *à trous*:** dla $m = 0, 1, \dots, I-1$ wyznaczenie aproksymacji na poziomie $J$ z bieżącego sygnału roboczego $x^{(m)}$:
   $$
   LTSC^{(m)} = \mathcal{W}_J\!\big(x^{(m)}\big),
   $$
   gdzie $\mathcal{W}_J$ oznacza $J$-poziomową filtrację dolnoprzepustową *à trous* z sekcji 3.1.
3. **Reszty względem surowego sygnału:** obliczenie reszt względem oryginalnych danych wejściowych $P_t$:
   $$
   r^{(m)}_t = P_t - LTSC^{(m)}_t.
   $$
4. **Skala i maska anomalii:** wyznaczenie $\operatorname{med}\big(r^{(m)}\big)$ oraz $\hat\sigma_{\text{MAD}}^{(m)}$ (z zabezpieczeniem $\hat\sigma_{\text{MAD}}^{(m)} = 10^{-8}$, gdy $\text{MAD} = 0$), a następnie zbioru obserwacji odstających $\mathcal{O}^{(m)}$.
5. **Warunek stopu:** jeżeli $\mathcal{O}^{(m)} = \emptyset$ (brak punktów przekraczających próg) lub osiągnięto maksymalną liczbę iteracji $m = I - 1$, procedura kończy się z wynikiem $LTSC = LTSC^{(m)}$.
6. **Korekta (winsoryzacja) sygnału roboczego:** dla punktów należących do $\mathcal{O}^{(m)}$ wartości w sygnale roboczym zastępuje się oczekiwanym poziomem bazowym powiększonym o medianę reszt:
   $$
   x^{(m+1)}_t = \begin{cases} LTSC^{(m)}_t + \operatorname{med}\big(r^{(m)}\big), & t \in \mathcal{O}^{(m)}, \\ x^{(m)}_t, & t \notin \mathcal{O}^{(m)}, \end{cases}
   $$
   po czym algorytm wraca do kroku 2.

### 4.3. Złożenie

Końcową linię bazową $LTSC_t$ oraz nadwyżkę umieralności wyznacza się jak w sekcji 3.2. W wariancie odpornym surowe reszty $P_t - LTSC_t$ nie sumują się już z $LTSC_t$ w sensie bezstratnej dekompozycji sygnału oczyszczonego $x^{(m)}$, lecz bezpośrednio izolują składową krótkookresową wraz z pełną skalą anomalii (np. nadwyżkowych zgonów pandemicznych).

---

## 5. Parametry

| Parametr | Wariant | Wartość domyślna | Znaczenie |
|---|---|---|---|
| $J$ (`levels`) | oba | 6 | Głębokość dekompozycji falkowej; wyznacza skalę odcięcia $2^J$ tygodni ($J=6$ odcina cykl roczny) |
| $h_0$ | oba | $\big[\tfrac{1}{16}, \tfrac{1}{4}, \tfrac{3}{8}, \tfrac{1}{4}, \tfrac{1}{16}\big]$ | Bazowy filtr dolnoprzepustowy (kubiczna falka $B_3$-spline) |
| `mode` | oba | `'reflect'` | Sposób obsługi warunków brzegowych podczas splotu |
| $I$ (`max_iter`) | odporny | 3 | Maksymalna liczba iteracji korekty odpornej |
| $k$ (`threshold_k`) | odporny | 3,0 | Mnożnik $\hat\sigma_{\text{MAD}}$ definiujący próg odcięcia anomalii; mniejsza wartość oznacza silniejsze tłumienie wahań |

---

## 6. Właściwości i ograniczenia

* **Nieparametryczność.** Metoda nie zakłada liniowości trendu ani stałego profilu sezonowego – automatycznie dopasowuje się do nieliniowych zmian demograficznych w długim horyzoncie.
* **Niezmienniczość względem przesunięcia i zerowe opóźnienie fazowe.** Brak decymacji w algorytmie *à trous* oraz symetria filtru $B_3$-spline eliminują przesunięcie fazowe i zależność wyniku od wyboru punktu startowego szeregu.
* **Odporność i wrażliwość na próg $k$.** Wariant odporny skutecznie chroni $LTSC_t$ przed zniekształceniem przez nagłe szoki i fale pandemii. Zbyt niska wartość `threshold_k` może jednak zaklasyfikować naturalne szczyty sezonowe jako anomalie i nadmiernie spłaszczyć linię bazową.
* **Złożoność obliczeniowa.** Dla wariantu podstawowego wynosi $\mathcal{O}(J \cdot N)$, a dla wariantu odpornego $\mathcal{O}(I \cdot J \cdot N)$. W implementacji wektorowej (NumPy) obliczenia dla szeregów wieloletnich wykonują się w ułamku sekundy.
* **Efekty brzegowe i analiza retrospektywna.** Na krańcach szeregu dokładność maleje ze względu na odbicie lustrzane (`mode='reflect'`), a symetryczne jądro filtru wymaga dostępu do obserwacji przyszłych (brak przyczynowości).
* **Zależność od $J$ (`levels`).** Dobór głębokości dekompozycji silnie wpływa na gładkość $LTSC_t$ i szacowaną łączną nadwyżkę; dla danych tygodniowych naturalnym progiem odseparowania cyklu rocznego jest $J = 6$.

---

## 7. Literatura

* Donoho, D. L., & Johnstone, J. M. (1994). Ideal spatial adaptation by wavelet shrinkage. *Biometrika*, 81(3), 425–455.
* Holschneider, M., Kronland-Martinet, R., Morlet, J., & Tchamitchian, P. (1989). A real-time algorithm for signal analysis with the help of the wavelet transform. W: *Wavelets: Time-Frequency Methods and Phase Space* (s. 286–297). Springer.
* Huber, P. J., & Ronchetti, E. M. (2009). *Robust Statistics* (wyd. 2). Wiley.
* Starck, J.-L., Fadili, J., & Murtagh, F. (2007). The undecimated wavelet decomposition and its reconstruction. *IEEE Transactions on Image Processing*, 16(2), 297–309.
* Weron, R. (2006). *Modeling and Forecasting Electricity Loads and Prices: A Statistical Approach*. Wiley.