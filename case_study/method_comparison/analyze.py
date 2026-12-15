"""Analiza wyników run.py: rankingi, testy, mapy dekompozycja × filtr.

Czyta outputs/<scenariusz>.csv.gz i zapisuje:
  outputs/summary.md           - wszystkie tabele (do przeglądania i do pracy),
  outputs/ranking_<grupa>.csv  - pełna tabela rankingu wg RMSE dla każdej grupy trajektorii,
  outputs/ranking_multi_<grupa>.csv - ranking wielokryterialny,
  outputs/heatmap_<scen.>.png  - mapy 4 × 7: RMSE bazy i błąd skumulowanej nadwyżki.

Grupy trajektorii: każdy scenariusz osobno, a S0 dodatkowo w podziale na trajektorie
z pandemią i bez niej.

Kryterium wyboru najlepszej metody jest wielokryterialne (MULTI_CRITERIA): w każdej
symulacji metody są szeregowane osobno według czterech metryk - RMSE bazy, |błąd
skumulowanej nadwyżki| w oknie anomalii, RMSE w spokojnych tygodniach i RMSE na brzegach
szeregu - a wynikiem symulacji jest średnia z tych czterech rang. Najlepsza metoda ma
najmniejszą średnią tej wielkości po symulacjach. Rankingi według samego RMSE zostają
jako szczegółowe tabele.

Porównanie jest sparowane (każda metoda dostaje te same trajektorie), więc:
  - ranga: miejsce metody w każdej symulacji, uśrednione,
  - test Friedmana: czy metody w ogóle się różnią,
  - różnica krytyczna Nemenyiego (Demšar 2006): metody, których średnia ranga różni się
    od najlepszej o mniej niż CD, są od niej statystycznie nierozróżnialne,
  - test Wilcoxona (par) każdej metody z najlepszą, z poprawką Holma.

Model generatora (--model, jak w run.py): model_domyslny czyta i zapisuje w outputs/,
model_domyslny_2 i _3 w outputs/model_domyslny_N/.

Uruchomienie (z katalogu głównego repozytorium):
    .venv/bin/python case_study/method_comparison/analyze.py
    .venv/bin/python case_study/method_comparison/analyze.py --model model_domyslny_2
"""
import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
SCENARIOS = ["S0_domyslny", "S1_bez_pandemii", "S2_krotka_historia"]
REFERENCE = "OLS | Brak"
PRIMARY = "baseline_rmse"   # metryka główna rankingu
ALPHA = 0.05
PER_100K = 1e5

# kolumna -> (etykieta, mnożnik do wyświetlania, kierunek 'lepiej')
METRICS = {
    "baseline_rmse": ("RMSE bazy /100k", PER_100K, "min"),
    "baseline_bias": ("bias /100k", PER_100K, "zero"),
    "baseline_comp_rel_rmse": ("wzgl. RMSE %", 1, "min"),
    "excess_cum_excess_rel_error": ("błąd skum. nadwyżki %", 1, "zero"),
    "baseline_comp_skill_score": ("skill vs OLS", 1, "max"),
    "baseline_comp_rmse_pandemic": ("RMSE pandemia /100k", PER_100K, "min"),
    "baseline_comp_rmse_quiet": ("RMSE spokojne /100k", PER_100K, "min"),
    "baseline_comp_rmse_edges": ("RMSE brzegi /100k", PER_100K, "min"),
}


# Ranking wielokryterialny: kolumna -> (etykieta, czy brać wartość bezwzględną)
MULTI_CRITERIA = {
    "baseline_rmse": ("RMSE bazy", False),                                   # ogólna dokładność bazy
    "excess_cum_excess_rel_error": ("|błąd skum. nadwyżki|", True),          # nadwyżka w oknie anomalii
    "baseline_comp_rmse_quiet": ("RMSE spokojne", False),                    # koszt filtra bez anomalii
    "baseline_comp_rmse_edges": ("RMSE brzegi", False),                      # ostatni rok - użycie praktyczne
}


#region ===== pomocnicze =====
def fmt(v, digits=1):
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return "—"
    if isinstance(v, (int, np.integer)):
        return str(v)
    if isinstance(v, (float, np.floating)):
        return f"{v:.{digits}f}"
    return str(v)


def md_table(df: pd.DataFrame, digits=1, index=True) -> str:
    """Tabela markdown bez zależności od tabulate."""
    d = df.reset_index() if index else df

    def cell(v):  # "|" w nazwach metod (np. "OLS | MAD") rozbijałby kolumny
        return fmt(v, digits).replace("|", "\\|")

    head = "| " + " | ".join(str(c).replace("|", "\\|") for c in d.columns) + " |"
    sep = "|" + "|".join("---" for _ in d.columns) + "|"
    rows = ["| " + " | ".join(cell(v) for v in row) + " |" for row in d.itertuples(index=False)]
    return "\n".join([head, sep, *rows])


def holm(pvals: pd.Series) -> pd.Series:
    """Poprawka Holma-Bonferroniego (p skorygowane, monotoniczne)."""
    p = pvals.dropna().sort_values()
    m = len(p)
    adj = np.maximum.accumulate((m - np.arange(m)) * p.to_numpy())
    return pd.Series(np.minimum(adj, 1.0), index=p.index).reindex(pvals.index)


def wide(df: pd.DataFrame, metric: str) -> pd.DataFrame:
    """Tabela symulacja × metoda dla jednej metryki (kolejność metod jak w danych)."""
    order = list(dict.fromkeys(df["pipeline"]))
    return df.pivot(index="simulation_id", columns="pipeline", values=metric)[order]
#endregion


def ranking(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Pełna tabela rankingu jednej grupy trajektorii i statystyki testów."""
    w = wide(df, PRIMARY)
    n, k = w.shape
    ranks = w.rank(axis=1, method="average")
    mean_rank = ranks.mean()
    best = mean_rank.idxmin()

    friedman = stats.friedmanchisquare(*[w[c] for c in w.columns])
    q = stats.studentized_range.ppf(1 - ALPHA, k, np.inf) / np.sqrt(2)
    cd = q * np.sqrt(k * (k + 1) / (6 * n))

    diff = w.sub(w[best], axis=0)            # > 0: metoda gorsza od najlepszej
    p_raw = pd.Series({c: (stats.wilcoxon(diff[c]).pvalue if c != best else np.nan) for c in w.columns})
    p_holm = holm(p_raw)

    out = pd.DataFrame(index=w.columns)
    out["dekompozycja"] = df.drop_duplicates("pipeline").set_index("pipeline").loc[w.columns, "decomposition"]
    out["filtr"] = df.drop_duplicates("pipeline").set_index("pipeline").loc[w.columns, "filter"]
    out["średnia ranga"] = mean_rank
    out["% wygranych"] = 100 * (ranks == 1).mean()
    out["≈ najlepsza (Nemenyi)"] = np.where(mean_rank - mean_rank[best] < cd, "tak", "")
    out["p Holm vs najlepsza"] = p_holm
    se = diff.std() / np.sqrt(n)
    out["Δ RMSE vs najlepsza /100k"] = diff.mean() * PER_100K
    out["Δ 95% CI ±"] = stats.t.ppf(0.975, n - 1) * se * PER_100K

    g = df.groupby("pipeline")
    for col, (label, scale, goal) in METRICS.items():
        out[label] = g[col].mean().reindex(w.columns) * scale
        if goal == "zero":
            out[f"|{label}|"] = g[col].apply(lambda s: s.abs().mean()).reindex(w.columns) * scale
    out[f"{METRICS[PRIMARY][0]} mediana"] = g[PRIMARY].median().reindex(w.columns) * PER_100K
    out["ms / trajektorię"] = (g["task_seconds"].first() / df["simulation_id"].nunique() * 1000).reindex(w.columns)

    out = out.sort_values("średnia ranga")
    info = dict(n=n, k=k, best=best, cd=cd, friedman_stat=friedman.statistic, friedman_p=friedman.pvalue)
    return out, info


def multi_ranking(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Ranking wielokryterialny: średnia z rang w czterech metrykach (MULTI_CRITERIA).

    W każdej symulacji metody dostają rangę w każdej metryce (1 = najlepsza), a wynikiem
    symulacji jest średnia tych rang. Test Friedmana i różnica krytyczna Nemenyiego
    liczone są na rangach tego wyniku w symulacjach.
    """
    order = list(dict.fromkeys(df["pipeline"]))
    per_metric = {}
    for col, (label, absolute) in MULTI_CRITERIA.items():
        w = df.pivot(index="simulation_id", columns="pipeline", values=col)[order]
        if absolute:
            w = w.abs()
        per_metric[label] = w.rank(axis=1, method="average")
    composite = sum(per_metric.values()) / len(per_metric)        # symulacja × metoda
    composite = composite.dropna(how="any")                          # symulacje z kompletem metryk
    n, k = composite.shape
    comp_rank = composite.rank(axis=1, method="average")
    mean_rank = comp_rank.mean()
    best = mean_rank.idxmin()
    friedman = stats.friedmanchisquare(*[composite[c] for c in composite.columns])
    cd = stats.studentized_range.ppf(1 - ALPHA, k, np.inf) / np.sqrt(2) * np.sqrt(k * (k + 1) / (6 * n))

    out = pd.DataFrame(index=order)
    out["średnia rang (kryterium)"] = composite.mean()
    out["ranga wyniku"] = mean_rank
    out["≈ najlepsza (Nemenyi)"] = np.where(mean_rank - mean_rank[best] < cd, "tak", "")
    for label, r in per_metric.items():
        out[f"ranga: {label}"] = r.loc[composite.index].mean()
    out["miejsce wg RMSE"] = out["ranga: RMSE bazy"].rank(method="min").astype(int)
    out = out.sort_values("ranga wyniku")
    out.insert(0, "miejsce", np.arange(1, len(out) + 1))
    return out, dict(n=n, k=k, best=best, cd=cd, friedman_stat=friedman.statistic, friedman_p=friedman.pvalue)


def filter_effect(df: pd.DataFrame) -> pd.DataFrame:
    """Zmiana średniego RMSE (%) względem tej samej dekompozycji bez filtra: filtr × dekompozycja."""
    m = df.groupby(["decomposition", "filter"])[PRIMARY].mean().unstack("decomposition")
    decomp_order = list(dict.fromkeys(df["decomposition"]))
    filter_order = list(dict.fromkeys(df["filter"]))
    m = m.loc[filter_order, decomp_order]
    return 100 * (m / m.loc["Brak"] - 1)


def heatmaps(df: pd.DataFrame, title: str, path: Path):
    decomp_order = list(dict.fromkeys(df["decomposition"]))
    filter_order = list(dict.fromkeys(df["filter"]))
    panels = [
        (PRIMARY, "RMSE bazy [na 100 tys.]", PER_100K, "viridis_r", False),
        ("excess_cum_excess_rel_error", "błąd skumulowanej nadwyżki [%]", 1, "RdBu", True),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(15, 4.8))
    for ax, (col, label, scale, cmap, centered) in zip(axes, panels):
        m = df.groupby(["decomposition", "filter"])[col].mean().unstack("filter").loc[decomp_order, filter_order] * scale
        vmax = np.nanmax(np.abs(m.values)) if centered else None
        im = ax.imshow(m.values, cmap=cmap, aspect="auto",
                       vmin=-vmax if centered else None, vmax=vmax)
        ax.set_xticks(range(len(filter_order)), filter_order, rotation=30, ha="right")
        ax.set_yticks(range(len(decomp_order)), decomp_order)
        lo, hi = np.nanmin(m.values), np.nanmax(m.values)
        for i in range(m.shape[0]):
            for j in range(m.shape[1]):
                v = m.values[i, j]
                dark = abs(v) > 0.6 * vmax if centered else v > lo + 0.5 * (hi - lo)
                ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=8,
                        color="white" if dark else "black")
        ax.set_title(label)
        fig.colorbar(im, ax=ax, shrink=0.85)
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    global OUTPUT_DIR
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", default="model_domyslny", choices=["model_domyslny", "model_domyslny_2", "model_domyslny_3"])
    model = parser.parse_args().model
    if model != "model_domyslny":
        OUTPUT_DIR = OUTPUT_DIR / model
    data = {s: pd.read_csv(OUTPUT_DIR / f"{s}.csv.gz") for s in SCENARIOS if (OUTPUT_DIR / f"{s}.csv.gz").exists()}
    if not data:
        raise SystemExit("Brak wyników - najpierw uruchom run.py")

    groups = {}
    for s, df in data.items():
        groups[s] = df
        if s == "S0_domyslny" and df["pandemic"].any() and (~df["pandemic"]).any():
            groups["S0_domyslny / z pandemią"] = df[df["pandemic"]]
            groups["S0_domyslny / bez pandemii"] = df[~df["pandemic"]]

    lines = ["# Porównanie metod – wyniki Monte Carlo", "", f"Model generatora: `{model}`.", ""]
    first = next(iter(data.values()))
    lines += [
        f"Ziarno: {int(first['seed'].iloc[0])}. Kryterium wyboru najlepszej metody: ranking wielokryterialny "
        "(średnia z rang w czterech metrykach: RMSE bazy, |błąd skumulowanej nadwyżki| w oknie anomalii, "
        "RMSE w spokojnych tygodniach, RMSE na brzegach). Tabele w sekcjach scenariuszy szeregują metody "
        "według samego RMSE bazy. "
        f"Metod: {first['pipeline'].nunique()} (pipeline iteracyjny, 3 iteracje). "
        "Wartości bezwzględne na 100 tys. osób (roczny współczynnik zgonów). "
        "Kolumny |…| to średnia wartości bezwzględnej metryk ze znakiem. "
        "„≈ najlepsza”: średnia ranga różni się od najlepszej o mniej niż różnica krytyczna Nemenyiego (α = 0,05). "
        "Czas na trajektorię zmierzony przy obliczeniach równoległych – orientacyjny.",
        "",
    ]

    multi_tables = {}
    winners = {}
    lines += ["## Ranking wielokryterialny", "",
              "W każdej symulacji metody są szeregowane osobno według każdej z czterech metryk, a wynikiem "
              "symulacji jest średnia tych rang. „średnia rang (kryterium)” to średnia tego wyniku po "
              "symulacjach, „ranga wyniku” – średnie miejsce metody według niego (na tej wielkości liczone są "
              "test Friedmana i różnica krytyczna Nemenyiego). Kolumny „ranga: …” pokazują średnie miejsce "
              "w poszczególnych metrykach (1 = najlepsza z 28).", ""]
    for g, df in groups.items():
        mt, minfo = multi_ranking(df)
        multi_tables[g] = mt
        mt.to_csv(OUTPUT_DIR / f"ranking_multi_{g.replace(' / ', '_').replace(' ', '_')}.csv")
        winners[g] = {"najlepsza (wielokryterialnie)": minfo["best"],
                      "≈ najlepsza (Nemenyi)": ", ".join(i for i in mt.index[mt["≈ najlepsza (Nemenyi)"] == "tak"]
                                                         if i != minfo["best"]) or "—",
                      "najlepsza wg RMSE": mt["ranga: RMSE bazy"].idxmin()}
        lines += [f"### {g}", "",
                  f"Trajektorii z kompletem metryk: {minfo['n']}. Test Friedmana: χ² = {minfo['friedman_stat']:.0f}, "
                  f"p = {minfo['friedman_p']:.1e}. Różnica krytyczna Nemenyiego: {minfo['cd']:.2f}. "
                  f"Najlepsza metoda: **{minfo['best']}**.", "",
                  md_table(mt.head(10).rename_axis("metoda"), digits=2), ""]
    lines[lines.index("## Ranking wielokryterialny") + 1:lines.index("## Ranking wielokryterialny") + 1] = [
        "", "Najlepsze metody w każdej grupie trajektorii:", "",
        md_table(pd.DataFrame(winners).T.rename_axis("grupa")), ""]

    lines += ["## Rankingi według RMSE bazy", ""]
    rank_tables = {}
    summary_cols = ["średnia ranga", "% wygranych", "≈ najlepsza (Nemenyi)", "p Holm vs najlepsza",
                    "RMSE bazy /100k", "Δ RMSE vs najlepsza /100k", "Δ 95% CI ±", "bias /100k",
                    "wzgl. RMSE %", "błąd skum. nadwyżki %", "skill vs OLS",
                    "RMSE pandemia /100k", "RMSE spokojne /100k", "RMSE brzegi /100k", "ms / trajektorię"]
    for g, df in groups.items():
        table, info = ranking(df)
        rank_tables[g] = table
        table.to_csv(OUTPUT_DIR / f"ranking_{g.replace(' / ', '_').replace(' ', '_')}.csv")
        lines += [
            f"### {g} (RMSE)",
            "",
            f"Trajektorii: {info['n']}. Test Friedmana: χ² = {info['friedman_stat']:.0f}, p = {info['friedman_p']:.1e}. "
            f"Różnica krytyczna Nemenyiego: {info['cd']:.2f}. Najlepsza metoda: **{info['best']}**.",
            "",
            md_table(table[summary_cols].rename_axis("metoda"), digits=2),
            "",
        ]

    lines += ["## Wpływ filtra: zmiana średniego RMSE względem tej samej dekompozycji bez filtra [%]", "",
              "Wartości ujemne: filtr poprawia bazę, dodatnie: pogarsza. S1 pokazuje koszt odporności, "
              "gdy dużych anomalii nie ma.", ""]
    for s, df in data.items():
        lines += [f"### {s}", "", md_table(filter_effect(df).rename_axis("filtr"), digits=1), ""]

    lines += ["## Średnie RMSE bazy [na 100 tys.]: dekompozycja × filtr", ""]
    for s, df in data.items():
        decomp_order = list(dict.fromkeys(df["decomposition"]))
        filter_order = list(dict.fromkeys(df["filter"]))
        m = df.groupby(["decomposition", "filter"])[PRIMARY].mean().unstack("filter").loc[decomp_order, filter_order]
        m["średnio"] = m.mean(axis=1)
        m.loc["średnio"] = m.mean()
        lines += [f"### {s}", "", md_table((m * PER_100K).rename_axis("dekompozycja"), digits=1), ""]
        heatmaps(df, s, OUTPUT_DIR / f"heatmap_{s}.png")

    # Stabilność rankingu między scenariuszami (tau Kendalla na średnich rangach)
    names = list(data)
    if len(names) > 1:
        tau = pd.DataFrame(index=names, columns=names, dtype=float)
        for a in names:
            for b in names:
                ra, rb = rank_tables[a]["średnia ranga"], rank_tables[b]["średnia ranga"].reindex(rank_tables[a].index)
                tau.loc[a, b] = stats.kendalltau(ra, rb).statistic
        top = pd.DataFrame({s: list(rank_tables[s].index[:5]) for s in names}, index=range(1, 6))
        tau_m = pd.DataFrame(index=names, columns=names, dtype=float)
        for a in names:
            for b in names:
                ra = multi_tables[a]["ranga wyniku"]
                tau_m.loc[a, b] = stats.kendalltau(ra, multi_tables[b]["ranga wyniku"].reindex(ra.index)).statistic
        top_m = pd.DataFrame({s: list(multi_tables[s].index[:5]) for s in names}, index=range(1, 6))
        lines += ["## Stabilność rankingu między scenariuszami", "",
                  "### Ranking wielokryterialny", "",
                  "Tau Kendalla między rankingami metod (1 = ten sam porządek).", "",
                  md_table(tau_m.rename_axis("scenariusz"), digits=2), "",
                  "Pięć najlepszych metod w każdym scenariuszu:", "",
                  md_table(top_m.rename_axis("miejsce")), "",
                  "### Ranking według RMSE bazy", "",
                  md_table(tau.rename_axis("scenariusz"), digits=2), "",
                  md_table(top.rename_axis("miejsce")), ""]

    (OUTPUT_DIR / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Zapisano {OUTPUT_DIR / 'summary.md'}")


if __name__ == "__main__":
    main()
