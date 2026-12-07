# VPT1 – jednostronny filtr kwantylowy outlierów

Przykład użycia na danych syntetycznych: `notebooks/VPT1_filtr.ipynb`.

## 1. Cel i idea metody

**VPT1** jest nieparametrycznym **filtrem outlierów**: otrzymuje szereg reszt po wstępnym usunięciu trendu i sezonowości i identyfikuje tygodnie o skrajnie wysokich wartościach, neutralizując je przed ponowną estymacją linii bazowej.

 W literaturze energetycznej wariant kwantylowy VPT1 definiowany jest symetrycznie jako dwustronne odcięcie skrajnych obserwacji powyżej górnego i poniżej dolnego kwantyla (Janczura i in., 2013). Na potrzeby modelowania szeregów umieralności filtr został zaadaptowany do postaci **jednostronnej** z progiem na poziomie 95. percentyla.

---

## 2. Definicja matematyczna

### 2.1. Postać klasyczna (dwustronna)

W oryginalnym wariancie dwustronnym dla wektora reszt $r_t$ ($t = 1, \dots, N$) i poziomu odcięcia $\alpha$ (standardowo $\alpha = 2{,}5\%$) za anomalie uznaje się obserwacje z obu ogonów rozkładu:

$$
\mathcal{I}_{\mathrm{sym}} = \lbrace t : r_t < q_{\alpha} \;\text{ lub }\; r_t > q_{1 - \alpha} \rbrace,
$$

gdzie $q_p$ oznacza $p$-ty kwantyl empiryczny wektora $r$. Wykryte obserwacje zastępuje się wartością oczekiwaną reszt (zerem).

### 2.2. Postać zaadaptowana do danych umieralności (jednostronna)

W implementacji projektowej dla wektora reszt $r = (r_1, \dots, r_N)$ wyznacza się próg odcięcia $T_{\mathrm{VPT1}}$ jako 95. percentyl empiryczny:

$$
T_{\mathrm{VPT1}} = q_{0{,}95}(r).
$$

Reguła filtra ma postać:

$$
\tilde{r}_t =
\begin{cases}
0, & \text{gdy } r_t > T_{\mathrm{VPT1}}, \\
r_t, & \text{w przeciwnym razie}.
\end{cases}
$$

Wszystkie tygodnie ze zbiorem indeksów $\mathcal{I}_{\mathrm{VPT1}} = \lbrace t : r_t > q_{0{,}95}(r) \rbrace$ otrzymują resztę równą $0$, podczas gdy pozostałe obserwacje pozostają niezmienione.

---

## 3. Uzasadnienie adaptacji dla szeregów zgonów

Przejście z reguły dwustronnej ($\alpha = 2{,}5\%$ z każdej strony) na regułę jednostronną ($5\%$ od góry) wynika z trzech własności danych demograficznych:

1. **Jednostronna asymetria anomalii:** epidemie grypy, fale pandemii COVID-19 oraz fale upałów wywołują wyłącznie gwałtowne **dodatnie** skoki śmiertelności.
2. **Brak ujemnych szoków wymagających usuwania:** ujemne wartości reszt odpowiadają zwykle łagodnym zimom lub naturalnemu szumowi losowemu. Zastępowanie dolnych $2{,}5\%$ reszt zerem prowadziłoby do sztucznego zawyżania najniższych obserwacji i obciążania bazy w górę.
3. **Czas trwania fal epidemicznych:** w danych energetycznych skoki to często pojedyncze punkty stanowiące ułamek procenta próby. W szeregach umieralności same fale COVID-19 i silniejsze sezony grypowe obejmują łącznie kilkadziesiąt tygodni (w danych używanych w aplikacji ok. 4–5% próby). Próg 97,5. percentyla odciąłby zaledwie ~31 tygodni, podczas gdy próg 95. percentyla obejmuje górne 5% obserwacji, przechwytując również część zboczy fal.


---

## 4. Parametry i ich dobór

| Parametr | Wartość domyślna | Wpływ na działanie filtra |
|---|---|---|
| `percentile` | `95.0` | Odsetek obserwacji pozostawionych bez zmian; górne $(100 - \mathrm{percentile})\%$ największych reszt jest zerowane. Mniejsza wartość oznacza bardziej agresywne przycinanie fal (kosztem częstszych fałszywych alarmów), większa – większe ryzyko przepuszczenia zboczy fali. |

---

## 5. Zalety i ograniczenia

* **Prostota i brak założeń parametrycznych:** filtr nie zakłada normalności rozkładu reszt ani konkretnej struktury autokorelacji, a jego złożoność obliczeniowa jest minimalna.
* **Stały odsetek odcinanych obserwacji:** jest to najważniejsze ograniczenie metody. VPT1 **zawsze** usuwa dokładnie $5\%$ najwyższych reszt, niezależnie od tego, czy w danym szeregu rzeczywiście wystąpiły epidemie:
  * na szeregu bez epidemii (np. czysty szum lub grupa wiekowa 0–14 lat) filtr niepotrzebnie zeruje $5\%$ najwyższych realizacji normalnego szumu, co może lekko zaniżyć linię bazową,
  * gdy łączny czas trwania fal przekracza $5\%$ długości szeregu, część tygodni na zboczach fal pozostaje nieusunięta; gdy jest krótszy niż $5\%$, usuwane są również zwykłe tygodnie z górnego ogona szumu.
* **Brak uwzględnienia ciągłości czasowej:** w przeciwieństwie do histerezy czy MRS, VPT1 ocenia każdy tydzień niezależnie od sąsiedztwa, nie wykorzystując faktu, że fale epidemiczne tworzą spójne odcinki w czasie.

---

## 6. Literatura

* Janczura, J., Trück, S., Weron, R., Wolff, R. C. (2013). Identifying spikes and seasonal components in electricity spot price data: A guide to robust modeling. *Energy Economics*, 38, 96–110.

