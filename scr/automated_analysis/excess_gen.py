import numpy as np

from scr.automated_analysis.baseline_gen import WEEKLY_YEAR_PERIOD, draw_param


class ExcessGenerator:
    def __init__(self, B_true, seed=None, rng=None):
        self.B_true = np.asarray(B_true, dtype=float)
        self.rng = rng if rng is not None else np.random.default_rng(seed)

    def create_spikes(self, p_spike, min_gamma, max_gamma):
        spikes_locations = self.rng.binomial(1, p_spike, size=len(self.B_true))
        gammas = self.rng.uniform(min_gamma, max_gamma, size=len(self.B_true))
        return spikes_locations * gammas * self.B_true

    def _wave_curve(self, ids, t0, k, theta, min_gamma, max_gamma):
        if k <= 1.0 or theta <= 0.0:
            raise ValueError("Parametry fali muszą spełniać warunki: k > 1 oraz theta > 0.")

        gamma_param = self.rng.uniform(min_gamma, max_gamma)
        A = self.B_true[t0] * gamma_param

        curve = np.zeros(len(ids), dtype=float)
        mask = ids > t0
        x = ids[mask] - t0

        
        log_val = (k - 1.0) * np.log(x / ((k - 1.0) * theta)) + (k - 1.0) - (x / theta)
        curve[mask] = A * np.exp(log_val)
        return curve

    def create_waves(self, k, theta, p_wave, min_gamma, max_gamma):
        waves = np.zeros_like(self.B_true)
        ids = np.arange(len(self.B_true))

        waves_amount = self.rng.binomial(len(self.B_true), p_wave)
        if waves_amount == 0:
            return waves

        waves_locations = self.rng.choice(ids, size=waves_amount, replace=False)

        for w in waves_locations:
            waves += self._wave_curve(
                ids=ids, t0=w, k=k, theta=theta, min_gamma=min_gamma, max_gamma=max_gamma
            )

        return waves

    def generate_epsilon(self, sigma, phi=0.0):
        if abs(phi) >= 1.0:
            raise ValueError("Parametr AR(1) musi spełniać warunek |phi| < 1.")

        n = len(self.B_true)
        if phi == 0.0:
            return self.rng.normal(0.0, sigma, size=n)

        eps = np.empty(n, dtype=float)
        eps[0] = self.rng.normal(0.0, sigma)
        innov_std = sigma * np.sqrt(1.0 - phi**2)
        innovations = self.rng.normal(0.0, innov_std, size=n)

        for t in range(1, n):
            eps[t] = phi * eps[t - 1] + innovations[t]

        return eps

    def normalize_excess(self, excess, max_ratio=None):
        max_val = np.max(excess)
        if max_val < 1e-12:
            return np.zeros_like(excess)
        if max_ratio is None:
            return excess
        cap = max_ratio * np.max(self.B_true)
        if max_val > cap:
            return excess * (cap / max_val)
        return excess

    def get_excess(
        self,
        p_spike=0.01,
        min_gamma_spike=0.5,
        max_gamma_spike=1.5,
        p_wave=0.003,
        min_gamma_wave=0.3,
        max_gamma_wave=1.2,
        k=None,
        theta=None,
        min_k=1.1,
        max_k=10.0,
        min_theta=1.0,
        max_theta=100.0,
        max_ratio=None,
    ):
        spikes = self.create_spikes(p_spike, min_gamma_spike, max_gamma_spike)

        if k is None:
            k = self.rng.uniform(min_k, max_k)
        if theta is None:
            theta = self.rng.uniform(min_theta, max_theta)

        waves = self.create_waves(k, theta, p_wave, min_gamma_wave, max_gamma_wave)
        raw_excess = spikes + waves

        return self.normalize_excess(raw_excess, max_ratio=max_ratio)

    #region ===== excess sezonowy (scenariusze kalibrowane do danych) ======
    # Metody poniżej zwracają excess WZGLĘDNY r_t (excess = B_t · r_t), więc wysokość
    # fali gamma to wprost nadwyżka względem bazy w szczycie (0.2 = +20%).
    # Pozycja w roku liczona jak w create_seasonal_baseline: t = 0 to tydzień start_week.

    def _pulse(self, t0, k, theta):
        """Kształt fali startującej w t0, ze szczytem równym 1 po (k-1)·theta tygodniach."""
        if k <= 1.0 or theta <= 0.0:
            raise ValueError("Parametry fali muszą spełniać warunki: k > 1 oraz theta > 0.")
        x = np.arange(len(self.B_true)) - t0
        curve = np.zeros(len(x), dtype=float)
        mask = x > 0
        curve[mask] = np.exp((k - 1.0) * np.log(x[mask] / ((k - 1.0) * theta)) + (k - 1.0) - x[mask] / theta)
        return curve

    def _n_years(self, period, start_week):
        # +1, żeby objąć też sezon, który zaczął się przed początkiem szeregu
        return int(np.ceil((len(self.B_true) + start_week - 1) / period)) + 1

    def create_winter_waves(self, p_wave=0.55, onset_week=(-6, 8), min_gamma=0.08, max_gamma=0.30,
                            k=(3, 6), theta=(1.0, 2.2), period=WEEKLY_YEAR_PERIOD, start_week=1):
        """Fale zimowe (grypa): w każdym sezonie z prawdopodobieństwem p_wave jedna fala.

        onset_week - tydzień roku, w którym fala się zaczyna (ujemny = grudzień poprzedniego roku);
        gamma ~ U(min_gamma, max_gamma) - nadwyżka w szczycie; k, theta - kształt i skala czasu,
        losowane osobno dla każdej fali (k=4, theta=1.5: szczyt po 4-5 tyg., fala trwa ok. 8 tyg.).
        """
        rel = np.zeros(len(self.B_true))
        for year in range(self._n_years(period, start_week)):
            if self.rng.random() >= p_wave:
                continue
            t0 = year * period + draw_param(self.rng, onset_week) - start_week
            gamma = self.rng.uniform(min_gamma, max_gamma)
            rel += gamma * self._pulse(t0, draw_param(self.rng, k), draw_param(self.rng, theta))
        return rel

    def create_summer_spikes(self, p_spike=0.3, weeks=(24, 33), min_gamma=0.10, max_gamma=0.25,
                             p_second_week=0.5, period=WEEKLY_YEAR_PERIOD, start_week=1):
        """Krótkie skoki latem (upały): w każdym roku z prawdopodobieństwem p_spike skok
        w tygodniu z zakresu `weeks`. Z prawdopodobieństwem p_second_week trwa 2 tygodnie
        (drugi tydzień ma 30-80% wysokości pierwszego)."""
        n = len(self.B_true)
        rel = np.zeros(n)
        for year in range(self._n_years(period, start_week)):
            if self.rng.random() >= p_spike:
                continue
            t = int(round(year * period + draw_param(self.rng, weeks) - start_week))
            gamma = self.rng.uniform(min_gamma, max_gamma)
            second = self.rng.random() < p_second_week
            if 0 <= t < n:
                rel[t] += gamma
                if second and t + 1 < n:
                    rel[t + 1] += self.rng.uniform(0.3, 0.8) * gamma
        return rel

    def create_pandemic_waves(self, n_waves=(2, 3), start=(0.3, 0.8), onset_week=(36, 46), gap=(20, 45),
                              min_gamma=0.4, max_gamma=1.0, k=(4, 8), theta=(1.0, 2.0),
                              period=WEEKLY_YEAR_PERIOD, start_week=1, rng=None):
        """Pandemia: seria 2-3 dużych fal, jak COVID-19 w Polsce w latach 2020-2021.

        Pierwsza fala startuje jesienią (onset_week) roku, który wypada w ułamku `start`
        długości szeregu; kolejne co `gap` tygodni. rng - opcjonalny osobny generator.
        """
        rng = self.rng if rng is None else rng
        n = len(self.B_true)
        year = np.floor(draw_param(rng, start) * (n + start_week - 1) / period)
        t0 = year * period + draw_param(rng, onset_week) - start_week
        lo, hi = (n_waves, n_waves) if np.ndim(n_waves) == 0 else n_waves
        rel = np.zeros(n)
        for _ in range(int(rng.integers(lo, hi + 1))):
            gamma = rng.uniform(min_gamma, max_gamma)
            rel += gamma * self._pulse(t0, draw_param(rng, k), draw_param(rng, theta))
            t0 += draw_param(rng, gap)
        return rel

    def get_seasonal_excess(
        self,
        p_winter_wave=0.55,
        wave_onset_week=(-6, 8),
        min_gamma_wave=0.08,
        max_gamma_wave=0.30,
        wave_k=(3, 6),
        wave_theta=(1.0, 2.2),
        p_summer_spike=0.3,
        spike_weeks=(24, 33),
        min_gamma_spike=0.10,
        max_gamma_spike=0.25,
        pandemic=False,
        pandemic_waves=(2, 3),
        min_gamma_pandemic=0.4,
        max_gamma_pandemic=1.0,
        period=WEEKLY_YEAR_PERIOD,
        start_week=1,
        max_ratio=None,
    ):
        """Excess jak w danych: fale zimowe + skoki latem (+ opcjonalnie pandemia).

        Pandemia ma własny generator liczb losowych (ziarno losowane zawsze), więc przy tym
        samym seedzie włączenie jej nie zmienia fal, skoków ani szumu - tylko je uzupełnia.
        """
        rel = self.create_winter_waves(p_wave=p_winter_wave, onset_week=wave_onset_week,
                                       min_gamma=min_gamma_wave, max_gamma=max_gamma_wave,
                                       k=wave_k, theta=wave_theta, period=period, start_week=start_week)
        rel += self.create_summer_spikes(p_spike=p_summer_spike, weeks=spike_weeks,
                                         min_gamma=min_gamma_spike, max_gamma=max_gamma_spike,
                                         period=period, start_week=start_week)
        pandemic_rng = np.random.default_rng(self.rng.integers(0, 2**32 - 1))
        if pandemic:
            rel += self.create_pandemic_waves(n_waves=pandemic_waves, min_gamma=min_gamma_pandemic,
                                              max_gamma=max_gamma_pandemic, period=period,
                                              start_week=start_week, rng=pandemic_rng)
        return self.normalize_excess(self.B_true * rel, max_ratio=max_ratio)
    #endregion