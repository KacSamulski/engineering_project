"""Kreator pipeline'ów w pasku bocznym - wspólny dla obu stron aplikacji.

Pipeline: dekompozytor -> filtr outlierów -> pętla -> ostateczna dekompozycja
(scr/estim_methods/iterative.py). Lista pipeline'ów siedzi w session_state,
więc metody dodane na jednej stronie są widoczne na drugiej.
"""
import pandas as pd
import streamlit as st

from scr.estim_methods.iterative import (
    DECOMPOSITIONS,
    DECOMPOSITION_LABELS,
    IterativePipeline,
)
from scr.estim_methods.outlier_filters import OUTLIER_FILTERS

NO_FILTER = "Brak"   # sam dekompozytor, bez pętli - punkt odniesienia
DECOMP_NAMES = list(DECOMPOSITIONS.keys())
FILTER_NAMES = [NO_FILTER, *OUTLIER_FILTERS.keys()]
STATE_KEY = "iter_pipelines"


def get_pipelines() -> list[IterativePipeline]:
    if STATE_KEY not in st.session_state:
        st.session_state[STATE_KEY] = [
            IterativePipeline(DECOMPOSITIONS["OLS"], None, name="OLS (bez filtra)")
        ]
    return st.session_state[STATE_KEY]


def decomp_name(p: IterativePipeline) -> str:
    return next(n for n, f in DECOMPOSITIONS.items() if f is p.decomposition)


def filter_name(p: IterativePipeline) -> str:
    return next((n for n, f in OUTLIER_FILTERS.items() if f is p.outlier_filter), NO_FILTER)


def pipelines_summary(pipelines: list[IterativePipeline]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Nazwa": p.name,
                "1. Dekompozytor": DECOMPOSITION_LABELS[decomp_name(p)],
                "2. Filtr outlierów": filter_name(p),
                "3. Liczba iteracji": str(p.n_iter) if p.outlier_filter is not None else "-",
            }
            for p in pipelines
        ]
    )


def default_name(decomp: str, filt: str, n_iter: int) -> str:
    """Nazwa, gdy pole nazwy zostało puste, np. 'OLS | MAD ×3'."""
    return f"{decomp} | {filt}" + (f" ×{n_iter}" if filt != NO_FILTER else "")


def _add_pipeline():
    pipelines = get_pipelines()
    decomp = st.session_state["new_decomp"]
    filt = st.session_state["new_filter"]
    n_iter = int(st.session_state["new_n_iter"])
    name = st.session_state["new_name"].strip() or default_name(decomp, filt, n_iter)

    # Wyniki (Monte Carlo, legendy wykresów) są grupowane po nazwie
    if any(p.name == name for p in pipelines):
        st.session_state["add_error"] = f"Metoda o nazwie „{name}” już istnieje - podaj inną nazwę."
        return

    pipelines.append(
        IterativePipeline(DECOMPOSITIONS[decomp], OUTLIER_FILTERS.get(filt), n_iter=n_iter, name=name)
    )
    st.session_state["new_name"] = ""
    st.session_state.pop("add_error", None)


def _delete_pipeline(idx: int):
    get_pipelines().pop(idx)


def render_pipeline_creator() -> list[IterativePipeline]:
    """Rysuje kreator (wywoływać wewnątrz `with st.sidebar:`) i zwraca listę pipeline'ów."""
    pipelines = get_pipelines()

    st.subheader("Nowa metoda")
    st.selectbox(
        label="Dekompozytor (trend + sezonowość)",
        options=DECOMP_NAMES,
        format_func=DECOMPOSITION_LABELS.get,
        key="new_decomp",
    )
    st.selectbox(
        label="Filtr outlierów",
        options=FILTER_NAMES,
        key="new_filter",
        help="„Brak” = sam dekompozytor, bez pętli.",
    )
    st.number_input(
        label="Liczba iteracji",
        min_value=1,
        max_value=10,
        value=3,
        step=1,
        key="new_n_iter",
        disabled=st.session_state["new_filter"] == NO_FILTER,
        help="Maksymalna liczba przebiegów pętli (kroki 1-3); kończy się wcześniej, "
             "gdy zbiór outlierów się nie zmienia.",
    )
    st.text_input(
        label="Nazwa",
        key="new_name",
        placeholder=default_name(
            st.session_state["new_decomp"], st.session_state["new_filter"], int(st.session_state["new_n_iter"])
        ),
        help="Puste pole = nazwa z ustawień (podpowiedź w polu).",
    )
    st.button("Dodaj metodę", on_click=_add_pipeline, type="primary", width='stretch')
    if "add_error" in st.session_state:
        st.error(st.session_state["add_error"])

    st.divider()
    st.subheader("Dodane metody")
    if not pipelines:
        st.caption("Brak - dodaj metodę powyżej.")
    for i, p in enumerate(pipelines):
        c_name, c_del = st.columns([5, 1], vertical_alignment="center")
        c_name.write(p.name)
        c_del.button("✕", key=f"del_{id(p)}", on_click=_delete_pipeline, args=(i,), help=f"Usuń „{p.name}”")

    return pipelines
