import pandas as pd

def convert_year_to_weeks(df, year_col = 'Year', week_col = 'Week', 
                   output_column_name = 'RelativeWeek'):
    min_year = df[year_col].min()
    df[output_column_name] = df[week_col] + (df[year_col] - min_year) * 52
    df[output_column_name] = df[output_column_name].astype(int)
    return df

def include_weeks_in_years(df, year_col = 'Year', week_col = 'Week', 
                   output_column_name = 'Year/Week'):
    df[output_column_name] = df[year_col] + df[week_col] / 52
    df[output_column_name] = df[output_column_name].astype(float)
    return df