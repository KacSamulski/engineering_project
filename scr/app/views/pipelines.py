from collections.abc import Callable
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from scr.app.pipeline_creator import pipelines_summary, render_pipeline_creator
from scr.automated_analysis.monte_carlo_tester import MonteCarloTester
from scr.automated_analysis.baseline_gen import trend_functions, WEEKLY_YEAR_PERIOD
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


if "mc_results" not in st.session_state:
    st.session_state["mc_results"] = None
if "mc_trajectories" not in st.session_state:
    st.session_state["mc_trajectories"] = None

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

col1, col2, col3 = st.columns(3)
with col1:
    n_simulations = st.number_input("Liczba symulacji", min_value=1, max_value=2000, value=30, step=10)
with col2:
    series_length = st.number_input("Długość szeregu (n)", min_value=104, max_value=5000, value=2000, step=100)
with col3:
    seed = st.number_input("Seed", min_value=0, max_value=999999, value=42, step=1)

with st.expander("Parametry generatora linii bazowej"):
    b1, b2 = st.columns(2)
    baseline_min = b1.number_input("Minimalna wartość trendu", value=0.05, step=0.01, format="%.3f")
    baseline_max = b2.number_input("Maksymalna wartość trendu", value=0.25, step=0.01, format="%.3f")
    use_seasonality = st.checkbox("Dodaj sezonowość", value=True)
    s1, s2, s3 = st.columns(3)
    season_period = s1.number_input("Okres sezonowości", min_value=0.01, value=float(WEEKLY_YEAR_PERIOD), step=1.0)
    n_harmonics = s2.number_input("Liczba harmonicznych", min_value=0, max_value=100, value=3, step=1)
    seasonality_amp = s3.number_input("Amplituda sezonowości", min_value=0.0, value=0.03, step=0.005, format="%.3f")
    selected_trends = st.multiselect("Dopuszczalne funkcje trendu", options=list(trend_functions), format_func=lambda f: f.__name__, default=list(trend_functions))
    configured_trends = {}
    for fn in selected_trends:
        configured_ranges = []
        for i, (low, high) in enumerate(trend_functions[fn], start=1):
            lo, hi = st.columns(2)
            configured_ranges.append((lo.number_input(f"{fn.__name__}: współczynnik {i} min", value=float(low), key=f"trend_{fn.__name__}_{i}_min"), hi.number_input(f"{fn.__name__}: współczynnik {i} max", value=float(high), key=f"trend_{fn.__name__}_{i}_max")))
        configured_trends[fn] = configured_ranges

with st.expander("Parametry generatora excessu i szumu"):
    ec1, ec2, ec3 = st.columns(3)
    p_spike = ec1.number_input("p_spike", min_value=0.0, max_value=1.0, value=0.05, step=0.01, format="%.3f")
    min_gamma = ec2.number_input("min_gamma_spike", min_value=0.0, max_value=5.0, value=0.3, step=0.1)
    max_gamma = ec3.number_input("max_gamma_spike", min_value=0.0, max_value=5.0, value=1.0, step=0.1)

    ec4, ec5, ec6 = st.columns(3)
    p_wave = ec4.number_input("p_wave", min_value=0.0, max_value=1.0, value=0.003, step=0.001, format="%.3f")
    min_gamma_wave = ec5.number_input("min_gamma_wave", min_value=0.0, max_value=5.0, value=0.3, step=0.1)
    max_gamma_wave = ec6.number_input("max_gamma_wave", min_value=0.0, max_value=5.0, value=1.2, step=0.1)
    ec7, ec8, ec9 = st.columns(3)
    min_k = ec7.number_input("min_k", min_value=1.001, value=1.1, step=0.1)
    max_k = ec8.number_input("max_k", min_value=1.001, value=10.0, step=0.5)
    min_theta = ec9.number_input("min_theta", min_value=0.001, value=1.0, step=1.0)
    ec10, ec11 = st.columns(2)
    max_theta = ec10.number_input("max_theta", min_value=0.001, value=100.0, step=1.0)
    max_ratio = ec11.number_input("max_ratio (0 = bez limitu)", min_value=0.0, value=0.0, step=0.1)

    nc1, nc2 = st.columns(2)
    sigma = nc1.number_input("Szum: sigma", min_value=0.0, max_value=1.0, value=0.02, step=0.005, format="%.3f")
    phi = nc2.number_input("Szum AR(1): phi", min_value=-0.99, max_value=0.99, value=0.01, step=0.05, format="%.2f")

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
can_run = bool(selected_indices) and (bool(selected_base_metrics) or bool(selected_exc_metrics))
if st.button("Uruchom test Monte Carlo", type="primary", disabled=not can_run):
    selected_pipelines = [pipelines[i] for i in selected_indices]
    base_metric_funcs = [BASELINE_METRICS[m] for m in selected_base_metrics]
    exc_metric_funcs = [EXCESS_METRICS[m] for m in selected_exc_metrics]
    base_comp_metric_funcs = [BASE_COMP_METRICS[m] for m in selected_base_comp_metrics]

    with st.spinner(f"Trwa symulacja ({n_simulations} trajektorii)..."):
        try:
            if not configured_trends:
                raise ValueError("Wybierz co najmniej jedną funkcję trendu.")
            if baseline_min > baseline_max:
                raise ValueError("Minimalna wartość trendu nie może przekraczać maksymalnej.")
            if min_gamma > max_gamma or min_gamma_wave > max_gamma_wave:
                raise ValueError("Dolny zakres gamma nie może przekraczać górnego.")
            if min_k > max_k or min_theta > max_theta:
                raise ValueError("Dolny zakres k/theta nie może przekraczać górnego.")
            if any(low > high for ranges in configured_trends.values() for low, high in ranges):
                raise ValueError("Dolny zakres współczynnika trendu nie może przekraczać górnego.")
            tester = MonteCarloTester(
                bgen_kwargs={"n": int(series_length), "trend_functions": configured_trends},
                seed=int(seed),
            )
            results_df = tester.perform_test(
                n_simulations=int(n_simulations),
                pipelines=selected_pipelines,
                baseline_estim_metrics=base_metric_funcs,
                excess_estim_metrics=exc_metric_funcs,
                base_comp_metrics=base_comp_metric_funcs,

                bgen_gen_kwargs={
                    "min_y": float(baseline_min), "max_y": float(baseline_max),
                    "use_seasonality": bool(use_seasonality), "period": float(season_period),
                    "n_harmonics": int(n_harmonics), "seasonality_amp": float(seasonality_amp),
                },

                egen_gen_kwargs={
                    "p_spike": float(p_spike),
                    "min_gamma_spike": float(min_gamma),
                    "max_gamma_spike": float(max_gamma),
                    "p_wave": float(p_wave),
                    "min_gamma_wave": float(min_gamma_wave),
                    "max_gamma_wave": float(max_gamma_wave),
                    "min_k": float(min_k), "max_k": float(max_k),
                    "min_theta": float(min_theta), "max_theta": float(max_theta),
                    "max_ratio": None if float(max_ratio) == 0 else float(max_ratio),
                },
                eps_kwargs={"sigma": float(sigma), "phi": float(phi)},
            )
            st.session_state["mc_results"] = results_df
            # getattr also keeps the app usable if Streamlit still holds an
            # instance from a pre-inspector class definition after hot reload.
            st.session_state["mc_trajectories"] = getattr(tester, "trajectories", None)
        except ValueError as err:
            st.error(f"Błąd w trakcie symulacji: {err}")

# 4. Prezentacja wyników
results_df: pd.DataFrame | None = st.session_state["mc_results"]
if results_df is not None and not results_df.empty:
    st.divider()
    st.subheader("Wyniki porównania")

    metric_cols = [c for c in results_df.columns if c not in ("simulation_id", "pipeline")]

    summary_df = results_df.groupby("pipeline")[metric_cols].agg(["mean", "median", "std"])
    if len(summary_df) > 1:
        st.dataframe(summary_df.style.apply(highlight_best, axis=0), width='stretch')
        st.caption(
            "Na zielono: najlepszy pipeline w kolumnie. Błędy i rozrzut - najmniejsza wartość, "
            "skill_score - największa, błędy ze znakiem (bias, cum_excess_*, peak_error) - najbliżej 0, "
            "points_over_baseline - najbliżej 0,5. W kolumnach std zawsze najmniejsza wartość "
            "(najstabilniejszy wynik między symulacjami)."
        )
    else:
        st.dataframe(summary_df, width='stretch')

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
        chart.add_trace(go.Scatter(x=x, y=trajectory["observed"], name="Dane obserwowane",
                                   line=dict(color="#777", width=1), opacity=0.55), row=1, col=1)
        chart.add_trace(go.Scatter(x=x, y=trajectory["baseline_true"], name="Prawdziwa linia bazowa",
                                   line=dict(color="black", dash="dash")), row=1, col=1)
        chart.add_trace(go.Scatter(x=x, y=trajectory["excess_true"], name="Prawdziwy excess",
                                   line=dict(color="black", dash="dash")), row=2, col=1)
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
        st.dataframe(trajectory_metrics, width="stretch", hide_index=True)

    with st.expander("Surowe wyniki (wszystkie symulacje)"):
        st.dataframe(results_df, width='stretch', hide_index=True)
