import numpy as np
import pandas as pd

from scr.automated_analysis.baseline_gen import BaselineGenerator, trend_functions
from scr.automated_analysis.excess_gen import ExcessGenerator


class MonteCarloTester:
    def __init__(self, bgen_kwargs=None, egen_kwargs=None, seed=None, scenario=None):
        """scenario - Scenario z scr.automated_analysis.scenarios. Bez niego tester działa
        jak dawniej (create_baseline + get_excess z argumentami perform_test)."""
        self.rng = np.random.default_rng(seed)
        self.scenario = scenario

        bgen_params = {"n": scenario.n if scenario is not None else 2000, "trend_functions": trend_functions}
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
        """Ze scenariuszem słowniki *_kwargs nadpisują pojedyncze parametry scenariusza.
        Bez scenariusza zastępują domyślne ustawienia w całości (jak dawniej)."""
        bgen_gen_kwargs = dict(bgen_gen_kwargs) if bgen_gen_kwargs is not None else {}
        if self.scenario is None:
            egen_gen_kwargs = (
                dict(egen_gen_kwargs)
                if egen_gen_kwargs is not None
                else {"p_spike": 0.05, "min_gamma_spike": 0.3, "max_gamma_spike": 1.0}
            )
            eps_kwargs = (
                dict(eps_kwargs)
                if eps_kwargs is not None
                else {"sigma": 0.02, "phi": 0.01}
            )

        run_results = []
        trajectories = []

        for sim_id in range(n_simulations):
            if self.scenario is None:
                b_t = self.bgen.create_baseline(**bgen_gen_kwargs)

                egen = ExcessGenerator(b_t, rng=self.rng, **self.egen_kwargs)
                excess = egen.get_excess(**egen_gen_kwargs)
                eps = egen.generate_epsilon(**eps_kwargs)
            else:
                b_t, excess, eps = self.scenario.generate(
                    self.bgen, self.rng,
                    baseline=bgen_gen_kwargs, excess=egen_gen_kwargs, noise=eps_kwargs,
                )

            y = (b_t + excess) * np.exp(eps)
            for name, arr in [("b_t", b_t), ("excess", excess), ("eps", eps)]:
                if not np.isfinite(arr).all():
                    raise ValueError(f"Sim {sim_id}: NaN/inf w {name}")

            trajectory = {
                "simulation_id": sim_id,
                "baseline_true": np.asarray(b_t).copy(),
                "excess_true": np.asarray(excess).copy(),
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
                # Bez prawdziwej nadwyżki (np. scenariusz 0-14 lat) metryki excessu są
                # nieokreślone - zostają NaN. Błąd tylko wtedy, gdy nadwyżka była.
                for metric, val in zip(excess_estim_metrics, excess_vals):
                    if not np.isfinite(val) and np.max(excess) > 0:
                        raise ValueError(
                            f"Sim {sim_id}, '{pipeline.name}': excess_{metric.__name__} = {val} "
                            f"(max excess={np.max(excess):.4f})"
                        )

                comp_vals = [metric(b_hat, b_t) for metric in base_comp_metrics]

                run_results.append(
                    [sim_id, pipeline.name] + baseline_vals + excess_vals + comp_vals
                )

            trajectories.append(trajectory)

        self.results = run_results
        self.trajectories = trajectories

        columns = (
            ["simulation_id", "pipeline"]
            + [f"baseline_{func.__name__}" for func in baseline_estim_metrics]
            + [f"excess_{func.__name__}" for func in excess_estim_metrics]
            + [f"baseline_comp_{func.__name__}" for func in base_comp_metrics]
        )

        return pd.DataFrame(run_results, columns=columns)