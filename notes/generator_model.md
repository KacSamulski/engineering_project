# Model generatora syntetycznych trajektorii (scenariusze kalibrowane)

Kod: `scr/automated_analysis/baseline_gen.py` (`create_seasonal_baseline`), `excess_gen.py` (`get_seasonal_excess`), `scenarios.py` (presety). W aplikacji: zakładka **Generator trajektorii** rozkłada przykładową trajektorię na te składowe (`Scenario.generate(..., parts=...)` zwraca składowe i wylosowane parametry bez zmiany wyniku). Dobór wartości i sprawdzenie na danych: [generator_kalibracja.md](generator_kalibracja.md). Dawny model zostaje jako scenariusz „Stres-test” i działa bez zmian.

---

## 1. Trajektoria

$$y_t = (B_t + E_t)\, e^{\varepsilon_t}, \qquad E_t = B_t \, r_t, \qquad t = 0, \dots, n-1$$

* $B_t$ – linia bazowa, $r_t$ – nadwyżka względna (0,2 = +20%), $\varepsilon_t$ – szum.
* Tydzień $t = 0$ to tydzień roku `start_week` (domyślnie 1, jak 2000-W01 w danych). Okres roczny $P = 365{,}2425 / 7 \approx 52{,}18$.
* Domyślna długość: $n = 1383$ (jak dane STMF 2000–2026).

## 2. Linia bazowa

$$B_t = L \cdot \exp(T_t + S_t)$$

* **Trend** (log-liniowy z krzywizną, wyśrodkowany – $L$ to średnia geometryczna trendu $L e^{T_t}$):
  $T_t = \ln(1+\Delta)\, x_t + \kappa\, x_t (x_t - 1) - \overline{(\cdot)}$, gdzie $x_t = t/(n-1)$, $\Delta$ – względna zmiana trendu od początku do końca szeregu, $\kappa$ – krzywizna.
* **Sezonowość** (multiplikatywna, stała faza):
  $S_t = A\, \tilde s(\varphi_t)$, $\;\varphi_t = 2\pi (t + \text{start\_week} - \text{peak\_week}) / P$, $\;s(\varphi) = \cos\varphi + w \cos(2\varphi + \delta)$, $\delta \sim U(-0{,}5;\, 0{,}5)$.
  $\tilde s$ to $s$ przeskalowane do $[-1, 1]$ na pełnym cyklu, więc $A$ to połowa rozstępu szczyt–dołek na skali log. Szczyt wypada w tygodniu `peak_week` z dokładnością do ok. 1,3 tygodnia (przesunięcie $\delta$ drugiej harmonicznej, przy $w \le 0{,}4$).
  Normalizacja wyrównuje szczyt i dołek, a nie średnią: przy $w > 0$ średnia $\tilde s$ w roku to od −0,33 do −0,09, więc baza leży średnio o ok. $0{,}1A$–$0{,}3A$ poniżej trendu – $L e^{T_t}$ to środek sezonowego wahania, a nie średnia roczna bazy.

## 3. Nadwyżka $r_t$

Fale mają kształt jak gęstość rozkładu gamma, ze szczytem równym 1 po $(k-1)\theta$ tygodniach od startu $t_0$:

$$g(x; k, \theta) = \left(\frac{x}{(k-1)\theta}\right)^{k-1} e^{(k-1) - x/\theta}, \quad x = t - t_0 > 0$$

Składniki się sumują (fale mogą na siebie nachodzić):

* **Fale zimowe** – w każdym sezonie $j$ z prawdopodobieństwem $p_w$ jedna fala $\gamma\, g(t - t_0)$, start $t_0 = jP + u - \text{start\_week}$, $u \sim U(-6, 8)$ (od połowy listopada do lutego). $\gamma$, $k$, $\theta$ losowane osobno dla każdej fali. Sezon sprzed początku szeregu też jest losowany, więc szereg może zacząć się w trakcie fali.
* **Skoki latem** (upały) – w każdym roku z prawdopodobieństwem $p_s$ skok $\gamma$ w tygodniu $u \sim U(24, 33)$; z prawdopodobieństwem 0,5 także w następnym tygodniu, o wysokości $U(0{,}3;\, 0{,}8)\cdot\gamma$.
* **Pandemia** (opcjonalnie) – 2–3 fale: pierwsza startuje jesienią (tydz. $U(36, 46)$) roku wypadającego w ułamku $U(0{,}3;\, 0{,}8)$ szeregu, kolejne co $U(20, 45)$ tygodni; $k \sim U(4, 8)$, $\theta \sim U(1, 2)$. Ma własny generator liczb losowych – przy tym samym seedzie jej włączenie nie zmienia bazy, fal, skoków ani szumu.

## 4. Szum

$$\varepsilon_t = \phi\, \varepsilon_{t-1} + \eta_t, \qquad \eta_t \sim N\big(0,\ \sigma^2 (1 - \phi^2)\big), \qquad \varepsilon_0 \sim N(0, \sigma^2)$$

Wariancja brzegowa zawsze $\sigma^2$ – $\phi$ zmienia tylko autokorelację.

## 5. Parametry

Każdy parametr to liczba albo para (lo, hi) – wtedy losowany z rozkładu jednostajnego osobno dla każdej trajektorii. Wartości dla grupy „ogółem” (presety pozostałych grup: [generator_kalibracja.md](generator_kalibracja.md), p. 3):

| Symbol | Parametr w kodzie | Ogółem |
|---|---|---|
| $L$ | `level` | 0,0103 |
| $\Delta$ | `trend_change` | 0 … +0,35 |
| $\kappa$ | `curvature` | −0,15 … 0,15 |
| $A$ | `seasonality_amp` | 0,04 … 0,085 |
| – | `peak_week` | 1 … 6 |
| $w$ | `second_harmonic` | 0,1 … 0,4 |
| $p_w$, $\gamma$ | `p_winter_wave`, `min/max_gamma_wave` | 0,55; 0,08 … 0,30 |
| $k$, $\theta$ fal zimowych | `wave_k`, `wave_theta` | 3 … 6; 1,0 … 2,2 |
| $p_s$, $\gamma$ | `p_summer_spike`, `min/max_gamma_spike` | 0,30; 0,10 … 0,25 |
| pandemia, $\gamma$ | `pandemic`, `min/max_gamma_pandemic` | tak; 0,45 … 1,10 |
| $\sigma$, $\phi$ | `sigma`, `phi` | 0,040; 0,52 |

Użycie:

```python
from scr.automated_analysis.scenarios import SCENARIOS
tester = MonteCarloTester(seed=42, scenario=SCENARIOS['85+'])
tester.perform_test(..., egen_gen_kwargs={'pandemic': False}, eps_kwargs={'sigma': 0.05})  # nadpisanie pojedynczych parametrów
```

## 6. Czego model nie ma

* jednej fali na sezon nie da się rozbić na dwa szczyty (grypa A, potem B) – epizody w grupach 65+ są o ok. tydzień krótsze niż w danych,
* sezonowość jest co roku taka sama (bez zmian amplitudy i fazy między latami),
* brak ujemnej nadwyżki (np. niedoboru zgonów po fali),
* szum jest lognormalny, a nie Poissona – przy małych liczbach zgonów (0–14) to przybliżenie,
* presety są tylko dla obu płci łącznie, a pandemia najwyżej jedna na trajektorię.
