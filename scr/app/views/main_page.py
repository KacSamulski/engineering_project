import streamlit as st

from scr.automated_analysis.analyzer import Analyzer, SEX_LABELS
from scr.app.pipeline_creator import render_pipeline_creator
from scr.app.config import float_data

df = st.session_state["df"]
analyzer = st.session_state["analyzer"]

st.title('Automatyczna estymacja linii bazowej na danych rzeczywistych')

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
#endregion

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

#region ======== informacje o danych ========
expander = st.expander(label='Informacje o danych')
expander.markdown(
    "Dane pochodzą z serii **Short-Term Mortality Fluctuations (STMF)** publikowanej przez "
    "Human Mortality Database i dotyczą **tygodniowej liczby zgonów w Polsce** "
    "od 2000 roku do 27. tygodnia 2026 roku.\n\n"
    "Każdy wiersz to jeden tydzień (`Year`, `Week`) dla jednej płci (`Sex`: m - mężczyźni, "
    "f - kobiety, b - obie płcie). Kolumny opisują grupy wieku 0-14, 15-64, 65-74, 75-84, 85+ oraz Total:\n"
    "- pierwszy zestaw kolumn to **liczby zgonów**,\n"
    "- drugi zestaw (z sufiksem `.1`) to **współczynniki zgonów** - zgony w przeliczeniu na osobę, "
    "w skali rocznej (np. 0,01 to 1000 zgonów na 100 tys. osób rocznie).\n\n"
    "Kolumna `Forecast` oznacza tygodnie, dla których liczba ludności użyta do współczynników jest prognozą."
)
expander.write(df.describe())
#endregion
