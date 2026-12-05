from collections.abc import Callable
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from scr.app.pipeline_creator import pipelines_summary, render_pipeline_creator
from scr.automated_analysis.monte_carlo_tester import MonteCarloTester
from scr.automated_analysis.scenarios import DEFAULT_SCENARIO, SCENARIOS, Scenario
# Dopasuj nazwę pliku, jeśli nazywa się inaczej niż metrics.py
from scr.automated_analysis.metrics import (
    METRIC_GOALS,
    baseline_estim_metrics,
    excess_estim_metrics,
    base_comp_metrics,
)

# ==================== REJESTRY ====================
BASELINE_METRICS: dict[str, Callable] = {f.__name__: f for f in baseline_estim_metrics}
EXCESS_METRICS: dict[str, Callable] = {f.__name__: f for f in excess_estim_metrics}
BASE_COMP_METRICS: dict[str, Callable] = {f.__name__: f for f in base_comp_metrics}

# Prefiksy, które MonteCarloTester dokleja do nazw metryk (najdłuższy pierwszy)
METRIC_PREFIXES = ("baseline_comp_", "baseline_", "excess_")
BEST_CELL_STYLE = "background-color: #c6efce; color: #006100; font-weight: 600"


def highlight_best(col: pd.Series) -> list[str]:
    """Styl kolumny tabeli wyników: zielone kafelki tam, gdzie pipeline jest najlepszy.

    Kolumna to (metryka z prefiksem, statystyka). Kierunek 'lepiej' bierze się
    z METRIC_GOALS; dla statystyki 'std' zawsze lepiej mniej. Remisy - wszystkie zielone.
    """
    metric, stat = col.name
    name = next((metric[len(p):] for p in METRIC_PREFIXES if metric.startswith(p)), metric)
    goal = "min" if stat == "std" else METRIC_GOALS.get(name, "min")

    if goal == "max":
        score = -col
    elif goal == "zero":
        score = col.abs()
    elif isinstance(goal, tuple):
        score = (col - goal[1]).abs()
    else:
        score = col

    if score.isna().all():
        return [""] * len(col)
    best = np.isclose(score, score.min(), rtol=1e-9, atol=0) & score.notna()
    return [BEST_CELL_STYLE if b else "" for b in best]


def pl_number(value: float) -> str:
    """3 cyfry znaczące, przecinek dziesiętny i znak minus (−), jak w reszcie aplikacji."""
    return format(value, ".3g").replace(".", ",").replace("-", "−")


def metrics_style(df: pd.DataFrame):
    """Styler z 3 cyframi znaczącymi dla kolumn liczbowych (float).

    Metryki są w jednostkach współczynnika zgonów (poziom ok. 0,0004-0,17), więc np. MSE
    rzędu 1e-8 przy stałej liczbie miejsc po przecinku wyglądałoby jak 0.
    """
    floats = df.select_dtypes("float").columns
    return df.style.format(pl_number, subset=floats, na_rep="–")


def render_generator_params(key: str, scenario: Scenario) -> tuple[dict, dict]:
    """Pola parametrów generatora; zwraca (excess, szum) - nadpisania parametrów scenariusza.

    Klucze widżetów zawierają klucz scenariusza, więc po zmianie scenariusza
    pola wracają do jego domyślnych wartości.
    """
    ex, noise = scenario.excess, scenario.noise
    if scenario.calibrated:
        pandemic = st.checkbox("Pandemia (2–3 duże fale, jak COVID-19)", value=ex["pandemic"], key=f"{key}_pandemic")
        wc1, wc2, wc3 = st.columns(3)
        p_wave = wc1.number_input("Fale zimowe: szansa w sezonie", min_value=0.0, max_value=1.0,
                                  value=float(ex["p_winter_wave"]), step=0.05, format="%.2f", key=f"{key}_p_wave")
        min_wave = wc2.number_input("Fale zimowe: min. wysokość", min_value=0.0, max_value=3.0,
                                    value=float(ex["min_gamma_wave"]), step=0.01, format="%.2f", key=f"{key}_min_wave")
        max_wave = wc3.number_input("Fale zimowe: maks. wysokość", min_value=0.0, max_value=3.0,
                                    value=float(ex["max_gamma_wave"]), step=0.01, format="%.2f", key=f"{key}_max_wave")
        sc1, sc2, sc3 = st.columns(3)
        p_spike = sc1.number_input("Skoki latem: szansa w roku", min_value=0.0, max_value=1.0,
                                   value=float(ex["p_summer_spike"]), step=0.05, format="%.2f", key=f"{key}_p_spike")
        min_spike = sc2.number_input("Skoki latem: min. wysokość", min_value=0.0, max_value=3.0,
                                     value=float(ex["min_gamma_spike"]), step=0.01, format="%.2f", key=f"{key}_min_spike")
        max_spike = sc3.number_input("Skoki latem: maks. wysokość", min_value=0.0, max_value=3.0,
                                     value=float(ex["max_gamma_spike"]), step=0.01, format="%.2f", key=f"{key}_max_spike")
        excess = {
            "pandemic": pandemic,
            "p_winter_wave": p_wave, "min_gamma_wave": min_wave, "max_gamma_wave": max_wave,
            "p_summer_spike": p_spike, "min_gamma_spike": min_spike, "max_gamma_spike": max_spike,
        }
    else:
        ec1, ec2, ec3 = st.columns(3)
        p_spike = ec1.number_input("p_spike", min_value=0.0, max_value=1.0, value=float(ex["p_spike"]),
                                   step=0.01, format="%.3f", key=f"{key}_p_spike")
        min_spike = ec2.number_input("min_gamma_spike", min_value=0.0, max_value=5.0,
                                     value=float(ex["min_gamma_spike"]), step=0.1, key=f"{key}_min_spike")
        max_spike = ec3.number_input("max_gamma_spike", min_value=0.0, max_value=5.0,
                                     value=float(ex["max_gamma_spike"]), step=0.1, key=f"{key}_max_spike")
        excess = {"p_spike": p_spike, "min_gamma_spike": min_spike, "max_gamma_spike": max_spike}

    nc1, nc2 = st.columns(2)
    sigma = nc1.number_input("Szum: sigma", min_value=0.0, max_value=1.0, value=float(noise["sigma"]),
                             step=0.005, format="%.3f", key=f"{key}_sigma")
    phi = nc2.number_input("Szum AR(1): phi", min_value=0.0, max_value=0.99, value=float(noise["phi"]),
                           step=0.05, format="%.2f", key=f"{key}_phi")
    if scenario.calibrated:
        st.caption("Wysokość fali lub skoku to nadwyżka w szczycie względem linii bazowej (0,20 = +20%). "
                   "Szum jest multiplikatywny: y = (B + excess)·exp(ε).")
    return excess, {"sigma": sigma, "phi": phi}


if "mc_results" not in st.session_state:
    st.session_state["mc_results"] = None
if "mc_trajectories" not in st.session_state:
    st.session_state["mc_trajectories"] = None
if "mc_scenario" not in st.session_state:
    st.session_state["mc_scenario"] = None

# ==================== SIDEBAR: KREATOR PIPELINE'ÓW ====================
# Wspólny z "Automatyczną analizą danych" - scr/app/pipeline_creator.py
with st.sidebar:
    pipelines = render_pipeline_creator()


# ==================== GŁÓWNY WIDOK: PORÓWNYWARKA ====================
st.title("Porównywarka metod (Monte Carlo)")

# 1. Podgląd pipeline'ów
st.subheader("Skonfigurowane pipeline'y")
if pipelines:
    st.dataframe(pipelines_summary(pipelines), width='stretch', hide_index=True)
else:
    st.info("Dodaj metodę w panelu bocznym.")

st.divider()

# 2. Konfiguracja Monte Carlo
st.subheader("Konfiguracja eksperymentu Monte Carlo")

# Scenariusze: scr/automated_analysis/scenarios.py, opis kalibracji: notes/generator_kalibracja.md
scenario_keys = list(SCENARIOS)
scenario_key = st.selectbox(
    "Scenariusz generatora",
    options=scenario_keys,
    index=scenario_keys.index(DEFAULT_SCENARIO),
    format_func=lambda k: SCENARIOS[k].label,
)
scenario = SCENARIOS[scenario_key]
st.caption(scenario.description)

col1, col2, col3 = st.columns(3)
with col1:
    n_simulations = st.number_input("Liczba symulacji", min_value=1, max_value=2000, value=30, step=10)
with col2:
    series_length = st.number_input("Długość szeregu (n)", min_value=104, max_value=5000, value=scenario.n,
                                    step=100, key=f"{scenario_key}_n")
with col3:
    seed = st.number_input("Seed", min_value=0, max_value=999999, value=42, step=1)

with st.expander("Parametry generatora excessu i szumu"):
    excess_params, noise_params = render_generator_params(scenario_key, scenario)

gamma_ranges_ok = all(excess_params[f"min_gamma_{part}"] <= excess_params[f"max_gamma_{part}"]
                      for part in ("wave", "spike") if f"min_gamma_{part}" in excess_params)
if not gamma_ranges_ok:
    st.error("Minimalna wysokość fali lub skoku jest większa od maksymalnej - popraw parametry generatora.")

selected_indices = st.multiselect(
    "Pipeline'y do porównania",
    options=range(len(pipelines)),
    default=list(range(len(pipelines))),
    format_func=lambda i: pipelines[i].name,
)

mc1, mc2 , mc3 = st.columns(3)
selected_base_metrics = mc1.multiselect(
    "Metryki linii bazowej (b_hat vs b_t)",
    options=list(BASELINE_METRICS.keys()),
    default=list(BASELINE_METRICS.keys()),
)
selected_exc_metrics = mc2.multiselect(
    "Metryki excessu (ex_hat vs excess)",
    options=list(EXCESS_METRICS.keys()),
    default=list(EXCESS_METRICS.keys()),
)
selected_base_comp_metrics = mc3.multiselect(
    "Metryki porównawcze (b_hat vs b_t)",
    options=list(BASE_COMP_METRICS.keys()),
    default=list(BASE_COMP_METRICS.keys()),
)

# 3. Uruchomienie testu
can_run = (bool(selected_indices) and (bool(selected_base_metrics) or bool(selected_exc_metrics))
           and gamma_ranges_ok)
if st.button("Uruchom test Monte Carlo", type="primary", disabled=not can_run):
    selected_pipelines = [pipelines[i] for i in selected_indices]
    base_metric_funcs = [BASELINE_METRICS[m] for m in selected_base_metrics]
    exc_metric_funcs = [EXCESS_METRICS[m] for m in selected_exc_metrics]
    base_comp_metric_funcs = [BASE_COMP_METRICS[m] for m in selected_base_comp_metrics]

    with st.spinner(f"Trwa symulacja ({n_simulations} trajektorii)..."):
        try:
            tester = MonteCarloTester(
                bgen_kwargs={"n": int(series_length)},
                seed=int(seed),
                scenario=scenario,
            )
            results_df = tester.perform_test(
                n_simulations=int(n_simulations),
                pipelines=selected_pipelines,
                baseline_estim_metrics=base_metric_funcs,
                excess_estim_metrics=exc_metric_funcs,
                base_comp_metrics=base_comp_metric_funcs,
                egen_gen_kwargs=excess_params,
                eps_kwargs=noise_params,
            )
            st.session_state["mc_results"] = results_df
            # getattr also keeps the app usable if Streamlit still holds an
            # instance from a pre-inspector class definition after hot reload.
            st.session_state["mc_trajectories"] = getattr(tester, "trajectories", None)
            pandemic_note = ", z pandemią" if excess_params.get("pandemic") else ""
            st.session_state["mc_scenario"] = (f"{scenario.label}{pandemic_note} · n = {int(series_length)} · "
                                               f"seed {int(seed)}")
        except ValueError as err:
            st.error(f"Błąd w trakcie symulacji: {err}")

# 4. Prezentacja wyników
results_df: pd.DataFrame | None = st.session_state["mc_results"]
if results_df is not None and not results_df.empty:
    st.divider()
    st.subheader("Wyniki porównania")
    if st.session_state["mc_scenario"]:
        st.caption(f"Scenariusz: {st.session_state['mc_scenario']}")

    metric_cols = [c for c in results_df.columns if c not in ("simulation_id", "pipeline")]
    empty_excess = [c for c in metric_cols if c.startswith("excess_") and results_df[c].isna().all()]
    if empty_excess:
        st.caption("Metryki excessu są puste: w wygenerowanych trajektoriach nie było prawdziwej nadwyżki "
                   "(np. scenariusz 0–14 lat), więc nie ma czego porównywać.")

    summary_df = results_df.groupby("pipeline")[metric_cols].agg(["mean", "median", "std"])
    if len(summary_df) > 1:
        st.dataframe(metrics_style(summary_df).apply(highlight_best, axis=0), width='stretch')
        st.caption(
            "Na zielono: najlepszy pipeline w kolumnie. Błędy i rozrzut - najmniejsza wartość, "
            "skill_score - największa, błędy ze znakiem (bias, cum_excess_*, peak_error) - najbliżej 0, "
            "points_over_baseline - najbliżej 0,5. W kolumnach std zawsze najmniejsza wartość "
            "(najstabilniejszy wynik między symulacjami)."
        )
    else:
        st.dataframe(metrics_style(summary_df), width='stretch')

    selected_plot_metric = st.selectbox("Wykres rozkładu metryki (boxplot)", options=metric_cols)
    fig = px.box(
        results_df,
        x="pipeline",
        y=selected_plot_metric,
        color="pipeline",
        points="all",
        hover_data={"simulation_id": True, "pipeline": False, selected_plot_metric: ":.5g"},
        title=f"Rozkład {selected_plot_metric} ({results_df['simulation_id'].nunique()} symulacji)",
    )
    st.plotly_chart(fig, width='stretch')

    # Inspect one generated series and compare each pipeline on the same input.
    trajectories = st.session_state.get("mc_trajectories")
    if trajectories:
        st.subheader("Inspekcja trajektorii")
        trajectory_ids = [item["simulation_id"] for item in trajectories]
        selected_id = st.selectbox("Trajektoria testowa", options=trajectory_ids)
        trajectory = trajectories[trajectory_ids.index(selected_id)]

        chart = make_subplots(
            rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1,
            subplot_titles=("Linia bazowa", "Excess"),
        )
        x = list(range(len(trajectory["observed"])))
        # prawdziwe linie: czarne w jasnym motywie, białe w ciemnym (żeby się wyróżniały)
        true_color = "white" if st.context.theme.type == "dark" else "black"
        chart.add_trace(go.Scatter(x=x, y=trajectory["observed"], name="Dane obserwowane",
                                   line=dict(color="#777", width=1), opacity=0.55), row=1, col=1)
        chart.add_trace(go.Scatter(x=x, y=trajectory["baseline_true"], name="Prawdziwa linia bazowa",
                                   line=dict(color=true_color, dash="dash")), row=1, col=1)
        chart.add_trace(go.Scatter(x=x, y=trajectory["excess_true"], name="Prawdziwy excess",
                                   line=dict(color=true_color, dash="dash")), row=2, col=1)
        for pipeline_name, estimates in trajectory["pipelines"].items():
            chart.add_trace(go.Scatter(x=x, y=estimates["baseline_estimate"], name=f"{pipeline_name} — baza"), row=1, col=1)
            chart.add_trace(go.Scatter(x=x, y=estimates["excess_estimate"], name=f"{pipeline_name} — excess"), row=2, col=1)
        chart.update_layout(
            title=f"Trajektoria {selected_id}: wyniki pipeline’ów",
            height=750, hovermode="x unified",
            legend=dict(orientation="h", yanchor="top", y=-0.16, xanchor="center", x=0.5),
            margin=dict(b=130),
        )
        chart.update_xaxes(title_text="Krok symulacji", row=2, col=1)
        chart.update_yaxes(title_text="Wartość", row=1, col=1)
        chart.update_yaxes(title_text="Excess", row=2, col=1)
        st.plotly_chart(chart, width="stretch")

        trajectory_metrics = results_df[results_df["simulation_id"] == selected_id].drop(columns="simulation_id")
        st.caption("Metryki każdego pipeline’u dla wybranej trajektorii")
        st.dataframe(metrics_style(trajectory_metrics), width="stretch", hide_index=True)

    with st.expander("Surowe wyniki (wszystkie symulacje)"):
        st.dataframe(metrics_style(results_df), width='stretch', hide_index=True)
