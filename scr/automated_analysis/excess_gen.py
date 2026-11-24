import numpy as np

class ExcessGenerator:
    def __init__(self, B_true):
        self.B_true = B_true

    def create_spikes(self, p_spike, min_gamma, max_gamma):
        spikes_locations = np.random.binomial(1, p_spike, size=len(self.B_true))
        gammas = np.random.uniform(min_gamma, max_gamma, size=len(self.B_true))
        return spikes_locations * gammas * self.B_true

    def _wave_curve(self, ids, t0, k, theta, min_gamma, max_gamma):
        gamma_param = np.random.uniform(min_gamma, max_gamma)
        A = self.B_true[t0] * gamma_param

        curve = np.zeros(len(ids), dtype=float)
        mask = ids > t0
        x = ids[mask] - t0

        curve[mask] = A * ((x / ((k - 1) * theta)) ** (k - 1)) * np.exp(k - 1 - x / theta)
        return curve
    
    def create_waves(self, k, theta, p_wave, min_gamma, max_gamma):
        waves = np.zeros_like(self.B_true)
        ids = np.arange(len(self.B_true))

        waves_amount = np.random.binomial(1, p_wave, size=len(self.B_true)).sum()
        waves_locations = np.random.choice(ids, size = waves_amount)

        for w in waves_locations:
            waves += self._wave_curve(ids = ids, t0=w, k=k, theta=theta,
               min_gamma=min_gamma, max_gamma=max_gamma)

        return waves

    def generate_epsilon(self, sigma, phi):
        n=len(self.B_true)
        if phi == 0.0:
            return np.random.normal(0, sigma, n)

        eps = np.empty(n, dtype=float)
        eps[0] = np.random.normal(0.0, sigma)
        innov_std = sigma * np.sqrt(1.0 - phi ** 2)
        innovations = np.random.normal(0.0, innov_std, size=n)

        for t in range(1, n):
            eps[t] = phi * eps[t - 1] + innovations[t]

        return eps

    def normalize_excess(self, excess):
        return self.B_true*excess / (1e-6+np.max(excess))


    def get_excess(self,p_spike=0.01, min_gamma_spike=0.5, max_gamma_spike=1.5,
                    p_wave=0.003, min_gamma_wave=0.3, max_gamma_wave=1.2,
                    k=None, theta=None, 
                    min_k=1+1e-6, max_k=10, 
                    min_theta=1e-6, max_theta=100,
                    #sigma=1, phi=0.0
                    ):
        spikes = self.create_spikes(p_spike, min_gamma_spike, max_gamma_spike)

        if k is None:
            k = np.random.uniform(min_k, max_k)
        if theta is None:
            theta = np.random.uniform(min_theta, max_theta)

        waves = self.create_waves(k, theta, p_wave, min_gamma_wave, max_gamma_wave)

        #epsilon = self.generate_epsilon(sigma, phi)

        raw_excess = (spikes+waves) #usunięto epsilon z sumy

        excess = self.normalize_excess(raw_excess)
        return excess
        