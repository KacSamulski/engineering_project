# Pipeline iteracyjny – odporna estymacja bazy przez nieodporną dekompozycję i filtr outlierów

---

## 1. Idea

Metody dekompozycji z kroku 1 (OLS, sin-EWMA, Wavelet) same w sobie są **nieodporne** – fale nadmiarowych zgonów (np. COVID) podnoszą wyznaczoną bazę. Zamiast budować odporność w każdą z nich osobno, pipeline robi to „z zewnątrz”:

1. wyznacza wstępną bazę metodą nieodporną,
2. w resztach wykrywa outliery i je neutralizuje,
3. z oczyszczonych reszt odbudowuje szereg bez anomalii,
4. powtarza kroki 1–3, a na końcu liczy bazę jeszcze raz tą samą metodą.

Odporność wynika więc z **filtra** i **pętli**, a nie z samej dekompozycji. Dzięki temu każdy dekompozytor można łączyć z każdym filtrem.

---

## 2. Schemat

Niech $y_t$ – oryginalny szereg (tygodniowy), $D(\cdot)$ – wybrany dekompozytor, $F(\cdot)$ – wybrany filtr, $y^{(0)} = y$.

Dla $i = 1, \dots, n_{\text{iter}}$:

* **KROK 1 – wstępna dekompozycja:** $B^{(i)}_t = D\big(y^{(i-1)}\big)_t$ (trend + sezonowość),
* **KROK 2 – filtr outlierów** na resztach **względnych**, liczonych względem **oryginalnych** danych:
  $$r_t = \frac{y_t - B^{(i)}_t}{B^{(i)}_t} , \qquad \tilde r = F(r)$$
* **KROK 3 – dodanie z powrotem trendu i sezonowości:** $y^{(i)}_t = B^{(i)}_t\,(1 + \tilde r_t)$,
* **warunek stopu:** jeśli zbiór tygodni oznaczonych jako outliery jest taki sam jak w poprzednim przebiegu – koniec pętli.

**KROK 4 – ostateczna estymacja:** $\hat B = D\big(y^{(i)}\big)$ – ta sama metoda co w kroku 1.

Szczegóły, które mają znaczenie:

* **Reszty względne** ($\frac{y-B}{B} $) są w tej samej skali co Excess w Analyzerze, więc progi filtrów nie zależą od poziomu szeregu (różne grupy wiekowe, rosnący trend).
* **Reszty zawsze względem oryginału.** Tydzień, który w jednej iteracji był outlierem, a w następnej już nie jest (bo baza się przesunęła), wraca do swojej prawdziwej wartości – nie zostaje „naprawiony” na zawsze.
* **Outlier → reszta 0**, czyli w kroku 3 tydzień dostaje wartość bazy $B_t$. Wyjątek: RFD (patrz niżej).
* Filtr **„Brak”** = sam krok 1, bez pętli – punkt odniesienia (wersja nieodporna).

---

## 3. KROK 1 / 4 – dekompozytory (nieodporne)

| Nazwa | Funkcja | Opis |
|---|---|---|
| Regresja harmoniczno-splajnowa (OLS) | `baselines.baseline_ols_raw` | MNK: stała + naturalny splajn trendu (`df=6`) + 2 harmoniczne o okresie 52,18 tyg. |
| sin-EWMA (nieodporny) | `baselines.sin_ewma` | Na $\log y$: trend liniowy + 2 harmoniczne (MNK), potem EWMA reszt (`span=91`); $B = \exp(S + T)$. Opis: [sin_ewma_ltsc.md](sin_ewma_ltsc.md). |
| Wavelet 6 (nieodporny) + RSC | `iterative.decomp_wavelet6_rsc` | Trend: à trous z filtrem $B_3$-spline, 6 poziomów (~64 tyg.), jedna dekompozycja bez korekty MAD. Sezonowość: RSC – mediana dla każdej pozycji w 52-tygodniowym cyklu, liczona na $y - \text{LTSC}$. $B = \text{LTSC} + \text{RSC}$. Opis falek: [wavelet_ltsc.md](wavelet_ltsc.md). |

---

## 4. KROK 2 – filtry outlierów

Oznaczenia: $\operatorname{med}(r)$ – mediana reszt, $\sigma_{\text{MAD}} = 1{,}4826 \cdot \operatorname{med}\big(|r - \operatorname{med}(r)|\big)$, $z_t = \dfrac{r_t - \operatorname{med}(r)}{\sigma_{\text{MAD}}}$.

| Filtr | Reguła wykrycia | Zastąpienie | Strony |
|---|---|---|---|
| **RFD** | $\lvert \Delta \tilde r_t \rvert > 3 \cdot \operatorname{std}(\Delta \tilde r)$, iteracyjnie (do 50 razy) | wartość z poprzedniego tygodnia | obie |
| **VPT1** | $r_t$ powyżej 95. percentyla $r$ | 0 | tylko nadwyżki |
| **MAD** | $\lvert z_t \rvert > 2{,}25$ | 0 | obie |
| **MAD jednostronny** | $z_t > 1{,}5$ | 0 | tylko nadwyżki |
| **Histereza** | każdy ciągły odcinek z $z_t > 0{,}25$, w którym choć jeden tydzień ma $z_t > 2{,}25$ | 0 | tylko nadwyżki |
| **MRS** | $P(\text{epidemia}_t) > 0{,}5$ w 2-stanowym modelu przełączania reżimów Markowa (EM) i $r_t > \operatorname{med}(r)$ | 0 | tylko nadwyżki |

Uwagi:

* **RFD** został w oryginalnej postaci (jak w OLS + RFD). Reaguje na skoki w różnicach, więc na wielotygodniowej fali oznacza głównie jej początek, a zastępowanie wartością z poprzedniego tygodnia przenosi podwyższony poziom dalej. W praktyce **pogarsza** wynik względem samego kroku 1 (tabela w p. 6).
* **MAD** i **MAD jednostronny** oceniają każdy tydzień osobno, na podstawie odpornego z-score. Szczegóły: [mad.md](mad.md).
* **Histereza** łapie całą falę – narastające i opadające zbocze – a nie tylko szczyt, jak MAD z jednym progiem. Odpowiada to uwadze, że skoki w naszych danych prawie nigdy nie są odosobnione. Szczegóły: [histereza.md](histereza.md).
* **MRS** nie ma progu na wielkość reszty: model sam szacuje z danych, jak wygląda i jak długo trwa epidemia, i podaje prawdopodobieństwo epidemii dla każdego tygodnia. Szczegóły: [mrs.md](mrs.md).
* Progi są obecnie **wpisane na sztywno** – w aplikacji nie da się ich zmienić. Progi MAD (2,25 dwustronny, 1,5 jednostronny) i histerezy (2,25; 0,25) dobrano na trajektoriach z generatora w `case_study/MAD_dobor_progu.ipynb` i `case_study/Histereza_dobor_progow.ipynb`; RFD (3) i VPT1 (95. percentyl) mają wartości klasyczne.

---