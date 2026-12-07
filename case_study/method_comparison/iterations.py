"""Wrażliwość wyników na liczbę iteracji pipeline'u: n_iter = 1, 3, 6, 10.

24 metody z filtrem (4 dekompozycje × 6 filtrów; metody „Brak” nie mają pętli)
w tych samych trzech scenariuszach i na tych samych trajektoriach co run.py
(to samo ziarno). Poza metrykami zapisuje, ile przebiegów pętla faktycznie wykonała
i czy zbiór outlierów przestał się zmieniać przed limitem (zbieżność).

Wyniki:
  outputs/iterations_<scenariusz>.csv.gz - surowe wyniki,
  outputs/iterations_summary.md          - tabele,
  outputs/iterations_<scenariusz>.png    - RMSE w funkcji n_iter.

Uruchomienie (z katalogu głównego repozytorium):
    .venv/bin/python case_study/method_comparison/iterations.py              # obliczenia + analiza
    .venv/bin/python case_study/method_comparison/iterations.py --analyze-only
"""
import argparse
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

from run import (  # noqa: E402  (run.py dodaje katalog repozytorium do sys.path)
    DEFAULT_N_SIM,
    DEFAULT_SEED,
    OUTPUT_DIR,
    REPO_ROOT,
    SCENARIOS,
    WINDOW_METRICS,
    method_name,
)
from analyze import md_table  # noqa: E402
from scr.automated_analysis.metrics import (  # noqa: E402
    base_comp_metrics,
    baseline_estim_metrics,
    excess_estim_metrics,
)
from scr.automated_analysis.monte_carlo_tester import MonteCarloTester  # noqa: E402
from scr.estim_methods.iterative import DECOMPOSITIONS, IterativePipeline  # noqa: E402
from scr.estim_methods.outlier_filters import OUTLIER_FILTERS  # noqa: E402

N_ITERS = [1, 3, 6, 10]
BASE_N_ITER = 3            # wartość używana w run.py i w aplikacji
METHODS = [(d, f) for d in DECOMPOSITIONS for f in OUTLIER_FILTERS]
PER_100K = 1e5


class RecordingPipeline(IterativePipeline):
    """Pipeline iteracyjny, który zapamiętuje diagnostykę pętli z każdego wywołania."""

    def __post_init__(self):
        super().__post_init__()
        self.history = []

    def get_B_pred(self, data):
        B, _ = self.run(data)
        self.history.append(self.last_run_info)
        return B


def run_task(scenario: str, decomp: str, filt: str, n_iter: int, n_sim: int, seed: int) -> pd.DataFrame:
    cfg = SCENARIOS[scenario]
    pipeline = RecordingPipeline(DECOMPOSITIONS[decomp], OUTLIER_FILTERS[filt], n_iter=n_iter,
                                 name=method_name(decomp, filt))
    tester = MonteCarloTester(bgen_kwargs={"n": cfg["n"]}, seed=seed)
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
    df.insert(5, "n_iter", n_iter)
    df["iterations_used"] = [h["iterations"] for h in pipeline.history]
    df["converged"] = [h["converged"] for h in pipeline.history]
    df["y_checksum"] = [float(np.sum(tr["observed"])) for tr in tester.trajectories]
    df["task_seconds"] = elapsed
    return df


def compute(args):
    tasks = [(s, d, f, k) for s in args.scenarios for d, f in METHODS for k in N_ITERS]
    # najdłuższe zadania najpierw (Robust OLS, dużo iteracji) - lepsze wykorzystanie procesów
    tasks.sort(key=lambda t: (t[1] == "Robust OLS", t[3]), reverse=True)
    print(f"{len(tasks)} zadań: {len(args.scenarios)} scenariusze × {len(METHODS)} metod × n_iter {N_ITERS}, "
          f"{args.n_sim} trajektorii, ziarno {args.seed}, procesy: {args.workers}", flush=True)
    results = {s: [] for s in args.scenarios}
    t_start = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(run_task, s, d, f, k, args.n_sim, args.seed): (s, d, f, k) for s, d, f, k in tasks}
        for i, fut in enumerate(as_completed(futures), start=1):
            s, d, f, k = futures[fut]
            df = fut.result()
            results[s].append(df)
            print(f"[{i:3d}/{len(tasks)}] {s:20s} {method_name(d, f):30s} n_iter={k:2d} "
                  f"{df['task_seconds'].iloc[0]:6.1f} s", flush=True)
    for s, frames in results.items():
        df = pd.concat(frames, ignore_index=True)
        n_distinct = df.groupby("simulation_id")["y_checksum"].nunique()
        if (n_distinct > 1).any():
            raise RuntimeError(f"{s}: różne trajektorie dla tej samej symulacji")
        df["seed"] = args.seed
        path = OUTPUT_DIR / f"iterations_{s}.csv.gz"
        df.sort_values(["simulation_id", "decomposition", "filter", "n_iter"]).to_csv(path, index=False)
        print(f"Zapisano {path.relative_to(REPO_ROOT)} ({len(df)} wierszy)")
    print(f"Czas całkowity: {time.perf_counter() - t_start:.0f} s")


#region ===== analiza =====
def ordered(df, col, values):
    return [v for v in values if v in set(df[col])]


def delta_vs_base(df: pd.DataFrame, metric: str) -> pd.DataFrame:
    """Sparowana zmiana metryki względem n_iter = 3: średnia i półszerokość 95% CI (na 100 tys.)."""
    w = df.pivot_table(index=["pipeline", "simulation_id"], columns="n_iter", values=metric)
    rows = {}
    for p, g in w.groupby(level="pipeline"):
        row = {}
        for k in N_ITERS:
            if k == BASE_N_ITER:
                continue
            d = (g[k] - g[BASE_N_ITER]) * PER_100K
            half = stats.t.ppf(0.975, len(d) - 1) * d.std() / np.sqrt(len(d))
            row[f"Δ n_iter={k}"] = d.mean()
            row[f"± 95% CI ({k})"] = half
        rows[p] = row
    return pd.DataFrame(rows).T


def plot(df: pd.DataFrame, title: str, path: Path):
    decomps = ordered(df, "decomposition", list(DECOMPOSITIONS))
    filters = ordered(df, "filter", list(OUTLIER_FILTERS))
    m = df.groupby(["decomposition", "filter", "n_iter"])["baseline_rmse"].mean() * PER_100K
    fig, axes = plt.subplots(1, len(decomps), figsize=(4.2 * len(decomps), 4), sharey=True)
    for ax, d in zip(np.atleast_1d(axes), decomps):
        for f in filters:
            s = m.loc[(d, f)]
            ax.plot(s.index, s.values, marker="o", label=f)
        ax.set_title(d)
        ax.set_xticks(N_ITERS)
        ax.set_xlabel("n_iter (maks. liczba iteracji)")
        ax.grid(alpha=0.3)
    np.atleast_1d(axes)[0].set_ylabel("RMSE bazy [na 100 tys.]")
    np.atleast_1d(axes)[-1].legend(fontsize=8)
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def analyze(scenarios):
    lines = ["# Wrażliwość na liczbę iteracji pipeline'u", "",
             f"n_iter = {N_ITERS} (maksymalna liczba przebiegów; pętla kończy się wcześniej, gdy zbiór outlierów "
             f"się nie zmienia). Odniesienie: n_iter = {BASE_N_ITER}, jak w run.py i w aplikacji. "
             "RMSE na 100 tys. Δ to sparowana zmiana średniego RMSE względem n_iter = 3 "
             "(ujemna = więcej/mniej iteracji poprawia bazę), z półszerokością 95% przedziału ufności.", ""]
    for s in scenarios:
        path = OUTPUT_DIR / f"iterations_{s}.csv.gz"
        if not path.exists():
            continue
        df = pd.read_csv(path)
        order = [method_name(d, f) for d, f in METHODS]
        n_sim = df["simulation_id"].nunique()
        lines += [f"## {s}", "", f"Trajektorii: {n_sim}.", ""]

        rmse = (df.groupby(["pipeline", "n_iter"])["baseline_rmse"].mean() * PER_100K).unstack("n_iter")
        rmse = rmse.reindex(order)
        rmse.columns = [f"RMSE n_iter={k}" for k in rmse.columns]
        delta = delta_vs_base(df, "baseline_rmse").reindex(order)
        lines += ["### RMSE bazy i zmiana względem n_iter = 3", "",
                  md_table(rmse.join(delta).rename_axis("metoda"), digits=2), ""]

        exc = df.groupby(["pipeline", "n_iter"])["excess_cum_excess_rel_error"].mean().unstack("n_iter").reindex(order)
        exc.columns = [f"n_iter={k}" for k in exc.columns]
        lines += ["### Błąd skumulowanej nadwyżki [%]", "", md_table(exc.rename_axis("metoda"), digits=2), ""]

        conv = df.groupby(["pipeline", "n_iter"]).agg(
            it=("iterations_used", "mean"), conv=("converged", "mean")).unstack("n_iter").reindex(order)
        conv_tab = pd.DataFrame(index=conv.index)
        for k in N_ITERS:
            conv_tab[f"śr. iteracji (limit {k})"] = conv[("it", k)]
        for k in N_ITERS:
            conv_tab[f"% zbieżnych (limit {k})"] = 100 * conv[("conv", k)]
        lines += ["### Zbieżność pętli", "",
                  "Średnia liczba wykonanych przebiegów i odsetek trajektorii, w których zbiór outlierów "
                  "przestał się zmieniać przed osiągnięciem limitu.", "",
                  md_table(conv_tab.rename_axis("metoda"), digits=1), ""]

        # Ranking metod przy każdym n_iter (średnie RMSE) i jego stabilność
        ranks = (df.groupby(["n_iter", "pipeline"])["baseline_rmse"].mean().unstack("n_iter")).rank()
        tau = {k: stats.kendalltau(ranks[BASE_N_ITER], ranks[k]).statistic for k in N_ITERS}
        top = pd.DataFrame({f"n_iter={k}": list(ranks[k].sort_values().index[:5]) for k in N_ITERS},
                           index=range(1, 6))
        lines += ["### Ranking metod (średnie RMSE)", "",
                  "Tau Kendalla względem rankingu przy n_iter = 3: "
                  + ", ".join(f"n_iter={k}: {tau[k]:.2f}" for k in N_ITERS if k != BASE_N_ITER) + ".", "",
                  md_table(top.rename_axis("miejsce")), ""]

        sec =(df.drop_duplicates(["pipeline", "n_iter"]).groupby("n_iter")["task_seconds"].sum() / n_sim * 1000)
        lines += ["Łączny czas wszystkich 24 metod na trajektorię [ms] (orientacyjnie, obliczenia równoległe): "
                  + ", ".join(f"n_iter={k}: {v:.0f}" for k, v in sec.items()) + ".", ""]

        plot(df, s, OUTPUT_DIR / f"iterations_{s}.png")

    (OUTPUT_DIR / "iterations_summary.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Zapisano {OUTPUT_DIR / 'iterations_summary.md'}")
#endregion


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--n-sim", type=int, default=DEFAULT_N_SIM)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--scenarios", nargs="+", default=list(SCENARIOS), choices=list(SCENARIOS))
    parser.add_argument("--workers", type=int, default=os.cpu_count())
    parser.add_argument("--analyze-only", action="store_true", help="tylko analiza istniejących wyników")
    args = parser.parse_args()
    OUTPUT_DIR.mkdir(exist_ok=True)
    if not args.analyze_only:
        compute(args)
    analyze(args.scenarios)


if __name__ == "__main__":
    main()
