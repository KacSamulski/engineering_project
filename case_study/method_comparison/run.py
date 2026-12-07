"""Porównanie metod: pełna siatka dekompozycja × filtr w trzech scenariuszach generatora.

Każda z 28 metod (4 dekompozycje × 6 filtrów + „Brak”, pipeline iteracyjny, 3 iteracje)
dostaje w danym scenariuszu dokładnie te same trajektorie z MonteCarloTester. Wyniki
(jeden wiersz na parę symulacja × metoda) trafiają do outputs/<scenariusz>.csv.gz,
a analizę robi analyze.py.

Obliczenia są dzielone na zadania po jednej metodzie. Każde zadanie tworzy własny
MonteCarloTester z tym samym ziarnem, więc generuje identyczne trajektorie (pipeline'y
nie korzystają z generatora liczb losowych). Zgodność sprawdza suma kontrolna szeregu
obserwowanego. Wynik nie zależy od liczby procesów.

Ziarno domyślne 2027 jest inne niż ziarno 2026, na którym w case study dobrano progi
MAD i histerezy oraz span sin-EWMA.

Uruchomienie (z katalogu głównego repozytorium):
    .venv/bin/python case_study/method_comparison/run.py
    .venv/bin/python case_study/method_comparison/run.py --n-sim 50 --scenarios S1_bez_pandemii
"""
import argparse
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scr.automated_analysis.metrics import (  # noqa: E402
    base_comp_metrics,
    baseline_estim_metrics,
    excess_estim_metrics,
)
from scr.automated_analysis.lc_generator import LCMonteCarloTester  # noqa: E402
from scr.automated_analysis.monte_carlo_tester import MonteCarloTester  # noqa: E402
from scr.estim_methods.iterative import DECOMPOSITIONS, IterativePipeline  # noqa: E402
from scr.estim_methods.outlier_filters import OUTLIER_FILTERS  # noqa: E402

OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
DEFAULT_SEED = 2027
DEFAULT_N_SIM = 500
N_ITER = 3
NO_FILTER = "Brak"

# Scenariusze: zmiany względem domyślnych ustawień generatora (aplikacja = wartości domyślne)
SCENARIOS = {
    # Domyślny generator skalibrowany na STMF POL: pandemia w ok. 80% trajektorii
    "S0_domyslny": dict(n=1383, egen={}),
    # Bez pandemii (generator skalibrowany na lata 2000-2019): ile kosztuje odporność
    "S1_bez_pandemii": dict(n=1383, egen={"p_pandemic": 0.0}),
    # 10 lat historii, pandemia zawsze: anomalie zajmują większą część szeregu
    "S2_krotka_historia": dict(n=520, egen={"p_pandemic": 1.0}),
    # Generator LC (Total, obie płcie; scr/automated_analysis/lc_generator.py): sezonowość
    # z profilu tygodniowego, epidemie zimą, upały latem, tło AR(2); pandemia jak w S0
    "S3_LC": dict(n=1383, generator="lc", egen={}),
    "S4_LC_bez_pandemii": dict(n=1383, generator="lc", egen={"p_pandemic": 0.0}),
}

METHODS = [(d, f) for d in DECOMPOSITIONS for f in [NO_FILTER, *OUTLIER_FILTERS]]


#region ===== metryki dodatkowe (okna) =====
# Liczone na bazie (pred = b_hat, true = b_t). Trafiają do grupy base_comp, w której
# tester dopuszcza NaN (np. okno pandemii w trajektorii bez pandemii).

def _rmse_on(pred, true, mask):
    if not np.any(mask):
        return np.nan
    return float(np.sqrt(np.mean((pred[mask] - true[mask]) ** 2)))


def rel_rmse(pred, true):
    """Względny RMSE bazy w % (kryterium z case study MAD i histerezy)."""
    return float(100 * np.sqrt(np.mean((pred / true - 1) ** 2)))


def rmse_pandemic(pred, true, pandemic_period=None):
    """RMSE bazy w okresie pandemii (NaN, gdy pandemii nie ma)."""
    mask = np.zeros(len(true), dtype=bool)
    if pandemic_period is not None:
        mask[pandemic_period[0]:pandemic_period[1] + 1] = True
    return _rmse_on(pred, true, mask)


def rmse_quiet(pred, true, excess_true=None):
    """RMSE bazy w tygodniach spokojnych: prawdziwy excess < 1% bazy."""
    if excess_true is None:
        return np.nan
    return _rmse_on(pred, true, np.asarray(excess_true) < 0.01 * true)


def rmse_edges(pred, true, edge=52):
    """RMSE bazy w pierwszym i ostatnim roku szeregu (efekty brzegowe)."""
    mask = np.zeros(len(true), dtype=bool)
    mask[:edge] = True
    mask[-edge:] = True
    return _rmse_on(pred, true, mask)


WINDOW_METRICS = [rel_rmse, rmse_pandemic, rmse_quiet, rmse_edges]
#endregion


def method_name(decomp: str, filt: str) -> str:
    return f"{decomp} | {filt}"


def make_tester(scenario: str, seed: int):
    """Tester dla scenariusza: generator domyślny albo generator LC."""
    cfg = SCENARIOS[scenario]
    if cfg.get("generator") == "lc":
        return LCMonteCarloTester(n=cfg["n"], seed=seed)
    return MonteCarloTester(bgen_kwargs={"n": cfg["n"]}, seed=seed)


def run_task(scenario: str, decomp: str, filt: str, n_sim: int, seed: int) -> pd.DataFrame:
    """Jedna metoda w jednym scenariuszu na n_sim trajektoriach."""
    cfg = SCENARIOS[scenario]
    pipeline = IterativePipeline(
        DECOMPOSITIONS[decomp],
        None if filt == NO_FILTER else OUTLIER_FILTERS[filt],
        n_iter=N_ITER,
        name=method_name(decomp, filt),
    )
    tester = make_tester(scenario, seed)
    t0 = time.perf_counter()
    df = tester.perform_test(
        n_simulations=n_sim,
        pipelines=[pipeline],
        baseline_estim_metrics=baseline_estim_metrics,
        excess_estim_metrics=excess_estim_metrics,
        base_comp_metrics=base_comp_metrics + WINDOW_METRICS,
        egen_gen_kwargs=cfg["egen"],
    )
    elapsed = time.perf_counter() - t0
    df.insert(0, "scenario", scenario)
    df.insert(3, "decomposition", decomp)
    df.insert(4, "filter", filt)
    df["y_checksum"] = [float(np.sum(tr["observed"])) for tr in tester.trajectories]
    df["task_seconds"] = elapsed
    return df


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--n-sim", type=int, default=DEFAULT_N_SIM, help="liczba trajektorii na scenariusz")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--scenarios", nargs="+", default=list(SCENARIOS), choices=list(SCENARIOS))
    parser.add_argument("--workers", type=int, default=os.cpu_count())
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(exist_ok=True)
    tasks = [(s, d, f) for s in args.scenarios for d, f in METHODS]
    print(f"{len(tasks)} zadań: {len(args.scenarios)} scenariusze × {len(METHODS)} metod, "
          f"{args.n_sim} trajektorii, ziarno {args.seed}, procesy: {args.workers}", flush=True)

    results = {s: [] for s in args.scenarios}
    t_start = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(run_task, s, d, f, args.n_sim, args.seed): (s, d, f) for s, d, f in tasks}
        for i, fut in enumerate(as_completed(futures), start=1):
            s, d, f = futures[fut]
            df = fut.result()
            results[s].append(df)
            print(f"[{i:3d}/{len(tasks)}] {s:20s} {method_name(d, f):30s} "
                  f"{df['task_seconds'].iloc[0]:6.1f} s", flush=True)

    for s, frames in results.items():
        df = pd.concat(frames, ignore_index=True)
        # Wszystkie metody muszą widzieć te same trajektorie
        n_distinct = df.groupby("simulation_id")["y_checksum"].nunique()
        if (n_distinct > 1).any():
            raise RuntimeError(f"{s}: różne trajektorie dla tej samej symulacji: {list(n_distinct[n_distinct > 1].index)}")
        df["seed"] = args.seed
        order = {method_name(d, f): i for i, (d, f) in enumerate(METHODS)}
        df = df.sort_values(["simulation_id", "pipeline"], key=lambda c: c.map(order) if c.name == "pipeline" else c)
        path = OUTPUT_DIR / f"{s}.csv.gz"
        df.to_csv(path, index=False)
        print(f"Zapisano {path.relative_to(REPO_ROOT)} ({len(df)} wierszy)")

    print(f"Czas całkowity: {time.perf_counter() - t_start:.0f} s")


if __name__ == "__main__":
    main()
