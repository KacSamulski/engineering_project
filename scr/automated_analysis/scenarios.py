"""Scenariusze generatora syntetycznych trajektorii (porównywarka Monte Carlo).

Dwa rodzaje scenariuszy:

* kalibrowane do danych STMF dla Polski (obie płcie, 2000-2026), osobno dla każdej
  grupy wiekowej. Baza multiplikatywna (trend + sezonowość ze szczytem zimą),
  excess z fal zimowych, letnich skoków i opcjonalnej pandemii, szum AR(1) na skali
  logarytmicznej. Parametry dobrane tak, żeby syntetyczne szeregi miały te same cechy
  co prawdziwe - sprawdzenie: python -m scr.automated_analysis.calibration,
  opis: notes/generator_kalibracja.md.
* stres-test - dawny generator (create_baseline + get_excess) z ustawieniami, które
  wcześniej były domyślne w aplikacji: dużo silnych, pojedynczych skoków i wieloletnie
  fale. Daleko od danych, ale dobrze sprawdza odporność metod.

Trajektoria: y_t = (B_t + E_t) · exp(eps_t), jak w MonteCarloTester.
"""
from dataclasses import dataclass, field

from scr.automated_analysis.excess_gen import ExcessGenerator

# Długość danych STMF dla Polski: 2000-W01 ... 2026-W27
STMF_N_WEEKS = 1383


@dataclass(frozen=True)
class Scenario:
    label: str
    description: str
    n: int = STMF_N_WEEKS
    calibrated: bool = True     # False -> dawny generator (stres-test)
    baseline: dict = field(default_factory=dict)  # kwargs create_seasonal_baseline / create_baseline
    excess: dict = field(default_factory=dict)    # kwargs get_seasonal_excess / get_excess
    noise: dict = field(default_factory=dict)     # kwargs generate_epsilon

    def generate(self, bgen, rng, baseline=None, excess=None, noise=None, parts=None):
        """Jedna trajektoria: (B_t, excess, eps). Słowniki baseline/excess/noise nadpisują
        pojedyncze parametry scenariusza (np. z formularza w aplikacji).

        parts - opcjonalny słownik, do którego trafiają składowe tej trajektorii i wylosowane
        parametry (zakładka „Generator” w aplikacji): parts['baseline'], parts['excess'],
        parts['kwargs'] (użyte parametry). Losowania i wynik są takie same jak bez niego.
        """
        b_kwargs = {**self.baseline, **(baseline or {})}
        e_kwargs = {**self.excess, **(excess or {})}
        n_kwargs = {**self.noise, **(noise or {})}
        b_parts = e_parts = None
        if parts is not None:
            b_parts, e_parts = {}, {}
            parts.update(calibrated=self.calibrated, baseline=b_parts, excess=e_parts,
                         kwargs={'baseline': b_kwargs, 'excess': e_kwargs, 'noise': n_kwargs})

        if self.calibrated:
            b_t = bgen.create_seasonal_baseline(**b_kwargs, parts=b_parts)
            egen = ExcessGenerator(b_t, rng=rng)
            excess_t = egen.get_seasonal_excess(**e_kwargs, parts=e_parts)
        else:
            b_t = bgen.create_baseline(**b_kwargs, parts=b_parts)
            egen = ExcessGenerator(b_t, rng=rng)
            excess_t = egen.get_excess(**e_kwargs, parts=e_parts)
        eps = egen.generate_epsilon(**n_kwargs)
        return b_t, excess_t, eps


def _stmf(label, level, trend_change, seasonality_amp, peak_week, sigma, phi,
          p_winter_wave=0.0, gamma_wave=(0.08, 0.30), p_summer_spike=0.0, gamma_spike=(0.10, 0.25),
          pandemic=True, gamma_pandemic=(0.4, 1.0), note=''):
    """Scenariusz kalibrowany do jednej grupy wiekowej (wartości z calibration.py)."""
    def pl(value, fmt):  # liczba z przecinkiem dziesiętnym
        return format(value, fmt).replace('.', ',')

    first_week, last_week = (w if w > 0 else w + 52 for w in peak_week)  # tydzień <= 0 to grudzień
    description = (
        f"Kalibracja do danych STMF (Polska, obie płcie, 2000–2026). Poziom {pl(level, 'g')}, "
        f"zmiana trendu {pl(trend_change[0], '+.0%')}…{pl(trend_change[1], '+.0%')}, "
        f"sezonowość {pl(seasonality_amp[0], '.1%')}–{pl(seasonality_amp[1], '.1%')} "
        f"(szczyt w tyg. {first_week}–{last_week}), szum AR(1) σ = {pl(sigma, 'g')}, φ = {pl(phi, 'g')}."
    )
    return Scenario(
        label=label,
        description=description + (f" {note}" if note else ""),
        baseline=dict(level=level, trend_change=trend_change, seasonality_amp=seasonality_amp,
                      peak_week=peak_week),
        excess=dict(p_winter_wave=p_winter_wave, min_gamma_wave=gamma_wave[0], max_gamma_wave=gamma_wave[1],
                    p_summer_spike=p_summer_spike, min_gamma_spike=gamma_spike[0],
                    max_gamma_spike=gamma_spike[1], pandemic=pandemic,
                    min_gamma_pandemic=gamma_pandemic[0], max_gamma_pandemic=gamma_pandemic[1]),
        noise=dict(sigma=sigma, phi=phi),
    )


#region ===== scenariusze ======
# Klucze grup wiekowych jak w scr.preprocessing.load.AGE_GROUPS
SCENARIOS: dict[str, Scenario] = {
    'Total': _stmf('Polska – ogółem', level=0.0103, trend_change=(0.0, 0.35),
                   seasonality_amp=(0.04, 0.085), peak_week=(1, 6), sigma=0.040, phi=0.52,
                   p_winter_wave=0.55, gamma_wave=(0.08, 0.30), p_summer_spike=0.30, gamma_spike=(0.10, 0.25),
                   gamma_pandemic=(0.45, 1.10)),
    '0-14': _stmf('Polska – 0–14 lat', level=0.0004, trend_change=(-0.70, -0.45),
                  seasonality_amp=(0.02, 0.06), peak_week=(22, 30), sigma=0.16, phi=0.10, pandemic=False,
                  note="Bez fal i skoków: w tej grupie nadwyżki nie odróżniają się od szumu Poissona."),
    '15-64': _stmf('Polska – 15–64 lata', level=0.0038, trend_change=(-0.35, -0.05),
                   seasonality_amp=(0.02, 0.05), peak_week=(-3, 3), sigma=0.045, phi=0.42,
                   p_winter_wave=0.10, gamma_wave=(0.06, 0.20), p_summer_spike=0.12, gamma_spike=(0.10, 0.22),
                   gamma_pandemic=(0.30, 0.75)),
    '65-74': _stmf('Polska – 65–74 lata', level=0.0252, trend_change=(-0.40, -0.10),
                   seasonality_amp=(0.035, 0.075), peak_week=(1, 6), sigma=0.042, phi=0.37,
                   p_winter_wave=0.30, gamma_wave=(0.07, 0.26), p_summer_spike=0.15, gamma_spike=(0.10, 0.22),
                   gamma_pandemic=(0.45, 1.10)),
    '75-84': _stmf('Polska – 75–84 lata', level=0.059, trend_change=(-0.45, -0.15),
                   seasonality_amp=(0.03, 0.08), peak_week=(1, 6), sigma=0.046, phi=0.45,
                   p_winter_wave=0.75, gamma_wave=(0.08, 0.38), p_summer_spike=0.30, gamma_spike=(0.10, 0.25),
                   gamma_pandemic=(0.55, 1.40)),
    '85+': _stmf('Polska – 85+ lat', level=0.166, trend_change=(-0.35, -0.05),
                 seasonality_amp=(0.06, 0.11), peak_week=(1, 6), sigma=0.060, phi=0.52,
                 p_winter_wave=0.65, gamma_wave=(0.10, 0.44), p_summer_spike=0.30, gamma_spike=(0.15, 0.35),
                 gamma_pandemic=(0.50, 1.15)),
    'stress': Scenario(
        label='Stres-test (dawne ustawienia)',
        description=("Dawny generator: trend w zakresie 0,05–0,25 (5-krotna różnica), sezonowość addytywna "
                     "o losowej fazie, średnio 2,6 pojedynczego skoku +30–100% rocznie i fale trwające "
                     "latami. Daleko od danych, ale dobrze sprawdza odporność metod."),
        n=2000,
        calibrated=False,
        excess=dict(p_spike=0.05, min_gamma_spike=0.3, max_gamma_spike=1.0),
        noise=dict(sigma=0.02, phi=0.01),
    ),
}
DEFAULT_SCENARIO = 'Total'
#endregion
