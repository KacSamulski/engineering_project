# Kalibracja generatora danych syntetycznych do danych STMF (Polska)

Ten katalog zawiera skrypty, z których wynikają obecne wartości domyślne generatora
(`BaselineGenerator`, `ExcessGenerator`, `MonteCarloTester`, aplikacja „Porównywarka metod”),
oraz zapis przebiegu kalibracji.

**Dane referencyjne:** `data/POLstmfout.csv`, Polska, współczynnik zgonów `rate_Total`, obie płcie,
1383 tygodnie od 2000-01-03 do 2026-06-29.

## Uruchomienie

Wszystkie skrypty uruchamia się z katalogu głównego repozytorium, np.:

```bash
.venv/bin/python case_study/generator_calibration/05_verify.py
```

| Plik | Zawartość |
|---|---|
| `common.py` | Wczytanie szeregu, odporna baza referencyjna, nadwyżka względna, kształt fali, wykrywanie epizodów. |
| `01_diagnose_old_defaults.py` | Diagnoza: jak długie były fale przy starych ustawieniach i jak długie są epizody w danych. |
| `02_baseline_and_noise.py` | Trend, sezonowość i szum: `n`, `min_y`, `max_y`, `seasonality_amp`, `sigma`, `phi`. |
| `03_waves.py` | Dopasowanie kształtu fali do sezonów grypy i fal COVID: `gamma_wave`, `k`, `theta`, `p_wave`, parametry pandemii. |
| `04_spikes.py` | Krótkie piki (1–2 tygodnie): `p_spike`, `gamma_spike`. |
| `05_verify.py` | Weryfikacja: statystyki 300 trajektorii z generatora a dane, dla starych i obecnych ustawień. |
| `06_pandemic_check.py` | Sprawdzenie składnika pandemicznego z wartościami domyślnymi. |
| `run_model_domyslny_2.sh` | Powtórzenie całej kalibracji z bazą sin-EWMA + histereza (patrz sekcja *model_domyślny_2*). |
| `run_model_domyslny_3.sh` | To samo z bazą Wavelet 6 + RSC + histereza (sekcja *model_domyślny_3*). |
| `outputs/*.txt` | Wyniki skryptów dla `model_domyślny` (baza OLS) z ostatniego uruchomienia. |
| `outputs/model_domyslny_2/*.txt`, `outputs/model_domyslny_3/*.txt` | Wyniki skryptów dla `model_domyślny_2` i `model_domyślny_3`. |

Skrypty są deterministyczne (stałe seedy), więc po ponownym uruchomieniu dają te same liczby.

Baza referencyjna jest wybierana zmienną środowiskową `CALIB_MODEL`: `model_domyslny` (domyślnie, opisany
niżej odporny OLS), `model_domyslny_2` (sin-EWMA z histerezą) albo `model_domyslny_3` (Wavelet 6 + RSC z histerezą).
Wartości domyślne generatora w kodzie to `model_domyślny`; parametry pozostałych są w `scr/automated_analysis/presets.py`.

## Baza referencyjna i nadwyżka

Prawdziwej linii bazowej w danych nie znamy, więc wszystkie porównania liczone są względem
**odpornej bazy referencyjnej** (`common.fit_reference_baseline`):

- model: `log(y) = trend liniowy + 3 harmoniczne` o okresie roku (52,18 tygodnia);
- dopasowanie tylko na latach 2000–2019, żeby COVID nie podniósł bazy;
- iteracyjne odrzucanie tygodni z resztą powyżej 2 sd (epidemie, upały) i poniżej −3 sd.

Nadwyżka względna to `y / B − 1`. Wszystkie wyniki zależą od tej bazy, więc są szacunkami, a nie dokładnymi wartościami.

## Przebieg kalibracji

### 1. Diagnoza starych ustawień

Stare ustawienia generowały fale o kształcie gamma z `k ~ U(1,1; 10)` i `θ ~ U(1; 100)` tygodni.
Mediana szerokości fali w połowie wysokości (FWHM) wynosiła **214 tygodni** (5–95%: 25–545),
a tylko 1,9% fal miało FWHM ≤ 12 tygodni.

W danych:
- sezony grypy dają 3–11 tygodni nadwyżki powyżej 10%;
- pojedyncze fale COVID mają FWHM 7–9 tygodni;
- najdłuższy ciągły epizod powyżej 10% (wrzesień 2020 – czerwiec 2021) to dwie fale COVID tuż po sobie.

Fale generatora były więc ok. 25–30 razy za szerokie i wyglądały jak dodatkowy trend, a nie jak anomalie.
Także linia bazowa nie pasowała do danych: trend zmieniał się 5-krotnie (0,05 → 0,25),
a sezonowość miała stałą amplitudę bezwzględną 0,03, czyli od ±12% do ±60% poziomu bazy.

### 2. Linia bazowa i szum (`02_baseline_and_noise.py`)

| Wielkość | Dane | Przyjęta wartość domyślna |
|---|---|---|
| długość szeregu | 1383 tygodnie | `n = 1383` |
| poziom bazy | średnio 0,00985 | `min_y = 0.0095`, `max_y = 0.0110` |
| zmiana trendu na cały szereg | ×1,16 (0,00912 → 0,01059) | ×1,16 |
| amplituda sezonowości | ±8,4% poziomu (≈ 0,00083) | `seasonality_amp = 0.0008` |
| harmoniczne 2. i 3. względem 1. | 0,11 i 0,10 | `n_harmonics = 3` (generator losuje wagi 0,2–1,0 / h) |
| odchylenie log-reszt (spokojne tygodnie) | 0,0286 | `sigma = 0.03` |
| autokorelacja log-reszt | 0,44 | `phi = 0.4` |

Wartości bazy podano w prawdziwej skali (roczny współczynnik zgonów ok. 0,01). Pozostałe parametry
są względne (amplitudy to wielokrotności bazy, a szum jest multiplikatywny), więc nie zależą od tej skali.

### 3. Fale – epidemie sezonowe (`03_waves.py`)

Do 12 sezonów grypy i 3 fal COVID dopasowano krzywą z generatora `c + γ·shape(t − t0; k, θ)`:

- **Amplituda grypy:** γ = 0,13–0,35, mediana 0,19 → `min_gamma_wave = 0.10`, `max_gamma_wave = 0.28`.
  Górna granica to 0,28, a nie 0,35, z powodu weryfikacji w kroku 5.
- **Szerokość:** FWHM 3,7–15,1 tygodnia, mediana 7,6. Fale są prawie symetryczne:
  dopasowanie często dochodzi do górnej granicy `k = 60`.
  Osobno `k` i `θ` są słabo identyfikowalne, stabilne są FWHM i amplituda.
  Przyjęto `k ~ U(5, 15)` i `θ ~ U(0,6; 1,4)`. Daje to FWHM 3,8–10,2 tygodnia (mediana 6,5) i fale bliskie symetrycznym.
- **Częstość:** w latach 2000–2019 było 8 wyraźnych fal (≥ 3 tygodnie powyżej 10%), czyli 0,40 rocznie,
  co odpowiada `p_wave ≈ 0.0077` na tydzień. Przyjęto `p_wave = 0.010`, bo w kroku 5 lepiej odtwarza
  liczbę epizodów ≥ 3 tygodni: część wygenerowanych fal jest mała i nie przekracza 10%.

### 4. Krótkie piki (`04_spikes.py`)

Pik to 1–2 tygodnie z log-nadwyżką powyżej 0,09 (ok. 3 sigma szumu). W danych:
- 37 takich epizodów w 1383 tygodniach, czyli 0,027 na tydzień;
- 21 z nich latem (upały), 7 na przełomie roku;
- obserwowana wysokość 10–25% bazy (mediana 12,6%).

Obserwowana wysokość zawiera szum, a piki poniżej progu nie są widoczne. Dlatego przyjęto
`p_spike = 0.02` oraz `min_gamma_spike = 0.05`, `max_gamma_spike = 0.20`.

### 5. Pandemia (`03_waves.py`, `06_pandemic_check.py`)

Fale COVID nie są szersze od fal grypy (FWHM 7,3–9,3 tygodnia). Różnią się trzema rzeczami:
- **wysokością:** γ = 0,64–0,89;
- **seryjnością:** 3 fale, szczyty 2020-11-02, 2021-04-05 i 2021-12-06, czyli odstępy 22 i 35 tygodni;
- **czasem trwania całego epizodu:** nadwyżka powyżej 10% od 2020-09-14 do 2022-04-04.

Dlatego pandemia jest osobnym składnikiem generatora (`ExcessGenerator.create_pandemic`):

| Parametr | Wartość domyślna | Źródło |
|---|---|---|
| `min/max_pandemic_waves` | 2 / 4 | 3 fale COVID |
| `min/max_gamma_pandemic` | 0,6 / 0,9 | γ fal COVID 0,64–0,89 |
| `min/max_pandemic_gap` | 20 / 36 tygodni | odstępy szczytów 22 i 35 tygodni |
| `p_pandemic` | 0,8 | wybór użytkownika: pandemia w większości trajektorii |

`k` i `θ` fal pandemicznych są losowane osobno dla każdej fali, z tych samych zakresów co fale grypy.

Wynik `06_pandemic_check.py` (500 trajektorii z pandemią):
- szczyty 0,53–1,01 × baza (mediana 0,74);
- 2, 3 lub 4 widoczne szczyty, mniej więcej po równo;
- odstępy szczytów z medianą 28 tygodni;
- okres pandemii trwa 29–131 tygodni (mediana 75; COVID ok. 81).

### 6. Weryfikacja (`05_verify.py`)

Statystyki nadwyżki względnej (y / B − 1), mediana po 300 trajektoriach.

**Bez pandemii**, n = 1044 tygodnie, dane 2000–2019:

| Statystyka | dane | stare ustawienia | wariant A (`max_gamma_wave = 0.35`) | **obecne** (`p_pandemic = 0`) |
|---|---|---|---|---|
| 90. percentyl | 8,7% | 84% | 7,2% | 6,9% |
| 99. percentyl | 23,7% | 145% | 27,6% | 23,3% |
| tygodnie > 10% | 8,0% | 49% | 7,6% | 7,0% |
| tygodnie > 20% | 1,4% | 41% | 2,9% | 1,9% |
| autokorelacja lag 1 | 0,69 | 0,85 | 0,73 | 0,68 |
| epizody > 10% trwające ≥ 3 tyg. / 1000 tyg. | 7,7 | 2,9 | 7,7 | 7,7 |
| najdłuższy epizod > 10% | 11 tyg. | 354 tyg. | 11 tyg. | 10 tyg. |
| baza maks./min. | 1,35 | 9,9 | 1,32 | 1,32 |

Obecne ustawienia odtwarzają dane 2000–2019 prawie we wszystkich statystykach. Wariant A miał za ciężki
górny ogon (99. percentyl, tygodnie > 20%), stąd obniżenie `max_gamma_wave` do 0,28. Krótkich
epizodów (1–2 tygodnie) jest nieco za mało: ok. 24 wobec 31 na 1000 tygodni.

**Z pandemią**, n = 1383 tygodnie, dane 2000–2026:

| Statystyka | dane | obecne (`p_pandemic = 0.8`) |
|---|---|---|
| 99. percentyl | 64% | 51% |
| tygodnie > 10% | 14,7% | 9,5% |
| tygodnie > 20% | 5,1% | 4,0% |
| najdłuższy epizod > 10% | 41 tyg. | 16 tyg. |
| najdłuższy epizod > 20% | 32 tyg. | 12 tyg. |

Z pandemią zgodność jest słabsza:
- **Brak długich ciągłych epizodów:** w danych dwie pierwsze fale COVID zlały się w jeden epizod
  trwający 41 tygodni. W generatorze nadwyżka między falami pandemii spada poniżej 10%.
- **Za mało nadwyżki w czasie pandemii:** w danych część nadwyżki z lat 2020–2022 utrzymywała się
  między falami. Generator tego nie odtwarza.
- **Jeden przypadek odniesienia:** pandemia w danych wystąpiła raz, więc te statystyki opierają się na jednym przypadku.

## Znane ograniczenia

- **Pora roku:** fale i piki są rozmieszczone losowo w ciągu roku, a w danych grypa przychodzi zimą, upały latem.
- **Kształt fal w trajektorii:** `k` i `θ` fal sezonowych są losowane raz na trajektorię, więc mają tę samą szerokość.
- **Baza po pandemii:** nie podnosi się. W danych lata 2023–2026 są ok. 1–6% powyżej 2019 roku.
- **Przerwy między falami pandemii:** nadwyżka nie utrzymuje się między falami (patrz weryfikacja z pandemią).
- **Zależność od bazy referencyjnej:** parametry zależą od przyjętej odpornej bazy. Inna metoda estymacji bazy dałaby nieco inne liczby.

---

# model_domyślny_2: kalibracja względem sin-EWMA z histerezą

Kalibrację powtórzono z inną bazą referencyjną, żeby sprawdzić, jak bardzo parametry generatora zależą od jej wyboru.
Uruchomienie: `bash case_study/generator_calibration/run_model_domyslny_2.sh`, wyniki w `outputs/model_domyslny_2/`.
Parametry: `scr/automated_analysis/presets.py` (`MODEL_DOMYSLNY_2`).

```python
from scr.automated_analysis.presets import PRESETS
tester.perform_test(n, pipelines, ..., **PRESETS["model_domyślny_2"])
```

## Baza referencyjna

Metoda to pipeline iteracyjny z projektu `sin-EWMA | Histereza` (`scr/estim_methods/iterative.py`):
sin-EWMA nieodporny (K = 2, span = 91), histereza (k_high, k_low) = (2,25; 0,25), 3 iteracje.
Różnice względem bazy `model_domyślny`:

| | `model_domyślny` | `model_domyślny_2` |
|---|---|---|
| model | `log(y)` = trend liniowy + 3 harmoniczne | `log(y)` = trend liniowy + 2 harmoniczne + dryf EWMA reszt |
| dane do dopasowania | tylko 2000–2019 | cały szereg 2000–2026, COVID usuwa filtr |
| odrzucanie nadwyżek | reszta > 2 sd lub < −3 sd | histereza: całe fale (zbocza i szczyt), tylko nadwyżki |
| trend | liniowy, ×1,16 | nieliniowy, min 0,00933 (2004), maks. 0,01126 (2022), ×1,21 |

Histereza oznacza 19,1% wszystkich tygodni (14,4% w latach 2000–2019). Użyto `n_iter = 3`, jak w projekcie (`N_ITER` w `iterative.py`).
Pipeline nie zbiega w 3 iteracjach (zbiór oznaczonych tygodni jeszcze się zmienia), a od liczby iteracji zależy górna granica trendu:

| `n_iter` | zbiega | zakres trendu | sezonowość | `sigma` | `phi` |
|---|---|---|---|---|---|
| **3** (przyjęte) | nie | 0,00933–0,01126 (×1,21) | 0,00077 | 0,0352 | 0,477 |
| 6 | nie | 0,00932–0,01086 (×1,17) | 0,00073 | 0,0352 | 0,477 |
| 10 | tak | 0,00932–0,01085 (×1,16) | 0,00073 | 0,0353 | 0,477 |

Po większej liczbie iteracji `max_y` spada z 0,0113 do 0,0109, a zakres trendu wraca do ×1,16 jak w `model_domyślny`.
Wygląda więc na to, że przy 3 iteracjach część COVID-u zostaje w dryfie EWMA i podnosi maksimum trendu w 2022 roku.
Pozostałe parametry (sezonowość, `sigma`, `phi`) praktycznie się nie zmieniają.

## Wyniki kalibracji

| Wielkość | `model_domyślny` | `model_domyślny_2` | Źródło |
|---|---|---|---|
| `min_y`, `max_y` | 0,0095; 0,0110 | **0,0093; 0,0113** | zakres trendu bazy (0,00933–0,01126) zaokrąglony na zewnątrz |
| `seasonality_amp` | 0,0008 | **0,0008** | ±7,7% poziomu (0,00077) |
| `n_harmonics` | 3 | **2** | sin-EWMA ma K = 2; 2. i 3. harmoniczna to 0,03 i 0,005 pierwszej |
| `sigma` | 0,03 | **0,035** | 0,0352, tygodnie nieoznaczone przez histerezę w latach 2000–2019 |
| `phi` | 0,4 | **0,48** | 0,477 |
| `min/max_gamma_wave` | 0,10 / 0,28 | **0,10 / 0,24** | grypa γ = 0,12–0,30, mediana 0,18; górna granica obniżona w weryfikacji |
| `p_wave` | 0,010 | **0,010** | dane: 0,0077; weryfikacja jak wyżej |
| `min/max_k`, `min/max_theta` | 5–15, 0,6–1,4 | **bez zmian** | FWHM grypy 3,5–16,4 tyg., mediana 6,8 (wcześniej 7,6) |
| `p_spike` | 0,02 | **0,015** | patrz niżej |
| `min/max_gamma_spike` | 0,05 / 0,20 | **0,05 / 0,20** | piki 11,8–24,4% bazy, mediana 14,3% |
| `min/max_gamma_pandemic` | 0,6 / 0,9 | **0,55 / 0,85** | COVID γ = 0,58–0,86 |
| `min/max_pandemic_waves`, `min/max_pandemic_gap`, `p_pandemic` | 2/4, 20/36, 0,8 | **bez zmian** | 3 fale, odstępy szczytów 22 i 35 tygodni |

Poziom bazy (średnio 0,01003) jest w `model_domyślny_2` zgodny z zakresem `min_y`–`max_y`. W `model_domyślny` zakres był
przesunięty o ok. 3,5% względem średniej bazy (0,00985).

**Piki.** Próg piku to 3 sigma szumu, czyli 0,11 (wcześniej 0,09). W danych jest 20 krótkich (1–2 tygodnie) epizodów
w 1383 tygodniach, 14 z nich latem i tylko 1 na przełomie roku (wcześniej 21 i 7 z 37). `p_spike` dobrano wprost:
w latach 2000–2019 jest 0,0134 krótkich epizodów na tydzień, a generator daje 0,0103 przy `p_spike = 0,010`,
0,0129 przy 0,015 i 0,0153 przy 0,020. Liczba długich epizodów (> 2 tygodnie) zgadza się niezależnie od `p_spike` (0,0067 wobec 0,0069).

**`max_gamma_wave`.** Weryfikacja bez pandemii (300 trajektorii, `p_spike = 0,015`):

| Statystyka | dane | 0,20 | 0,22 | **0,24** | 0,26 | 0,28 |
|---|---|---|---|---|---|---|
| 99. percentyl | 19,4% | 19,2% | 20,2% | **21,1%** | 22,1% | 23,4% |
| tygodnie > 10% | 6,3% | 5,8% | 6,0% | **6,3%** | 6,6% | 6,9% |
| tygodnie > 20% | 0,9% | 0,9% | 1,1% | **1,3%** | 1,6% | 1,9% |
| autokorelacja lag 1 | 0,69 | 0,63 | 0,64 | **0,66** | 0,68 | 0,69 |
| epizody > 10% ≥ 3 tyg. / 1000 tyg. | 7,7 | 6,7 | 6,7 | **7,7** | 7,7 | 7,7 |

Przyjęto 0,24: przy 0,20–0,22 brakuje długich epizodów i autokorelacji, przy 0,26–0,28 górny ogon jest za ciężki.
To kompromis, nie optimum.

## Weryfikacja

Statystyki nadwyżki względnej względem bazy `model_domyślny_2` (`outputs/model_domyslny_2/05_verify.txt`), mediana po 300 trajektoriach.
Kolumna `model_domyślny` to parametry z pierwszej kalibracji, ocenione względem nowej bazy.

**Bez pandemii**, n = 1044, dane 2000–2019:

| Statystyka | dane | `model_domyślny` | `model_domyślny_2` |
|---|---|---|---|
| 90. percentyl | 7,5% | 6,9% | 7,1% |
| 99. percentyl | 19,4% | 23,3% | 21,1% |
| tygodnie > 10% | 6,3% | 7,0% | 6,3% |
| tygodnie > 20% | 0,9% | 1,9% | 1,3% |
| autokorelacja lag 1 | 0,69 | 0,68 | 0,66 |
| epizody > 10% ≥ 3 tyg. / 1000 tyg. | 7,7 | 7,7 | 7,7 |
| najdłuższy epizod > 10% | 10 tyg. | 10 tyg. | 10 tyg. |
| mediana nadwyżki | 0,2% | 0,6% | 0,6% |

**Z pandemią**, n = 1383, dane 2000–2026:

| Statystyka | dane | `model_domyślny` | `model_domyślny_2` |
|---|---|---|---|
| 99. percentyl | 59% | 51% | 46% |
| tygodnie > 10% | 10,0% | 9,5% | 8,8% |
| tygodnie > 20% | 3,8% | 4,0% | 3,4% |
| najdłuższy epizod > 10% | 37 tyg. | 16 tyg. | 16 tyg. |
| najdłuższy epizod > 20% | 17 tyg. | 12 tyg. | 12 tyg. |

Składnik pandemiczny (`outputs/model_domyslny_2/06_pandemic_check.txt`, 500 trajektorii): szczyty 0,48–0,96 bazy
(mediana 0,69; COVID 0,58–0,86), 2, 3 lub 4 szczyty mniej więcej po równo, okres pandemii o medianie 75 tygodni (COVID ok. 75).

## Wnioski i ograniczenia

- **Większość parametrów nie zależy od bazy.** `seasonality_amp`, `p_wave`, `k`, `theta`, zakresy pandemii i długość
  szeregu wychodzą takie same albo prawie takie same. Różnią się szum (`sigma` +17%, `phi` +0,08), `p_spike` (−25%),
  `max_gamma_wave` (−14%) i zakres trendu (×1,21 zamiast ×1,16, przy `n_iter = 10` ×1,16).
- **Wyższy szum nie wynika z reguły wyboru tygodni.** Gdy reszty względem bazy `model_domyślny_2` obciąć tą samą regułą
  co w `model_domyślny` (iteracyjnie > 2 sd i < −3 sd), wychodzi `sigma` = 0,033 i `phi` = 0,50, czyli nadal więcej niż 0,029 i 0,44.
  Przyczyny nie ustalono: baza z dryfem EWMA dopasowuje się do danych inaczej niż odporny OLS z lat 2000–2019.
- **Obcięcie rozkładu szumu.** `sigma` i `phi` liczone są z tygodni nieoznaczonych przez histerezę (894 z 1044 w latach 2000–2019),
  więc rozkład reszt jest obcięty od góry. Odporna `sigma` z MAD na wszystkich tygodniach 2000–2019 wynosi 0,041.
- **Baza po 2020 roku jest mieszanką.** Średnia baza (względem 2000) rośnie z 1,057 w 2019 do 1,132 w 2022, po czym spada do 1,10–1,11.
  Część wzrostu to realna zmiana poziomu po pandemii (lata 2023–2026 są 1–6% powyżej 2019), a część to COVID w dryfie EWMA
  (patrz tabela `n_iter`). Z danych nie da się tego rozdzielić, a `max_y = 0,0113` zawiera oba efekty.
- **Test pipeline'u `sin-EWMA | Histereza` na tym generatorze nie jest niezależny od kalibracji.** Generator odtwarza
  statystyki nadwyżki liczonej względem tej właśnie metody. Dla metod opartych na OLS analogiczny problem dotyczy `model_domyślny`.
  Sensowne jest porównywanie wyników metod na obu generatorach.
- **Mediana nadwyżki** w generatorze (0,6%) jest wyższa niż w danych względem bazy `model_domyślny_2` (0,2%).
  W `model_domyślny` generator dawał 0,6% wobec 0,9% w danych.
- **Pozostałe ograniczenia z `model_domyślny` nadal obowiązują:** brak sezonowości fal i pików, brak długich epizodów
  w pandemii (najdłuższy epizod > 10%: 16 wobec 37 tygodni), jeden przypadek pandemii.

---

# model_domyślny_3: kalibracja względem Wavelet 6 + RSC z histerezą

Kalibrację powtórzono po raz trzeci, z bazą z innej rodziny metod: dekompozycja nieparametryczna (Wavelet LTSC, 6 poziomów,
plus RSC, czyli mediana profilu rocznego) zamiast regresji harmonicznej.
Uruchomienie: `bash case_study/generator_calibration/run_model_domyslny_3.sh`, wyniki w `outputs/model_domyslny_3/`.
Parametry: `scr/automated_analysis/presets.py` (`MODEL_DOMYSLNY_3`).

## Baza referencyjna

Pipeline iteracyjny `Wavelet 6 + RSC | Histereza` z projektu, 3 iteracje, cały szereg 2000–2026, histereza jak w `model_domyślny_2`.
**Wybór filtra to moja decyzja:** polecenie mówiło tylko „wavelet + RSC”. Bez filtra baza wchłania COVID: odchylenie
log-reszt w latach 2000–2019 wynosi 0,050 (z histerezą 0,032), a maksimum trendu 0,0134 (z histerezą 0,0118 przed wygładzeniem).
MAD jednostronny i MRS dają zbliżone liczby co histereza (`sigma` 0,031 i 0,035, maksimum trendu 0,0119 i 0,0118 przed wygładzeniem).

Histereza oznacza 20,9% wszystkich tygodni (17,9% w latach 2000–2019). Pipeline nie zbiega w 3 iteracjach:

| `n_iter` | zbiega | zakres trendu | sezonowość | `sigma` | `phi` |
|---|---|---|---|---|---|
| **3** (przyjęte) | nie | 0,00921–0,01130 (×1,23) | 0,00092 | 0,0320 | 0,464 |
| 6 | nie | 0,00921–0,01108 (×1,20) | 0,00092 | 0,0318 | 0,450 |
| 10 | tak | 0,00921–0,01106 (×1,20) | 0,00092 | 0,0317 | 0,450 |

Trend wygładzono 53-tygodniową średnią kroczącą (w `model_domyślny_2` nie było tego kroku): RSC to mediana profilu
dla każdego tygodnia roku, więc zostawia w „reszcie po harmonicznych” szczegóły roczne, których nie należy liczyć do trendu.
Maksimum trendu (sierpień 2021) zawiera część COVID-u, tak jak w `model_domyślny_2`.

**Harmoniczne.** 2. i 3. harmoniczna to 0,06 i 0,07 pierwszej. Baza RSC nie jest ograniczona do K = 2, więc to jedyna z trzech baz,
która sama pokazuje, że 3. harmoniczna nie jest zaniedbywalna. Dlatego `n_harmonics = 3`, a nie 2 jak w `model_domyślny_2`.

## Wyniki kalibracji

| Wielkość | `model_domyślny` | `model_domyślny_2` | `model_domyślny_3` |
|---|---|---|---|
| `min_y`, `max_y` | 0,0095; 0,0110 | 0,0093; 0,0113 | **0,0092; 0,0113** |
| `seasonality_amp` | 0,0008 | 0,0008 | **0,0009** |
| `n_harmonics` | 3 | 2 | **3** |
| `sigma` | 0,03 | 0,035 | **0,032** |
| `phi` | 0,4 | 0,48 | **0,46** |
| `min/max_gamma_wave` | 0,10 / 0,28 | 0,10 / 0,24 | **0,10 / 0,22** |
| `p_wave` | 0,010 | 0,010 | **0,010** |
| `p_spike` | 0,02 | 0,015 | **0,03** |
| `min/max_gamma_pandemic` | 0,6 / 0,9 | 0,55 / 0,85 | **0,55 / 0,85** |

Pozostałe parametry (`k`, `theta`, `min/max_gamma_spike`, zakresy i `p_pandemic` pandemii) bez zmian.

- **Fale:** grypa γ = 0,10–0,30 (mediana 0,18), FWHM 3,1–19,3 tygodnia (mediana 6,1); COVID γ = 0,56–0,84, FWHM 6,1–10,1.
  W latach 2000–2019 jest tylko 6 wyraźnych fal (0,0057 na tydzień wobec 0,0077 w pozostałych bazach).
  Przyjęto `p_wave = 0,010` jak wcześniej, a `max_gamma_wave = 0,22`. Porównanie par (`max_gamma_wave` / `p_wave`) pod kątem
  90. i 99. percentyla, tygodni > 10% i > 20%, autokorelacji oraz liczby epizodów: 0,20/0,012 (suma błędów względnych 0,84),
  0,22/0,010 (0,91), 0,24/0,010 (1,15). Wybrano drugą, bo `p_wave` zostaje zgodne z pozostałymi modelami.
- **Piki:** próg 0,10 (3 sigma). W danych 25 krótkich epizodów w 1383 tygodniach, 16 latem i 4 na przełomie roku;
  wysokość 10,8–23,8% (mediana 13,5%). W latach 2000–2019 jest 0,0211 krótkich epizodów na tydzień,
  a generator daje 0,0165 przy `p_spike = 0,02`, 0,0193 przy 0,025 i 0,0222 przy 0,03, stąd 0,03.
  To dużo więcej niż w pozostałych modelach (`p_spike` 0,02 i 0,015); przyczyny nie badałem.

## Weryfikacja

Statystyki nadwyżki względem bazy `model_domyślny_3` (`outputs/model_domyslny_3/05_verify.txt`), mediana po 300 trajektoriach.

| Statystyka | dane 2000–2019 | `model_domyślny` | `model_domyślny_3` |
|---|---|---|---|
| 90. percentyl | 7,5% | 6,9% | 7,3% |
| 99. percentyl | 19,3% | 23,3% | 20,6% |
| tygodnie > 10% | 6,5% | 7,0% | 7,0% |
| tygodnie > 20% | 1,0% | 1,9% | 1,2% |
| autokorelacja lag 1 | 0,65 | 0,68 | **0,60** |
| epizody > 10% / 1000 tyg. | 31,6 | 23,9 | 31,6 |
| epizody > 10% ≥ 3 tyg. / 1000 tyg. | 5,7 | 7,7 | 6,7 |
| najdłuższy epizod > 10% | 8 | 10 | 9 |

Z pandemią (n = 1383): tygodnie > 10% 9,3% wobec 9,4% w generatorze, > 20% 3,5% wobec 3,2%, 99. percentyl 50% wobec 47%,
najdłuższy epizod > 10% 18 wobec 15,5 tygodnia (w `model_domyślny_3` dane nie zlewają dwóch fal COVID w jeden epizod tak jak w innych bazach).
Pandemia (`06_pandemic_check.txt`): szczyty 0,48–0,97 bazy (mediana 0,69; COVID 0,56–0,84), okres o medianie 75 tygodni (COVID 72).

## Wnioski i ograniczenia

- **Autokorelacja jest za niska** (0,60 wobec 0,65). Mogłoby ją poprawić podniesienie `phi` albo obniżenie `p_spike`
  (nie sprawdzałem); nie dostrajano dalej, bo odchylenie jest umiarkowane.
- **Baza zakres maks./min.:** w danych 1,48, w generatorze 1,43 (w `model_domyślny_2` odpowiednio 1,39 i 1,39).
  Prawdopodobnie dlatego, że RSC nie ogranicza sezonowości do 3 harmonicznych, a generator tak (nie sprawdzałem).
- **Wybór filtra histerezy** jest przyjęty z `model_domyślny_2`. Dla MAD jednostronnego lub MRS parametry byłyby niemal takie same.
- **Pozostałe ograniczenia** z `model_domyślny` i `model_domyślny_2` (COVID w trendzie, brak sezonowości fal, jeden przypadek pandemii) nadal obowiązują.
  RSC dodatkowo tnie szereg co 52 tygodnie, więc po latach z 53. tygodniem faza przesuwa się o tydzień.
