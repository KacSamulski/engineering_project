# MAD – filtr obserwacji odstających oparty na medianie i MAD (wariant dwustronny i jednostronny)

Implementacja: `scr/estim_methods/outlier_filters.py` (`filter_mad`, `filter_mad_one_sided`).  
Przykład na danych syntetycznych: `notebooks/MAD_filtr.ipynb` (numeracja sekcji zgodna z niniejszą notatką).

---

## 1. Cel i idea metody

Filtr MAD wskazuje w szeregu liczb **pojedyncze obserwacje, które odstają od typowego poziomu o więcej niż kilka odchyleń**. Odchylenie jest mierzone odpornie: zamiast średniej i odchylenia standardowego (same ulegają wpływowi obserwacji odstających) używa się **mediany** i **mediany odchyleń bezwzględnych** (MAD, *median absolute deviation*). Każdą obserwację przelicza się na odporny z-score, a odstającą jest ta, której z-score przekracza próg.

Istnieją dwa warianty:

* **dwustronny** – oznacza obserwacje nietypowo wysokie i nietypowo niskie ($\lvert z_t \rvert > k$),
* **jednostronny** – oznacza tylko obserwacje nietypowo wysokie ($z_t > k$); stosuje się go, gdy interesują nas wyłącznie odchylenia w górę.

Każdą obserwację ocenia się niezależnie od jej sąsiadów.

---

## 2. Definicja matematyczna

Wejście: szereg $x_1, \dots, x_N$.

### 2.1. Odporny z-score

$$
z_t = \frac{x_t - \mathrm{med}(x)}{\sigma_{\mathrm{MAD}}}, \qquad
\sigma_{\mathrm{MAD}} = 1{,}4826 \cdot \mathrm{med}\big|x - \mathrm{med}(x)\big|.
$$

Stała $1{,}4826$ normalizuje MAD do odchylenia standardowego rozkładu normalnego: dla danych normalnych $\sigma_{\mathrm{MAD}} \approx \sigma$. Mediana i MAD są odporne na obserwacje odstające, dopóki stanowią one wyraźnie mniej niż połowę punktów, więc odstające wartości nie przesuwają progów w swoją stronę, jak działoby się przy średniej i odchyleniu standardowym. Progi są wyrażone w jednostkach $\sigma_{\mathrm{MAD}}$, więc nie zależą od jednostek ani poziomu szeregu. Gdy MAD jest równy zero, implementacja przyjmuje $\sigma_{\mathrm{MAD}} = 10^{-8}$ (sekcja 8).

### 2.2. Reguła dwustronna

$$
\mathcal{I}_{\pm} = \lbrace t : \lvert z_t \rvert > k \rbrace .
$$

### 2.3. Reguła jednostronna

$$
\mathcal{I}_{+} = \lbrace t : z_t > k \rbrace .
$$

Odpowiednik dla wartości nietypowo niskich, $\mathcal{I}_{-} = \lbrace t : z_t < -k \rbrace$, daje zastosowanie reguły jednostronnej do szeregu $-x$ (wtedy $z_t$ zmienia znak). Zachodzi

$$
\mathcal{I}_{\pm} = \mathcal{I}_{+} \cup \mathcal{I}_{-},
$$

więc wariant dwustronny to połączenie dwóch jednostronnych. Kod projektu zawiera warianty $\mathcal{I}_{\pm}$ i $\mathcal{I}_{+}$.

**Przykład** ($k = 3$):

| $t$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| $z_t$ | 0,4 | **3,4** | 1,1 | −0,7 | **−3,8** | 0,2 | 2,9 | −1,5 |

Wariant dwustronny oznacza punkty $2$ i $5$ ($\mathcal{I}_{\pm} = \lbrace 2, 5 \rbrace$), a jednostronny wyłącznie punkt $2$ ($\mathcal{I}_{+} = \lbrace 2 \rbrace$). Punkt $7$ ($z_7 = 2{,}9$) nie przekracza progu, więc nie jest oznaczony w żadnym wariancie.

---

## 3. Algorytm i implementacja

Funkcje `filter_mad(r, k=3.0)` i `filter_mad_one_sided(r, k=3.0)` przyjmują analizowany szereg (argument `r`) i wykonują:

1. oblicza medianę i $\sigma_{\mathrm{MAD}}$, a z nich $z_t$ (sekcja 2.1),
2. wyznacza maskę oznaczeń: `abs(z) > k` (dwustronny) albo `z > k` (jednostronny),
3. ustawia wartość oznaczonych punktów na zero.

Koszt jest liniowy względem $N$ (poza wyznaczeniem mediany). Filtr jest jednoprzebiegowy.

---

## 4. Reguła filtra

Wynikiem filtra jest szereg o tej samej długości, w którym oznaczone punkty mają wartość zero:

$$
\tilde x_t =
\begin{cases}
0, & t \in \mathcal{I}, \\
x_t, & \text{w przeciwnym razie},
\end{cases}
$$

gdzie $\mathcal{I}$ to $\mathcal{I}_{\pm}$ albo $\mathcal{I}_{+}$. Zero jest sensownym zastąpieniem dla szeregu wycentrowanego wokół zera. Sama reguła wyznacza tylko zbiór $\mathcal{I}$, więc można użyć innego zastąpienia, np. mediany szeregu.

---

## 5. Własności

1. **Niezmienniczość na przekształcenia liniowe.** Dla $x_t \to a x_t + b$ ($a > 0$) mediana przesuwa się o $b$, a MAD skaluje o $a$, więc $z_t$ i zbiór $\mathcal{I}$ się nie zmieniają.
2. **Monotoniczność względem progu.** Obniżenie $k$ nie zmniejsza zbioru $\mathcal{I}$, a $\mathcal{I}_{+} \subseteq \mathcal{I}_{\pm}$.
3. **Zachowanie na szumie.** Dla niezależnego szumu normalnego $P(z > 3) \approx 0{,}135\%$ (wariant jednostronny), a $P(\lvert z \rvert > 3) \approx 0{,}27\%$ (dwustronny). Filtr oznacza więc średnio 1 punkt na ok. 740 (jednostronny) lub 370 (dwustronny) w szumie bez żadnych odchyleń. Dla szumu o innym rozkładzie lub z autokorelacją te odsetki są inne.

---

## 6. Parametry i wartości domyślne

| Parametr | Wartość domyślna | Znaczenie |
|---|---|---|
| `k` ($k$), wariant dwustronny | `2.25` | próg w jednostkach $\sigma_{\mathrm{MAD}}$; wyższy – oznaczane są tylko skrajniejsze punkty, niższy – więcej fałszywych alarmów w szumie |
| `k` ($k$), wariant jednostronny | `1.5` | jak wyżej |

Progi domyślne dobrano na 300 trajektoriach z generatora skalibrowanego na danych STMF dla Polski (pipeline iteracyjny z regresją harmoniczno-splajnową, 3 iteracje), minimalizując względny błąd linii bazowej (`case_study/MAD_dobor_progu.ipynb`). Wariant jednostronny osiąga najmniejszy błąd przy $k = 1{,}5$ (1,39% wobec 1,64% przy $k = 3$ i 3,95% bez filtra), a dwustronny przy $k = 2{,}25$ (1,56%). Przy niższym progu wariant dwustronny usuwa także tygodnie z niedoborem zgonów, co podnosi linię bazową, dlatego jego optimum leży wyżej. Ceną niskiego progu są fałszywe alarmy: przy $k = 1{,}5$ filtr oznacza 13% tygodni, w tym 2,7% tygodni spokojnych. Wcześniej oba warianty miały domyślnie $k = 3$ (reguła trzech odchyleń). Wywołanie z wartościami domyślnymi:

```python
from scr.estim_methods.outlier_filters import filter_mad, filter_mad_one_sided

x_clean = filter_mad(x)                        # dwustronny, k=2.25
x_clean = filter_mad_one_sided(x)              # jednostronny, k=1.5
x_clean = filter_mad_one_sided(x, k=1.5)       # to samo, jawnie
```

---

## 7. Przykład na danych syntetycznych

Notatnik `notebooks/MAD_filtr.ipynb` ilustruje podstawy działania obu wariantów na prostym, całkowicie syntetycznym szeregu: szumie gaussowskim $\mathcal N(0, 1)$ z kilkoma pojedynczymi odchyleniami w górę i w dół. Dane nie mają związku z danymi projektu i służą wyłącznie do pokazania, jak metoda działa. Notatnik zawiera:

* odporny z-score i próg o wartości domyślnej (sekcja 2),
* własną implementację obu wariantów wraz ze sprawdzeniem zgodności z `filter_mad` i `filter_mad_one_sided`,
* widok szeregu przed i po filtracji, z zaznaczonymi progami.

---

## 8. Ograniczenia

* **Każdy punkt jest oceniany osobno.** Filtr nie widzi, że sąsiednie punkty też są podwyższone, więc epizod trwający kilka punktów jest oznaczony tylko w tych punktach, które przekraczają próg, a jego zbocza zostają.
* **Jedna mediana i jedno $\sigma_{\mathrm{MAD}}$ dla całego szeregu.** Filtr zakłada, że szereg waha się wokół stałego poziomu ze stałą zmiennością. Trend lub zmiana wariancji w czasie przesuwa progi względem lokalnego poziomu i szumu, więc w razie potrzeby szereg należy najpierw wycentrować i pozbawić trendu. Odporność mediany i MAD wymaga ponadto, by punkty odstające stanowiły wyraźną mniejszość.
* **MAD równy zero.** Gdy ponad połowa wartości jest identyczna (np. dane dyskretne z wieloma zerami), MAD wynosi zero i przyjęte $\sigma_{\mathrm{MAD}} = 10^{-8}$ powoduje oznaczenie każdego punktu różnego od mediany.
* **Próg symetryczny w wariancie dwustronnym.** Dla rozkładów skośnych jeden próg po obu stronach mediany nie odpowiada tej samej liczbie punktów odstających po każdej stronie.
* **Twarda decyzja.** Filtr zwraca klasyfikację zero-jedynkową, bez miary pewności.
* **Próg jest ustalany z góry** i nie wynika z modelu danych; odsetki z sekcji 5 dotyczą szumu normalnego.

---

## 9. Możliwe rozszerzenia

* inne odporne estymatory skali (np. $Q_n$, $S_n$) zamiast MAD,
* lokalna skala i lokalna mediana (kroczący MAD) zamiast globalnych,
* uwzględnienie sąsiedztwa punktu, np. drugi, niższy próg dla punktów sąsiadujących z oznaczonymi,
* osobne progi dla strony górnej i dolnej.

---

## 10. Literatura

* Hampel, F. R. (1974). The Influence Curve and Its Role in Robust Estimation. *Journal of the American Statistical Association*, 69(346), 383–393. – MAD jako odporny estymator skali; punkt załamania mediany i MAD równy 50%.
* Iglewicz, B., & Hoaglin, D. C. (1993). *How to Detect and Handle Outliers*. ASQC Quality Press. – odporny (zmodyfikowany) z-score oparty na medianie i MAD oraz reguła progowa do wskazywania obserwacji odstających.
