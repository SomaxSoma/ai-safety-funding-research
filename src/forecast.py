"""2027 forecast with a backtest. Output: data/clean/backtest.csv, data/clean/forecast.csv.

Funded money (philanthropy + government) is forecast from its own history. Labs are an estimate built at a fixed
growth rate (src.aggregate.LAB_GROWTH), so they are grown at that rate, not forecast from themselves.

Each method predicts 1-3 years ahead from every origin year 2018-2023, and is scored against what happened.
The method with the lowest median absolute percent error makes the 2027 point forecast. The interval comes from
resampling the last five yearly log growth rates (bootstrap).

Usage: uv run python -m src.forecast
"""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from src.aggregate import LAB_GROWTH

CLEAN = Path("data/clean")
LAB = "AI labs internal (estimate)"
ORIGINS = range(2018, 2024)
HORIZONS = (1, 2, 3)
TARGET = 2027
DRAWS = 20_000
Method = Callable[[pd.Series, int], float]  # (history up to origin, horizon) -> prediction


def naive(h: pd.Series, k: int) -> float:  # noqa: ARG001 - same signature for every method
    return float(h.iloc[-1])


def cagr3(h: pd.Series, k: int) -> float:
    g = (h.iloc[-1] / h.iloc[-4]) ** (1 / 3)
    return float(h.iloc[-1] * g**k)


def loglinear(h: pd.Series, k: int) -> float:
    h = h[h > 0]  # low estimate is 0 in 2015
    slope, intercept = np.polyfit(h.index.to_numpy(), np.log(h.to_numpy()), 1)
    return float(np.exp(intercept + slope * (h.index[-1] + k)))


METHODS: dict[str, Method] = {"naive": naive, "cagr3": cagr3, "loglinear": loglinear}


@dataclass(frozen=True, slots=True)
class Score:
    method: str
    mdape: float  # median absolute percent error
    bias: float  # median signed percent error (negative = forecast too low)
    n: int


def backtest(y: pd.Series) -> tuple[pd.DataFrame, list[Score]]:
    rows = [
        {"method": m, "origin": o, "h": k, "pred": f(y.loc[:o], k), "actual": y.loc[o + k]}
        for m, f in METHODS.items()
        for o in ORIGINS
        for k in HORIZONS
        if o + k in y.index
    ]
    bt = pd.DataFrame(rows).assign(pct=lambda d: (d.pred - d.actual) / d.actual * 100)
    scores = [Score(str(m), float(g.pct.abs().median()), float(g.pct.median()), len(g)) for m, g in bt.groupby("method")]
    return bt, sorted(scores, key=lambda s: s.mdape)


def interval(y: pd.Series, rng: np.random.Generator) -> np.ndarray:
    growth = np.diff(np.log(y.loc[TARGET - 6 :].to_numpy()))
    return float(y.iloc[-1]) * np.exp(rng.choice(growth, DRAWS))


def main() -> None:
    a = pd.read_csv(CLEAN / "annual.csv")
    a = a[a.view == "committed"]
    funded = a[a.group != LAB].groupby("year")[["low", "central", "high"]].sum()
    lab_next = a[(a.group == LAB) & (a.year == TARGET - 1)][["low", "central", "high"]].sum() * LAB_GROWTH

    bt, scores = backtest(funded.central)
    bt.to_csv(CLEAN / "backtest.csv", index=False)
    for s in scores:
        print(f"{s.method:10s} MdAPE {s.mdape:6.1f}%  bias {s.bias:+6.1f}%  n={s.n}")
    best = METHODS[scores[0].method]

    rng = np.random.default_rng(2027)
    out = []
    for est in ("low", "central", "high"):
        y = funded[est]
        draws = interval(y, rng)
        point = best(y, TARGET - int(y.index[-1]))
        out.append(
            {
                "estimate": est,
                "funded_2026": y.iloc[-1],
                "funded_2027_point": point,
                "funded_2027_p10": np.percentile(draws, 10),
                "funded_2027_p50": np.percentile(draws, 50),
                "funded_2027_p90": np.percentile(draws, 90),
                "labs_2027": lab_next[est],
                "total_2027_point": point + lab_next[est],
                "method": scores[0].method,
            }
        )
    fc = pd.DataFrame(out)
    fc.to_csv(CLEAN / "forecast.csv", index=False)
    print(fc.set_index("estimate").drop(columns="method").div(1e6).round(0).to_string())


if __name__ == "__main__":
    main()
