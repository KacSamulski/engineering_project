# Generator syntetycznych trajektorii skalibrowany do danych STMF

Implementacja: `scr/automated_analysis/scenarios.py` (presety), `baseline_gen.py` (`create_seasonal_baseline`), `excess_gen.py` (`get_seasonal_excess`), sprawdzenie: `scr/automated_analysis/calibration.py`. W aplikacji: **Porównywarka metod → Scenariusz generatora**. Zwięzły opis samego modelu (wzory, parametry): [generator_model.md](generator_model.md).

---

## 1. Po co

Dawny generator (dziś scenariusz **Stres-test**) tworzył szeregi zupełnie niepodobne do tygodniowej śmiertelności w Polsce. Zmierzone tą samą procedurą co dane (p. 4), ogółem, obie płcie:

| Cecha | Dane | Dawny generator |
|---|---|---|
| zmiana trendu w całym okresie | ×1,14 | ×4,1 |
| amplituda sezonowości (względna) | 7,4% | 16% |
| szczyt sezonowości | tydz. 5 (luty) | losowy – zimą w ok. 40% trajektorii |
| epizody nadwyżki na rok | 0,68 | 2,0 |
| mediana długości epizodu | 5,5 tyg. | 1 tydz. |
| mediana szczytu epizodu | +19% | +62% |
| epizody 1-tygodniowe | 19% | 82% |

Przyczyny: trend skalowany min-max do [0,05; 0,25] (zawsze 5-krotna różnica), sezonowość addytywna o losowej fazie, `p_spike = 0.05` (średnio 2,6 pojedynczego skoku +30–100% rocznie – w danych skoki prawie nigdy nie są odosobnione, por. [uwagi.md](uwagi.md)), a fale z $k \sim U(1{,}1;\,10)$, $\theta \sim U(1;\,100)$ mają szczyt średnio po 174 tygodniach – wyglądają jak zmiana trendu.

---

## 2. Model

$$y_t = (B_t + E_t)\, e^{\varepsilon_t}, \qquad B_t = L \cdot \exp(T_t + S_t), \qquad E_t = B_t \cdot r_t$$

* **Trend** $T_t$ – log-liniowy z lekką krzywizną: łączna względna zmiana od początku do końca szeregu ~ $U$(`trend_change`), wyśrodkowany tak, że $L$ to średni poziom.
* **Sezonowość** $S_t$ – multiplikatywna (skaluje się z poziomem, jak w danych), dwie harmoniczne okresu 52,18 tyg., szczyt w tygodniu `peak_week` (zimą), amplituda (połowa rozstępu) ~ $U$(`seasonality_amp`).
* **Excess** $r_t$ – względny (0,2 = +20% ponad bazę):
  * **fale zimowe** – w każdym sezonie z prawdopodobieństwem `p_winter_wave` jedna fala zaczynająca się między połową listopada a lutym; kształt jak gęstość rozkładu gamma, $k \sim U(3, 6)$, $\theta \sim U(1; 2{,}2)$ losowane dla każdej fali (szczyt po 2–11 tyg.), wysokość szczytu ~ $U$(`min_gamma_wave`, `max_gamma_wave`),
  * **skoki latem** (upały) – w każdym roku z prawdopodobieństwem `p_summer_spike` skok w tyg. 24–33 trwający 1–2 tygodnie,
  * **pandemia** (opcjonalnie) – 2–3 duże fale co 20–45 tygodni, pierwsza jesienią; ma własny generator liczb losowych, więc przy tym samym seedzie jej włączenie nie zmienia bazy, fal ani szumu – można porównywać pary trajektorii z pandemią i bez.
* **Szum** $\varepsilon_t$ – AR(1) o wariancji brzegowej $\sigma^2$ (jak wcześniej).

Każdy parametr scenariusza to liczba albo para (lo, hi) – wtedy losowany dla każdej trajektorii.

---

## 3. Presety (obie płcie)

| Grupa | Poziom | Zmiana trendu | Sezonowość | Szczyt (tydz.) | σ | φ | Fale zimowe: szansa, wysokość | Skoki latem: szansa, wysokość | Pandemia |
|---|---|---|---|---|---|---|---|---|---|
| Ogółem | 0,0103 | 0…+35% | 4–8,5% | 1–6 | 0,040 | 0,52 | 0,55; 8–30% | 0,30; 10–25% | 45–110% |
| 0–14 | 0,0004 | −70…−45% | 2–6% | 22–30 | 0,16 | 0,10 | – | – | wyłączona |
| 15–64 | 0,0038 | −35…−5% | 2–5% | 49–3 | 0,045 | 0,42 | 0,10; 6–20% | 0,12; 10–22% | 30–75% |
| 65–74 | 0,0252 | −40…−10% | 3,5–7,5% | 1–6 | 0,042 | 0,37 | 0,30; 7–26% | 0,15; 10–22% | 45–110% |
| 75–84 | 0,059 | −45…−15% | 3–8% | 1–6 | 0,046 | 0,45 | 0,75; 8–38% | 0,30; 10–25% | 55–140% |
| 85+ | 0,166 | −35…−5% | 6–11% | 1–6 | 0,060 | 0,52 | 0,65; 10–44% | 0,30; 15–35% | 50–115% |

Długość szeregu: 1383 tygodnie (jak dane, 2000–2026). Pandemia jest domyślnie włączona (w danych jest COVID-19), poza grupą 0–14, w której dane nie pokazują nadwyżki – MRS nic tam nie usuwa ([mrs.md](mrs.md)), a „epizody” to pojedyncze tygodnie wybijające się z szumu Poissona (ok. 49 zgonów tygodniowo). Dlatego w 0–14 nie ma też fal ani skoków – sam szum odtwarza liczbę takich epizodów (0,30 rocznie).

Amplituda i szczyt sezonowości w presetach to **prawdziwe** parametry bazy – amplituda jest trochę niższa, a szczyt o tydzień wcześniejszy niż zmierzone na danych, bo fale zimowe częściowo „wchodzą” w oszacowaną sezonowość.

---

## 4. Jak sprawdzaliśmy

Te same cechy liczymy dla danych i dla trajektorii z generatora **tą samą procedurą**, więc liczby są porównywalne 1:1:

* baza – pipeline iteracyjny OLS + MRS, reszty $r_t = y_t / B_t - 1$,
* szum – odporne $\sigma$ (MAD) reszt logarytmicznych i ich autokorelacja rzędu 1 w spokojnych tygodniach,
* epizody nadwyżki – histereza: odcinek z $r_t > 1{,}5\sigma$, w którym choć raz $r_t > 3\sigma$,
* sezonowość – profil bazy względem średniej kroczącej 52 tyg., trend – średnia bazy w pierwszym i ostatnim pełnym roku.

Bez pandemii (dane bez lat 2020–2022, generator: mediana ze 100 trajektorii):

| Grupa | Sezonowość | σ | φ | Epizody / rok | Długość epizodu | Szczyt epizodu |
|---|---|---|---|---|---|---|
| Ogółem | 7,4% / 7,5% | 0,046 / 0,046 | 0,55 / 0,55 | 0,68 / 0,64 | 5,5 / 5 | +19% / +21% |
| 0–14 | 4,7% / 4,9% | 0,159 / 0,161 | 0,09 / 0,09 | 0,30 / 0,30 | 1 / 1 | +57% / +53% |
| 15–64 | 3,9% / 3,9% | 0,046 / 0,046 | 0,40 / 0,40 | 0,21 / 0,23 | 2 / 2 | +18% / +17% |
| 65–74 | 6,8% / 6,7% | 0,046 / 0,046 | 0,41 / 0,40 | 0,34 / 0,34 | 5 / 4 | +18% / +19% |
| 75–84 | 8,7% / 8,3% | 0,055 / 0,058 | 0,54 / 0,57 | 0,60 / 0,64 | 6 / 5 | +22% / +24% |
| 85+ | 11,0% / 11,3% | 0,071 / 0,072 | 0,57 / 0,57 | 0,64 / 0,64 | 6 / 5 | +28% / +30% |

(dane / generator). Z pandemią (cały szereg z danych):

| Grupa | Największy szczyt | Udział tygodni usuniętych przez MRS |
|---|---|---|
| Ogółem | +100% / +96% | 10,6% / 9,6% |
| 15–64 | +68% / +66% | 5,1% / 3,1% |
| 65–74 | +98% / +94% | 6,1% / 5,6% |
| 75–84 | +126% / +123% | 9,7% / 11,1% |
| 85+ | +106% / +103% | 12,9% / 11,6% |

Wartości z danych mieszczą się w przedziale p10–p90 generatora dla prawie wszystkich cech i grup. Ponowne sprawdzenie (np. po zmianie presetów):

```
python -m scr.automated_analysis.calibration              # wszystkie grupy, bez pandemii
python -m scr.automated_analysis.calibration Total 85+ --pandemic
```

---

## 5. Ograniczenia i uwagi

* **Epizody są ok. 1 tydzień krótsze** niż w danych (grupy 65+). Dłuższe fale nie pomagają – częściowo wchodzą w oszacowaną sezonowość i szum. Prawdziwe sezony grypy mają czasem dwa szczyty (grypa A, potem B), czego model jednej fali nie oddaje.
* **Metryki w porównywarce są w jednostkach współczynnika zgonów** (RMSE, MAE, bias…). Przy poziomie ok. 0,01 zamiast 0,05–0,25 wartości są wielokrotnie mniejsze niż w dawnym generatorze i nie da się ich porównać ze starymi wynikami. Ranking metod można porównywać.
* **Definicja bazy**: typowa zima to sezonowość, sezon cięższy niż zwykle to nadwyżka – tak samo jak w metodach estymacji w projekcie.
* **Stres-test** zostaje: częste, silne anomalie wciąż dobrze sprawdzają odporność metod. Tryb bez scenariusza (`MonteCarloTester` bez argumentu `scenario`) działa dokładnie jak wcześniej, więc wyniki np. z `MRS.ipynb` są odtwarzalne.
