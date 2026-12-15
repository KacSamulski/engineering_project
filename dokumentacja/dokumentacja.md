# Odporne metody estymacji trendu i sezonowości dla danych o śmiertelności tygodniowej

**Autorzy:** Filip Dorsz, Albert Janik, Szymon Klim, Maksymilian Osiński, Kacper Samulski

## Spis treści

1. [Wprowadzenie do problemu](#1-wprowadzenie-do-problemu)
2. [Etapy prac](#2-etapy-prac)
3. [Dane](#3-dane)
4. [Przewodnik po aplikacji](#4-przewodnik-po-aplikacji)
5. [Wykorzystane metody](#5-wykorzystane-metody)
6. [Pipeline](#6-pipeline)
7. [Case study](#7-case-study)
8. [Sposób porównywania metod](#8-sposób-porównywania-metod)
9. [Wyniki, wnioski i dalsze kierunki](#9-wyniki-wnioski-i-dalsze-kierunki)
10. [Bibliografia](#10-bibliografia)
11. [Oświadczenie o korzystaniu ze sztucznej inteligencji](#11-oświadczenie-o-korzystaniu-ze-sztucznej-inteligencji)
12. [Oświadczenie o podziale pracy](#12-oświadczenie-o-podziale-pracy)

## 1. Wprowadzenie do problemu

Wynik zakładu ubezpieczeń na życie zależy od tego, ile zgonów faktycznie wystąpi w porównaniu z przyjętymi założeniami. Gdy przez kilka tygodni umiera wyraźnie więcej osób niż zwykle, wypłaty rosną ponad oczekiwania. Regulacje Solvency II uwzględniają to ryzyko w scenariuszu katastroficznym, który zakłada wzrost współczynników śmiertelności o 0,15 punktu procentowego w ciągu roku, a pandemia COVID-19 pokazała, że szok tej skali jest realny. Aby ocenić rozmiar takiego zdarzenia, trzeba wiedzieć, ile zgonów wystąpiłoby w zwykłych warunkach. Wyznaczenie tego poziomu odniesienia jest przedmiotem projektu.

Tygodniowa liczba zgonów jest wypadkową kilku nakładających się zjawisk. Najwolniej zmienia się trend długoterminowy, odzwierciedlający starzenie się populacji i postęp w ochronie zdrowia. Nakłada się na niego sezonowość roczna ze szczytem w miesiącach zimowych i minimum latem. Obraz uzupełniają szum losowy i krótkotrwałe szoki, takie jak epidemie grypy czy fale upałów.

Miarą skutków takich szoków jest nadwyżkowa śmiertelność. Jej wyznaczenie wymaga linii bazowej $B_t$, czyli poziomu śmiertelności, jakiego należałoby oczekiwać w tygodniu $t$ przy braku szoków. Nadwyżkę definiujemy jako różnicę między obserwowanym współczynnikiem zgonów $P_t$ a linią bazową:

$$
E_t = P_t - B_t.
$$

Nadwyżka jest więc wyrażona w tych samych jednostkach co współczynnik zgonów, tak jak szok katastroficzny z Solvency II. W wykresach i tabelach podajemy ją w przeliczeniu na 100 tys. osób. Łączną nadwyżkę w danym okresie podajemy też jako procent linii bazowej, $\sum_t E_t / \sum_t B_t$, co pozwala porównywać grupy wieku o różnym poziomie śmiertelności.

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

Pod głównym wykresem znajdują się wykresy nadwyżki śmiertelności, osobne dla każdej metody, wyrażone na 100 tys. osób. Nadwyżka dodatnia jest zaznaczona kolorem czerwonym, a ujemna niebieskim. Panele mają wspólną skalę osi pionowej, więc wielkości nadwyżki można porównywać bezpośrednio.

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

Wszystkie metody dostępne w aplikacji i porównywane w sekcji 9 mają tę samą budowę: są pipeline'em złożonym z metody dekompozycji i filtra obserwacji odstających. Ta sekcja opisuje, jak działa pipeline i dlaczego ma właśnie taką postać.

### 6.1. Idea

Klasyczne metody dekompozycji, takie jak regresja harmoniczno-splajnowa, sin-EWMA czy dekompozycja falkowa, traktują wszystkie tygodnie jednakowo, więc fale epidemii podnoszą wyznaczoną linię bazową. Jednym ze sposobów rozwiązania tego problemu jest budowanie odporności w każdą metodę osobno, na przykład przez zmianę funkcji straty. Pipeline robi to inaczej: odporność zapewnia z zewnątrz, przez oddzielenie dwóch zadań.

1. **Dekompozycja** wyznacza linię bazową, czyli trend i sezonowość.
2. **Filtr** wskazuje w resztach tygodnie odstające i neutralizuje je, zanim dekompozycja zostanie policzona ponownie.

Ten schemat przenieśliśmy z modelowania cen energii elektrycznej (Janczura i in., 2013), gdzie służy do oddzielenia składowej sezonowej od skoków cen. Jego zaletą jest modułowość: każdą metodę dekompozycji można połączyć z każdym filtrem, bez zmian w żadnej z nich.

### 6.2. Przebieg krok po kroku

Oznaczmy przez $P_t$ obserwowany tygodniowy współczynnik zgonów, przez $D$ wybraną metodę dekompozycji, a przez $F$ wybrany filtr. Pipeline zaczyna od oryginalnego szeregu, $\tilde P^{(0)} = P$, i powtarza w pętli trzy kroki. Kolejne przebiegi pętli numerujemy przez $i = 1, 2, \dots$

```text
           ┌───────────────────────────────────────────────────────────┐
           ▼                                                           │
   P̃ ─► [1] dekompozycja  B = D(P̃)                                     │
           │                                                           │
           ▼                                                           │
       [2] reszty względne r = P / B − 1  ─►  filtr  r̃ = F(r)          │
           │                                                           │
           ▼                                                           │
      [3] odbudowa szeregu  P̃ = B · (1 + r̃)  ── zbiór obserwacji ──────┘
           │                                  odstających się zmienił
           │                                  i limit nieosiągnięty
           ▼
      [4] ostateczna linia bazowa  B̂ = D(P̃)
```

**Krok 1 – dekompozycja.** Metoda $D$ wyznacza wstępną linię bazową z bieżącego szeregu: $B^{(i)} = D\big(\tilde P^{(i-1)}\big)$. W pierwszym przebiegu jest to szereg oryginalny, więc linia bazowa jest jeszcze zawyżona przez epidemie.

**Krok 2 – filtr.** Filtr otrzymuje reszty względne, liczone zawsze względem oryginalnych obserwacji:

$$
r_t = \frac{P_t}{B^{(i)}_t} - 1, \qquad \tilde r = F(r).
$$

Tygodnie, które filtr uzna za odstające, dostają resztę równą zeru (wyjątkiem jest filtr RFD, zob. 6.3). Pozostałe reszty nie zmieniają się.

**Krok 3 – odbudowa szeregu.** Trend i sezonowość wracają do oczyszczonych reszt: $\tilde P^{(i)}_t = B^{(i)}_t \,(1 + \tilde r_t)$. W tygodniach zwykłych daje to z powrotem oryginalną obserwację $P_t$, a w tygodniach odstających wartość linii bazowej $B^{(i)}_t$, czyli poziom, jaki byłby bez szoku.

**Warunek stopu.** Pętla kończy się, gdy zbiór tygodni uznanych za odstające jest taki sam jak w poprzednim przebiegu albo gdy osiągnięty zostanie limit iteracji. Domyślny limit to 3 iteracje, co uzasadnia wniosek 5 w punkcie 9.1.

**Krok 4 – ostateczna estymacja.** Ta sama metoda $D$ liczy linię bazową na oczyszczonym szeregu: $\hat B = D\big(\tilde P\big)$. Pipeline zwraca linię bazową $\hat B$, z której nadwyżkę wyznacza się zgodnie z sekcją 1 jako $\hat E_t = P_t - \hat B_t$.

### 6.3. Uzasadnienie przyjętych rozwiązań

**Reszty zawsze względem oryginału.** Gdyby w kolejnych przebiegach filtr działał na już oczyszczonym szeregu $\tilde P$, tydzień raz uznany za odstający pozostałby „naprawiony” na zawsze, nawet jeśli był to błąd pierwszej, zawyżonej dekompozycji. Ponieważ reszty liczone są względem $P_t$, każdy tydzień jest w każdym przebiegu oceniany od nowa. Tydzień, który przestał być odstający, wraca do swojej prawdziwej wartości.

**Zastąpienie wartością linii bazowej.** Wyzerowanie reszty oznacza przyjęcie, że w tym tygodniu nie było szoku. W odróżnieniu od usunięcia obserwacji szereg zachowuje regularną siatkę tygodni, której wymagają metody falkowe, EWMA i RSC. Wyjątkiem jest filtr RFD, pozostawiony w oryginalnej postaci, który zastępuje wykryty tydzień wartością z tygodnia poprzedniego.

**Pętla zamiast jednego przebiegu.** Pierwsza dekompozycja jest zawyżona przez epidemie, więc reszty w trakcie fali są zaniżone, a filtr wykrywa głównie jej szczyt. Po jego usunięciu linia bazowa się obniża, a w kolejnym przebiegu nad próg wychodzą także zbocza fali. Każda iteracja odsłania więc większą część anomalii.

**Ostateczna dekompozycja tą samą metodą.** Linia bazowa z kroku 1 ostatniego przebiegu była liczona na szeregu sprzed ostatniego filtrowania. Krok 4 wyznacza ją na szeregu w pełni oczyszczonym. Użycie tej samej metody sprawia, że końcowa linia bazowa ma kształt typowy dla wybranej dekompozycji, a filtr zmienia tylko wartości tygodni odstających w szeregu, na którym jest ona liczona.

### 6.4. Elementy pipeline'u

Każda metoda dekompozycji jest funkcją, która przyjmuje szereg i zwraca linię bazową tej samej długości. Każdy filtr przyjmuje reszty względne i zwraca reszty oczyszczone. Ten wspólny interfejs pozwala połączyć dowolną dekompozycję z dowolnym filtrem.

| Element | Dostępne warianty |
|---|---|
| Dekompozycja (kroki 1 i 4) | regresja harmoniczno-splajnowa (OLS), sin-EWMA, dekompozycja falkowa (6 poziomów) z RSC, regresja medianowa (Robust OLS) |
| Filtr (krok 2) | RFD, VPT1, MAD, MAD jednostronny, histereza, MRS lub „Brak” |

Opcja „Brak” oznacza samą dekompozycję, wykonaną raz na oryginalnym szeregu, bez filtra i bez pętli. Służy jako punkt odniesienia: pokazuje, ile zmienia dodanie filtra do danej dekompozycji. Razem z tą opcją daje to 4 × 7 = 28 kombinacji, które porównujemy w sekcji 9. Progi filtrów są stałe: dla MAD i histerezy zostały dobrane w case study opisanych w sekcji 7, dla RFD i VPT1 przyjęliśmy wartości klasyczne, a filtr MRS uznaje tydzień za odstający, gdy prawdopodobieństwo stanu epidemii przekracza 0,5.

## 7. Case study

Sekcja *Case study* zbiera analizy, eksperymenty doboru parametrów oraz prototypy pełnych potoków obliczeniowych w katalogu `case_study/`, które ilustrują kolejne etapy dochodzenia zespołu do ostatecznej architektury aplikacji. W przeciwieństwie do sekcji 5 (poświęconej pojedynczym metodom w izolacji), materiały w tej części pokazują cały przepływ przetwarzania danych krok po kroku – od wczytania szeregu, przez wstępną dekompozycję i filtrację anomalii, aż po ponowną estymację bazy, rozkład na składowe oraz analizę jakościową i ilościową efektów. Powtórzenie opisu wybranych metod w kontekście całego potoku jest tu celowe: pozwala prześledzić uzasadnienie kolejności kroków, kalibrację parametrów oraz pierwsze wnioski badawcze (zarówno obiecujące rozwiązania, jak i warianty odrzucone po testach).

- **Porównanie klasycznego OLS ($L_2$) z autorskim odpornym OLS ($L_1$):** [`OLS_vs_Robust_OLS.ipynb`](../case_study/OLS_vs_Robust_OLS.ipynb) – bezpośrednie zestawienie obu wariantów regresji harmoniczno-splajnowej na danych rzeczywistych, pokazujące, jak zmiana funkcji straty na normę $L_1$ ogranicza podciąganie końcówki trendu przez fale COVID-19 i usuwa ujemny dryf reszt po 2022 roku.
- **Prototyp potoku `OLS + VPT1`:** [`VPT.ipynb`](../case_study/VPT.ipynb) – kompletny, referencyjny potok `OLS → VPT1 → rekonstrukcja → OLS` na danych rzeczywistych wraz z krótkim uzasadnieniem kolejności etapów (dlaczego filtracja musi następować dopiero po wstępnym zdjęciu trendu i sezonowości) oraz diagnostyką trendu, rocznego profilu sezonowości i rozkładu reszt.
- **Prototyp potoku `OLS + RFD` i analiza ograniczeń filtru różnicowego:** [`RFD.ipynb`](../case_study/RFD.ipynb) – analogiczny pełny potok wykorzystujący rekurencyjny filtr na pierwszych różnicach (RFD), pokazujący na danych rzeczywistych efekt maskowania na wielotygodniowych falach epidemicznych oraz jego wpływ na zawyżenie końcowej linii bazowej.
- **Koncepcja hybrydowa `OLS + VPT1 + OLS medianowy (L1)`:** [`VPT_medianowe_opis.ipynb`](../case_study/VPT_medianowe_opis.ipynb) – opis autorskiego wariantu dwuetapowego łączącego wstępny OLS i filtrację VPT1 z końcową estymacją w normie $L_1$; sama weryfikacja ilościowa tego pomysłu została bezpośrednio wpięta do kolejnego notatnika ze scenariuszami syntetycznymi.
- **Analiza porównawcza na kontrolowanych trajektoriach syntetycznych:** [`syntetyczne_dane.ipynb`](../case_study/syntetyczne_dane.ipynb) – symulacje Monte Carlo (100 symulacji dla 4 scenariuszy: *proces czysty*, *izolowane piki*, *fale plateau*, *ekstremalna kumulacja fal*) zestawiające warianty OLS (`OLS`, `OLS + RFD`, `OLS + VPT1`, `Robust OLS`, hybrydę `OLS + VPT1 + Median (L1)`, `Iteracyjny OLS + Histereza`) oraz odporny `sin-EWMA`. Potwierdza wyraźną przewagę histerezy na falach, słabość RFD oraz pokazuje, że koncepcja hybrydowa `OLS + VPT1 + Median (L1)` nie sprawdziła się (w scenariuszu fal plateau daje wyższe błędy niż sam `Robust OLS`).
- **Pełny potok `Wavelet LTSC + RSC`:** [`RSC_case.ipynb`](../case_study/RSC_case.ipynb) – case study łączące odporny detrending falkowy z nieparametryczną estymacją sezonowości metodą RSC oraz porównaniem z klasyczną średnią sezonową zarówno na danych rzeczywistych, jak i na teście syntetycznym ze znanym profilem.
- **Dobór parametru `span` w metodzie `sin-EWMA`:**
  - [`sin_ewma_span.ipynb`](../case_study/sin_ewma_span.ipynb) – eksperyment półsyntetyczny na rzeczywistym tle z wstrzykniętą falą pandemiczną, badający kompromis między tłumieniem fal a śledzeniem trwałej zmiany poziomu;
  - [`sin_ewma_span_generator.ipynb`](../case_study/sin_ewma_span_generator.ipynb) – powtórzenie analizy doboru `span` w schemacie w pełni syntetycznym na trajektoriach z generatora z falami pandemicznymi.
- **Dobór progu $k$ dla filtru `MAD`:** [`MAD_dobor_progu.ipynb`](../case_study/MAD_dobor_progu.ipynb) – analiza wpływu progu $k$ na linię bazową oraz kompromis między pomijaniem zboczy fal a usuwaniem zwykłego szumu na trajektoriach z generatora.
- **Dobór progów ($k_{\mathrm{high}}$, $k_{\mathrm{low}}$) dla filtru z histerezą:** [`Histereza_dobor_progow.ipynb`](../case_study/Histereza_dobor_progow.ipynb) – analogiczna kalibracja progów wysokiego (detekcja epizodu) i niskiego (rozszerzanie na zbocza) na tych samych trajektoriach z generatora.
- **Kalibracja generatora danych syntetycznych do danych STMF:** [`generator_calibration/raport.md`](../case_study/generator_calibration/raport.md) – dokumentacja skryptów i wyników dopasowania domyślnych parametrów generatora (`BaselineGenerator`, `ExcessGenerator`) do historycznych danych umieralności dla Polski.


## 8. Sposób porównywania metod

Implementacja znajduje się w plikach `scr/automated_analysis/baseline_gen.py`, `excess_gen.py` oraz `monte_carlo_tester.py`, a konfiguracja interfejsu i przekazywanie parametrów — w `scr/app/views/pipelines.py`.

#### Oznaczenia

Niech $n$ oznacza długość szeregu, a $t = 0, 1, \dots, n-1$ indeks kolejnej obserwacji (indeksowanie od zera, tak jak w kodzie). Przyjmujemy następujące symbole:

* $B_t$ — prawdziwa linia bazowa,
* $E_t$ — prawdziwy *excess* (nadwyżka),
* $\varepsilon_t$ — szum losowy,
* $Y_t$ — szereg obserwowany, przekazywany jako wejście do pipeline’ów,
* $\hat{B}_t$, $\hat{E}_t$ — estymaty linii bazowej oraz *excessu* wyznaczone przez dany pipeline.

---

#### 1. Generator linii bazowej

##### Siatka czasu i losowanie trendu

Generator buduje równomierną siatkę na odcinku $[0, 1]$:

$$x_i = \frac{i}{n - 1}, \qquad i = 0, 1, \dots, n-1$$

(odpowiednik `np.linspace(0, 1, n)`). W każdej symulacji losuje z jednakowym prawdopodobieństwem jedną z dostępnych funkcji trendu, a następnie dobiera jej współczynniki z zadanych rozkładów jednostajnych.

| Funkcja | Wzór surowego trendu | Domyślne przedziały współczynników |
|---|---|---|
| Liniowa (`linear`) | $f(x) = a x$ | $a \sim \mathcal{U}(-1, 1)$ |
| Kwadratowa (`quadratic`) | $f(x) = a x^2 + b x$ | $a, b \sim \mathcal{U}(-1, 1)$ |
| Sinusoidalna (`sine`) | $f(x) = \sin(2\pi a x + b)$ | $a \sim \mathcal{U}(0{,}25,\, 0{,}5)$, $b \sim \mathcal{U}(0, 2\pi)$ |

W aplikacji można zaznaczyć dowolny podzbiór tych funkcji i zmienić granice losowania każdego współczynnika. Wszystkie włączone typy trendu mają równą szansę wylosowania — ustawiane przedziały dotyczą wyłącznie wartości parametrów, nie wag losowania.

Surowy wektor wartości $f_i$ jest następnie przeskalowywany do docelowego przedziału $[\text{min\_y},\, \text{max\_y}]$:

$$T_i = \text{min\_y} + \frac{f_i - \min(f)}{\max(f) - \min(f)} \cdot (\text{max\_y} - \text{min\_y})$$

Jeżeli rozpiętość $\max(f) - \min(f) < 10^{-12}$, generator zwraca stały wektor o wartości $\frac{\text{min\_y} + \text{max\_y}}{2}$. Skalowanie ma na celu zapewnienie sensowności wyników (tj. współczynnik umieralności $<1.0$).

##### Sezonowość

Jeśli w konfiguracji włączono opcję sezonowości (`use_seasonality`), generator buduje dodatkowo okresowy składnik $S_t$, który na końcu zostanie dodany do przeskalowanego trendu $T_t$.

Składnik sezonowy powstaje jako suma $H$ **harmonicznych**, czyli fal sinusoidalnych o częstotliwościach będących kolejnymi wielokrotnościami podstawowego okresu $P$ (wyrażonego w liczbie obserwacji, np. $P \approx 52{,}18$ dla cyklu rocznego w danych tygodniowych). Pierwsza harmoniczna ($h = 1$) odpowiada za główny cykl (jeden pełny okres co $P$ kroków), a kolejne ($h = 2, \dots, H$) nakładają na niego szybsze, drobniejsze wahania — dzięki temu profil sezonowy może być asymetryczny i bogatszy niż pojedyncza sinusoida.

Dla każdej harmonicznej $h = 1, \dots, H$ losowane są niezależnie waga $u_h \sim \mathcal{U}(0{,}2,\, 1{,}0)$ oraz przesunięcie fazowe $\varphi_h \sim \mathcal{U}(0, 2\pi)$. Wpływ wyższych harmonicznych jest tłumiony czynnikiem $1/h$, więc kształt nadal dominuje cykl podstawowy:

$$S'_t = \sum_{h=1}^{H} \frac{u_h}{h} \sin\left(\frac{2\pi h t}{P} + \varphi_h\right)$$

Otrzymany przebieg $S'_t$ jest następnie normalizowany tak, aby jego maksymalna wartość bezwzględna wynosiła dokładnie $A$:

$$S_t = A \cdot \frac{S'_t}{\max_j |S'_j|}$$

Gdy $\max_j |S'_j| < 10^{-12}$ (np. dla $H = 0$), składnik sezonowy jest zerowy. Na końcu sezonowość jest dodawana do trendu, a wynik obcinany od dołu do $10^{-6}$:

$$B_t = \max\left(T_t + S_t,\; 10^{-6}\right)$$

Obcinanie działa wyłącznie przy włączonej sezonowości (chroni przed wartościami niedodatnimi, gdy amplituda sezonowości przekracza lokalny poziom trendu). Przy wyłączonej sezonowości linia bazowa to po prostu przeskalowany trend $B_t = T_t$, bez obcinania.

| Parametr | Znaczenie |
|---|---|
| `n` | Długość każdej trajektorii (w aplikacji: „Długość szeregu (n)”). |
| `min_y`, `max_y` | Dolna i górna granica, do których skalowany jest sam trend przed dodaniem sezonowości. |
| `trend_functions` | Zbiór dopuszczalnych funkcji trendu wraz z przedziałami losowania ich współczynników. |
| `use_seasonality` | Flaga decydująca, czy dodać składnik sezonowy. |
| `period` ($P$) | Okres sezonowości w liczbie obserwacji. Wartość domyślna $365{,}2425 / 7 \approx 52{,}18$ odpowiada rokowi w danych tygodniowych. |
| `n_harmonics` ($H$) | Liczba składowych sinusoidalnych. Wartość `0` wyłącza sezonowość. |
| `seasonality_amp` ($A$) | Maksymalna wartość bezwzględna znormalizowanej sezonowości. |

---

#### 2. Generator *excessu*

Generator przyjmuje gotową bazę $B_t$ i tworzy nadwyżkę jako sumę pojedynczych pików, asymetrycznych fal (epidemie sezonowe, np. grypa) oraz opcjonalnego epizodu pandemicznego, którą można następnie ograniczyć wspólnym limitem:

$$E_{\text{raw}, t} = E_{\text{spike}, t} + E_{\text{wave}, t} + E_{\text{pand}, t}$$

##### Piki

Dla każdego punktu $t$ losowana jest zmienna Bernoulliego $Z_t \sim \text{Bernoulli}(p_{\text{spike}})$ oraz — niezależnie — względna amplituda $\Gamma_t \sim \mathcal{U}(\text{min\_gamma\_spike},\, \text{max\_gamma\_spike})$. Wartość piku wynosi:

$$E_{\text{spike}, t} = Z_t \cdot \Gamma_t \cdot B_t$$

Oznacza to, że w każdym kroku pik pojawia się z prawdopodobieństwem $p_{\text{spike}}$, a jego wysokość jest proporcjonalna do lokalnej wartości linii bazowej. Dla punktów z $Z_t = 0$ wylosowana wartość $\Gamma_t$ jest zerowana.

##### Fale

W każdej trajektorii losowane są parametry kształtu i skali czasu (o ile w API nie podano ich na sztywno):

$$k \sim \mathcal{U}(\text{min\_k},\, \text{max\_k}), \qquad \theta \sim \mathcal{U}(\text{min\_theta},\, \text{max\_theta})$$

Liczba fal pochodzi z rozkładu dwumianowego $M \sim \text{Binomial}(n, p_{\text{wave}})$, a ich momenty startu $t_0$ są losowane bez powtórzeń ze zbioru $\{0, 1, \dots, n-1\}$. Dla każdej fali osobno losowany jest mnożnik amplitudy $\gamma \sim \mathcal{U}(\text{min\_gamma\_wave},\, \text{max\_gamma\_wave})$, co wyznacza jej szczyt $A_0 = \gamma B_{t_0}$.

Pojedyncza fala przyjmuje wartość $0$ dla $t \le t_0$. Dla $t > t_0$, podstawiając $x = t - t_0$, jej przebieg zadaje wzór (zapisany w kodzie w dziedzinie logarytmicznej dla stabilności numerycznej):

$$W_t = A_0 \cdot \exp\left((k - 1)\ln\left(\frac{x}{(k - 1)\theta}\right) + (k - 1) - \frac{x}{\theta}\right)$$

Konstrukcja wymaga $k > 1$ oraz $\theta > 0$. Krzywa osiąga maksimum równe dokładnie $A_0$ po czasie $x = (k - 1)\theta$ od startu; parametr $k$ steruje kształtem (asymetrią), a $\theta$ rozciągnięciem w czasie. Fale sumują się punkt po punkcie:

$$E_{\text{wave}, t} = \sum_{j=1}^{M} W_{j, t}$$

Dla $M = 0$ składnik falowy jest równy zeru.

##### Pandemia

Pandemia odróżnia się od epidemii sezonowej nie szerokością pojedynczej fali (w danych POL fale COVID miały szerokość w połowie wysokości 7–9 tygodni, tak jak fale grypy), lecz wysokością szczytów i tym, że przychodzi seriami. Dlatego jest osobnym składnikiem:

1. Z prawdopodobieństwem `p_pandemic` (raz na trajektorię) pandemia występuje. Przy `p_pandemic = 0` nie jest losowana żadna liczba, więc trajektorie dla danego seeda są takie same jak bez tego składnika.
2. Liczba fal $L \sim \mathcal{U}\{\text{min\_pandemic\_waves}, \dots, \text{max\_pandemic\_waves}\}$, a odstępy między startami kolejnych fal $\Delta_j \sim \mathcal{U}(\text{min\_pandemic\_gap},\, \text{max\_pandemic\_gap})$ tygodni.
3. Start serii jest losowany tak, aby cała seria zmieściła się w szeregu (jeśli to możliwe).
4. Każda fala ma kształt jak w sekcji *Fale*, z amplitudą $\gamma \sim \mathcal{U}(\text{min\_gamma\_pandemic},\, \text{max\_gamma\_pandemic})$. Parametry $k$ i $\theta$ są losowane **osobno dla każdej fali** z tych samych zakresów co fale sezonowe.

Okres pandemii to tygodnie, w których $E_{\text{pand}, t}$ przekracza 1% swojego maksimum. Wartości domyślne (2–4 fale, $\gamma$ 0,6–0,9, odstępy 20–36 tygodni) odpowiadają falom COVID w Polsce: trzy fale o szczytach 64–89% bazy, ze szczytami odległymi o 22 i 36 tygodni.

| Parametr | Znaczenie |
|---|---|
| `p_pandemic` | Prawdopodobieństwo wystąpienia pandemii w trajektorii (domyślnie 0,8). |
| `min_pandemic_waves`, `max_pandemic_waves` | Zakres liczby fal w serii pandemicznej. |
| `min_gamma_pandemic`, `max_gamma_pandemic` | Zakres względnej amplitudy fali pandemicznej. |
| `min_pandemic_gap`, `max_pandemic_gap` | Zakres odstępu (w tygodniach) między startami kolejnych fal. |

##### Ograniczenie maksymalnego *excessu*

Jeżeli maksymalna wartość surowego *excessu* jest mniejsza niż $10^{-12}$, generator zwraca wektor zer. Gdy parametr `max_ratio` nie jest ustawiony (`None`), nadwyżka nie jest skalowana: $E_t = E_{\text{raw}, t}$.

Dla dodatniego `max_ratio` wyznaczany jest wspólny sufit proporcjonalny do maksimum bazy:

$$C = \text{max\_ratio} \cdot \max_t B_t$$

Jeśli $\max_t E_{\text{raw}, t} > C$, cały wektor *excessu* jest proporcjonalnie zmniejszany:

$$E_t = E_{\text{raw}, t} \cdot \frac{C}{\max_j E_{\text{raw}, j}}$$

W przeciwnym razie nadwyżka pozostaje bez zmian. Limit dotyczy łącznej sumy pików i fal, nie każdego zdarzenia osobno. W aplikacji wartość `max_ratio = 0` jest mapowana na `None` (brak limitu).

| Parametr | Znaczenie |
|---|---|
| `p_spike` | Prawdopodobieństwo wystąpienia piku w pojedynczym punkcie ($[0, 1]$). |
| `min_gamma_spike`, `max_gamma_spike` | Zakres losowania względnej amplitudy piku względem lokalnej bazy. |
| `p_wave` | Parametr rozkładu dwumianowego liczby fal (wartość oczekiwana to $n \cdot p_{\text{wave}}$). |
| `min_gamma_wave`, `max_gamma_wave` | Zakres losowania względnej amplitudy fali względem bazy w punkcie jej startu $t_0$. |
| `min_k`, `max_k` | Zakres losowania parametru kształtu $k$ (wymagane $k > 1$). |
| `min_theta`, `max_theta` | Zakres losowania parametru skali czasu $\theta$ (wymagane $\theta > 0$). |
| `k`, `theta` | Opcjonalne stałe wartości w API; ich podanie pomija losowanie z przedziałów (aplikacja webowa zawsze losuje je z zakresów). |
| `max_ratio` | Opcjonalny górny limit całego *excessu* jako wielokrotność $\max_t B_t$. |
| `B_true` | Prawdziwa linia bazowa, względem której skalowane są piki i fale. |

---

#### 3. Szum i generowanie obserwacji

Szum $\varepsilon_t$ ma rozkład normalny o zerowej średniej i docelowym odchyleniu standardowym $\sigma$. Sposób jego generowania zależy od parametru autokorelacji $\phi$ (gdzie $-1 < \phi < 1$):

* **Brak autokorelacji ($\phi = 0$):** generator tworzy zwykły biały szum — każda kolejna wartość jest losowana niezależnie z rozkładu $\varepsilon_t \sim \mathcal{N}(0, \sigma^2)$.
* **Szum skorelowany ($\phi \ne 0$):** generator tworzy stacjonarny proces $\text{AR}(1)$, w którym bieżąca wartość zależy częściowo od poprzedniej:

$$\varepsilon_0 \sim \mathcal{N}(0, \sigma^2)$$

$$\varepsilon_t = \phi \varepsilon_{t-1} + \eta_t, \qquad \eta_t \sim \mathcal{N}\big(0,\; \sigma^2(1 - \phi^2)\big) \quad \text{dla } t \ge 1$$

W każdym kroku do części „odziedziczonej” z poprzedniego punktu ($\phi \varepsilon_{t-1}$) dokładany jest nowy, niezależny składnik losowy $\eta_t$ (tzw. innowacja). Ponieważ część wariancji przenosi się już z $\varepsilon_{t-1}$, wariancja samej innowacji $\eta_t$ jest zmniejszana czynnikiem $(1 - \phi^2)$ — dokładnie tyle potrzeba, aby łączne odchylenie standardowe całego procesu $\varepsilon_t$ wciąż wynosiło $\sigma$, a nie rosło wraz ze wzrostem $|\phi|$. Dodatnie $\phi$ sprawia, że sąsiednie odchylenia częściej mają ten sam znak (tworzą „serie” powyżej lub poniżej zera), a ujemne powoduje naprzemienne przeskoki znaku z kroku na krok.

Gotowy szereg obserwowany powstaje przez multiplikatywne nałożenie szumu na sumę bazy i *excessu*:

$$Y_t = (B_t + E_t) \exp(\varepsilon_t)$$

Szum działa więc addytywnie w skali logarytmicznej, co przy dodatnim $B_t + E_t$ gwarantuje dodatniość wszystkich obserwacji $Y_t$.

| Parametr | Znaczenie |
|---|---|
| `sigma` ($\sigma$) | Docelowe odchylenie standardowe szumu $\varepsilon_t$. Wartość `0` całkowicie wyłącza szum. |
| `phi` ($\phi$) | Współczynnik autokorelacji procesu $\text{AR}(1)$ z przedziału $-1 < \phi < 1$. Wartość `0` daje niezależny biały szum. |
---

#### 4. Przebieg eksperymentu Monte Carlo

1. `MonteCarloTester` inicjalizuje główny generator liczb losowych (`rng`) ziarnem `seed`, z którego losuje też ziarno dla `BaselineGenerator`.
2. W każdej z `n_simulations` iteracji generowana jest nowa linia bazowa $B_t$.
3. Na podstawie $B_t$ powstają *excess* $E_t$ oraz szum $\varepsilon_t$, a następnie obserwacje $Y_t$.
4. Każdy wybrany pipeline otrzymuje w danej iteracji **dokładnie ten sam** szereg $Y_t$ i wyznacza estymatę bazy $\hat{B}_t$.
5. Estymowany *excess* obliczany jest jako reszta: $\hat{E}_t = Y_t - \hat{B}_t$.
6. Wybrane metryki oceniają jakość odtworzenia bazy ($\hat{B}_t$ vs $B_t$) oraz *excessu*. Wyniki zapisywane są osobno dla każdej pary `(simulation_id, pipeline)`.

Szczegóły metryk, które wymagają kontekstu symulacji (tester przekazuje go jako argumenty nazwane, jeśli metryka je przyjmuje):

* **Metryki *excessu*** porównują $\hat{E}_t$ z nadwyżką obserwowaną $Y_t - B_t$, a nie z $E_t$. Różnica $\hat{E}_t - (Y_t - B_t) = B_t - \hat{B}_t$ nie zawiera szumu, więc idealna baza daje błąd 0. Okno anomalii to tygodnie, w których prawdziwy *excess* generatora przekracza 5% bazy: $E_t > 0{,}05 \cdot B_t$. Szczyt w `peak_error` to $\arg\max_t E_t$. Gdy okno jest puste, metryka ma wartość `NaN`.
* **`skill_score`** $= 1 - \text{MSE}(\hat{B}) / \text{MSE}(\hat{B}^{\text{ref}})$, gdzie $\hat{B}^{\text{ref}}$ to regresja harmoniczno-splajnowa (OLS) bez filtra na tej samej trajektorii. Wartość 0 oznacza wynik jak metoda nieodporna, 1 – idealną bazę, wartość ujemna – wynik gorszy niż OLS bez filtra.

Ponieważ wszystkie porównywane pipeline’y pracują w ramach jednej iteracji na identycznych danych wejściowych, różnice między ich wynikami wynikają wyłącznie z właściwości samych metod, a nie z przypadkowego losowania trajektorii.

| Parametr | Znaczenie |
|---|---|
| `n_simulations` | Liczba niezależnie wygenerowanych trajektorii. Większa próba stabilizuje statystyki kosztem czasu obliczeń. |
| `n` | Długość każdej trajektorii; wpływa też na oczekiwaną liczbę fal ($n \cdot p_{\text{wave}}$). |
| `seed` | Ziarno generatora losowego. Przy niezmienionym kodzie, konfiguracji i kolejności wywołań zapewnia powtarzalność eksperymentu. |
| Pipeline’y | Zestawy metod estymujące bazę z obserwacji $Y_t$. |
| Metryki bazy | Funkcje porównujące $\hat{B}_t$ z prawdziwą bazą $B_t$ (prefiks `baseline_`). |
| Metryki *excessu* | Funkcje porównujące $\hat{E}_t$ z nadwyżką obserwowaną $Y_t - B_t$ w oknie $E_t > 0{,}05 \cdot B_t$ (prefiks `excess_`). |
| Metryki porównawcze bazy | Dodatkowy, niezależny zestaw metryk oceniających $\hat{B}_t$ względem $B_t$ (prefiks `baseline_comp_`). |

---

#### 5. Różnice między aplikacją webową a API

Aplikacja w Streamlit udostępnia kontrolki dla wszystkich parametrów opisanych wyżej. Przy bezpośrednim wywołaniu klasy `MonteCarloTester` w Pythonie konfigurację przekazuje się przez słowniki argumentów:

| Argument API | Przeznaczenie |
|---|---|
| `bgen_kwargs` | Argumenty konstruktora `BaselineGenerator` (głównie `n` i `trend_functions`). |
| `egen_kwargs` | Dodatkowe argumenty konstruktora `ExcessGenerator` (bazę i współdzielony `rng` przekazuje sam tester). |
| `bgen_gen_kwargs` | Argumenty `create_baseline` (`min_y`, `max_y`, sezonowość, okres, liczba harmonicznych, amplituda). |
| `egen_gen_kwargs` | Argumenty `get_excess` (prawdopodobieństwa, zakresy amplitud, parametry fal, `max_ratio`). |
| `eps_kwargs` | Argumenty `generate_epsilon` (`sigma`, `phi`). |

Wartości domyślne zależą od warstwy wywołania. Aplikacja webowa zawsze jawnie przekazuje wartości ze swoich kontrolek. Przy bezpośrednim użyciu `MonteCarloTester.perform_test` bez podania słowników generowania:
* baza korzysta z domyślnych ustawień `BaselineGenerator` (`n=1383`, `min_y=0.0095`, `max_y=0.0110`, sezonowość włączona z amplitudą `0.0008`),
* *excess* przyjmuje domyślne wartości `get_excess`: `p_spike=0.02`, `min/max_gamma_spike=0.05/0.20`, `p_wave=0.010`, `min/max_gamma_wave=0.10/0.28`, `min/max_k=5/15`, `min/max_theta=0.6/1.4`,
* pandemia występuje z prawdopodobieństwem `p_pandemic=0.8` (2–4 fale, `gamma` 0,6–0,9, odstępy 20–36 tygodni),
* szum przyjmuje `sigma=0.03` oraz `phi=0.4`.

Te same wartości są domyślne w aplikacji. Zostały skalibrowane na danych STMF dla Polski (`rate_Total`, obie płcie):
* długość i poziom bazy odpowiadają danym 2000–2026 (1383 tygodnie, współczynnik ok. 0,01, wzrost trendu ok. 1,16 raza, sezonowość ok. ±8% poziomu),
* szum to odchylenie (0,029) i autokorelacja (0,44) log-reszt w tygodniach bez nadwyżki,
* piki i fale odtwarzają rozkład nadwyżki z lat 2000–2019: 99. percentyl ok. 24% bazy, ok. 8% tygodni powyżej 10% nadwyżki, najdłuższy epizod ok. 10–11 tygodni, szerokość fali grypy w połowie wysokości 4–9 tygodni.

Pandemia (fale COVID o szczycie 64–89% bazy) jest osobnym składnikiem generatora, opisanym w sekcji *Pandemia*. Aby testować tylko sezonowe epidemie, ustaw `p_pandemic=0`.

---

#### 6. Wyniki i walidacja poprawności

Dla każdej symulacji tester zapisuje pełną trajektorię ($B_t$, $E_t$, $\varepsilon_t$, $Y_t$ oraz estymaty każdego pipeline’u), a także składowe *excessu* (`excess_components`: `spikes`, `waves`, `pandemic`, po zastosowaniu `max_ratio`) i okres pandemii (`pandemic_period`: `(start, koniec)` albo `None`). W trakcie działania sprawdza skończoność (brak `NaN` i `inf`) dla wygenerowanej bazy, *excessu*, szumu, estymat $\hat{B}_t$ oraz metryk z grup `baseline_` i `excess_` — w razie błędu przerywa test z komunikatem `ValueError`.

Zwracana tabela (`DataFrame`) zawiera jeden wiersz na parę `(simulation_id, pipeline)`, kolumnę `pandemic` (czy w trajektorii wystąpiła pandemia) oraz kolumny z prefiksami `baseline_`, `excess_` i `baseline_comp_`. W aplikacji wyniki są prezentowane w następujących formach:
* **Wybór grupy trajektorii** — gdy w teście wystąpiła choć jedna pandemia, tabelę i boxplot można ograniczyć do trajektorii z pandemią albo bez niej.
* **Tabela podsumowująca** — grupuje wyniki po nazwie pipeline’u i wylicza średnią, medianę oraz odchylenie standardowe; przy więcej niż jednym pipeline’ie podświetla na zielono najlepszy wynik w każdej kolumnie (dla `std` zawsze najmniejszy).
* **Wykres pudełkowy (boxplot)** — pokazuje rozkład wybranej metryki pomiędzy symulacjami wraz z poszczególnymi punktami.
* **Inspektor trajektorii** — pozwala wybrać konkretny numer symulacji i porównać na wspólnym wykresie $Y_t$, $B_t$, $E_t$ oraz estymaty wszystkich pipeline’ów wraz z ich metrykami dla tego jednego przebiegu.

## 9. Wyniki, wnioski i dalsze kierunki

### 9.1. Wyniki i wnioski

Wszystkie 28 kombinacji czterech dekompozycji i siedmiu wariantów filtra, wliczając brak filtra, porównaliśmy na tych samych 500 trajektoriach w trzech scenariuszach generatora: domyślnym, bez pandemii oraz z dziesięcioletnią historią. Każdy pipeline działał z limitem 3 iteracji, czyli z wartością domyślną aplikacji (punkt 6.2). Rysunek 10 przedstawia wyniki dla scenariusza domyślnego, który najlepiej odpowiada danym dla Polski. Pełne rankingi, testy statystyczne i wyniki pozostałych scenariuszy znajdują się w `case_study/method_comparison/`.

![Porównanie metod w scenariuszu domyślnym](img/porownanie_metod.png)

*Rysunek 10. Średni błąd linii bazowej na 100 tys. osób oraz błąd łącznej nadwyżki w procentach dla wszystkich kombinacji dekompozycji i filtra w scenariuszu domyślnym, przy limicie 3 iteracji pipeline'u.*

1. O jakości linii bazowej decyduje przede wszystkim filtrowanie obserwacji odstających, a dopiero w drugiej kolejności wybór dekompozycji. Widać to w pierwszej kolumnie rysunku 10: nieodporne dekompozycje bez filtra mają błąd linii bazowej od 39 do 43 na 100 tys. osób, bo tygodnie epidemii podciągają linię bazową w górę. W efekcie łączna nadwyżka jest zaniżona o 22–27%. Dobry filtr zmniejsza błąd linii bazowej o 56–66%, a błąd nadwyżki do kilku procent, niezależnie od tego, z którą nieodporną dekompozycją działa.

2. Najlepiej wypada regresja harmoniczno-splajnowa z filtrem z histerezą. W scenariuszu domyślnym zajmuje pierwsze miejsce zarówno w rankingu łączącym kilka miar, jak i według samego błędu linii bazowej. Tuż za nią są ta sama regresja z jednostronnym filtrem MAD i z filtrem MRS, a test statystyczny nie pozwala odróżnić tych trzech metod. W scenariuszu bez pandemii prowadzi regresja z filtrem MRS, a przy krótkiej, dziesięcioletniej historii dekompozycja falkowa z histerezą, jednak regresja z histerezą w obu przypadkach pozostaje w grupie metod nieodróżnialnych od najlepszej.

3. Filtry jednostronne, usuwające tylko nadwyżki, działają lepiej od dwustronnego filtra MAD. Ten ostatni usuwa również tygodnie z niedoborem zgonów, przez co podnosi linię bazową. Histereza ma przewagę nad pozostałymi filtrami, bo oznacza całą falę razem ze zboczami, a nie tylko tygodnie przekraczające próg. Filtr RFD jako jedyny w każdej konfiguracji pogarsza linię bazową, ponieważ na wielotygodniowych falach wykrywa głównie ich początek. Filtr VPT1 poprawia wynik, ale wyraźnie słabiej niż pozostałe filtry, bo zawsze odcina stały odsetek tygodni niezależnie od tego, czy wystąpiła anomalia.

4. Regresja medianowa jest odporna sama w sobie: bez filtra ma ponad dwukrotnie mniejszy błąd niż pozostałe dekompozycje bez filtra, a dodanie filtra prawie nic nie zmienia, co widać w ostatnim wierszu rysunku 10. Przegrywa jednak z regresją harmoniczno-splajnową połączoną z dobrze dobranym filtrem. Dekompozycja falkowa z RSC sprawdza się najlepiej przy krótkiej historii danych. Dekompozycja sin-EWMA z filtrem najdokładniej odtwarza łączną nadwyżkę, lecz wyraźnie traci na dokładności linii bazowej na początku i końcu szeregu.

5. Trzy iteracje pipeline'u wystarczają. Sprawdziliśmy to, powtarzając porównanie z limitem 1, 3, 6 i 10 iteracji na tych samych 500 trajektoriach. Przy jednej iteracji błąd linii bazowej najlepszej metody jest o około jedną trzecią większy, bo filtr działa wtedy na resztach z dekompozycji zniekształconej jeszcze przez epidemie. Kolejne iteracje ponad trzy poprawiają wynik już tylko nieznacznie: dla regresji harmoniczno-splajnowej z histerezą błąd linii bazowej spada z 13,8 do 13,6 na 100 tys. osób. Szczegółowe wyniki znajdują się w `case_study/method_comparison/outputs/iterations_summary.md`.

6. W praktyce rekomendujemy regresję harmoniczno-splajnową z filtrem z histerezą o progach $k_{\mathrm{high}} = 2{,}25$ i $k_{\mathrm{low}} = 0{,}25$ oraz trzema iteracjami. Te progi są ustawione w aplikacji jako domyślne. Prostszą alternatywą o niemal takiej samej jakości jest jednostronny filtr MAD z progiem $k = 1{,}5$. Filtr MRS daje podobne wyniki, ale liczy się kilkakrotnie dłużej. Na danych dla Polski wybór metody ma istotne skutki: łączna nadwyżka współczynnika zgonów w latach 2020–2022 wynosi 5,5% linii bazowej według regresji bez filtra i 15,9% według regresji z filtrem z histerezą. Wszystkie powyższe wnioski opierają się na danych syntetycznych, a ich ograniczenia omawia punkt 9.2.

### 9.2. Ograniczenia i dalsze kierunki

Najważniejszym ograniczeniem jest to, że wszystkie porównania opierają się na jednym generatorze danych syntetycznych, a jego budowa sprzyja regresji harmoniczno-splajnowej. Linia bazowa z generatora jest sumą gładkiego trendu i sezonowości złożonej z trzech harmonicznych o okresie rocznym, której kształt powtarza się co roku. Regresja harmoniczno-splajnowa zakłada niemal dokładnie taki model: gładki trend opisany splajnem i dwie pary harmonicznych o tym samym okresie, przy czym trzecia harmoniczna generatora ma najwyżej jedną trzecią wagi pierwszej. Model jest więc prawie poprawnie wyspecyfikowany i po usunięciu epidemii odtwarza linię bazową bardzo dokładnie. Metody nieparametryczne, takie jak sin-EWMA czy dekompozycja falkowa, nie korzystają z tej wiedzy o postaci linii bazowej. Część przewagi regresji harmoniczno-splajnowej wynika zatem z budowy generatora i na danych o innej strukturze może być mniejsza.

Podobne uproszczenia dotyczą nadwyżki i szumu. W generatorze nadwyżka jest wyłącznie dodatnia, a szum ma stałą wariancję, co sprzyja filtrom jednostronnym z jednym progiem dla całego szeregu. Progi filtrów MAD i histerezy dobraliśmy na tym samym generatorze, choć na innych trajektoriach niż w porównaniu, więc ich optymalność również dotyczy danych o tej strukturze. W danych rzeczywistych amplituda sezonowości zmienia się z roku na rok, a zmienność szumu zależy od pory roku i grupy wieku. Prawdziwa linia bazowa danych rzeczywistych pozostaje nieznana, dlatego wyniki dla Polski jedynie ilustrują działanie metod. Porównanie objęło ponadto tylko jeden kraj i współczynnik zgonów dla całej populacji.

Najważniejszym kierunkiem dalszych prac jest sprawdzenie wyników na generatorach o innej strukturze linii bazowej. Naturalnym kandydatem jest tygodniowy model Lee-Cartera, skalibrowany na danych rzeczywistych. Jego linia bazowa ma swobodny profil tygodniowy, zmienną z roku na rok amplitudę sezonowości i trend opisany losowym lokalnym trendem liniowym, więc nie należy do rodziny modeli regresji harmoniczno-splajnowej. Jeśli ranking metod utrzyma się także na takich danych, wnioski z porównania będą znacznie mocniejsze. Uzupełnieniem może być schemat półsyntetyczny, w którym tłem jest rzeczywisty szereg z lat bez pandemii, a nadwyżka jest do niego dodawana, jak w `case_study/sin_ewma_span.ipynb`.

Warto też porównać metody na danych innych krajów dostępnych w STMF oraz w poszczególnych grupach wieku, a od strony samych metod rozważyć progi filtrów dostosowane do zmiennej w czasie zmienności szumu oraz przedziały niepewności dla linii bazowej i nadwyżki, potrzebne w zastosowaniach ubezpieczeniowych.

## 10. Bibliografia

- Canny, J. (1986). A Computational Approach to Edge Detection. *IEEE Transactions on Pattern Analysis and Machine Intelligence*, PAMI-8(6), 679–698.
- Hampel, F. R. (1974). The Influence Curve and Its Role in Robust Estimation. *Journal of the American Statistical Association*, 69(346), 383–393.
- Hastie, T., Tibshirani, R., Friedman, J. (2009). *The Elements of Statistical Learning*. Springer.
- Huber, P. J., Ronchetti, E. M. (2009). *Robust Statistics* (wyd. 2). Wiley.
- Iglewicz, B., Hoaglin, D. C. (1993). *How to Detect and Handle Outliers*. ASQC Quality Press.
- Janczura, J., Trück, S., Weron, R., Wolff, R. C. (2013). Identifying spikes and seasonal components in electricity spot price data: A guide to robust modeling. *Energy Economics*, 38, 96–110.
- Janczura, J., Weron, R. (2010). An empirical comparison of alternate regime-switching models for electricity spot prices. *Energy Economics*, 32(5), 1059–1073.
- Serfling, R. E. (1963). Methods for current statistical analysis of excess pneumonia-influenza deaths. *Public Health Reports*, 78(6), 494–506.
- Weron, R. (2006). *Modeling and Forecasting Electricity Loads and Prices: A Statistical Approach*. Wiley.

## 11. Oświadczenie o korzystaniu ze sztucznej inteligencji

W pracy korzystaliśmy z narzędzi AI (Google Gemini oraz Anthropic Claude) w następującym istotnym zakresie:

- wsparcie w obsłudze kontroli wersji Git, w tym rozwiązywanie konfliktów przy scalaniu zmian,
- konsultowanie koncepcji kalibracji generatora danych syntetycznych oraz struktury wybranych analiz,
- pomoc w koncepcyjnym zrozumieniu metod,
- wsparcie programistyczne przy wdrażaniu większych zmian technicznych w aplikacji,
- pomoc redakcyjna przy porządkowaniu tekstu na podstawie opracowanych przez zespół materiałów.

Zweryfikowaliśmy uzyskane wyniki w następujący sposób: każda modyfikacja była poprzedzona samodzielnym sformułowaniem problemu, założeń i planu zmian przez zespół; wszystkie propozycje kodu i tekstu były na bieżąco przeglądane, uruchamiane oraz sprawdzane pod kątem poprawności obliczeniowej, metodologicznej i zgodności z literaturą. Bierzemy pełną odpowiedzialność za treść pracy.

## 12. Oświadczenie o podziale pracy

Wkład poszczególnych członków zespołu w realizację projektu obejmował następujący zakres prac:

**1. Filip Dorsz**

- implementacja i dokumentacja metod OLS, Robust OLS, VPT1, RFD
- przygotowanie case study dot. porównania OLS vs Robust OLS, potoku RFD, potoku VPT1 oraz koncepcji OLS+VPT1+Robust OLS
- przygotowanie case study dot. porównania wybranych metod na danych syntetycznych (`syntetyczne_dane`), wyciągnięcie pierwszych wniosków
- udział w procesie kształtowania pipeline'u
- przygotowanie części dokumentacji głównej

**2. Albert Janik**

- implementacja i dokumentacja metod LASSO-DFM (usunięta z powodu niekompatybilności z aplikacją) oraz MRS
- przygotowanie case study dot. doboru progów MAD i histerezy
- wizualne usprawnienia aplikacji
- przygotowanie znacznej części dokumentacji głównej

**3. Szymon Klim**

- implementacja i dokumentacja metody Wavelet LTSC z uwzględnieniem parametru `levels`
- implementacja metryk porównujących z linią bazową
- dokumentacja zastosowanych metryk
- przygotowanie części dokumentacji głównej

**4. Maksymilian Osiński**

- implementacja i dokumentacja metod sin-EWMA, histerezy oraz MAD
- projektowanie pipeline'u, rozszerzenie o iteracje
- rozwijanie aplikacji webowej
- rozbudowa generatora i kalibracja modelu do danych rzeczywistych
- wygenerowanie danych do porównywania metod
- przygotowanie case study dot. doboru parametru `span` dla sin-EWMA na danych półsyntetycznych i syntetycznych
- przeniesienie dokumentacji na stronę internetową za pośrednictwem GitHub Pages

**5. Kacper Samulski**

- implementacja i dokumentacja metody RSC
- stworzenie szkieletu aplikacji webowej
- stworzenie pierwszej wersji generatora trajektorii
- implementacja metody Monte Carlo oraz dokumentacja generatora i metody Monte Carlo
