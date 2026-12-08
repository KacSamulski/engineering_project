# Histereza – filtr obserwacji odstających z dwoma progami

Implementacja: `scr/estim_methods/outlier_filters.py` (`filter_hysteresis`).  
Przykład na danych syntetycznych: `notebooks/Histereza_filtr.ipynb` (numeracja sekcji zgodna z niniejszą notatką).

---

## 1. Cel i idea metody

Histereza jest filtrem, który w szeregu liczb wskazuje **epizody nietypowo wysokich wartości**, czyli obserwacje odstające. Wiele zjawisk daje epizody, które nie są pojedynczymi punktami: wartość narasta, osiąga szczyt i opada, więc kilka kolejnych punktów jest podwyższonych, choć tylko szczyt wyraźnie wyróżnia się na tle szumu.

Filtr z jednym progiem ma wtedy kłopot. Wysoki próg oznacza tylko szczyt, a zbocza epizodu, które są już podwyższone, ale leżą jeszcze poniżej progu, zostają nieoznaczone. Niski próg obejmuje zbocza, ale oznacza też dużo zwykłego szumu.

Histereza używa **dwóch progów**:

* **wysoki** ($k_{\mathrm{high}}$) – „zapłon": punkt powyżej tego progu na pewno jest odstający,
* **niski** ($k_{\mathrm{low}}$) – „rozszerzanie": punkty sąsiadujące z zapłonem, które przekraczają próg niski, należą do tego samego epizodu.

Sam próg niski nie wystarcza, żeby uznać punkt za odstający. Punkt musi być połączony z punktem powyżej progu wysokiego nieprzerwanym ciągiem punktów powyżej progu niskiego. Dzięki temu filtr obejmuje cały epizod, łącznie ze zboczami, a jednocześnie rzadko reaguje na szum: próg niski jest wprawdzie przekraczany przez wiele punktów szumu, ale usuwane są tylko te, które sąsiadują ze szczytem.

Nazwa pochodzi od przerzutnika z histerezą: próg włączenia jest wyższy niż próg wyłączenia, więc o stanie decyduje nie tylko bieżąca wartość, lecz także stan poprzedni. Progowanie z histerezą jest klasyczną techniką detekcji krawędzi w obrazach (Canny, 1986); tutaj jest zastosowane do szeregu jednowymiarowego.

---

## 2. Definicja matematyczna

Wejście: szereg $x_1, \dots, x_N$.

### 2.1. Odporny z-score

$$
z_t = \frac{x_t - \mathrm{med}(x)}{\sigma_{\mathrm{MAD}}}, \qquad
\sigma_{\mathrm{MAD}} = 1{,}4826 \cdot \mathrm{med}\big|x - \mathrm{med}(x)\big|.
$$

Stała $1{,}4826$ normalizuje medianę odchyleń bezwzględnych (MAD) do odchylenia standardowego rozkładu normalnego. Mediana i MAD są odporne na obserwacje odstające, dopóki stanowią one wyraźnie mniej niż połowę punktów, więc epizody nie przesuwają progów w swoją stronę, jak działoby się przy średniej i odchyleniu standardowym. Progi są wyrażone w jednostkach $\sigma_{\mathrm{MAD}}$, więc nie zależą od jednostek ani poziomu szeregu. Gdy MAD jest równy zero (np. szereg stały), implementacja przyjmuje $\sigma_{\mathrm{MAD}} = 10^{-8}$, co daje $z_t = 0$ i brak oznaczeń.

### 2.2. Dwa progi i odcinki

$$
\mathcal{L} = \lbrace t : z_t > k_{\mathrm{low}} \rbrace, \qquad
\mathcal{H} = \lbrace t : z_t > k_{\mathrm{high}} \rbrace.
$$

Przy $k_{\mathrm{low}} \le k_{\mathrm{high}}$ zachodzi $\mathcal{H} \subseteq \mathcal{L}$. Zbiór $\mathcal{L}$ rozpada się na maksymalne **odcinki spójne** $C_1, \dots, C_m$, czyli ciągi kolejnych punktów, z których każdy ma $z_t > k_{\mathrm{low}}$, a punkty bezpośrednio przed i po odcinku już nie.

### 2.3. Reguła

Odstający jest każdy punkt z odcinka, w którym co najmniej jeden punkt przekracza próg wysoki:

$$
\mathcal{I} = \bigcup \lbrace C_j : C_j \cap \mathcal{H} \neq \emptyset \rbrace.
$$

Odcinki powyżej progu niskiego, w których nie ma punktu powyżej progu wysokiego, nie są oznaczane.

**Przykład** ($k_{\mathrm{low}} = 1{,}5$, $k_{\mathrm{high}} = 3$):

| $t$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| $z_t$ | 0,4 | 1,8 | 2,2 | **3,4** | 2,9 | 1,7 | 0,9 | 2,0 | 1,1 | 0,3 |

Punkty $2$–$6$ tworzą odcinek powyżej progu niskiego i zawierają punkt $4$ powyżej progu wysokiego, więc cały odcinek jest oznaczony: $\mathcal{I} = \lbrace 2, 3, 4, 5, 6 \rbrace$. Punkt $8$ ma $z_8 = 2{,}0 > 1{,}5$, ale stanowi osobny odcinek bez punktu powyżej $3$, więc nie jest oznaczony. Sam próg wysoki oznaczyłby wyłącznie punkt $4$.

### 2.4. Równoważne sformułowanie – propagacja od szczytów

Punkt $t$ należy do $\mathcal{I}$ wtedy i tylko wtedy, gdy $z_t > k_{\mathrm{low}}$ i istnieje $s \in \mathcal{H}$, taki że wszystkie punkty między $s$ a $t$ (włącznie z końcami) mają $z_u > k_{\mathrm{low}}$. Stąd zapis w postaci dwóch przebiegów po szeregu:

$$
f_t = (z_t > k_{\mathrm{low}}) \wedge \big( (z_t > k_{\mathrm{high}}) \vee f_{t-1} \big), \quad f_0 = 0 \qquad \text{(w przód)},
$$

$$
b_t = (z_t > k_{\mathrm{low}}) \wedge \big( (z_t > k_{\mathrm{high}}) \vee b_{t+1} \big), \quad b_{N+1} = 0 \qquad \text{(wstecz)},
$$

$$
t \in \mathcal{I} \iff f_t \vee b_t.
$$

Przebieg w przód jest dokładnie przerzutnikiem z histerezą: włącza się po przekroczeniu progu wysokiego i wyłącza dopiero wtedy, gdy wartość spadnie poniżej niskiego, więc obejmuje opadające zbocze epizodu. Przebieg wstecz obejmuje zbocze narastające, czyli punkty przed szczytem, do których przebieg w przód jeszcze nie dotarł. Ten zapis jest użyty w notatniku `Histereza_filtr.ipynb` i sprawdzany pod kątem zgodności z kodem projektu.

### 2.5. Przypadki szczególne

| Ustawienie progów | Zachowanie filtra |
|---|---|
| $k_{\mathrm{low}} < k_{\mathrm{high}}$ | histereza właściwa; im niższy $k_{\mathrm{low}}$, tym szerzej filtr obejmuje zbocza |
| $k_{\mathrm{low}} = k_{\mathrm{high}}$ | $\mathcal{L} = \mathcal{H}$, więc filtr oznacza tylko punkty $z_t > k_{\mathrm{high}}$, bez rozszerzania |
| $k_{\mathrm{low}} > k_{\mathrm{high}}$ | każdy punkt z $\mathcal{L}$ jest też w $\mathcal{H}$, więc filtr oznacza tylko punkty $z_t > k_{\mathrm{low}}$; próg wysoki nie ma znaczenia |
| $k_{\mathrm{low}}$ poniżej najmniejszego $z_t$ | $\mathcal{L}$ to cały szereg, więc gdy którykolwiek punkt przekracza $k_{\mathrm{high}}$, oznaczony jest cały szereg (ustawienie bez sensu) |
| $k_{\mathrm{high}}$ powyżej największego $z_t$ | $\mathcal{H} = \emptyset$, filtr nic nie oznacza |

---

## 3. Algorytm i implementacja

Funkcja `filter_hysteresis(r, k_high=3.0, k_low=1.5)` przyjmuje analizowany szereg (argument `r`) i wykonuje:

1. oblicza $z_t$ (sekcja 2.1),
2. wyznacza wskaźniki `above_low` ($z_t > k_{\mathrm{low}}$) i `above_high` ($z_t > k_{\mathrm{high}}$),
3. znajduje granice odcinków powyżej progu niskiego: różnica `np.diff` wskaźnika `above_low` uzupełnionego zerami z obu stron daje $+1$ na początku i $-1$ po końcu każdego odcinka (odcinki sięgające początku lub końca szeregu są traktowane tak samo jak pozostałe),
4. dla każdego odcinka sprawdza, czy zawiera punkt z `above_high`; jeśli tak, oznacza cały odcinek,
5. ustawia wartość oznaczonych punktów na zero.

Koszt jest liniowy względem $N$ (poza wyznaczeniem mediany). Filtr jest jednoprzebiegowy i nie ma pętli iterującej do stabilizacji wyniku.

---

## 4. Reguła filtra

Wynikiem filtra jest szereg o tej samej długości, w którym oznaczone punkty mają wartość zero:

$$
\tilde x_t =
\begin{cases}
0, & t \in \mathcal{I}, \\
x_t, & \text{w przeciwnym razie}.
\end{cases}
$$

* Zero jest sensownym zastąpieniem dla szeregu wycentrowanego wokół zera. Sama reguła wyznacza tylko zbiór $\mathcal{I}$, więc można użyć innego zastąpienia, np. mediany szeregu.
* Filtr jest **jednostronny**: oznacza tylko wartości powyżej mediany ($z_t > k$), czyli nietypowo wysokie. Odpowiednik dla wartości nietypowo niskich daje zastosowanie tej samej reguły do szeregu $-x$ (wtedy $z_t$ zmienia znak). Wersję dwustronną można uzyskać, łącząc zbiory $\mathcal{I}$ dla $x$ i $-x$; kod projektu jej nie zawiera.

---

## 5. Własności

1. **Niezmienniczość na przekształcenia liniowe.** Dla $x_t \to a x_t + b$ ($a > 0$) mediana przesuwa się o $b$, a MAD skaluje o $a$, więc $z_t$ i zbiór $\mathcal{I}$ się nie zmieniają.
2. **Monotoniczność względem progów.** Obniżenie któregokolwiek z progów nie zmniejsza zbioru $\mathcal{I}$: niższy $k_{\mathrm{low}}$ powiększa odcinki, a niższy $k_{\mathrm{high}}$ sprawia, że więcej odcinków zawiera zapłon.
3. **Zachowanie na szumie.** Dla niezależnego szumu normalnego $P(z > 3) \approx 0{,}135\%$, a $P(z > 1{,}5) \approx 6{,}7\%$. Zapłon zdarza się więc rzadko, a każdy z nich przyciąga średnio tylko ułamek sąsiadów (każdy sąsiad przekracza próg niski z prawdopodobieństwem 6,7%). Oczekiwany odsetek oznaczonych punktów wynosi w przybliżeniu $0{,}135\% \cdot \big(1 + 2 \cdot 0{,}067 / (1 - 0{,}067)\big) \approx 0{,}15\%$. W symulacji szumu normalnego ($N = 1250$, 2000 powtórzeń) filtr oznaczał średnio 0,16% punktów, czyli ok. 2 punkty na szereg. Dla szumu o innym rozkładzie lub z autokorelacją te odsetki są inne.

---

## 6. Parametry i wartości domyślne

| Parametr | Wartość domyślna | Znaczenie |
|---|---|---|
| `k_high` ($k_{\mathrm{high}}$) | `2.25` | próg zapłonu w jednostkach $\sigma_{\mathrm{MAD}}$; wyższy – epizody ze słabszym szczytem nie są wykrywane wcale, niższy – więcej zapłonów w szumie |
| `k_low` ($k_{\mathrm{low}}$) | `0.25` | próg rozszerzania w jednostkach $\sigma_{\mathrm{MAD}}$; niższy – szersze obejmowanie zboczy, ale też więcej punktów szumu przy epizodzie i łatwiejsze łączenie sąsiednich odcinków, wyższy – filtr bliższy filtrowi jednoprogowemu |

Progi domyślne $(k_{\mathrm{high}}, k_{\mathrm{low}}) = (2{,}25;\ 0{,}25)$ dobrano na 300 trajektoriach z generatora skalibrowanego na danych STMF dla Polski (pipeline iteracyjny z regresją harmoniczno-splajnową, 3 iteracje), minimalizując względny błąd linii bazowej (`case_study/Histereza_dobor_progow.ipynb`). Błąd wynosi wtedy 1,35% wobec 1,45% przy dawnych progach $(3;\ 1{,}5)$ i 3,95% bez filtra. Mapa błędu jest płaska w okolicy optimum ($k_{\mathrm{high}}$ 2–2,75, $k_{\mathrm{low}}$ 0–0,75), więc wybór pary w tym obszarze nie ma praktycznego znaczenia. Przy optimum filtr oznacza 17% tygodni, w tym 4% tygodni spokojnych; mniej fałszywych alarmów (ok. 2%) dają pary $(2{,}5;\ 0{,}5)$ i $(2{,}25;\ 0{,}75)$. Powinno zachodzić $k_{\mathrm{low}} \le k_{\mathrm{high}}$ (sekcja 2.5).

Wywołanie z wartościami domyślnymi:

```python
from scr.estim_methods.outlier_filters import filter_hysteresis

x_clean = filter_hysteresis(x)                              # k_high=2.25, k_low=0.25
x_clean = filter_hysteresis(x, k_high=2.25, k_low=0.25)     # to samo, jawnie
```

---

## 7. Przykład na danych syntetycznych

Notatnik `notebooks/Histereza_filtr.ipynb` ilustruje podstawy działania filtra na prostym, całkowicie syntetycznym szeregu: szumie gaussowskim $\mathcal N(0, 1)$ z trzema wzgórkami o kształcie krzywej Gaussa (dwa wysokie i jeden niski, którego szczyt nie sięga progu wysokiego). Dane nie mają związku z danymi projektu i służą wyłącznie do pokazania, jak metoda działa. Notatnik zawiera:

* odporny z-score i dwa progi o wartościach domyślnych (sekcja 2),
* własną implementację filtra w postaci dwóch przebiegów (sekcja 2.4) wraz ze sprawdzeniem zgodności z `filter_hysteresis`,
* widok szeregu przed i po filtracji, z zaznaczonymi progami oraz rozróżnieniem punktów zapłonu i rozszerzenia.

---

## 8. Ograniczenia

* **Epizody ze słabym szczytem nie są wykrywane.** Sam próg niski niczego nie oznacza. Epizod, w którym żaden punkt nie przekracza $k_{\mathrm{high}}$, zostaje nieoznaczony w całości.
* **Brzegi epizodów.** Punkty na początku i końcu epizodu, w których nadwyżka jest poniżej $k_{\mathrm{low}} \cdot \sigma_{\mathrm{MAD}}$, nie dają się odróżnić od szumu i zostają.
* **Przerwa w epizodzie.** Jeden punkt poniżej progu niskiego rozdziela epizod na dwa odcinki. Punkt przerwy nie jest oznaczony, a odcinek, który nie ma własnego punktu powyżej $k_{\mathrm{high}}$, również nie.
* **Łączenie sąsiednich epizodów.** Jeżeli między dwoma epizodami wartość nie spada poniżej $k_{\mathrm{low}}$, powstaje jeden długi odcinek i oznaczone są także punkty pomiędzy epizodami.
* **Brak minimalnej długości.** Pojedynczy punkt z $z_t > k_{\mathrm{high}}$ jest oznaczany tak samo jak cały epizod, razem z sąsiadami powyżej progu niskiego.
* **Jedno $\sigma_{\mathrm{MAD}}$ i jedna mediana dla całego szeregu.** Filtr zakłada, że poza epizodami szereg waha się wokół stałego poziomu ze stałą zmiennością. Trend lub zmiana wariancji w czasie przesuwa progi względem lokalnego poziomu i szumu, więc w razie potrzeby szereg należy najpierw wycentrować i pozbawić trendu. Odporność mediany i MAD wymaga ponadto, by epizody stanowiły wyraźną mniejszość punktów.
* **Twarda decyzja.** Filtr zwraca klasyfikację zero-jedynkową, bez miary pewności.
* **Progi są ustalane z góry** i nie wynikają z modelu danych; odsetki z sekcji 5 dotyczą szumu normalnego.

---

## 9. Możliwe rozszerzenia

* minimalna długość odcinka, żeby pojedynczy punkt nie był traktowany jak epizod,
* tolerancja na krótką przerwę: scalanie odcinków rozdzielonych jednym punktem poniżej progu niskiego,
* lokalna skala zamiast jednego $\sigma_{\mathrm{MAD}}$ (np. kroczący MAD),
* wersja dwustronna (sekcja 4).

---

## 10. Literatura

* Canny, J. (1986). A Computational Approach to Edge Detection. *IEEE Transactions on Pattern Analysis and Machine Intelligence*, PAMI-8(6), 679–698. – progowanie z histerezą (próg wysoki jako zapłon, niski jako rozszerzanie) w detekcji krawędzi.
