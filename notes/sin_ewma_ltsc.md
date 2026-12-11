# sin-EWMA LTSC – estymacja długookresowej składowej sezonowej


## 1. Cel i idea metody

Metoda sin-EWMA służy do wyodrębnienia **długookresowej składowej sezonowej** (ang. *Long-Term Seasonal Component*, **LTSC**) szeregu tygodniowych współczynników umieralności $P_t$, $t = 0, 1, \dots, N-1$. Podział szeregu na składową długookresową (LTSC) i krótkookresową (STSC) pochodzi z literatury dotyczącej modelowania cen energii elektrycznej (Weron, 2006). LTSC obejmuje wolnozmienny trend oraz regularny cykl roczny i pełni rolę **linii bazowej** – poziomu umieralności oczekiwanego w nieobecności zdarzeń nadzwyczajnych. Odchylenie od niej definiuje **nadwyżkę umieralności**:

$$
\text{Excess}_t = \frac{P_t - LTSC_t}{LTSC_t} = \frac{P_t}{LTSC_t} - 1.
$$

Model formułowany jest w skali logarytmicznej, $y_t = \log P_t$. Uzasadnieniem jest multiplikatywny charakter składowych: amplituda wahań sezonowych jest proporcjonalna do poziomu umieralności, a nie stała w jednostkach bezwzględnych. Logarytm przekształca strukturę multiplikatywną w addytywną, a różnice w skali logarytmicznej interpretuje się jako zmiany względne.

Logarytm linii bazowej jest sumą dwóch składników:

$$
\log LTSC_t = S_t + T_t,
$$

gdzie:

* $S_t$ – **składnik parametryczny**: deterministyczna funkcja czasu złożona z trendu liniowego i harmonicznych Fouriera (model Serflinga),
* $T_t$ – **składnik dryfu**: wykładniczo ważona średnia krocząca (ang. *Exponentially Weighted Moving Average*, **EWMA**) reszt modelu parametrycznego, korygująca odchylenia poziomu od trendu liniowego.

Nazwa metody pochodzi od tych dwóch składników: sinusoidalnego modelu sezonowości oraz wygładzania EWMA.

---

## 2. Specyfikacja modelu

### 2.1. Składnik parametryczny – model Serflinga

Składnik $S_t$ ma postać modelu regresji harmonicznej (Serfling, 1963):

$$
S_t = \beta_0 + \beta_1 \frac{t}{p} + \sum_{k=1}^{K} \left[ a_k \sin\!\left(\frac{2\pi k t}{p}\right) + b_k \cos\!\left(\frac{2\pi k t}{p}\right) \right],
$$

gdzie:

* $\beta_0$ – poziom bazowy w skali logarytmicznej,
* $\beta_1$ – nachylenie trendu na rok; normalizacja czasu przez $p$ nadaje współczynnikowi interpretację rocznej zmiany logarytmu ($e^{\beta_1} - 1$ to średnia roczna zmiana względna) oraz poprawia uwarunkowanie macierzy planu,
* $p = 365{,}2425 / 7 \approx 52{,}18$ – średnia długość roku w tygodniach z uwzględnieniem lat przestępnych, co zapobiega narastającemu przesunięciu fazy cyklu w szeregach wieloletnich,
* $a_k, b_k$ – współczynniki $k$-tej harmonicznej; para $(a_k, b_k)$ wyznacza amplitudę $A_k = \sqrt{a_k^2 + b_k^2}$ i przesunięcie fazowe $\varphi_k = \operatorname{atan2}(b_k, a_k)$, dzięki czemu model pozostaje liniowy względem parametrów.

Przyjmuje się $K = 2$. Pierwsza harmoniczna (okres $p$) opisuje podstawowy cykl roczny, druga (okres $p/2$) pozwala odwzorować jego asymetrię – ostrzejszy szczyt zimowy i szersze minimum letnie.

### 2.2. Składnik dryfu – EWMA reszt

Model parametryczny zakłada trend ściśle liniowy w całym okresie oraz identyczny profil sezonowy w każdym roku. W szeregach wieloletnich tempo zmian umieralności nie jest stałe, dlatego reszty

$$
r_t = y_t - \hat S_t
$$

zawierają wolnozmienną składową systematyczną. Składnik $T_t$ jest jej estymatorem uzyskanym przez wygładzenie wykładnicze reszt. Parametr wygładzania $\lambda \in (0, 1)$ wyrażany jest przez parametr `span`:

$$
\lambda = \frac{2}{\text{span} + 1}.
$$

---

## 3. Wariant podstawowy (nieodporny)

### 3.1. Estymacja składnika parametrycznego

Niech $x_t = \big(1,\ \tfrac{t}{p},\ \sin\tfrac{2\pi t}{p},\ \cos\tfrac{2\pi t}{p},\ \sin\tfrac{4\pi t}{p},\ \cos\tfrac{4\pi t}{p}\big)^\top$, a $\mathbf{X} \in \mathbb{R}^{N \times 6}$ będzie macierzą planu o wierszach $x_t^\top$. Wektor parametrów $\theta = (\beta_0, \beta_1, a_1, b_1, a_2, b_2)^\top$ wyznacza się metodą najmniejszych kwadratów (MNK):

$$
\hat\theta = \arg\min_\theta \sum_{t=0}^{N-1} \big(y_t - x_t^\top\theta\big)^2 = (\mathbf{X}^\top\mathbf{X})^{-1}\mathbf{X}^\top \mathbf{y}.
$$

W implementacji rozwiązanie wyznaczane jest przez rozkład SVD (`np.linalg.lstsq`), bez jawnego odwracania macierzy $\mathbf{X}^\top\mathbf{X}$. Następnie oblicza się $\hat S_t = x_t^\top\hat\theta$ oraz reszty $r_t = y_t - \hat S_t$.

### 3.2. Jednostronne wygładzanie wykładnicze

Składnik dryfu wyznacza się rekurencyjnie:

$$
T_0 = r_0, \qquad T_t = \lambda r_t + (1 - \lambda)\, T_{t-1}, \quad t = 1, \dots, N-1,
$$

co jest równoważne postaci jawnej

$$
T_t = \sum_{j=0}^{t-1} \lambda (1-\lambda)^j\, r_{t-j} + (1-\lambda)^t r_0.
$$

Wartość $T_t$ zależy wyłącznie od obserwacji bieżącej i wcześniejszych (filtr przyczynowy). Własności filtru opisują trzy wielkości:

* **okres półtrwania** wag: $h = \ln 0{,}5 / \ln(1-\lambda)$,
* **średnie opóźnienie**: $\sum_{j \ge 0} j\,\lambda(1-\lambda)^j = (1-\lambda)/\lambda = (\text{span} - 1)/2$,
* **wzmocnienie przy częstotliwości rocznej** $\omega_1 = 2\pi/p$: $|H(\omega_1)| = \lambda \,/\, |1 - (1-\lambda)e^{-i\omega_1}|$ – część amplitudy rocznej oscylacji reszt, która przenika do $T_t$.

| `span` | $\lambda$ | okres półtrwania [tyg.] | średnie opóźnienie [tyg.] | $\lvert H(\omega_1)\rvert$ |
|---|---|---|---|---|
| 30 | 0,065 | 10,4 | 14,5 | 0,485 |
| 52 | 0,038 | 18,0 | 25,5 | 0,304 |
| 91 | 0,022 | 31,5 | 45,0 | 0,180 |
| 104 | 0,019 | 36,0 | 51,5 | 0,158 |
| 130 | 0,015 | 45,1 | 64,5 | 0,127 |
| 169 | 0,012 | 58,6 | 84,0 | 0,098 |

### 3.3. Złożenie

$$
LTSC_t = \exp\big(\hat S_t + T_t\big), \qquad \text{Excess}_t = \frac{P_t}{LTSC_t} - 1, \qquad D^{\text{exc}}_t = D_t\left(1 - \frac{LTSC_t}{P_t}\right),
$$

gdzie $D_t$ oznacza liczbę zgonów, a $D^{\text{exc}}_t$ – nadwyżkową liczbę zgonów. Iloraz $D_t / P_t$ jest ekspozycją populacji w tygodniu $t$, zatem $D_t \cdot LTSC_t / P_t$ jest oczekiwaną liczbą zgonów przy umieralności bazowej.

### 3.4. Ograniczenia wariantu podstawowego

* **Brak odporności estymatora MNK.** Kwadratowa funkcja straty przypisuje obserwacjom odstającym nieograniczony wpływ: wielotygodniowe fale nadwyżki zawyżają $\hat\beta_0$ i $\hat\beta_1$ oraz zniekształcają amplitudę harmonicznych.
* **Wchłanianie anomalii przez $T_t$.** Reszty z okresu anomalii wchodzą do EWMA bez ograniczenia, podnosząc linię bazową w czasie trwania zdarzenia i po nim. Skutkiem jest zaniżenie nadwyżki w trakcie zdarzenia oraz pozorny niedobór zgonów po jego zakończeniu.
* **Opóźnienie fazowe.** Filtr przyczynowy reaguje na zmianę poziomu ze średnim opóźnieniem $(\text{span}-1)/2$ tygodni.
* **Warunek początkowy.** $T_0 = r_0$ nadaje pierwszej reszcie wagę $(1-\lambda)^t$, istotną przez pierwsze kilkadziesiąt tygodni.

---

## 4. Wariant odporny (wagi Tukeya)

Wariant odporny modyfikuje trzy elementy procedury: estymację $S_t$, reszty wchodzące do wygładzania oraz sam filtr wygładzający.

### 4.1. Estymator M z funkcją Tukeya

Estymator M (Huber i Ronchetti, 2009) zastępuje kwadratową funkcję straty funkcją $\rho$ o ograniczonym wzroście:

$$
\hat\theta = \arg\min_\theta \sum_{t=0}^{N-1} \rho\!\left(\frac{y_t - x_t^\top\theta}{\hat\sigma}\right),
$$

gdzie $\hat\sigma$ jest odporną miarą skali reszt. Zastosowano funkcję dwukwadratową Tukeya (ang. *bisquare*) ze stałą strojenia $c$:

$$
\rho_c(u) = \begin{cases} \dfrac{c^2}{6}\left[1 - \left(1 - \left(\dfrac{u}{c}\right)^2\right)^3\right], & |u| \le c, \\[2mm] \dfrac{c^2}{6}, & |u| > c, \end{cases}
\qquad
w_c(u) = \frac{\psi_c(u)}{u} = \begin{cases} \left(1 - \left(\dfrac{u}{c}\right)^2\right)^2, & |u| < c, \\[1mm] 0, & |u| \ge c, \end{cases}
$$

gdzie $\psi_c = \rho_c'$. Funkcja $\psi_c$ jest **powracająca do zera** (ang. *redescending*): obserwacje o resztach przekraczających $c\hat\sigma$ otrzymują wagę zerową i nie wpływają na estymator. Stała $c = 4{,}685$ zapewnia 95% efektywności asymptotycznej względem MNK przy normalnym rozkładzie błędów.

Skalę reszt szacuje się odpornie medianą odchyleń bezwzględnych (MAD):

$$
\hat\sigma = 1{,}4826 \cdot \operatorname{med}_t \big|r_t - \operatorname{med}(r)\big|,
$$

gdzie czynnik $1{,}4826$ zapewnia zgodność $\hat\sigma$ z odchyleniem standardowym przy rozkładzie normalnym.

### 4.2. Algorytm IRLS

Warunek pierwszego rzędu estymatora M ma postać ważonych równań normalnych $\sum_t w_t\, x_t (y_t - x_t^\top\theta) = 0$ z wagami zależnymi od $\theta$. Rozwiązuje się go iteracyjnie ważoną metodą najmniejszych kwadratów (ang. *Iteratively Reweighted Least Squares*, **IRLS**):

1. **Inicjalizacja:** $\theta^{(0)}$ – estymator MNK.
2. **Reszty i skala:** $r^{(m)} = \mathbf{y} - \mathbf{X}\theta^{(m)}$, $\hat\sigma^{(m)} = 1{,}4826 \cdot \operatorname{MAD}(r^{(m)})$.
3. **Wagi:** $w_t^{(m)} = w_c\big(r_t^{(m)} / \hat\sigma^{(m)}\big)$.
4. **Ważone MNK:**
   $$
   \theta^{(m+1)} = \big(\mathbf{X}^\top \mathbf{W}^{(m)} \mathbf{X}\big)^{-1} \mathbf{X}^\top \mathbf{W}^{(m)} \mathbf{y}, \qquad \mathbf{W}^{(m)} = \operatorname{diag}\big(w^{(m)}\big),
   $$
   realizowane jako zwykłe MNK dla przeskalowanych danych $\sqrt{w_t}\,x_t$ i $\sqrt{w_t}\,y_t$.
5. **Warunek stopu:** $|\theta^{(m+1)} - \theta^{(m)}| \le 10^{-8}$ (kryterium `np.allclose`) lub osiągnięcie 50 iteracji. Gdy $\hat\sigma^{(m)} = 0$, procedura kończy się wcześniej.

Skala $\hat\sigma$ jest aktualizowana w każdej iteracji. Ponieważ $\rho_c$ nie jest funkcją wypukłą, IRLS zbiega do minimum lokalnego zależnego od punktu startowego; start z MNK jest wystarczający, gdy udział obserwacji odstających nie jest dominujący.

### 4.3. Przycięcie reszt

Estymator M chroni $\hat S_t$, lecz reszty z okresów anomalii pozostają duże i bez dalszej modyfikacji weszłyby do $T_t$. Reszty $R_t = y_t - \hat S_t$ są zatem przycinane (winsoryzowane) do przedziału

$$
\tilde R_t = \min\Big\{\max\big\{R_t,\ \operatorname{med}(R) - \kappa\hat\sigma_R\big\},\ \operatorname{med}(R) + \kappa\hat\sigma_R\Big\}, \qquad \hat\sigma_R = 1{,}4826 \cdot \operatorname{MAD}(R),
$$

z $\kappa = 2{,}5$. Operacja odpowiada zastosowaniu funkcji $\psi$ Hubera do odchyleń $R_t - \operatorname{med}(R)$ i ogranicza wpływ pojedynczej obserwacji na $T_t$.

### 4.4. Dwustronne wygładzanie wykładnicze

Zamiast filtru przyczynowego stosuje się średnią dwóch przebiegów EWMA z normalizacją sumy wag ($q = 1 - \lambda$):

$$
F_t = \frac{\sum_{j=0}^{t} q^j\, \tilde R_{t-j}}{\sum_{j=0}^{t} q^j}, \qquad
B_t = \frac{\sum_{j=0}^{N-1-t} q^j\, \tilde R_{t+j}}{\sum_{j=0}^{N-1-t} q^j}, \qquad
T_t = \tfrac{1}{2}\big(F_t + B_t\big).
$$

$F_t$ wyznacza się rekurencyjnie: $n_t = \tilde R_t + q\,n_{t-1}$, $d_t = 1 + q\,d_{t-1}$, $F_t = n_t / d_t$ (analogicznie $B_t$ dla szeregu odwróconego w czasie). Normalizacja usuwa problem warunku początkowego z sekcji 3.2.

Z dala od krańców szeregu filtr ma symetryczne jądro o wagach $\lambda$ dla $j = 0$ i $\tfrac{\lambda}{2}(1-\lambda)^{|j|}$ dla $j \ne 0$, a jego funkcja przenoszenia jest rzeczywista, $\operatorname{Re} H(\omega)$. Oznacza to **zerowe przesunięcie fazowe** (brak opóźnienia) oraz silniejsze tłumienie częstotliwości rocznej niż w filtrze jednostronnym (dla `span` = 52: $0{,}110$ wobec $0{,}304$). Kosztem jest wykorzystanie obserwacji przyszłych: metoda nadaje się do analizy retrospektywnej, a nie do bieżącego monitoringu.

### 4.5. Złożenie

Linię bazową i nadwyżkę wyznacza się jak w sekcji 3.3, podstawiając $\hat S_t$ z estymatora M oraz $T_t$ z sekcji 4.4.

---

## 5. Parametry

| Parametr | Wariant | Wartość domyślna | Znaczenie |
|---|---|---|---|
| $p$ | oba | $365{,}2425/7$ | Okres cyklu rocznego w tygodniach |
| $K$ | oba | 2 | Liczba par harmonicznych Fouriera |
| `span` | podstawowy | 91 | Parametr wygładzania EWMA; większa wartość daje gładszą linię bazową kosztem wolniejszej adaptacji. Wartości domyślne to optimum kryterium $\min \max(\bar a, \bar b)$ na trajektoriach z generatora z pandemią (`case_study/sin_ewma_span_generator.ipynb`); dla pojedynczego długiego epizodu w rodzaju COVID-19 optimum jest wyższe: 169 i 130 (`case_study/sin_ewma_span.ipynb`) |
| `span` | odporny | 52 | Jak wyżej |
| $c$ (`tukey_c`) | odporny | 4,685 | Stała strojenia funkcji Tukeya; mniejsza wartość oznacza silniejsze odrzucanie obserwacji odstających kosztem efektywności |
| $\kappa$ (`clip`) | odporny | 2,5 | Próg przycięcia reszt w jednostkach $\hat\sigma_R$ |
| `n_iter` | odporny | 50 | Maksymalna liczba iteracji IRLS |

---

## 6. Właściwości i ograniczenia

* **Rozwiązanie w postaci zamkniętej (wariant podstawowy).** Estymacja jest liniowa względem $\mathbf{y}$, jednoznaczna i natychmiastowa obliczeniowo.
* **Odporność (wariant odporny).** Estymator M ogranicza wpływ anomalii na $\hat S_t$, a przycięcie reszt ogranicza ich wpływ na $T_t$. Wpływ nie jest jednak zerowy: długotrwała anomalia dostarcza wielu reszt przyciętych do $+\kappa\hat\sigma_R$, które łącznie podnoszą $T_t$.
* **Stały profil sezonowy.** Amplituda i faza harmonicznych są wspólne dla całego okresu. $T_t$ koryguje poziom, lecz nie kształt sezonu.
* **Trend liniowy.** Krzywizna trendu długookresowego nie jest modelowana w $S_t$ i przechodzi do $T_t$.
* **Efekty brzegowe.** W wariancie podstawowym dotyczą początku szeregu (warunek początkowy). W wariancie dwustronnym na obu krańcach jeden z przebiegów EWMA opiera się na niewielkiej liczbie obserwacji, przez co $T_t$ jest tam bardziej zmienne.
* **Zależność od `span`.** Szacowana łączna nadwyżka istotnie zależy od `span`; wybór tego parametru wymaga uzasadnienia.

---

## 7. Literatura

* Serfling, R. E. (1963). Methods for current statistical analysis of excess pneumonia-influenza deaths. *Public Health Reports*, 78(6), 494–506.
* Weron, R. (2006). *Modeling and Forecasting Electricity Loads and Prices: A Statistical Approach*. Wiley.
* Huber, P. J., Ronchetti, E. M. (2009). *Robust Statistics* (wyd. 2). Wiley.
