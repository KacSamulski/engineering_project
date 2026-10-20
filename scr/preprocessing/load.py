import warnings

import pandas as pd

from scr.paths import STMF_CSV

AGE_GROUPS = ['0-14', '15-64', '65-74', '75-84', '85+', 'Total']
SEXES = ['m', 'f', 'b']
KINDS = ['deaths', 'rate']

# W pliku STMF nagłówki grup wiekowych występują dwa razy: najpierw liczby zgonów,
# potem współczynniki zgonów (pandas dokleja drugiej grupie '.1').
# Nadajemy kolumnom jednoznaczne nazwy.
_RAW_COLUMNS = (['CountryCode', 'Year', 'Week', 'Sex']
                + AGE_GROUPS
                + [f'{age}.1' for age in AGE_GROUPS]
                + ['Split', 'SplitSex', 'Forecast'])
COLUMNS = (['country', 'year', 'week', 'sex']
           + [f'deaths_{age}' for age in AGE_GROUPS]
           + [f'rate_{age}' for age in AGE_GROUPS]
           + ['split', 'split_sex', 'forecast'])


def iso_week_to_date(year, week):
    """Poniedziałek danego tygodnia ISO. Obsługuje lata z 53 tygodniami."""
    return pd.to_datetime(year.astype(str) + '-W' + week.astype(str).str.zfill(2) + '-1',
                          format='%G-W%V-%u')


def load_stmf(path=STMF_CSV):
    """Wczytuje plik STMF i zwraca oczyszczoną tabelę.

    Kolumny: country, year, week, sex, date (poniedziałek tygodnia ISO),
    deaths_<grupa>, rate_<grupa>, split, split_sex, forecast (bool).
    forecast=True oznacza współczynniki liczone na prognozowanej populacji.
    """
    df = pd.read_csv(path)
    if list(df.columns) != _RAW_COLUMNS:
        raise ValueError(f'Nieoczekiwane kolumny w {path}: {list(df.columns)}')
    df.columns = COLUMNS

    df['date'] = iso_week_to_date(df['year'], df['week'])
    df[['split', 'split_sex', 'forecast']] = df[['split', 'split_sex', 'forecast']].astype(bool)
    df = df.sort_values(['country', 'sex', 'date']).reset_index(drop=True)

    _validate(df)
    return df


def _validate(df):
    duplicates = df.duplicated(['country', 'sex', 'date'])
    if duplicates.any():
        raise ValueError(f'Zduplikowane tygodnie:\n{df.loc[duplicates, ["country", "sex", "year", "week"]]}')

    for (country, sex), group in df.groupby(['country', 'sex']):
        gaps = group['date'].diff().dt.days.dropna() != 7
        if gaps.any():
            warnings.warn(f'{country}/{sex}: brakujące tygodnie przed {group.loc[gaps[gaps].index, "date"].dt.date.tolist()}')


def get_series(df, sex='b', age='Total', kind='rate', include_forecast=True):
    """Jeden szereg czasowy z indeksem dat, gotowy do metod estymacji (.to_numpy()).
    
        sex: 
            f - kobiety
            m - mężczyźni
            b - wszyscy
            
        age:
            '0-14'
            '15-64'
            '65-74'
            '75-84'
            '85+'
            'Total'    
    """
    if sex not in SEXES:
        raise ValueError(f'sex musi być jednym z {SEXES}')
    if age not in AGE_GROUPS:
        raise ValueError(f'age musi być jednym z {AGE_GROUPS}')
    if kind not in KINDS:
        raise ValueError(f'kind musi być jednym z {KINDS}')
    if df['country'].nunique() > 1:
        raise ValueError('Dane zawierają więcej niż jeden kraj, przefiltruj je najpierw po country')

    rows = df[df['sex'] == sex]
    if not include_forecast:
        rows = rows[~rows['forecast']]

    return rows.set_index('date')[f'{kind}_{age}']
