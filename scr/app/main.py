import streamlit as st
import pandas as pd
import numpy as np

from streamlit_dynamic_filters import DynamicFilters
from estim_methods.baselines import BASELINE_ESTIMATION_METHODS
from estim_methods.custom import CUSTOM_ESTIMATION_METHODS
from automated_analysis.analyzer import Analyzer, SEX_LABELS
from scr.app.config import string_data, int_data, float_data, remaining_int_data
from scr.paths import STMF_CSV

#region ======= streamlit config ========
st.set_page_config(layout="wide")

col1, col2 = st.columns([1,3])
#endregion

with col1:

    st.title('Automatyczna analiza danych')
    #region ======== dane ========
    @st.cache_data
    def load_data():
        df = pd.read_csv('data/POLstmfout.csv')
        return df

    expander = st.expander(label='Informacje o danych')

    df = load_data()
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


    expander.write(df.describe())
    expander.text('Tu napisać coś ładnego o strukturze danych.')
#endregion

#region ======== wybór metody i grup wiekowych ========
filters = {'Grupa wiekowa': float_data,
           'Metody podstawowe' : list(BASELINE_ESTIMATION_METHODS.keys()),
           'Metody własne': list(CUSTOM_ESTIMATION_METHODS.keys())}

with st.sidebar:
    st.write("Opcje analizy")

    sex = st.selectbox(label="Płeć",
                       options=list(SEX_LABELS),
                       format_func=SEX_LABELS.get)

    age_groups = st.multiselect(label="Grupa wiekowa",
                                   options = filters['Grupa wiekowa'],
                                   default="Total.1",
                                   format_func=Analyzer.age_label)

    baseline_methods = st.multiselect(label="Metody podstawowe",
                                         options = filters['Metody podstawowe'],
                                         default=filters['Metody podstawowe'])

    custom_methods = st.multiselect(label ="Metody własne",
                                       options = filters['Metody własne'],
                                       default=filters['Metody własne'])

with col1:

    st.subheader('Wybrane parametry')

    all_methods = baseline_methods + custom_methods

    if not all_methods and not age_groups:
        st.write("Nie wybrano żadnych parametrów")
    else:
        st.write(f"Wybrana płeć: {SEX_LABELS[sex]}")
        st.write(f"Wybrane grupy wiekowe: {[Analyzer.age_label(g) for g in age_groups]}")
        st.write(f"Wybrane metody podstawowe:  {baseline_methods}")
        st.write(f"Wybrane metody własne:   {custom_methods}")
#endregion

with col2:
    st.subheader('Wykresy')

    fig = analyzer.generate_plot(age_groups=age_groups, all_methods=all_methods, sex=sex)

    st.plotly_chart(fig, width='stretch')

    st.subheader('Excess')

    if not age_groups:
        st.write("Wybierz co najmniej jedną grupę wiekową, żeby zobaczyć Excess.")
    elif not analyzer.excess_methods(all_methods):
        st.write("Wybierz co najmniej jedną metodę estymacji (ORG nie ma Excess), żeby zobaczyć Excess.")
    else:
        # Panele - każda metoda osobno, wspólna skala Y w obrębie grupy wiekowej
        fig_excess = analyzer.generate_excess_plot(age_groups=age_groups, all_methods=all_methods, sex=sex)
        # theme=None - zostawiamy własny styl wykresu (biały, z ramką) zamiast motywu Streamlita
        st.plotly_chart(fig_excess, width='stretch', theme=None)
        st.caption("Potem gdy będziemy generować syntetyczny szereg ze znanym excessem to będzie można porównać, "
                   "teraz to za dużo nie mówi")