import numpy as np
import pandas as pd

from scr.automated_analysis.baseline_gen import *
from scr.automated_analysis.baseline_gen import trend_functions
from scr.automated_analysis.estim_pipeline import EstimPipeline
from scr.automated_analysis.excess_gen import ExcessGenerator

class MonteCarloTester:
    def __init__(self, bgen_kwargs=dict(n = 2000, trend_functions=trend_functions), egen_kwargs=dict()):
        self.bgen = BaselineGenerator(**bgen_kwargs)
        self.egen_kwargs = egen_kwargs
        self.results = []

    def perform_test(self, n_simulations, pipelines, baseline_estim_metrics,
                     excess_estim_metrics, bgen_gen_kwargs=dict(), egen_gen_kwargs=dict(p_spike=0.05, min_gamma_spike=0.3, max_gamma_spike=1.0)):
        for i in range(n_simulations):
            b_t = self.bgen.create_trend(**bgen_gen_kwargs)
            egen = ExcessGenerator(b_t, **self.egen_kwargs)
            excess = egen.get_excess(**egen_gen_kwargs)
            eps = egen.generate_epsilon(sigma = 0.02, phi=0.01)

            for pipeline in pipelines:
                b_hat = pipeline.get_B_pred(b_t+excess+eps)
                ex_hat = b_t+excess+eps-b_hat
                metrics = []
                for metric in baseline_estim_metrics:
                    metrics.append(metric(b_hat, b_t))
                for metric in excess_estim_metrics:
                    metrics.append(metric(ex_hat, excess))
                self.results.append([pipeline.name]+metrics)
        columns = ['pipeline']+[func.__name__ for func in baseline_estim_metrics]+[func.__name__ for func in excess_estim_metrics]

        df = pd.DataFrame(self.results, columns=columns)
        return df