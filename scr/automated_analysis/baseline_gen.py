import numpy as np

# Okres sezonowości rocznej dla danych tygodniowych (jak w metodach estymacji)
WEEKLY_YEAR_PERIOD = 365.2425 / 7  # ~52.18 tygodnia


def draw_param(rng, spec):
    """Parametr scenariusza: liczba -> ta liczba, para (lo, hi) -> losowanie z U(lo, hi)."""
    if np.ndim(spec) == 0:
        return float(spec)
    lo, hi = spec
    return float(rng.uniform(lo, hi))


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

    def create_trend(self, min_y=0.05, max_y=0.25, parts=None):
        """parts - opcjonalny słownik, do którego trafia wylosowana funkcja trendu i jej argumenty."""
        funcs = list(self.trend_functions.keys())
        current_function = funcs[self.rng.integers(len(funcs))]
        args = [self.rng.uniform(*r) for r in self.trend_functions[current_function]]
        if parts is not None:
            parts.update(trend_function=current_function.__name__, trend_args=[float(a) for a in args])

        trend_line = current_function(self.x, *args)

        t_min, t_max = trend_line.min(), trend_line.max()
        span = t_max - t_min
        if span < 1e-12:
            return np.full(self.n, (min_y + max_y) / 2.0)

        return (trend_line - t_min) / span * (max_y - min_y) + min_y

    def create_seasonality(self, period=WEEKLY_YEAR_PERIOD, n_harmonics=3, amplitude=0.03, parts=None):
        """parts - opcjonalny słownik, do którego trafiają wagi i fazy harmonicznych."""
        t = np.arange(self.n)
        seasonality = np.zeros(self.n, dtype=float)

        for h in range(1, n_harmonics + 1):
            
            weight = self.rng.uniform(0.2, 1.0) / h
            phase = self.rng.uniform(0, 2 * np.pi)
            seasonality += weight * np.sin(2 * np.pi * h * t / period + phase)
            if parts is not None:
                parts.setdefault('harmonics', []).append({'h': h, 'weight': float(weight), 'phase': float(phase)})

        max_abs = np.max(np.abs(seasonality))
        if max_abs < 1e-12:
            return seasonality

        return seasonality / max_abs * amplitude

    def create_baseline(
        self,
        min_y=0.05,
        max_y=0.25,
        use_seasonality=True,
        period=WEEKLY_YEAR_PERIOD,
        n_harmonics=3,
        seasonality_amp=0.03,
        parts=None,
    ):
        """parts - opcjonalny słownik: dostaje składowe (trend, seasonality) i wylosowane parametry."""
        baseline = self.create_trend(min_y=min_y, max_y=max_y, parts=parts)
        if parts is not None:
            parts['trend'] = baseline
        if use_seasonality:
            seasonality = self.create_seasonality(
                period=period, n_harmonics=n_harmonics, amplitude=seasonality_amp, parts=parts
            )
            baseline = baseline + seasonality
            if parts is not None:
                parts.update(seasonality=seasonality, clipped=int((baseline < 1e-6).sum()))
            
            baseline = np.clip(baseline, a_min=1e-6, a_max=None)
        return baseline

    def create_seasonal_baseline(
        self,
        level=0.0103,
        trend_change=(0.0, 0.35),
        curvature=(-0.15, 0.15),
        seasonality_amp=(0.04, 0.085),
        peak_week=(1, 6),
        second_harmonic=(0.1, 0.4),
        period=WEEKLY_YEAR_PERIOD,
        start_week=1,
        parts=None,
    ):
        """Linia bazowa jak w danych STMF: B_t = level · exp(trend_t + sezonowość_t).

        W odróżnieniu od create_baseline oba składniki są multiplikatywne
        (sezonowość skaluje się z poziomem śmiertelności), a szczyt sezonu wypada zimą.
        Każdy parametr to liczba albo para (lo, hi) - wtedy losowany z U(lo, hi).

            level           - średni poziom bazy (współczynnik zgonów)
            trend_change    - względna zmiana trendu od początku do końca szeregu
                              (np. -0.2 = spadek o 20%)
            curvature       - krzywizna trendu na skali log (0 = trend log-liniowy)
            seasonality_amp - względna amplituda sezonowości (połowa rozstępu szczyt-dołek)
            peak_week       - tydzień roku ze szczytem sezonowości
            second_harmonic - waga drugiej harmonicznej (asymetria zimy i lata)
            start_week      - tydzień roku, od którego zaczyna się szereg
            parts           - opcjonalny słownik: dostaje składowe na skali log
                              (log_trend, log_season) i wylosowane wartości parametrów
        """
        x = self.x
        change = draw_param(self.rng, trend_change)
        if change <= -1:
            raise ValueError("trend_change musi być większe od -1.")
        kappa = draw_param(self.rng, curvature)
        log_trend = np.log1p(change) * x + kappa * x * (x - 1)
        log_trend -= log_trend.mean()

        # faza liczona od tygodnia 1 (pozycja 0), tak jak tygodnie ISO w danych
        t = np.arange(self.n) + (start_week - 1)
        peak = draw_param(self.rng, peak_week)
        phase = 2 * np.pi * (t - (peak - 1)) / period
        weight = draw_param(self.rng, second_harmonic)
        shift = self.rng.uniform(-0.5, 0.5)

        def shape(ph):
            return np.cos(ph) + weight * np.cos(2 * ph + shift)

        # normalizacja do [-1, 1] na pełnym cyklu, żeby amplituda znaczyła to samo przy każdej wadze
        cycle = shape(np.linspace(0, 2 * np.pi, 1024, endpoint=False))
        mid, half = (cycle.max() + cycle.min()) / 2, (cycle.max() - cycle.min()) / 2
        season = (shape(phase) - mid) / half

        amplitude = draw_param(self.rng, seasonality_amp)
        log_season = amplitude * season
        if parts is not None:
            parts.update(level=float(level), trend_change=change, curvature=kappa, log_trend=log_trend,
                         peak_week=peak, second_harmonic=weight, harmonic_shift=float(shift),
                         seasonality_amp=amplitude, log_season=log_season,
                         period=float(period), start_week=start_week)
        return level * np.exp(log_trend + log_season)