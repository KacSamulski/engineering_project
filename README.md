# Odporne metody estymacji trendu i sezonowości dla danych o śmiertelności tygodniowej

Projekt inżynierski poświęcony wyznaczaniu bazowej śmiertelności (trendu długoterminowego i sezonowości rocznej) oraz nadwyżki zgonów w obecności anomalii epidemicznych na tygodniowych danych STMF dla Polski (`data/POLstmfout.csv`). W ramach projektu powstała również aplikacja Streamlit do analizy danych rzeczywistych oraz porównywania metod w symulacji Monte Carlo.

Pełna dokumentacja projektu znajduje się w pliku [`dokumentacja/dokumentacja.md`](dokumentacja/dokumentacja.md).

## Struktura projektu

```text
├── dokumentacja/   # pełna dokumentacja projektu i ilustracje
├── notes/          # formalne opisy teoretyczne metod i filtrów
├── notebooks/      # implementacje pojedynczych metod z przykładami
├── case_study/     # pełne potoki, dobór parametrów i eksperymenty porównawcze
├── data/           # dane STMF dla Polski oraz metadane
├── scr/            # kod metod, generatora, porównywarki i aplikacji Streamlit
├── pyproject.toml
└── requirements.txt
```

## Instalacja i uruchomienie

Wymagany **Python >= 3.12**. Z głównego katalogu repozytorium:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

Uruchomienie aplikacji Streamlit (`http://localhost:8501`):

```bash
PYTHONPATH=./scr streamlit run scr/app/main.py
```

W PowerShellu na Windowsie:

```powershell
$env:PYTHONPATH = "./scr"; streamlit run scr/app/main.py
```
