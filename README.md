# Projekt inzynierski najlepszych stosujacych byków

## About
No generalnie robimy projekt co tu dużo mówić

### Zasady (szkic i sugestie tylko nie zamierzam się rządzić)
 - Nie pracujemy na tych samych jupyter notebookach. Merge'owanie tego syfu praktycznie nigdy się nie kończy dobrze,
 - Dpbrze się bawimy

## Project structure
```text
├── README.md
├── data
│   ├── POLstmfout.csv
│   ├── STMFNote.pdf
│   └── STMFmetadata.pdf
├── notebooks
│   └── EDA.ipynb
├── notes
│   └── metody_odpornej_estymacji_w_danych_energetycznych.md
        #wgenerowane żebyśmy mogli sobie podpatrzyć co jest w baseline'owych sposobach
├── requirements.txt
└── scr
    ├── EDA.ipynb   
    ├── app
    │   ├── config.py
    │   └── main.py
    ├── automated_analysis
    │   └── analyzer.py
    ├── estim_methods
    │   ├── baselines.py
    │   └── custom.py
    └── preprocessing
        └── unify_timeaxis.py
```
## Installation

Tworzenie wirtualnego środowiska

`python -m venv .venv`

Aktywacja wirtualnego środowiska

`source .venv/bin/activate`

lub na windows:

`.venv/bin/activate.bat`

Instalacja pakietów

`pip install -r requirements.txt`

Instalacja projektu w trybie edytowalnym (dzięki temu `import scr...` działa z każdego katalogu, także w notebookach)

`pip install -e .`

Uruchomienie aplikacji

`PYTHONPATH=./scr streamlit run scr/app/main.py`

windows:

'$env:PYTHONPATH="./scr"
streamlit run scr/app/main.py'