# Metody Odpornej Estymacji Trendów i Sezonowości w Danych Energetycznych

Analiza szeregów czasowych na rynkach energii elektrycznej (tzw. *spot prices*) wymaga specjalistycznego podejścia ze względu na występowanie ekstremalnych skoków cenowych (ang. *spikes*) oraz złożonej sezonowości (dziennej, tygodniowej i rocznej). 

Poniżej przedstawiono matematyczny opis klasycznych i odpornych metod estymacji oraz filtrowania, opartych na literaturze przedmiotu (m.in. pracach R. Werona). Niech $P_t$ oznacza cenę energii w chwili $t$, gdzie $t = 1, 2, \dots, N$.

---

## 1. Metody Filtrowania Skoków Cenowych (Outlier Filtering)

Zanim przystąpi się do estymacji trendu, konieczne jest zidentyfikowanie i zneutralizowanie wartości odstających, które mogłyby zaburzyć modele statystyczne.

### ORG (Original)
Metoda bazowa (benchmark). Oznacza brak jakiejkolwiek ingerencji w surowe dane. Szereg po "przefiltrowaniu" jest identyczny z szeregiem wejściowym.
$$ P_t^{ORG} = P_t $$

### VPT1 (Variable Price Threshold) Filip
Metoda oparta na zmiennym, lokalnym progu cenowym (ang. *Variable Price Threshold*). Analizuje ona otoczenie każdego punktu danych w przesuwnym oknie o stałej szerokości $W$.

Dla każdej chwili $t$ obliczana jest lokalna średnia arytmetyczna $\mu_t$ oraz lokalne odchylenie standardowe $\sigma_t$ na podstawie okna danych:
$$ \mu_t = \frac{1}{W} \sum_{i = t - W/2}^{t + W/2} P_i $$
$$ \sigma_t = \sqrt{ \frac{1}{W-1} \sum_{i = t - W/2}^{t + W/2} (P_i - \mu_t)^2 } $$

Następnie definiuje się górny i dolny próg akceptowalności przy użyciu stałej $c$ (najczęściej $c = 3$, co odpowiada regule trzech sigm):
$$ T_t^{upper} = \mu_t + c \cdot \sigma_t $$
$$ T_t^{lower} = \mu_t - c \cdot \sigma_t $$

Jeśli cena $P_t$ wykracza poza te progi, uznawana jest za anomalię i zastępowana wartością z progu lub lokalną średnią:
$$ 
P_t^{VPT1} = 
\begin{cases} 
\mu_t, & \text{jeśli } P_t > T_t^{upper} \text{ lub } P_t < T_t^{lower} \\ 
P_t, & \text{w przeciwnym wypadku} 
\end{cases} 
$$

### RFD (Recursive Filter on Differences) Filip
Filtr rekursywny oparty na różnicach (przyrostach) cen. Rynki energii charakteryzują się tym, że skoki są często jednodniowe (cena gwałtownie rośnie, a następnego dnia spada do normalnego poziomu). RFD analizuje logarytmiczne lub absolutne zwroty cenowe:
$$ \Delta P_t = P_t - P_{t-1} $$

Wyznacza się odchylenie standardowe różnic $\sigma_{\Delta}$ dla całego szeregu lub w oknach. Obserwacja $P_t$ jest uznawana za skok, jeśli bezwzględna zmiana ceny przekracza ustalony próg (np. $3\sigma_{\Delta}$):
$$ |\Delta P_t| > 3 \cdot \sigma_{\Delta} $$

Filtr działa rekursywnie. Jeśli w chwili $t$ wykryto anomalię, wartość $P_t$ jest zastępowana (np. wartością z poprzedniego dnia $P_{t-1}$), a do obliczeń dla kroku $t+1$ używa się już przefiltrowanej wartości $P_t^{RFD}$:
$$ 
P_t^{RFD} = 
\begin{cases} 
P_{t-1}^{RFD}, & \text{jeśli } |P_t - P_{t-1}^{RFD}| > 3 \cdot \sigma_{\Delta} \\ 
P_t, & \text{w przeciwnym wypadku} 
\end{cases} 
$$

### LASSO-DFM (Lasso w modelu czynnikowym) Albert
Metoda Chou, Yen, Yen (2020), opisana w przeglądzie Peña i Yohai (2026), sekcja 2.3.2. W odróżnieniu od filtrów powyżej działa jednocześnie na wielu szeregach. U nas to $m = 10$ szeregów tygodniowych log-współczynników zgonów: 5 grup wieku (0–14, 15–64, 65–74, 75–84, 85+) osobno dla mężczyzn i kobiet. Tworzą one macierz $X$ o wymiarach $T \times m$ (kolumny scentrowane).
 
Dane rozkłada się na wspólny trend, rzadką macierz outlierów $J$ i szum:
$$ X = FP' + J + N $$
gdzie $F$ to czynniki (wspólny trend), a $P$ to ładunki (wrażliwość każdego szeregu na trend). Dla jednego czynnika jest to model Lee–Cartera. Parametry wyznacza się z zadania lasso:
$$ \min_{F,P,J} \|X - FP' - J\|_F^2 + \delta\|J\|_1, \qquad F'F/T = I_r $$
 
Algorytm startuje od $J^{(0)} = 0$ i naprzemiennie: (1) szacuje $F$ i $P$ metodą PCA na danych $X - J$, (2) aktualizuje outliery miękkim progowaniem reszt $L = X - FP'$:
$$ J_{it} = \operatorname{sign}(L_{it})\big(|L_{it}| - \delta/2\big)_+ , \qquad \delta = \hat\sigma\sqrt{8\ln T} $$
gdzie $\hat\sigma$ to średnie odchylenie standardowe reszt z PCA. Oczyszczone dane to $X - J$.
 
---

## 2. Estymacja Krótkoterminowej Sezonowości

### RSC (Robust Seasonal Component) Kacper
Odporny komponent sezonowy, stosowany zazwyczaj do wyodrębniania profilu dni tygodnia (ang. *Short-Term Seasonal Component* - STSC). Klasyczne metody używają średniej arytmetycznej dla danego dnia tygodnia, co jest bardzo wrażliwe na nieprzefiltrowane skoki cen (nawet jeden ogromny skok w poniedziałek zawyża średnią dla wszystkich poniedziałków).

Metoda RSC wykorzystuje **medianę** – miarę statystyczną wysoce odporną na wartości skrajne (jej punkt załamania, ang. *breakdown point*, wynosi 50%).

Niech $s_k$ oznacza profil sezonowy dla dnia $k$ (gdzie $k \in \{1, 2, \dots, 7\}$ odpowiada dniom od poniedziałku do niedzieli). Profil ten obliczany jest jako:
$$ s_k = \text{median} \{ P_{k + 7j} \}_{j=0}^{M} $$
gdzie $M$ to liczba tygodni w analizowanym zbiorze danych. Wartości $s_k$ są następnie centrowane tak, aby ich suma w tygodniu wynosiła zero (lub by ich średnia mnożnikowa wynosiła 1, w zależności od przyjętego modelu addytywnego lub multiplikatywnego).

---

## 3. Estymacja Długoterminowego Trendu (LTSC)

Komponent LTSC (ang. *Long-Term Seasonal Component*) ma za zadanie uchwycić wolnozmienne tendencje makroekonomiczne (trend) oraz cykl roczny (zima/lato), ignorując wahania dzienne i tygodniowe.

### Wavelet LTSC (Dekompozycja Falkowa) Szymon
Metoda ta opiera się na Dyskretnej Transformacie Falkowej (ang. *Discrete Wavelet Transform* - DWT). Sygnał cenowy $P_t$ jest dekomponowany na ortogonalne komponenty o różnych częstotliwościach za pomocą wybranej falki matki (np. Daubechies - db4).

Sygnał można zapisać jako sumę aproksymacji na poziomie $J$ (niskie częstotliwości) oraz detali z poziomów od $1$ do $J$ (wysokie częstotliwości):
$$ P_t = A_J(t) + \sum_{j=1}^{J} D_j(t) $$

Aby wyznaczyć gładki, długoterminowy trend $LTSC$, odrzuca się wszystkie detale $D_j(t)$ (które zawierają szum rynkowy, skoki i krótkoterminową sezonowość), pozostawiając jedynie najniższą częstotliwość (aproksymację na poziomie $J$, gdzie np. $J=6$ lub $7$):
$$ LTSC_t^{Wavelet} = A_J(t) $$
Metoda ta jest z natury nieparametryczna i bardzo elastycznie dopasowuje się do nieliniowych zmian trendu.

### sin-EWMA LTSC   Maks
Jest to metoda parametryczno-stochastyczna, która modeluje trend długoterminowy jako sumę dwóch komponentów: deterministycznej sezonowości rocznej oraz stochastycznego trendu makroekonomicznego.

**Krok 1: Sezonowość roczna (sin)**
Zakładamy, że cykl roczny można opisać funkcją trygonometryczną. Dopasowujemy do danych metodą najmniejszych kwadratów (NLS) funkcję sinusoidalną:
$$ S_t = A \sin \left( \frac{2\pi t}{365.25} + \phi \right) + C $$
gdzie $A$ to amplituda, $\phi$ to przesunięcie fazowe, a $C$ to stała bazowa.
* dla naszych danych inaczej zdefiniujemy sezonowość

**Krok 2: Trend stochastyczny (EWMA)**
Odejmujemy dopasowany cykl roczny od cen (lub przefiltrowanych cen), uzyskując reszty:
$$ R_t = P_t - S_t $$
Aby uchwycić powolne zmiany trendu w resztach, stosuje się wykładniczo ważoną średnią kroczącą (ang. *Exponentially Weighted Moving Average*). Wygładzony trend $T_t$ oblicza się rekursywnie:
$$ T_t = \lambda R_t + (1 - \lambda) T_{t-1} $$
gdzie $\lambda \in (0, 1)$ to parametr wygładzania (im mniejszy, tym gładszy trend).

**Krok 3: Złożenie modeli**
Ostateczny komponent długoterminowy to suma rocznej sinusoidy i wygładzonych reszt EWMA:
$$ LTSC_t^{sin-EWMA} = S_t + T_t $$