import streamlit as st

from scr.estim_methods.baselines import BASELINE_ESTIMATION_METHODS
from scr.estim_methods.custom import CUSTOM_ESTIMATION_METHODS
from scr.automated_analysis.analyzer import Analyzer, SEX_LABELS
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
filters = {'Grupa wiekowa': float_data,
           'Metody podstawowe' : list(BASELINE_ESTIMATION_METHODS.keys()),
           'Metody własne': list(CUSTOM_ESTIMATION_METHODS.keys())}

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
        st.caption("Potem gdy będziemy generować syntetyczny szereg ze znanym excessem to będzie można porównać, "
                   "teraz to za dużo nie mówi")