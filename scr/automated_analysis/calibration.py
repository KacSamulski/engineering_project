"""Sprawdzenie scenariuszy generatora na danych STMF (scr/automated_analysis/scenarios.py).

Te same cechy liczymy dla prawdziwego szeregu i dla trajektorii z generatora, TĄ SAMĄ
procedurą, więc liczby są porównywalne 1:1:
    * baza - pipeline iteracyjny OLS + MRS (jak w porównywarce),
    * reszty r_t = y_t / B_t - 1, szum = odporne sigma reszt logarytmicznych,
    * epizody nadwyżki - histereza: odcinek z r > 1.5σ, w którym choć raz r > 3σ.

Uruchomienie (z katalogu engineering_project):
    python -m scr.automated_analysis.calibration                 # wszystkie grupy, bez pandemii
    python -m scr.automated_analysis.calibration Total 85+ --pandemic

Bez --pandemic epizody w danych liczymy bez lat 2020-2022 (generator bez pandemii),
z --pandemic - na całym szeregu (generator z pandemią). Opis: notes/generator_kalibracja.md.
"""
import argparse
import warnings

import numpy as np
import pandas as pd

from scr.automated_analysis.baseline_gen import BaselineGenerator
from scr.automated_analysis.scenarios import SCENARIOS
from scr.estim_methods.iterative import DECOMPOSITIONS, IterativePipeline
from scr.estim_methods.outlier_filters import OUTLIER_FILTERS
from scr.preprocessing.load import load_stmf, get_series

PANDEMIC_YEARS = (2020, 2021, 2022)
REFERENCE_PIPELINE = IterativePipeline(DECOMPOSITIONS['OLS'], OUTLIER_FILTERS['MRS'], n_iter=3, name='OLS | MRS')

FEATURE_LABELS = {
    'trend_change': 'zmiana trendu (pierwszy -> ostatni pełny rok)',
    'seasonality_amp': 'amplituda sezonowości (względna)',
    'seasonality_peak_week': 'tydzień szczytu sezonowości',
    'noise_sigma': 'szum: sigma reszt log',
    'noise_phi': 'szum: autokorelacja rzędu 1',
    'episodes_per_year': 'epizody nadwyżki na rok',
    'episode_weeks': 'długość epizodu (mediana, tyg.)',
    'episode_peak': 'szczyt epizodu (mediana)',
    'episode_peak_max': 'największy szczyt epizodu',
    'winter_share': 'udział epizodów zimowych',
    'one_week_share': 'udział epizodów 1-tygodniowych',
    'mrs_share': 'udział tygodni usuniętych przez MRS',
}


def _episodes(r, sigma, k_high=3.0, k_low=1.5):
    """Odcinki (start, koniec) z r > k_low·sigma, w których choć raz r > k_high·sigma."""
    above = r > k_low * sigma
    edges = np.diff(np.concatenate([[0], above.astype(int), [0]]))
    return [(s, e) for s, e in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1))
            if (r[s:e] > k_high * sigma).any()]


def series_features(y, dates, exclude_years=()):
    """Cechy tygodniowego szeregu współczynników zgonów (klucze jak w FEATURE_LABELS).

    exclude_years - lata pomijane przy liczeniu epizodów (np. pandemia).
    """
    y = np.asarray(y, dtype=float)
    B, mask = REFERENCE_PIPELINE.run(y)
    r = y / B - 1

    # szum: odporne sigma i autokorelacja w spokojnych tygodniach
    e = np.log(y / B)
    e = e - np.median(e)
    sigma = 1.4826 * np.median(np.abs(e))
    calm = np.abs(e) < 2.5 * sigma
    pairs = calm[1:] & calm[:-1]
    phi = np.corrcoef(e[1:][pairs], e[:-1][pairs])[0, 1]

    # trend: średnia bazy w pierwszym i ostatnim pełnym roku
    years = dates.year.to_numpy()
    yearly = pd.Series(B).groupby(years).agg(['mean', 'size'])
    yearly = yearly.loc[yearly['size'] >= 52, 'mean']
    trend_change = yearly.iloc[-1] / yearly.iloc[0] - 1

    # sezonowość: profil bazy względem średniej kroczącej 52 tyg.
    weeks = dates.isocalendar().week.to_numpy()
    trend = pd.Series(B).rolling(52, center=True, min_periods=26).mean().to_numpy()
    profile = pd.Series(B / trend - 1).groupby(weeks).mean()

    episodes = [(s, e_) for s, e_ in _episodes(r, sigma) if years[s] not in exclude_years]
    n_years = (~np.isin(years, exclude_years)).sum() / (365.2425 / 7)
    lengths = np.array([e_ - s for s, e_ in episodes])
    peaks = np.array([r[s:e_].max() for s, e_ in episodes])
    peak_weeks = np.array([weeks[s + np.argmax(r[s:e_])] for s, e_ in episodes])
    has_episodes = len(episodes) > 0

    return {
        'trend_change': trend_change,
        'seasonality_amp': (profile.max() - profile.min()) / 2,
        'seasonality_peak_week': int(profile.idxmax()),
        'noise_sigma': sigma,
        'noise_phi': phi,
        'episodes_per_year': len(episodes) / n_years,
        'episode_weeks': np.median(lengths) if has_episodes else np.nan,
        'episode_peak': np.median(peaks) if has_episodes else np.nan,
        'episode_peak_max': peaks.max() if has_episodes else np.nan,
        'winter_share': np.mean((peak_weeks >= 47) | (peak_weeks <= 13)) if has_episodes else np.nan,
        'one_week_share': np.mean(lengths == 1) if has_episodes else np.nan,
        'mrs_share': mask.mean(),
    }


def synthetic_dates(n):
    """Daty tygodni syntetycznego szeregu: tydzień t = 0 to 2000-W01 (poniedziałek 3.01.2000),
    jak początek danych STMF. Generator nie zna kalendarza - to tylko umowna oś czasu."""
    return pd.date_range('2000-01-03', periods=n, freq='7D')


def scenario_features(scenario, n_sim=100, seed=42, **excess_overrides):
    """Cechy n_sim trajektorii scenariusza (DataFrame, wiersz = trajektoria).
    Szereg zaczyna się w 1. tygodniu 2000 r., jak dane STMF."""
    rng = np.random.default_rng(seed)
    bgen = BaselineGenerator(n=scenario.n, seed=int(rng.integers(0, 2**32 - 1)))
    dates = synthetic_dates(scenario.n)
    rows = []
    for _ in range(n_sim):
        b_t, excess, eps = scenario.generate(bgen, rng, excess=excess_overrides)
        rows.append(series_features((b_t + excess) * np.exp(eps), dates))
    return pd.DataFrame(rows)


def compare_with_data(age, n_sim=100, seed=42, pandemic=False, df=None):
    """Tabela: cechy prawdziwego szeregu (obie płcie) vs mediana i p10-p90 z generatora."""
    df = load_stmf() if df is None else df
    real = get_series(df, 'b', age)
    data = series_features(real.to_numpy(), real.index, exclude_years=() if pandemic else PANDEMIC_YEARS)
    sim = scenario_features(SCENARIOS[age], n_sim=n_sim, seed=seed, pandemic=pandemic)
    table = pd.DataFrame({
        'dane': pd.Series(data),
        'generator (mediana)': sim.median(),
        'p10': sim.quantile(0.1),
        'p90': sim.quantile(0.9),
    })
    return table.rename(index=FEATURE_LABELS)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    calibrated = [k for k, s in SCENARIOS.items() if s.calibrated]
    parser.add_argument('ages', nargs='*', choices=calibrated, help='grupy wiekowe (domyślnie wszystkie)')
    parser.add_argument('--n-sim', type=int, default=100)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--pandemic', action='store_true', help='generator z pandemią, dane z latami 2020-2022')
    args = parser.parse_args()

    warnings.filterwarnings('ignore', category=RuntimeWarning)
    df = load_stmf()
    pd.set_option('display.width', 200)
    for age in args.ages or calibrated:
        table = compare_with_data(age, n_sim=args.n_sim, seed=args.seed, pandemic=args.pandemic, df=df)
        print(f'\n===== {SCENARIOS[age].label} ({"z pandemią" if args.pandemic else "bez pandemii"}) =====')
        print(table.round(3).to_string())


if __name__ == '__main__':
    main()
