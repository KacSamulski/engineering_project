import streamlit as st

from scr.automated_analysis.analyzer import Analyzer, SEX_LABELS
from scr.app.pipeline_creator import render_pipeline_creator
from scr.app.config import float_data

df = st.session_state["df"]
analyzer = st.session_state["analyzer"]

col1, col2 = st.columns([1,3])

with col1:
    st.title('Automatyczna analiza danych')

    expander = st.expander(label='Informacje o danych')
    expander.write(df.describe())
    expander.text('Tu napisać coś ładnego o strukturze danych.')

#region ======== wybór metody i grup wiekowych ========
filters = {'Grupa wiekowa': float_data}

with st.sidebar:
    st.write("Opcje analizy")

    sex = st.selectbox(label="Płeć",
                       options=list(SEX_LABELS),
                       format_func=SEX_LABELS.get)

    age_group = st.selectbox(label="Grupa wiekowa",
                             options = filters['Grupa wiekowa'],
                             index = filters['Grupa wiekowa'].index("Total.1"),
                             format_func=Analyzer.age_label)
    # Analyzer przyjmuje listę grup - przekazujemy jedną
    age_groups = [age_group]

    st.divider()
    # Ten sam kreator co w "Porównywarce metod" (wspólna lista metod)
    all_methods = render_pipeline_creator()

with col1:
    st.subheader('Wybrane parametry')

    st.write(f"Wybrana płeć: {SEX_LABELS[sex]}")
    st.write(f"Wybrana grupa wiekowa: {Analyzer.age_label(age_group)}")
    st.write(f"Wybrane metody: {[p.name for p in all_methods]}")
#endregion

with col2:
    st.subheader('Wykresy')

    fig = analyzer.generate_plot(age_groups=age_groups, all_methods=all_methods, sex=sex)

    st.plotly_chart(fig, width='stretch')
    masks = [analyzer.outliers(m, age_group, sex) for m in all_methods]
    if any(m is not None and m.any() for m in masks):
        st.caption("Kropki nad słupkami - tygodnie uznane przez filtr za outliery, w kolorze linii metody. "
                   "Kliknięcie metody w legendzie ukrywa też jej kropki.")

    st.subheader('Excess')

    if not analyzer.excess_methods(all_methods):
        st.write("Dodaj metodę w panelu bocznym, żeby zobaczyć Excess.")
    else:
        # Panele - każda metoda osobno, wspólna skala Y w obrębie grupy wiekowej
        fig_excess = analyzer.generate_excess_plot(age_groups=age_groups, all_methods=all_methods, sex=sex)
        # theme=None - zostawiamy własny styl wykresu (biały, z ramką) zamiast motywu Streamlita
        st.plotly_chart(fig_excess, width='stretch', theme=None)
        st.caption("Excess = współczynnik zgonów − linia bazowa, na 100 tys. osób (roczny współczynnik zgonów). "
                   "Panele jednej grupy wieku mają wspólną skalę osi pionowej.")