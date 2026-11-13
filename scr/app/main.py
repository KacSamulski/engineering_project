import streamlit as st
import pandas as pd
import numpy as np

from streamlit_dynamic_filters import DynamicFilters
from estim_methods.baselines import BASELINE_ESTIMATION_METHODS
from estim_methods.custom import CUSTOM_ESTIMATION_METHODS
from automated_analysis.analyzer import Analyzer, SEX_LABELS
from scr.app.config import string_data, int_data, float_data, remaining_int_data
from scr.paths import STMF_CSV
from scr.synthetic.lee_carter import calibrate_from_stmf, synthetic_dataset, YEARS as SYNTH_YEARS

#region ======= streamlit config ========
st.set_page_config(layout="wide")

col1, col2 = st.columns([1,3])
#endregion

#region ======== dane ========
DATA_SOURCES = {'real': 'Rzeczywiste (STMF)', 'synthetic': 'Syntetyczne (Lee-Carter)'}

@st.cache_data
def load_data():
    df = pd.read_csv('data/POLstmfout.csv')
    return df

# Kalibracja modelu Lee-Cartera na danych rzeczywistych (~1 s) - raz na serwer
@st.cache_resource
def get_lee_carter_model():
    return calibrate_from_stmf(load_data())

# Jedna trajektoria z modelu - każde ziarno daje inną, ta sama wartość ziarna zawsze tę samą
@st.cache_data
def load_synthetic_data(seed):
    model, time, E = get_lee_carter_model()
    return synthetic_dataset(model, time, E, seed=seed)

with st.sidebar:
    st.write("Dane")

    data_source = st.radio(label="Źródło danych",
                           options=list(DATA_SOURCES),
                           format_func=DATA_SOURCES.get)

    if data_source == 'synthetic':
        seed = st.number_input(label="Ziarno trajektorii", min_value=0, value=1, step=1,
                               help="Każde ziarno to inna losowa trajektoria z tego samego modelu.")
        df = load_synthetic_data(int(seed))
        data_key = f'synthetic-{int(seed)}'
    else:
        df = load_data()
        data_key = 'real'

#region ======= analysis engine =========
# cache_resource - ten sam Analyzer między przeładowaniami strony, więc wyniki
# metod (czasem wolnych, np. odpornych) liczą się raz, a nie przy każdym kliknięciu.
# data_key w kluczu - osobny Analyzer dla danych rzeczywistych i każdej trajektorii
# (argument _df nie jest brany pod uwagę przy wyszukiwaniu w pamięci).
# Uwaga: zmiany w plikach poza scr/app (np. analyzer.py, metody) Streamlit widzi
# dopiero po restarcie serwera. id(Analyzer) w kluczu - po przeładowaniu klasy
# powstaje nowy obiekt zamiast starego z nieaktualnym kodem i wynikami.
@st.cache_resource
def get_analyzer(_df, data_key, analyzer_class_id):
    return Analyzer(df = _df)

analyzer = get_analyzer(df, data_key, id(Analyzer))
#endregion

with col1:

    st.title('Automatyczna analiza danych')

    expander = st.expander(label='Informacje o danych')
    expander.write(df.describe())
    if data_source == 'synthetic':
        expander.markdown(
            f'Jedna trajektoria z tygodniowego modelu Lee-Cartera z ukrytym czynnikiem szoków '
            f'(`notebooks/symulacja_wLC copy.ipynb`), skalibrowanego na danych rzeczywistych '
            f'{SYNTH_YEARS[0]}–{SYNTH_YEARS[1]} dla obu płci. Prawdziwa linia bazowa jest znana. '
            f'Grupa Total to suma grup 15+ (bez 0-14).')
    else:
        expander.text('Tu napisać coś ładnego o strukturze danych.')
#endregion

#region ======== wybór metody i grup wiekowych ========
# Dostępne tylko te płcie i grupy, które są w danych (syntetyczne: obie płcie, grupy 15+)
age_options = [c for c in float_data if c in df.columns]
sex_options = [s for s in SEX_LABELS if s in set(df['Sex'])]

filters = {'Grupa wiekowa': age_options,
           'Metody podstawowe' : list(BASELINE_ESTIMATION_METHODS.keys()),
           'Metody własne': list(CUSTOM_ESTIMATION_METHODS.keys())}

with st.sidebar:
    st.write("Opcje analizy")

    sex = st.selectbox(label="Płeć",
                       options=sex_options,
                       format_func=SEX_LABELS.get)

    age_group = st.selectbox(label="Grupa wiekowa",
                             options = filters['Grupa wiekowa'],
                             index = filters['Grupa wiekowa'].index("Total.1"),
                             format_func=Analyzer.age_label)
    # Analyzer przyjmuje listę grup - przekazujemy jedną
    age_groups = [age_group]

    baseline_methods = st.multiselect(label="Metody podstawowe",
                                         options = filters['Metody podstawowe'],
                                         default=filters['Metody podstawowe'])

    custom_methods = st.multiselect(label ="Metody własne",
                                       options = filters['Metody własne'],
                                       default=filters['Metody własne'])

with col1:

    st.subheader('Wybrane parametry')

    all_methods = baseline_methods + custom_methods

    st.write(f"Wybrana płeć: {SEX_LABELS[sex]}")
    st.write(f"Wybrana grupa wiekowa: {Analyzer.age_label(age_group)}")
    st.write(f"Wybrane metody podstawowe:  {baseline_methods}")
    st.write(f"Wybrane metody własne:   {custom_methods}")
#endregion

with col2:
    st.subheader('Wykresy')

    fig = analyzer.generate_plot(age_groups=age_groups, all_methods=all_methods, sex=sex)

    st.plotly_chart(fig, width='stretch')

    st.subheader('Excess')

    if not analyzer.excess_methods(all_methods):
        st.write("Wybierz co najmniej jedną metodę estymacji (ORG nie ma Excess), żeby zobaczyć Excess.")
    else:
        # Panele - każda metoda osobno, wspólna skala Y w obrębie grupy wiekowej
        fig_excess = analyzer.generate_excess_plot(age_groups=age_groups, all_methods=all_methods, sex=sex)
        # theme=None - zostawiamy własny styl wykresu (biały, z ramką) zamiast motywu Streamlita
        st.plotly_chart(fig_excess, width='stretch', theme=None)
        if data_source == 'synthetic':
            st.caption("Żółta linia – prawdziwy Excess, liczony ze znanej linii bazowej modelu. "
                       "Błąd linii bazowej – średnie |LTSC / prawdziwa linia bazowa − 1|: "
                       "im mniejszy, tym lepiej metoda odtwarza linię bazową.")
        else:
            st.caption("Potem gdy będziemy generować syntetyczny szereg ze znanym excessem to będzie można porównać, "
                       "teraz to za dużo nie mówi")