import streamlit as st
from dataclasses import dataclass
from collections.abc import Callable

from scr.estim_methods.baselines import BASELINE_ESTIMATION_METHODS
from scr.estim_methods.custom import CUSTOM_ESTIMATION_METHODS
from scr.automated_analysis.analyzer import Analyzer, SEX_LABELS
from scr.app.config import float_data

@dataclass
class EstimPipeline:
    name: str | None = None
    denoising: Callable | None = None
    trend: Callable | None = None
    seasonality: Callable | None = None

    def __post_init__(self):
        self.update_methods()

    def update_methods(self):
        if self.denoising is None:
            self.denoising = lambda x: x
        if self.trend is None:
            self.trend = lambda x: x
        if self.seasonality is None:
            self.seasonality = lambda x: x

    def rename(self, name: str):
        self.name = name

    def get_denoised(self, series):
        return self.denoising(series)

    def get_trend(self, series):
        if 'no denoising' in self.trend.tags:
            trend = self.trend(series)
            return trend
        else:
            trend = self.trend(self.get_denoised(series))
            return trend

    def get_seasonality(self, series):
        if 'requires detrending' in self.seasonality.tags:
            return self.seasonality(series - self.get_trend())
        else:
            return self.seasonality(series)


df = st.session_state["df"]
analyzer = st.session_state["analyzer"]

# Słownik dostępnych metod: nazwa -> callable (lub None)
ALL_METHODS: dict[str, Callable | None] = {
    "Brak": None,
    **BASELINE_ESTIMATION_METHODS,
    **CUSTOM_ESTIMATION_METHODS,
}
METHOD_NAMES = list(ALL_METHODS.keys())

def get_method_name(func: Callable | None) -> str:
    for name, f in ALL_METHODS.items():
        if f is func:
            return name
    return "Brak"

if "pipelines" not in st.session_state:
    st.session_state["pipelines"] = [EstimPipeline(name="baseline")]

pipelines = st.session_state["pipelines"]

def add_pipeline():
    pipelines.append(EstimPipeline(name=f"new pipeline {len(pipelines)}"))

def rename_pipeline():
    idx = st.session_state["selected_pipeline_idx"]
    new_name = st.session_state["pipeline_name_input"].strip()
    if new_name:
        pipelines[idx].rename(new_name)

with st.sidebar:
    st.write("Kreator pipeline'ów")
    st.button("Dodaj pipeline", on_click=add_pipeline)

    st.write("Edytuj pipeline")
    selected_idx = st.selectbox(
        label="Pipeline",
        options=range(len(pipelines)),
        format_func=lambda i: pipelines[i].name,
        key="selected_pipeline_idx",
    )
    current_pipeline = pipelines[selected_idx]

    st.text_input(label="Nazwa", key="pipeline_name_input")
    st.button("Nazwij", on_click=rename_pipeline)

    # Wybór metod (przypisuje callable lub None do aktualnego pipeline'u)
    denoising_name = st.selectbox(
        label="1. Denoising",
        options=METHOD_NAMES,
        index=METHOD_NAMES.index(get_method_name(current_pipeline.denoising)),
        key=f"denoising_{selected_idx}",
    )
    current_pipeline.denoising = ALL_METHODS[denoising_name]

    trend_name = st.selectbox(
        label="2. Trend (LTSC)",
        options=METHOD_NAMES,
        index=METHOD_NAMES.index(get_method_name(current_pipeline.trend)),
        key=f"trend_{selected_idx}",
    )
    current_pipeline.trend = ALL_METHODS[trend_name]

    seasonality_name = st.selectbox(
        label="3. Sezonowość (STSC)",
        options=METHOD_NAMES,
        index=METHOD_NAMES.index(get_method_name(current_pipeline.seasonality)),
        key=f"seasonality_{selected_idx}",
    )
    current_pipeline.seasonality = ALL_METHODS[seasonality_name]

st.title("Porównywarka metod")