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
├── notes
│   └── metody_odpornej_estymacji_w_danych_energetycznych.md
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

OLD:

engineering_project/
├── data
│   └── POLstmfout.csv
├── notes    #folder na notatki dla nas dla ułatwienia komunikacji
│   └── metody_odpornej_estymacji_w_danych_energetycznych.md
        #wgenerowane żebyśmy mogli sobie podpatrzyć co jest w baseline'owych sposobach
├── README.md
├── requirements.txt
└── scr
    ├── automated_analysis  #będzie klasa odpowiedzialna za automatyczne analizy
    │   └── analyzer.py
    ├── EDA.ipynb #notatnik do analizy danych. Proponuję żeby każdy miał swój na branchu
    ├── estim_methods
    │   └── baselines.py        #podstawowe metody podpatrzone z prezki
    └── preprocessing
        └── unify_timeaxis.py       #metoda do robienia jakiejś sensownej osi czasowej
```
## Installation

Tworzenie wirtualnego środowiska

`python -m venv .venv`

Aktywacja wirtualnego środowiska

`source/.venv/bin/activate`

lub na windows:

`.venv/bin/activate.bat`

Instalacja pakietów

`pip install -r requirements.txt`
