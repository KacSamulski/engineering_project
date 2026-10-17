import streamlit as st
import pandas as pd
import numpy as np

from streamlit_dynamic_filters import DynamicFilters
from config import string_data, int_data, float_data, remaining_int_data
from estim_methods.baselines import BASELINE_ESTIMATION_METHODS
from estim_methods.custom import CUSTOM_ESTIMATION_METHODS

#region ======= streamlit config ========

st.set_page_config(layout="wide")

col1, col2 = st.columns([1,3])


with col1:

    st.title('Automatyczna analiza danych')
    #region ======== dane ========
    @st.cache_data
    def load_data():
        df = pd.read_csv('data/POLstmfout.csv')
        return df

    expander = st.expander(label='Informacje o danych')

    df = load_data()

    expander.write(df.describe())
    expander.text('Tu napisać coś ładnego o strukturze danych.')
#endregion

#region ======== wybór metody i grup wiekowych ========
filters = {'Grupa wiekowa': float_data,
           'Metody podstawowe' : list(BASELINE_ESTIMATION_METHODS.keys()),
           'Metody własne': list(CUSTOM_ESTIMATION_METHODS.keys())}

with st.sidebar:
    st.write("Opcje analizy")
    
    age_groups = st.multiselect(label="Grupa wiekowa",
                                   options = filters['Grupa wiekowa'],
                                   default=filters['Grupa wiekowa'])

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
        st.write(f"Wybrane grupy wiekowe: {age_groups}")
        st.write(f"Wybrane metody podstawowe:  {baseline_methods}")
        st.write(f"Wybrane metody własne:   {custom_methods}")
#endregion
