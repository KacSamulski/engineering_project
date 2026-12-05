"""Rysunki do dokumentacji. Uruchamiać z głównego katalogu repozytorium:

    python dokumentacja/wykresy.py

Pliki PNG trafiają do dokumentacja/img/.
"""
from datetime import date
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from scr.estim_methods.iterative import DECOMPOSITIONS, IterativePipeline
from scr.estim_methods.outlier_filters import OUTLIER_FILTERS

OUT_DIR = Path(__file__).parent / "img"
DATA = "#9a9a9a"
BLUE = "#257de0"
ORANGE = "#f47230"
TEXT = "#191919"
TEXT_SECONDARY = "#666666"

plt.rcParams.update({
    "figure.dpi": 150,
    "font.size": 10,
    "axes.edgecolor": "#cccccc",
    "axes.labelcolor": TEXT,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": "#ececec",
    "grid.linewidth": 0.8,
    "xtick.color": TEXT_SECONDARY,
    "ytick.color": TEXT_SECONDARY,
    "legend.frameon": False,
})


def load_series(sex: str = "b", col: str = "Total") -> pd.DataFrame:
    """Tygodniowy współczynnik zgonów w procentach, z datą poniedziałku tygodnia ISO."""
    df = pd.read_csv("data/POLstmfout.csv")
    rate_col = f"{col}.1"
    df = df[df["Sex"] == sex].sort_values(["Year", "Week"]).reset_index(drop=True)
    df["date"] = [pd.Timestamp(date.fromisocalendar(y, w, 1)) for y, w in zip(df["Year"], df["Week"])]
    df["rate"] = df[rate_col] * 100
    return df[["Year", "Week", "date", "rate"]]


def fig_linia_bazowa(df: pd.DataFrame) -> None:
    """Wprowadzenie: linia bazowa OLS bez filtra i z filtrem MAD na tle lat 2015–2023."""
    P = df["rate"].to_numpy(dtype=float)
    B_raw = IterativePipeline(DECOMPOSITIONS["OLS"], None).run(P)[0]
    B_mad = IterativePipeline(DECOMPOSITIONS["OLS"], OUTLIER_FILTERS["MAD"], n_iter=3).run(P)[0]

    sel = (df["Year"] >= 2015) & (df["Year"] <= 2023)
    x = df.loc[sel, "date"]

    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(x, P[sel], color=DATA, linewidth=1, label="Dane")
    ax.plot(x, B_raw[sel], color=ORANGE, linewidth=2, label="Linia bazowa bez filtra")
    ax.plot(x, B_mad[sel], color=BLUE, linewidth=2, label="Linia bazowa z filtrem")
    ax.set_ylabel("Współczynnik zgonów w skali roku [%]")
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "linia_bazowa_filtr.png")
    plt.close(fig)


def fig_szereg(df: pd.DataFrame) -> None:
    """Dane: współczynnik zgonów ogółem w całym dostępnym okresie."""
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.plot(df["date"], df["rate"], color=BLUE, linewidth=1)
    ax.set_ylabel("Współczynnik zgonów w skali roku [%]")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "wspolczynnik_zgonow.png")
    plt.close(fig)


if __name__ == "__main__":
    OUT_DIR.mkdir(exist_ok=True)
    series = load_series()
    fig_linia_bazowa(series)
    fig_szereg(series)
