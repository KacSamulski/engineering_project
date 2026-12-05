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
| `outputs/*.txt` | Wyniki wszystkich skryptów z ostatniego uruchomienia. |

Skrypty są deterministyczne (stałe seedy), więc po ponownym uruchomieniu dają te same liczby.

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
