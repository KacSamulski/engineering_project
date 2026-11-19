import streamlit as st
from scr.estim_methods.baselines import BASELINE_ESTIMATION_METHODS
from scr.estim_methods.custom import CUSTOM_ESTIMATION_METHODS
from scr.automated_analysis.analyzer import Analyzer, SEX_LABELS
from scr.app.config import float_data

df = st.session_state["df"]
analyzer = st.session_state['analyzer']
analyzer.add_pipeline(name='1',
                      denoising=None,
                      trend=None,
                      seasonality=None)

with st.sidebar:
    st.write("Kreator pipeline'ów")
    st.button('Dodaj pipeline', on_click=analyzer.add_pipeline())

    st.write('Edytuj pipeline')
    current_pipeline = st.selectbox(label='Pipeline',
                                    options=analyzer.pipelines,
                                    #format_func = lambda x: x.name
                                    )
                 


