# RSC (Robust Seasonal Component) – odporna estymacja krótkoterminowej sezonowości za pomocą mediany

---

## 1. Cel metody – idea

RSC (*Robust Seasonal Component*) służy do wyznaczania **krótkoterminowego komponentu sezonowego (STSC – *Short-Term Seasonal Component*)**, czyli powtarzalnego profilu wahań wewnątrz ustalonego, stałego cyklu.

W przeciwieństwie do metod `Wavelet LTSC` i `sin-EWMA LTSC`, RSC nie modeluje długoterminowego trendu — pracuje wyłącznie na szeregu uprzednio pozbawionym trendu długoterminowego (*detrendingu*):

$$
e_t = P_t - \text{LTSC}_t
$$

gdzie $P_t$ to oryginalny, surowy szereg czasowy (bez wcześniejszego usuwania skoków), a $\text{LTSC}_t$ to wyestymowany długoterminowy trend bazowy.

Pełna linia bazowa uwzględniająca oba składniki przyjmuje postać:

$$
\text{Base}_t = \text{LTSC}_t + \text{RSC}_t
$$

Nadwyżkowa śmiertelność (anomalie) wyznaczana jest analogicznie jak w pozostałych metodach:

$$
\text{Excess}_t = \frac{P_t - \text{Base}_t}{\text{Base}_t}
$$

---

## 2. Dlaczego klasyczna średnia sezonowa nie wystarcza?

* **Wrażliwość na optymalizację $L_2$:** Klasyczny estymator profilowy oblicza średnią arytmetyczną z odpowiadających sobie pozycji cyklu ($\hat{s}_j^{\text{mean}} = \frac{1}{K}\sum_{i=1}^{K} M_{i,j}$), przez co każda skrajna obserwacja ma duży wpływ na wynik.
* **Asymetria anomalii w danych umieralności:** Wstrząsy epidemiczne (fale COVID-19, sezonowe epidemie grypy) przyjmują niemal wyłącznie wartości dodatnie, co systematycznie „podciąga” profil klasycznej średniej w górę.
* **Brak potrzeby wstępnego odszumiania:** Mediana używana w RSC ma maksymalny punkt załamania ($50\%$), dzięki czemu samodzielnie ignoruje skrajne piki i nie wymaga wcześniejszego stosowania filtrów anomalii (takich jak VPT1 czy RFD).

---

## 3. Algorytm RSC krok po kroku

Niech $e = [e_1, e_2, \dots, e_N]^\top$ oznacza wektor zdetrendowanych reszt, a $P \in \mathbb{N}$ całkowitą długość badanego cyklu (w projekcie domyślnie $P = 52$ tygodnie dla sezonu rocznego):

1. **Odporny detrending (krok wstępny):** Wyznacza się trend długoterminowy $\text{LTSC}_t$ i odejmuje go od surowego szeregu ($e_t = P_t - \text{LTSC}_t$). Zastosowany detrender również powinien być odporny (np. odporny `Wavelet LTSC` z korektą MAD) — w przeciwnym razie anomalie podciągną linię trendu w górę, a mediana reszt przesunie się sztucznie poniżej zera.
2. **Przycięcie (*Truncation*):** Wyznacza się liczbę pełnych cykli $K = \lfloor N / P \rfloor$ oraz resztę $r = N \bmod P$. Do estymacji profilu wykorzystuje się pierwsze $K \cdot P$ obserwacji.
3. **Macierzowanie (*Reshape*):** Przycięty wektor przekształca się w dwuwymiarową macierz $M \in \mathbb{R}^{K \times P}$, w której wiersze odpowiadają kolejnym cyklom, a kolumny poszczególnym pozycjom w cyklu:
   $$
   M = \begin{bmatrix}
   e_1 & e_2 & \dots & e_P \\
   e_{P+1} & e_{P+2} & \dots & e_{2P} \\
   \vdots & \vdots & \ddots & \vdots \\
   e_{(K-1)P+1} & e_{(K-1)P+2} & \dots & e_{KP}
   \end{bmatrix}
   $$
4. **Estymacja profilu (mediana kolumnowa):** Dla każdej kolumny $j \in \{1, \dots, P\}$ wyznacza się medianę:
   $$
   \hat{s}_j^{\text{RSC}} = \operatorname{median}_{i=1,\dots,K}\big(M_{i,j}\big)
   $$
5. **Rekonstrukcja (*Tiling*) i wyrównanie długości:** Otrzymany profil $\hat{s} = [\hat{s}_1^{\text{RSC}}, \dots, \hat{s}_P^{\text{RSC}}]$ powiela się $K$-krotnie, a gdy $r > 0$, na końcu dokleja się jego prefiks $[\hat{s}_1^{\text{RSC}}, \dots, \hat{s}_r^{\text{RSC}}]$, przywracając pierwotną długość $N$.

---

## 4. Dobór parametru $P$ i adaptacja do danych tygodniowych

W oryginalnej pracy Janczury et al. (2013) metoda RSC wyznaczała profil wewnątrztygodniowy dla danych dziennych ($P = 7$). W przypadku tygodniowych danych umieralności z bazy STMF parametr $P$ dobiera się do całkowitej liczby tygodni w badanym cyklu:

| $P$ | Rozdzielczość danych | Znaczenie cyklu | Komentarz |
|---|---|---|---|
| `7` | dzienne | cykl tygodniowy (pon.–ndz.) | oryginalne zastosowanie z literatury (ceny energii) |
| `13` | tygodniowe | cykl kwartalny | dokładnie dzieli 52-tygodniowy rok na 4 równe kwartały; brak rozjeżdżania się siatki |
| `52` | tygodniowe | **cykl roczny (domyślny)** | oddaje pełną sezonowość roczną, ale ignoruje lata 53-tygodniowe |
| brak (miesiąc) | tygodniowe | cykl miesięczny | niemożliwy bezpośrednio (miesiąc $\approx 4{,}33$ tyg.); wymaga wcześniejszej agregacji do danych miesięcznych |

---

## 5. Założenia wstępne przed implementacją

Aby metoda działała poprawnie w docelowym notatniku i pipeline'ie projektu, szereg wejściowy musi spełniać następujące warunki:

* **Wymagany detrending:** Przed podaniem danych do RSC należy usunąć trend długoterminowy (najlepiej metodą odporną, np. odpornym `Wavelet LTSC` o `levels = 6`, który nie pochłania zmienności kwartalnej).
* **Brak wstępnego odszumiania:** Do obliczenia reszt $e_t = P_t - \text{LTSC}_t$ przekazuje się surowe obserwacje $P_t$ bez wcześniejszego filtrowania skoków (VPT1/RFD), aby w pełni wykorzystać odporność mediany.
* **Czystość i wyrównanie osi czasu:** Szereg musi być posortowany chronologicznie, pozbawiony braków (`NaN`) oraz obserwacji prognozowanych, a jego pierwszy element powinien odpowiadać początkowi badanego cyklu (np. 1. tydzień roku/kwartału).

---

## 6. Ograniczenia i zagrożenia

* **Zależność od jakości detrendera:** Sama odporność RSC nie kompensuje błędów z etapu LTSC — nieodporny detrender zawyża trend podczas epidemii, przez co profil RSC ulega systematycznemu przesunięciu w dół.
* **Stały kształt profilu w czasie:** RSC zakłada, że amplituda i faza cyklu są identyczne przez cały wieloletni okres badania; metoda nie wychwytuje stopniowej ewolucji sezonowości.
* **Dryf kalendarzowy:** Sztywna, całkowita długość okresu ($P = 13$ lub $P = 52$) nie uwzględnia lat 53-tygodniowych, co przy wieloletnich szeregach powoduje powolne przesuwanie się faz cyklu względem kalendarza.
* **Pominięcie niepełnego cyklu końcowego:** Ostatnie $r = N \bmod P$ obserwacji jest odcinane przy liczeniu mediany i odtwarzane wyłącznie przez powielenie początku profilu.

---

## 7. Literatura

* J. Janczura, S. Trück, R. Weron, R. C. Wolff (2013). *Identifying spikes and seasonal components in electricity spot price data: A guide to robust modeling.* Energy Economics, 38, 96–110.
* R. Weron (2006). *Modeling and Forecasting Electricity Loads and Prices.* Wiley – podział na składowe LTSC i STSC.
* P. J. Huber, E. M. Ronchetti (2009). *Robust Statistics.* Wiley – teoria estymatorów odpornych i punktu załamania mediany.
* Human Mortality Database – *STMF: Methods Protocol* (`data/STMFNote.pdf`, `data/STMFmetadata.pdf`).