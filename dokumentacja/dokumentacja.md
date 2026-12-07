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

## 6. Pipeline

## 7. Case study

## 8. Sposób porównywania metod

## 9. Wyniki

## 10. Wnioski

## 11. Ograniczenia i dalsze kierunki

## 12. Bibliografia

- Janczura, J., Trück, S., Weron, R., Wolff, R. C. (2013). Identifying spikes and seasonal components in electricity spot price data: A guide to robust modeling. *Energy Economics*, 38, 96–110.
