from pathlib import Path
import streamlit as st
import pandas as pd

from scr.automated_analysis.analyzer import Analyzer
from scr.app.accent_color import render_accent_color

#region ======= streamlit config ========
st.set_page_config(layout="wide")
#endregion

#region ======== dane ========
@st.cache_data
def load_data():
    df = pd.read_csv('data/POLstmfout.csv')
    return df

df = load_data()
#endregion

#region ======= analysis engine =========
# cache_resource - ten sam Analyzer między przeładowaniami strony, więc wyniki
# metod (czasem wolnych, np. odpornych) liczą się raz, a nie przy każdym kliknięciu
# Uwaga: zmiany w plikach poza scr/app (np. analyzer.py, metody) Streamlit widzi
# dopiero po restarcie serwera. id(Analyzer) w kluczu - po przeładowaniu klasy
# powstaje nowy obiekt zamiast starego z nieaktualnym kodem i wynikami.
@st.cache_resource
def get_analyzer(_df, analyzer_class_id):
    return Analyzer(df = _df)

analyzer = get_analyzer(df, id(Analyzer))

st.session_state["df"] = df
st.session_state["analyzer"] = analyzer
#endregion

main_page = st.Page(
    Path(__file__).parent / "views" / "main_page.py",
    title="Automatyczna analiza danych",
    default=True,
)

pipelines_page = st.Page(
    Path(__file__).parent / "views" / "pipelines.py",
    title = "Porównywarka metod",
    default=False
)

pg = st.navigation([main_page, pipelines_page],
                   position="sidebar")
render_accent_color()   # kółko z kolorem wiodącym w prawym górnym rogu (na każdej stronie)
pg.run()