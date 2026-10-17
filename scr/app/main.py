import streamlit as st
import pandas as pd
import numpy as np

from streamlit_dynamic_filters import DynamicFilters
from scr.app.config import string_data, int_data, float_data, remaining_int_data
from scr.estim_methods.baselines import BASELINE_ESTIMATION_METHODS
from scr.estim_methods.custom import CUSTOM_ESTIMATION_METHODS
from scr.paths import STMF_CSV


st.title('Automatyczna analiza danych')
#region ======== dane ========
@st.cache_data
def load_data():
    df = pd.read_csv(STMF_CSV)
    return df

expander = st.expander(label='Informacje o danych')

df = load_data()

expander.write(df.describe())
expander.text('Tu napisać coś ładnego o strukturze danych.')
#endregion

#=====#=====#=====#=====#=====#=====#=====
#TODO: DODAĆ ILOCZYN KARTEZJAŃSKI FILTRÓW ZEBY TEN SYF ZADZIAŁAŁ

filters = {'Grupa wiekowa': float_data,
           'Metody podstawowe' : BASELINE_ESTIMATION_METHODS.keys(),
           'Metody własne': CUSTOM_ESTIMATION_METHODS.keys()}
filters_df = pd.DataFrame(filters)

dynamic_columns = DynamicFilters(df=filters_df, filters=filters_df.columns)

with st.sidebar:
    dynamic_columns.display_filters()



dynamic_columns.display_df()
