import pandas as pd

# Tygodnie w STMF to tygodnie ISO - niektóre lata (np. 2004, 2009, 2015, 2020) mają
# ich 53. Liczenie osi jako rok + tydzień/52 dawało tygodniowi 53 to samo miejsce
# co tygodniowi 1 następnego roku, więc oś liczymy z prawdziwych dat.


def iso_week_thursday(df, year_col = 'Year', week_col = 'Week'):
    """Czwartek tygodnia ISO - zawsze leży w roku, do którego należy tydzień."""
    return pd.to_datetime(df[year_col].astype(str) + '-W' + df[week_col].astype(str).str.zfill(2) + '-4',
                          format='%G-W%V-%u')


def convert_year_to_weeks(df, year_col = 'Year', week_col = 'Week',
                   output_column_name = 'RelativeWeek'):
    """Numer kolejnego tygodnia; pierwszy tydzień najwcześniejszego roku ma numer 1."""
    dates = iso_week_thursday(df, year_col, week_col)
    first_week = iso_week_thursday(pd.DataFrame({year_col: [df[year_col].min()], week_col: [1]}),
                                   year_col, week_col)[0]
    df[output_column_name] = ((dates - first_week).dt.days // 7 + 1).astype(int)
    return df

def include_weeks_in_years(df, year_col = 'Year', week_col = 'Week',
                   output_column_name = 'Year/Week'):
    """Czas jako ułamek roku, np. 2020.5 - pozycja czwartku tygodnia w roku kalendarzowym."""
    dates = iso_week_thursday(df, year_col, week_col)
    days_in_year = 365 + dates.dt.is_leap_year.astype(int)
    df[output_column_name] = (dates.dt.year + (dates.dt.dayofyear - 1) / days_in_year).astype(float)
    return df
