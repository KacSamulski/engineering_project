import streamlit as st
from dataclasses import dataclass
from collections.abc import Callable

@dataclass
class EstimPipeline:
    name: str | None = None
    denoising: Callable | None = None
    trend: Callable | None = None
    seasonality: Callable | None = None

    def rename(self, name: str):
        self.name = name

    def __call__(self, series):
        pass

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