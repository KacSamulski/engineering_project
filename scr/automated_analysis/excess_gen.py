import numpy as np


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