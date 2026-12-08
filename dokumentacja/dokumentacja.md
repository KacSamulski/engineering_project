# Odporne metody estymacji trendu i sezonowości dla danych o śmiertelności tygodniowej

## Spis treści

1. [Wprowadzenie do problemu](#1-wprowadzenie-do-problemu)
2. [Etapy prac](#2-etapy-prac)
3. [Dane](#3-dane)
4. [Przewodnik po aplikacji](#4-przewodnik-po-aplikacji)
5. [Wykorzystane metody](#5-wykorzystane-metody)
6. [Pipeline](#6-pipeline)
7. [Case study](#7-case-study)
8. [Sposób porównywania metod](#8-sposób-porównywania-metod)
9. [Wyniki](#9-wyniki)
10. [Wnioski](#10-wnioski)
11. [Ograniczenia i dalsze kierunki](#11-ograniczenia-i-dalsze-kierunki)
12. [Bibliografia](#12-bibliografia)

## 1. Wprowadzenie do problemu

Wynik zakładu ubezpieczeń na życie zależy od tego, ile zgonów faktycznie wystąpi w porównaniu z przyjętymi założeniami. Gdy przez kilka tygodni umiera wyraźnie więcej osób niż zwykle, wypłaty rosną ponad oczekiwania. Regulacje Solvency II uwzględniają to ryzyko w scenariuszu katastroficznym, który zakłada wzrost współczynników śmiertelności o 0,15 punktu procentowego w ciągu roku, a pandemia COVID-19 pokazała, że szok tej skali jest realny. Aby ocenić rozmiar takiego zdarzenia, trzeba wiedzieć, ile zgonów wystąpiłoby w zwykłych warunkach. Wyznaczenie tego poziomu odniesienia jest przedmiotem projektu.

Tygodniowa liczba zgonów jest wypadkową kilku nakładających się zjawisk. Najwolniej zmienia się trend długoterminowy, odzwierciedlający starzenie się populacji i postęp w ochronie zdrowia. Nakłada się na niego sezonowość roczna ze szczytem w miesiącach zimowych i minimum latem. Obraz uzupełniają szum losowy i krótkotrwałe szoki, takie jak epidemie grypy czy fale upałów.

Miarą skutków takich szoków jest nadwyżkowa śmiertelność. Jej wyznaczenie wymaga linii bazowej $B_t$, czyli poziomu śmiertelności, jakiego należałoby oczekiwać w tygodniu $t$ przy braku szoków. Nadwyżkę definiujemy jako względne odchylenie obserwacji $P_t$ od linii bazowej:

$$
E_t = \frac{P_t}{B_t} - 1.
$$

Linia bazowa jest jednak nieobserwowalna i trzeba ją oszacować z tych samych danych, w których występują szoki. Klasyczne metody estymacji trendu i sezonowości traktują wszystkie obserwacje jednakowo, więc tygodnie epidemii podnoszą oszacowaną linię bazową. W efekcie część nadmiarowych zgonów zostaje uznana za normalny poziom śmiertelności, a nadwyżka jest zaniżona.

![Linia bazowa bez filtra i z filtrem](img/linia_bazowa_filtr.png)

*Rysunek 1. Tygodniowy współczynnik zgonów w Polsce w latach 2015–2023 oraz linia bazowa wyznaczona regresją harmoniczno-splajnową bez filtra i z filtrem MAD.*

Celem projektu jest porównanie odpornych metod estymacji trendu i sezonowości, czyli metod wyznaczających linię bazową w sposób możliwie niewrażliwy na obserwacje odstające. Inspiracją są techniki opracowane do modelowania cen energii elektrycznej, w których podobną rolę odgrywają gwałtowne skoki cen. Główną ideę tego podejścia, czyli oddzielenie estymacji trendu i sezonowości od filtrowania skoków, przenieśliśmy na dane o śmiertelności.

Porównanie metod utrudnia to, że dla danych rzeczywistych prawdziwa linia bazowa nie jest znana. Dlatego metody oceniamy przede wszystkim na danych syntetycznych o znanej linii bazowej i nadwyżce, generowanych wielokrotnie w symulacji Monte Carlo. Dane rzeczywiste służą do ilustracji działania metod.

## 2. Etapy prac

Prace prowadziliśmy w pięcioosobowym zespole od połowy października do początku grudnia 2026 roku. Przebiegały one w następujących etapach:

- Wczytanie danych STMF dla Polski i ich wstępna analiza eksploracyjna.
- Przegląd metod odpornej estymacji trendu i sezonowości oraz podział metod między członków zespołu.
- Ustalenie wspólnego schematu, w którym najpierw estymowana jest linia bazowa, a następnie w resztach wykrywane są obserwacje odstające.
- Opracowanie metod, z których każda otrzymała notatkę z opisem teoretycznym i notebook z implementacją. Powstały kolejno VPT i RFD, sin-EWMA w wersji podstawowej i odpornej, dekompozycja falkowa z RSC, regresja medianowa oraz filtry MAD, histereza i MRS. Model LASSO-DFM pozostał eksperymentem poza główną częścią projektu.
- Rozwój aplikacji Streamlit, prowadzony równolegle z opracowywaniem metod. Każda gotowa metoda trafiała do aplikacji i mogła zostać zestawiona z pozostałymi na danych rzeczywistych.
- Budowa generatora syntetycznych szeregów ze znaną linią bazową i nadwyżką oraz porównywarki Monte Carlo oceniającej metody za pomocą zestawu metryk błędu.
- Ujednolicenie metod w pipeline iteracyjny, w którym dowolną metodę dekompozycji można połączyć z dowolnym filtrem obserwacji odstających.
- Poszukiwania kombinacji metod dającej najbardziej realistyczne wyniki.
- Wspólne wyciąganie wniosków.

## 3. Dane

Źródłem danych jest seria Short-Term Mortality Fluctuations, publikowana przez Human Mortality Database. Dane dla Polski pochodzą w niej pierwotnie z Eurostatu. Korzystamy z pliku `data/POLstmfout.csv`, a jego opis i metadane znajdują się w plikach `data/STMFNote.pdf` i `data/STMFmetadata.pdf`.

Szereg obejmuje 1383 tygodnie, od pierwszego tygodnia 2000 roku do 27. tygodnia 2026 roku. Tygodnie są numerowane zgodnie z normą ISO 8601, trwają od poniedziałku do niedzieli, a rok liczy zwykle 52 tygodnie. W badanym okresie 53 tygodnie miały lata 2004, 2009, 2015 i 2020, co trzeba uwzględnić przy modelowaniu sezonowości.

Dane są podzielone według płci oraz pięciu grup wieku: 0–14, 15–64, 65–74, 75–84 i 85+. Dla każdej płci dostępne są też wartości dla całej populacji. Każdy przekrój zawiera dwie zmienne: tygodniową liczbę zgonów i tygodniowy współczynnik zgonów. Współczynnik jest ilorazem liczby zgonów w danym tygodniu i jednej pięćdziesiątej drugiej rocznej ekspozycji na ryzyko, jest więc wyrażony w skali roku. Dla całej populacji wynosi przeciętnie około 1%.

| Kolumna | Opis |
|---|---|
| `CountryCode` | kod kraju, w naszym przypadku `POL` |
| `Year`, `Week` | rok i numer tygodnia według ISO 8601 |
| `Sex` | płeć: `m` oznacza mężczyzn, `f` kobiety, `b` obie płcie łącznie |
| `0-14`, `15-64`, `65-74`, `75-84`, `85+`, `Total` | liczby zgonów w grupach wieku i w całej populacji |
| `0-14.1`, `15-64.1`, `65-74.1`, `75-84.1`, `85+.1`, `Total.1` | współczynniki zgonów w tych samych grupach |
| `Split` | flaga oszacowania podziału na grupy wieku, w całym pliku równa 0 |
| `SplitSex` | flaga oszacowania podziału według płci, w całym pliku równa 0 |
| `Forecast` | wartość 1 oznacza współczynniki policzone na prognozowanej ekspozycji |

W pliku źródłowym kolumny liczb zgonów i współczynników mają te same nazwy. Biblioteka pandas przy wczytywaniu dodaje do drugiej grupy przyrostek `.1` i pod takimi nazwami współczynniki występują w kodzie projektu.

Dane za lata 2000–2025 są ostateczne, natomiast dane za 2026 rok mają charakter wstępny i mogą zostać skorygowane po napłynięciu spóźnionych zgłoszeń zgonów. Od 2024 roku rzeczywista ekspozycja nie jest jeszcze znana, dlatego współczynniki są liczone na ekspozycji prognozowanej, co sygnalizuje kolumna `Forecast`. Zerowe wartości kolumn `Split` i `SplitSex` oznaczają, że podział na grupy wieku i płeć pochodzi bezpośrednio z danych źródłowych i nie był szacowany.

Przeciętnie w Polsce umiera około 7,6 tys. osób tygodniowo. Średnia ta wzrosła z około 7,1 tys. w 2000 roku do 7,8 tys. w 2019 roku, a w 2021 roku sięgnęła prawie 10 tys. Najwyższy współczynnik zgonów przypadł na 45. tydzień 2020 roku i był 2,2 razy wyższy od mediany całego szeregu. Grupy wieku znacznie różnią się skalą. W grupie 0–14 umiera średnio około 50 osób tygodniowo, w pozostałych grupach od 1,7 do 2,1 tys. Przy kilkudziesięciu zgonach tygodniowo losowe wahania sięgają kilkunastu procent, dlatego szereg dla dzieci jest silnie zaszumiony i wymaga ostrożnej interpretacji.

![Współczynnik zgonów w latach 2000–2026](img/wspolczynnik_zgonow.png)

*Rysunek 2. Tygodniowy współczynnik zgonów w Polsce w latach 2000–2026 dla całej populacji.*

W analizie korzystamy ze współczynników zgonów. Uwzględniają one zmiany liczebności populacji, więc ich trend nie wynika z samego wzrostu lub spadku liczby ludności. Współczynnik dla całej populacji nie jest jednak standaryzowany wiekiem, dlatego jego trend odzwierciedla również starzenie się społeczeństwa.

## 4. Przewodnik po aplikacji

Aplikacja napisana w bibliotece Streamlit pozwala zastosować opracowane metody do danych rzeczywistych i porównać je na danych syntetycznych bez pisania kodu.

### 4.1. Uruchomienie

Aplikację uruchamia się z głównego katalogu repozytorium. Po utworzeniu i aktywowaniu środowiska wirtualnego należy zainstalować wymagane biblioteki oraz sam projekt, a następnie uruchomić serwer Streamlit:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
PYTHONPATH=./scr streamlit run scr/app/main.py
```

Aplikacja otwiera się w przeglądarce pod adresem `http://localhost:8501`.

### 4.2. Układ aplikacji

Aplikacja składa się z dwóch stron dostępnych w menu panelu bocznego: „Automatyczna analiza danych” i „Porównywarka metod”. Pod menu znajduje się kreator metod, wspólny dla obu stron, więc metoda dodana na jednej stronie jest od razu dostępna na drugiej. W prawym górnym rogu umieszczono kółko wyboru koloru, którym można zmienić kolor wiodący interfejsu. Motyw jasny lub ciemny wybiera się w ustawieniach dostępnych w menu Streamlit, również w prawym górnym rogu.

![Strona aplikacji](img/aplikacja.png)

*Rysunek 3. Strona „Automatyczna analiza danych” z menu i kreatorem metod w panelu bocznym.*

### 4.3. Kreator metod

Każda metoda w aplikacji jest pipeline'em złożonym z metody dekompozycji i filtra obserwacji odstających. Dekompozycję wybiera się spośród regresji harmoniczno-splajnowej, sin-EWMA, dekompozycji falkowej z RSC i regresji medianowej. Filtrem może być RFD, VPT1, MAD, jednostronny MAD, histereza lub MRS. Opcja „Brak” oznacza samą dekompozycję bez filtrowania i służy jako punkt odniesienia.

Gdy filtr jest wybrany, dekompozycja i filtrowanie są powtarzane w pętli. Pole „Liczba iteracji” określa maksymalną liczbę przebiegów, przy czym pętla kończy się wcześniej, jeśli zbiór wykrytych obserwacji odstających przestaje się zmieniać. Nazwę metody można wpisać samodzielnie. Puste pole oznacza nazwę utworzoną z ustawień, na przykład `OLS | MAD ×3`.

Przycisk „Dodaj metodę” dopisuje metodę do listy „Dodane metody”, z której każdą pozycję można usunąć. Na starcie lista zawiera regresję harmoniczno-splajnową bez filtra.


### 4.4. Automatyczna analiza danych

Na tej stronie metody są stosowane do danych rzeczywistych. W panelu bocznym wybiera się płeć i jedną grupę wieku, domyślnie całą populację. Rozwijana sekcja „Informacje o danych” zawiera podstawowe statystyki opisowe wszystkich kolumn.

Główny wykres przedstawia tygodniowe współczynniki zgonów od 2000 roku w postaci słupków oraz linie bazowe wyznaczone przez dodane metody. Kropki nad słupkami, w kolorze linii danej metody, oznaczają tygodnie uznane przez jej filtr za obserwacje odstające. Kliknięcie nazwy metody w legendzie ukrywa jej linię razem z kropkami, co ułatwia porównanie wybranych metod.

![Główny wykres](img/analiza_wykres.png)

*Rysunek 4. Główny wykres dla trzech metod, przybliżony do lat 2017–2024. Kropki oznaczają tygodnie uznane przez filtry za obserwacje odstające.*

Pod głównym wykresem znajdują się wykresy nadwyżki śmiertelności, osobne dla każdej metody. Nadwyżka dodatnia jest zaznaczona kolorem czerwonym, a ujemna niebieskim. Panele mają wspólną skalę osi pionowej, więc wielkości nadwyżki można porównywać bezpośrednio.

![Wykresy nadwyżki](img/analiza_nadwyzka.png)

*Rysunek 5. Nadwyżka śmiertelności wyznaczona przez trzy metody.*

### 4.5. Porównywarka metod

Porównywarka ocenia metody na danych syntetycznych, dla których znana jest prawdziwa linia bazowa i prawdziwa nadwyżka. Na górze strony tabela zestawia skonfigurowane metody z ich ustawieniami.

Ustawienia eksperymentu obejmują liczbę symulacji, długość generowanego szeregu w tygodniach i ziarno generatora liczb losowych, które zapewnia powtarzalność wyników. Domyślnie wykonywanych jest 30 symulacji szeregów o długości 1383 tygodni, równej długości danych rzeczywistych, z ziarnem 42. W dwóch rozwijanych sekcjach można zmienić parametry generatora, których wartości domyślne dobrano tak, aby szeregi syntetyczne przypominały dane dla Polski. Pierwsza sekcja dotyczy linii bazowej, czyli postaci i zakresu trendu oraz kształtu sezonowości. Druga dotyczy nadwyżki i szumu: częstości i wielkości pojedynczych skoków oraz dłuższych fal, odchylenia standardowego i autokorelacji szumu, a także pandemii, czyli serii kilku dużych fal pojawiającej się w części trajektorii. Następnie wybiera się metody do porównania i metryki, podzielone na metryki błędu linii bazowej, metryki błędu nadwyżki i metryki porównawcze. Eksperyment uruchamia przycisk „Uruchom test Monte Carlo”.

![Konfiguracja eksperymentu](img/porownywarka_konfiguracja.png)

*Rysunek 6. Konfiguracja eksperymentu Monte Carlo.*

Tabela wyników podaje średnią, medianę i odchylenie standardowe każdej metryki dla każdej metody, a najlepsza wartość w kolumnie jest wyróżniona kolorem zielonym. Metryki bezwzględne są wyrażone w przeliczeniu na 100 tys. osób. Wyniki można też ograniczyć do trajektorii z pandemią albo do trajektorii bez niej. Wykres pudełkowy pokazuje rozkład wybranej metryki we wszystkich symulacjach. W części „Inspekcja trajektorii” można wybrać pojedynczą symulację i zobaczyć na jednym wykresie dane, prawdziwą linię bazową i nadwyżkę oraz oszacowania wszystkich metod. Pod wykresem podane są wartości metryk dla tej symulacji. Surowe wyniki wszystkich symulacji znajdują się w rozwijanej sekcji na końcu strony.

![Tabela wyników](img/porownywarka_tabela.png)

*Rysunek 7. Fragment tabeli wyników z wyróżnionymi najlepszymi wartościami.*

![Wykres pudełkowy](img/porownywarka_boxplot.png)

*Rysunek 8. Rozkład pierwiastka błędu średniokwadratowego linii bazowej w 30 symulacjach.*

![Inspekcja trajektorii](img/porownywarka_trajektoria.png)

*Rysunek 9. Inspekcja pojedynczej trajektorii z pandemią: prawdziwa i oszacowana linia bazowa oraz nadwyżka.*

## 5. Wykorzystane metody

Dokumentacja metod wykorzystanych w projekcie została podzielona na dwie uzupełniające się warstwy dla każdej metody z osobna (oddzielnie dla dekompozytorów trendu i sezonowości oraz oddzielnie dla filtrów obserwacji odstających):

- **Opis merytoryczny w katalogu `notes/` (`.md`)** – formalna specyfikacja matematyczna metody, definicje parametrów, miejsce w schemacie przetwarzania, zalety oraz ograniczenia.
- **Implementacja i przykład użycia w katalogu `notebooks/` (`.ipynb`)** – wyizolowany kod samej metody (bez pełnego potoku) podzielony na bloki z krótkim opisem w Markdownie:
  - dla metod estymacji **trendu i sezonowości** – z prezentacją oryginalnej trajektorii dla danych przed i po zastosowaniu metody,
  - dla **filtrów obserwacji odstających** – z pokazaniem działania przed i po filtracji na danych syntetycznych o znanej strukturze.

Każda z metod ma własną wersję implementacyjną wykorzystywaną bezpośrednio w aplikacji i porównywarce, działającą dokładnie według tych samych założeń i reguł, co przedstawione w notatnikach przykłady.

### 5.1. Metody estymacji trendu i sezonowości

| Metoda | Krótka charakterystyka | Opis (`notes/`) | Implementacja (`notebooks/`) |
|---|---|---|---|
| **Regresja harmoniczno-splajnowa (OLS)** | Nieodporny model łączący naturalny splajn kubiczny trendu z dwiema parami harmonicznych Fouriera, estymowany metodą najmniejszych kwadratów. | [ols.md](../notes/ols.md) | [OLS.ipynb](../notebooks/OLS.ipynb) |
| **OLS medianowy / Robust OLS ($L_1$)** | Autorska modyfikacja powyższego modelu: identyczna macierz planu, lecz minimalizacja sumy wartości bezwzględnych reszt ($L_1$), co daje odporność w jednym kroku. | [ols_medianowy.md](../notes/ols_medianowy.md) | [OLS_medianowy.ipynb](../notebooks/OLS_medianowy.ipynb) |
| **sin-EWMA LTSC (podstawowy)** | Nieodporny model multiplikatywny ($\log \mathrm{LTSC}_t = S_t + T_t$): model Serflinga (trend liniowy + dwie harmoniczne) estymowany MNK oraz jednostronne wygładzanie wykładnicze EWMA reszt. | [sin_ewma_ltsc.md](../notes/sin_ewma_ltsc.md) | [sin_ewma_podstawowy.ipynb](../notebooks/sin_ewma_podstawowy.ipynb) |
| **sin-EWMA LTSC (odporny)** | Rozszerzenie wersji podstawowej: dopasowanie $S_t$ metodą IRLS z wagami Tukeya, przycinanie reszt w jednostkach MAD oraz dwustronne wygładzanie EWMA bez opóźnienia. | [sin_ewma_ltsc.md](../notes/sin_ewma_ltsc.md) *(sekcja 4)* | [sin-ewma.ipynb](../notebooks/sin-ewma.ipynb) |
| **Wavelet LTSC** | Nieparametryczna estymacja długoterminowego trendu algorytmem falkowym z filtrem $B_3$-spline, w wariancie nieodpornym oraz odpornym z iteracyjną winsoryzacją outlierów na podstawie MAD. | [wavelet_ltsc.md](../notes/wavelet_ltsc.md) | [Wavelet_LTSC.ipynb](../notebooks/Wavelet_LTSC.ipynb) |
| **RSC (*Robust Seasonal Component*)** | Nieparametryczna metoda estymacji krótkoterminowego profilu sezonowego za pomocą mediany kolumnowej na szeregu uprzednio pozbawionym trendu (np. przez Wavelet LTSC). | [RSC.md](../notes/RSC.md) | [RSC_implementation.ipynb](../notebooks/RSC_implementation.ipynb) |

### 5.2. Filtry obserwacji odstających

Filtry działają w kroku 2 potoku iteracyjnego na względnych resztach, po wstępnym usunięciu trendu i sezonowości.

| Filtr | Krótka charakterystyka | Opis (`notes/`) | Implementacja (`notebooks/`) |
|---|---|---|---|
| **VPT1 (jednostronny)** | Adaptacja kwantylowego filtru z rynków energii: wyznacza 95. percentyl reszt i zeruje obserwacje powyżej progu. | [vpt1.md](../notes/vpt1.md) | [VPT1_filtr.ipynb](../notebooks/VPT1_filtr.ipynb) |
| **RFD (*Recursive Filter on Differences*)** | Iteracyjny filtr na pierwszych różnicach $\Delta r_t = r_t - r_{t-1}$ z progiem $3\sigma_{\Delta}$; wykryte skoki zastępuje wartością z tygodnia poprzedniego. | [rfd.md](../notes/rfd.md) | [RFD_filtr.ipynb](../notebooks/RFD_filtr.ipynb) |
| **MAD (dwustronny i jednostronny)** | Filtr progowy oparty na odpornym z-score: zeruje obserwacje z $\lvert z_t \rvert > k$ (dwustronny) lub wyłącznie nadwyżki $z_t > k$ (jednostronny). | [mad.md](../notes/mad.md) | [MAD_filtr.ipynb](../notebooks/MAD_filtr.ipynb) |
| **Histereza** | Jednostronny filtr z dwoma progami ($k_{\mathrm{high}}$ i $k_{\mathrm{low}}$): oznacza całe ciągłe epizody z $z_t > k_{\mathrm{low}}$, w których co najmniej jeden tydzień przekracza $z_t > k_{\mathrm{high}}$, wyłapując również zbocza fal. | [histereza.md](../notes/histereza.md) | [Histereza_filtr.ipynb](../notebooks/Histereza_filtr.ipynb) |
| **MRS (*Markov Regime-Switching*)** | Dwustanowy model przełączania reżimów Markowa estymowany algorytmem EM; zeruje reszty o prawdopodobieństwie epidemii $\pi_t > 0{,}5$ (przy spełnieniu kryteriów stanu epidemicznego). | [mrs.md](../notes/mrs.md) | [MRS_filtr.ipynb](../notebooks/MRS_filtr.ipynb) |


## 6. Pipeline

## 7. Case study

Sekcja *Case study* zbiera analizy, eksperymenty doboru parametrów oraz prototypy pełnych potoków obliczeniowych w katalogu `case_study/`, które ilustrują kolejne etapy dochodzenia zespołu do ostatecznej architektury aplikacji. W przeciwieństwie do sekcji 5 (poświęconej pojedynczym metodom w izolacji), materiały w tej części pokazują cały przepływ przetwarzania danych krok po kroku – od wczytania szeregu, przez wstępną dekompozycję i filtrację anomalii, aż po ponowną estymację bazy, rozkład na składowe oraz analizę jakościową i ilościową efektów. Powtórzenie opisu wybranych metod w kontekście całego potoku jest tu celowe: pozwala prześledzić uzasadnienie kolejności kroków, kalibrację parametrów oraz pierwsze wnioski badawcze (zarówno obiecujące rozwiązania, jak i warianty odrzucone po testach).

- **Porównanie klasycznego OLS ($L_2$) z autorskim odpornym OLS ($L_1$):** [`OLS_vs_Robust_OLS.ipynb`](../case_study/OLS_vs_Robust_OLS.ipynb) – bezpośrednie zestawienie obu wariantów regresji harmoniczno-splajnowej na danych rzeczywistych, pokazujące, jak zmiana funkcji straty na normę $L_1$ ogranicza podciąganie końcówki trendu przez fale COVID-19 i usuwa ujemny dryf reszt po 2022 roku.
- **Prototyp potoku `OLS + VPT1`:** [`VPT.ipynb`](../case_study/VPT.ipynb) – kompletny, referencyjny potok `OLS → VPT1 → rekonstrukcja → OLS` na danych rzeczywistych wraz z krótkim uzasadnieniem kolejności etapów (dlaczego filtracja musi następować dopiero po wstępnym zdjęciu trendu i sezonowości) oraz diagnostyką trendu, rocznego profilu sezonowości i rozkładu reszt.
- **Prototyp potoku `OLS + RFD` i analiza ograniczeń filtru różnicowego:** [`RFD.ipynb`](../case_study/RFD.ipynb) – analogiczny pełny potok wykorzystujący rekurencyjny filtr na pierwszych różnicach (RFD), pokazujący na danych rzeczywistych efekt maskowania na wielotygodniowych falach epidemicznych oraz jego wpływ na zawyżenie końcowej linii bazowej.
- **Koncepcja hybrydowa `OLS + VPT1 + OLS medianowy (L1)`:** [`VPT_medianowe_opis.ipynb`](../case_study/VPT_medianowe_opis.ipynb) – opis autorskiego wariantu dwuetapowego łączącego wstępny OLS i filtrację VPT1 z końcową estymacją w normie $L_1$; sama weryfikacja ilościowa tego pomysłu została bezpośrednio wpięta do kolejnego notatnika ze scenariuszami syntetycznymi.
- **Analiza porównawcza na kontrolowanych trajektoriach syntetycznych:** [`syntetyczne_dane.ipynb`](../case_study/syntetyczne_dane.ipynb) – symulacje Monte Carlo (100 symulacji dla 4 scenariuszy: *proces czysty*, *izolowane piki*, *fale plateau*, *ekstremalna kumulacja fal*) zestawiający warianty OLS (`OLS`, `OLS + RFD`, `OLS + VPT1`, `Robust OLS`, hybrydę `OLS + VPT1 + Median (L1)`, `Iteracyjny OLS + Histereza`) oraz odporny `sin-EWMA`. Potwierdza wyraźną przewagę histerezy na falach, słabość RFD oraz pokazuje, że koncepcja hybrydowa `OLS + VPT1 + Median (L1)` nie sprawdziła się (w scenariuszu fal plateau daje wyższe błędy niż sam `Robust OLS`).
- **Pełny potok `Wavelet LTSC + RSC`:** [`RSC_case.ipynb`](../case_study/RSC_case.ipynb) – case study łączące odporny detrending falkowy z nieparametryczną estymacją sezonowości metodą RSC oraz porównaniem z klasyczną średnią sezonową zarówno na danych rzeczywistych, jak i na teście syntetycznym ze znanym profilem.
- **Dobór parametru `span` w metodzie `sin-EWMA`:**
  - [`sin_ewma_span.ipynb`](../case_study/sin_ewma_span.ipynb) – eksperyment półsyntetyczny na rzeczywistym tle z wstrzykniętą falą pandemiczną, badający kompromis między tłumieniem fal a śledzeniem trwałej zmiany poziomu;
  - [`sin_ewma_span_generator.ipynb`](../case_study/sin_ewma_span_generator.ipynb) – powtórzenie analizy doboru `span` w schemacie w pełni syntetycznym na trajektoriach z generatora z falami pandemicznymi.
- **Dobór progu $k$ dla filtru `MAD`:** [`MAD_dobor_progu.ipynb`](../case_study/MAD_dobor_progu.ipynb) – analiza wpływu progu $k$ na linię bazową oraz kompromis między pomijaniem zboczy fal a usuwaniem zwykłego szumu na trajektoriach z generatora.
- **Dobór progów ($k_{\mathrm{high}}$, $k_{\mathrm{low}}$) dla filtru z histerezą:** [`Histereza_dobor_progow.ipynb`](../case_study/Histereza_dobor_progow.ipynb) – analogiczna kalibracja progów wysokiego (detekcja epizodu) i niskiego (rozszerzanie na zbocza) na tych samych trajektoriach z generatora.
- **Kalibracja generatora danych syntetycznych do danych STMF:** [`generator_calibration/raport.md`](../case_study/generator_calibration/raport.md) – dokumentacja skryptów i wyników dopasowania domyślnych parametrów generatora (`BaselineGenerator`, `ExcessGenerator`) do historycznych danych umieralności dla Polski.


## 8. Sposób porównywania metod

## 9. Wyniki

## 10. Wnioski

## 11. Ograniczenia i dalsze kierunki

## 12. Bibliografia

- Janczura, J., Trück, S., Weron, R., Wolff, R. C. (2013). Identifying spikes and seasonal components in electricity spot price data: A guide to robust modeling. *Energy Economics*, 38, 96–110.
