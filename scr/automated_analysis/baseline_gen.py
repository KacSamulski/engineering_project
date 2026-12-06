import numpy as np

# Okres sezonowości rocznej dla danych tygodniowych (jak w metodach estymacji)
WEEKLY_YEAR_PERIOD = 365.2425 / 7  # ~52.18 tygodnia

# Wartości domyślne skalibrowane na danych STMF dla Polski (rate_Total, obie płcie,
# 2000-2026): 1383 tygodnie, roczny współczynnik zgonów ~0.0095-0.011 (trend rośnie
# ~1.16 raza), sezonowość ~±8% poziomu bazy.
DEFAULT_N = 1383
DEFAULT_MIN_Y = 0.0095
DEFAULT_MAX_Y = 0.0110
DEFAULT_SEASONALITY_AMP = 0.0008


def linear(x, a):
    return x * a


def quadratic(x, a, b):
    return x**2 * a + x * b


def sine(x, a, b):
    return np.sin(x * a * 2 * np.pi + b)


trend_functions = {
    linear: [(-1, 1)],
    quadratic: [(-1, 1), (-1, 1)],
    sine: [(0.25, 0.5), (0, 2 * np.pi)],
}


class BaselineGenerator:
    def __init__(self, n, trend_functions=trend_functions, seed=None):
        self.n = n
        self.x = np.linspace(0, 1, self.n)
        self.trend_functions = trend_functions
        self.rng = np.random.default_rng(seed)

    def create_trend(self, min_y=DEFAULT_MIN_Y, max_y=DEFAULT_MAX_Y):
        funcs = list(self.trend_functions.keys())
        current_function = funcs[self.rng.integers(len(funcs))]
        args = [self.rng.uniform(*r) for r in self.trend_functions[current_function]]

        trend_line = current_function(self.x, *args)

        t_min, t_max = trend_line.min(), trend_line.max()
        span = t_max - t_min
        if span < 1e-12:
            return np.full(self.n, (min_y + max_y) / 2.0)

        return (trend_line - t_min) / span * (max_y - min_y) + min_y

    def create_seasonality(self, period=WEEKLY_YEAR_PERIOD, n_harmonics=3, amplitude=DEFAULT_SEASONALITY_AMP):
        t = np.arange(self.n)
        seasonality = np.zeros(self.n, dtype=float)

        for h in range(1, n_harmonics + 1):
            
            weight = self.rng.uniform(0.2, 1.0) / h
            phase = self.rng.uniform(0, 2 * np.pi)
            seasonality += weight * np.sin(2 * np.pi * h * t / period + phase)

        max_abs = np.max(np.abs(seasonality))
        if max_abs < 1e-12:
            return seasonality

        return seasonality / max_abs * amplitude

    def create_baseline(
        self,
        min_y=DEFAULT_MIN_Y,
        max_y=DEFAULT_MAX_Y,
        use_seasonality=True,
        period=WEEKLY_YEAR_PERIOD,
        n_harmonics=3,
        seasonality_amp=DEFAULT_SEASONALITY_AMP,
    ):
        baseline = self.create_trend(min_y=min_y, max_y=max_y)
        if use_seasonality:
            seasonality = self.create_seasonality(
                period=period, n_harmonics=n_harmonics, amplitude=seasonality_amp
            )
            baseline = baseline + seasonality
            
            baseline = np.clip(baseline, a_min=1e-6, a_max=None)
        return baseline