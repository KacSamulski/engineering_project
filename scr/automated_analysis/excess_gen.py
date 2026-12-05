import numpy as np


class ExcessGenerator:
    def __init__(self, B_true, seed=None, rng=None):
        self.B_true = np.asarray(B_true, dtype=float)
        self.rng = rng if rng is not None else np.random.default_rng(seed)
        # Wypełniane przez get_excess: składowe excessu (po ewentualnym max_ratio)
        # i okres pandemii (start, koniec) albo None.
        self.components = {}
        self.pandemic_period = None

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

    def create_pandemic(
        self,
        p_pandemic,
        min_waves,
        max_waves,
        min_gamma,
        max_gamma,
        min_gap,
        max_gap,
        min_k,
        max_k,
        min_theta,
        max_theta,
    ):
        """Rzadki epizod pandemiczny: seria kilku dużych fal w odstępach kilku miesięcy.

        Z prawdopodobieństwem p_pandemic (raz na trajektorię) wstawia od min_waves do
        max_waves fal; odstęp między startami kolejnych fal ~ U(min_gap, max_gap) tygodni.
        W odróżnieniu od fal grypy k i theta są losowane osobno dla każdej fali.
        Zwraca (krzywa, (start, koniec)) albo (zera, None), gdy pandemii nie ma.
        """
        n = len(self.B_true)
        pandemic = np.zeros(n, dtype=float)
        # Bez losowania przy p_pandemic = 0, żeby stare seedy dawały te same trajektorie
        if p_pandemic <= 0.0 or self.rng.random() >= p_pandemic:
            return pandemic, None
        if min_waves < 1 or min_waves > max_waves:
            raise ValueError("Liczba fal pandemii musi spełniać 1 <= min <= max.")

        ids = np.arange(n)
        n_waves = int(self.rng.integers(min_waves, max_waves + 1))
        gaps = self.rng.uniform(min_gap, max_gap, size=n_waves - 1)
        offsets = np.concatenate([[0.0], np.cumsum(gaps)]).round().astype(int)

        # Cała seria mieści się w szeregu, jeśli to możliwe; inaczej jest ucinana na końcu
        start = int(self.rng.integers(0, max(1, n - offsets[-1] - int(max_gap))))
        for off in offsets:
            t0 = start + off
            if t0 >= n - 1:
                break
            pandemic += self._wave_curve(
                ids=ids,
                t0=t0,
                k=self.rng.uniform(min_k, max_k),
                theta=self.rng.uniform(min_theta, max_theta),
                min_gamma=min_gamma,
                max_gamma=max_gamma,
            )

        # Okres pandemii: tygodnie, w których nadwyżka pandemiczna > 1% jej szczytu
        active = np.flatnonzero(pandemic > 0.01 * pandemic.max()) if pandemic.max() > 0 else []
        period = (int(active[0]), int(active[-1])) if len(active) else None
        return pandemic, period

    def generate_epsilon(self, sigma=0.03, phi=0.4):
        # Domyślne: odchylenie i autokorelacja log-reszt w "spokojnych" tygodniach STMF POL.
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
        p_spike=0.02,
        min_gamma_spike=0.05,
        max_gamma_spike=0.20,
        p_wave=0.010,
        min_gamma_wave=0.10,
        max_gamma_wave=0.28,
        k=None,
        theta=None,
        min_k=5.0,
        max_k=15.0,
        min_theta=0.6,
        max_theta=1.4,
        max_ratio=None,
        p_pandemic=0.8,
        min_pandemic_waves=2,
        max_pandemic_waves=4,
        min_gamma_pandemic=0.6,
        max_gamma_pandemic=0.9,
        min_pandemic_gap=20.0,
        max_pandemic_gap=36.0,
    ):
        # Domyślne skalibrowane na STMF POL 2000-2019 (bez pandemii):
        # - piki: ~2% tygodni (upały, przełom roku), 5-20% bazy;
        # - fale: ~0.5 fali grypy na rok, szczyt 10-28% bazy, szerokość w połowie
        #   wysokości ~3-13 tygodni (k i theta dają prawie symetryczną falę).
        # Pandemia (domyślnie w 80% trajektorii, p_pandemic = 0.8): wzorowana na COVID w POL -
        # 3 fale o szczycie 64-89% bazy, szczyty w odstępach 22 i 36 tygodni,
        # pojedyncza fala o podobnej szerokości jak fala grypy (FWHM 7-9 tyg.).
        spikes = self.create_spikes(p_spike, min_gamma_spike, max_gamma_spike)

        if k is None:
            k = self.rng.uniform(min_k, max_k)
        if theta is None:
            theta = self.rng.uniform(min_theta, max_theta)

        waves = self.create_waves(k, theta, p_wave, min_gamma_wave, max_gamma_wave)
        pandemic, self.pandemic_period = self.create_pandemic(
            p_pandemic,
            min_pandemic_waves,
            max_pandemic_waves,
            min_gamma_pandemic,
            max_gamma_pandemic,
            min_pandemic_gap,
            max_pandemic_gap,
            min_k,
            max_k,
            min_theta,
            max_theta,
        )
        raw_excess = spikes + waves + pandemic
        excess = self.normalize_excess(raw_excess, max_ratio=max_ratio)

        # Ten sam współczynnik max_ratio dla każdej składowej, żeby sumowały się do excessu
        raw_max = np.max(raw_excess)
        scale = np.max(excess) / raw_max if raw_max >= 1e-12 else 0.0
        self.components = {
            "spikes": spikes * scale,
            "waves": waves * scale,
            "pandemic": pandemic * scale,
        }
        return excess