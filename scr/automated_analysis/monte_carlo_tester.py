import numpy as np
import pandas as pd

from scr.automated_analysis.baseline_gen import DEFAULT_N, BaselineGenerator, trend_functions
from scr.automated_analysis.excess_gen import ExcessGenerator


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
            b_t = self.bgen.create_baseline(**bgen_gen_kwargs)

            egen = ExcessGenerator(b_t, rng=self.rng, **self.egen_kwargs)
            excess = egen.get_excess(**egen_gen_kwargs)
            eps = egen.generate_epsilon(**eps_kwargs)

            y = (b_t + excess) * np.exp(eps)
            for name, arr in [("b_t", b_t), ("excess", excess), ("eps", eps)]:
                if not np.isfinite(arr).all():
                    raise ValueError(f"Sim {sim_id}: NaN/inf w {name}")

            trajectory = {
                "simulation_id": sim_id,
                "baseline_true": np.asarray(b_t).copy(),
                "excess_true": np.asarray(excess).copy(),
                # Składowe excessu (spikes, waves, pandemic) i okres pandemii (start, koniec) lub None
                "excess_components": {name: arr.copy() for name, arr in egen.components.items()},
                "pandemic_period": egen.pandemic_period,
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

                baseline_vals = [metric(b_hat, b_t) for metric in baseline_estim_metrics]
                for metric, val in zip(baseline_estim_metrics, baseline_vals):
                    if not np.isfinite(val):
                        raise ValueError(
                            f"Sim {sim_id}, '{pipeline.name}': baseline_{metric.__name__} = {val}"
                        )

                excess_vals = [metric(ex_hat, excess) for metric in excess_estim_metrics]
                for metric, val in zip(excess_estim_metrics, excess_vals):
                    if not np.isfinite(val):
                        raise ValueError(
                            f"Sim {sim_id}, '{pipeline.name}': excess_{metric.__name__} = {val} "
                            f"(max excess={np.max(excess):.4f})"
                        )

                comp_vals = [metric(b_hat, b_t) for metric in base_comp_metrics]

                run_results.append(
                    [sim_id, pipeline.name, egen.pandemic_period is not None]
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