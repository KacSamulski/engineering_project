import inspect

import numpy as np
import pandas as pd

from scr.automated_analysis.baseline_gen import DEFAULT_N, BaselineGenerator, trend_functions
from scr.automated_analysis.excess_gen import ExcessGenerator
from scr.estim_methods.baselines import baseline_ols_raw


def call_metric(metric, pred, true, context):
    """Wywołuje metrykę z (pred, true) i tymi polami kontekstu symulacji,
    które metryka przyjmuje jako argumenty (np. excess_true, reference_baseline)."""
    params = inspect.signature(metric).parameters
    kwargs = {k: v for k, v in context.items() if k in params}
    return metric(pred, true, **kwargs)


class MonteCarloTester:
    def __init__(self, bgen_kwargs=None, egen_kwargs=None, seed=None):
        self.rng = np.random.default_rng(seed)

        bgen_params = {"n": DEFAULT_N, "trend_functions": trend_functions}
        if bgen_kwargs is not None:
            bgen_params.update(bgen_kwargs)
        bgen_params.setdefault("seed", self.rng.integers(0, 2**32 - 1))

        self.bgen = BaselineGenerator(**bgen_params)
        self.egen_kwargs = dict(egen_kwargs) if egen_kwargs is not None else {}
        self.results = []
        self.trajectories = []

    def generate_trajectory(self, bgen_gen_kwargs, egen_gen_kwargs, eps_kwargs):
        """Jedna trajektoria: prawdziwa baza, excess, szum (w skali log) i obserwacje.

        Podklasy mogą podmienić generator (np. LCMonteCarloTester), zachowując
        całą resztę testu: pipeline'y, metryki i format wyników.
        """
        b_t = self.bgen.create_baseline(**bgen_gen_kwargs)

        egen = ExcessGenerator(b_t, rng=self.rng, **self.egen_kwargs)
        excess = egen.get_excess(**egen_gen_kwargs)
        eps = egen.generate_epsilon(**eps_kwargs)

        return {
            "baseline": b_t,
            "excess": excess,
            "noise": eps,
            "observed": (b_t + excess) * np.exp(eps),
            "components": egen.components,
            "pandemic_period": egen.pandemic_period,
        }

    def perform_test(
        self,
        n_simulations,
        pipelines,
        baseline_estim_metrics,
        excess_estim_metrics,
        base_comp_metrics,
        bgen_gen_kwargs=None,
        egen_gen_kwargs=None,
        eps_kwargs=None,
    ):
        bgen_gen_kwargs = dict(bgen_gen_kwargs) if bgen_gen_kwargs is not None else {}
        # Brak słownika = wartości domyślne z get_excess / generate_epsilon
        egen_gen_kwargs = dict(egen_gen_kwargs) if egen_gen_kwargs is not None else {}
        eps_kwargs = dict(eps_kwargs) if eps_kwargs is not None else {}

        run_results = []
        trajectories = []

        for sim_id in range(n_simulations):
            gen = self.generate_trajectory(bgen_gen_kwargs, egen_gen_kwargs, eps_kwargs)
            b_t, excess, eps, y = gen["baseline"], gen["excess"], gen["noise"], gen["observed"]
            pandemic_period = gen["pandemic_period"]

            for name, arr in [("b_t", b_t), ("excess", excess), ("eps", eps), ("y", y)]:
                if not np.isfinite(arr).all():
                    raise ValueError(f"Sim {sim_id}: NaN/inf w {name}")

            # Kontekst dla metryk: prawdziwe składowe i baza odniesienia (OLS bez filtra,
            # czyli metoda nieodporna) - względem niej liczony jest skill_score.
            # Metryki excessu porównują ex_hat z nadwyżką obserwowaną y - b_t (bez szumu
            # w różnicy), a okno anomalii wyznaczają z prawdziwego excessu generatora.
            excess_obs = y - b_t
            context = {
                "baseline_true": b_t,
                "excess_true": excess,
                "pandemic_period": pandemic_period,
                "reference_baseline": np.asarray(baseline_ols_raw(y), dtype=float),
            }

            trajectory = {
                "simulation_id": sim_id,
                "baseline_true": np.asarray(b_t).copy(),
                "excess_true": np.asarray(excess).copy(),
                # Składowe excessu (spikes, waves, pandemic) i okres pandemii (start, koniec) lub None
                "excess_components": {name: np.asarray(arr).copy() for name, arr in gen["components"].items()},
                "pandemic_period": pandemic_period,
                "noise": np.asarray(eps).copy(),
                "observed": np.asarray(y).copy(),
                "pipelines": {},
            }

            for pipeline in pipelines:
                b_hat = pipeline.get_B_pred(y)
                if not np.isfinite(b_hat).all():
                    n_nans = np.isnan(b_hat).sum()
                    raise ValueError(
                        f"Sim {sim_id}, pipeline '{pipeline.name}': b_hat ma {n_nans} NaN-ów!"
                    )

                ex_hat = y - b_hat

                trajectory["pipelines"][pipeline.name] = {
                    "baseline_estimate": np.asarray(b_hat).copy(),
                    "excess_estimate": np.asarray(ex_hat).copy(),
                }

                baseline_vals = [call_metric(metric, b_hat, b_t, context) for metric in baseline_estim_metrics]
                for metric, val in zip(baseline_estim_metrics, baseline_vals):
                    if not np.isfinite(val):
                        raise ValueError(
                            f"Sim {sim_id}, '{pipeline.name}': baseline_{metric.__name__} = {val}"
                        )

                excess_vals = [call_metric(metric, ex_hat, excess_obs, context) for metric in excess_estim_metrics]
                for metric, val in zip(excess_estim_metrics, excess_vals):
                    # NaN = puste okno anomalii (np. trajektoria bez nadwyżki) - dopuszczalne
                    if np.isinf(val):
                        raise ValueError(
                            f"Sim {sim_id}, '{pipeline.name}': excess_{metric.__name__} = {val} "
                            f"(max excess={np.max(excess):.4f})"
                        )

                comp_vals = [call_metric(metric, b_hat, b_t, context) for metric in base_comp_metrics]

                run_results.append(
                    [sim_id, pipeline.name, pandemic_period is not None]
                    + baseline_vals + excess_vals + comp_vals
                )

            trajectories.append(trajectory)

        self.results = run_results
        self.trajectories = trajectories

        columns = (
            ["simulation_id", "pipeline", "pandemic"]
            + [f"baseline_{func.__name__}" for func in baseline_estim_metrics]
            + [f"excess_{func.__name__}" for func in excess_estim_metrics]
            + [f"baseline_comp_{func.__name__}" for func in base_comp_metrics]
        )

        return pd.DataFrame(run_results, columns=columns)