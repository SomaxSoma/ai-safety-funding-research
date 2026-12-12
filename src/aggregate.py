"""Yearly AI safety money, US + UK funders, in constant 2025 USD. Output: data/clean/annual.csv.

Two views of the same money:
  committed  - full grant amount in the award year (how funders report; comparable to CG self-reports)
  disbursed  - multi-year grants spread evenly over their years (closer to money spent per year)

Three estimates from the taxonomy score: low = score 3, central = score >= 2, high = score >= 1.

Usage: uv run python -m src.aggregate
"""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import pandas as pd

from src.taxonomy import MIN_SCORE, Estimate

RAW = Path("data/raw")
CLEAN = Path("data/clean")
YEARS = range(2015, 2027)
BASE_YEAR = 2025
View = Literal["committed", "disbursed"]
ESTIMATES: tuple[Estimate, ...] = ("low", "central", "high")
WORDS = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "twenty": 20}

# Coefficient Giving self-reported commitments to technical AI safety, security and fieldbuilding (USD, nominal).
# Source: data/raw/docs/cg_urgently_scaling_2026.html. 2026 = "on track to commit over $1 billion".
CG_SELF_REPORT = {2024: 168e6, 2025: 351e6, 2026: 1000e6}

# Grants in the data explain 59% of contributions that 13 safety nonprofits report on their 990s (33 org-years,
# data/clean/validation_990.csv). The rest comes from donors with no public grant records. High estimate only.
DATA_COVERAGE_OF_990 = 0.59
# Lab-internal safety spend, 2025 (USD). No lab publishes it, so it is headcount x loaded cost, with stated assumptions.
# Headcount: McAleese "AI Safety Field Growth Analysis 2025" (dedicated teams only, author says undercount):
#   Anthropic 40, Google DeepMind 30 + 10 governance, OpenAI 15 + 10 governance, Meta 5 = 110.
#   Central x2 and high x4 cover safeguards, red-team, alignment-science and policy staff outside "dedicated" teams (assumption).
# Cost: base pay = median DOL H-1B filing for "Member of Technical Staff" at Anthropic and OpenAI, $300k (data/clean/h1b.csv).
#   Loaded multiplier 1.4 (benefits, tax, office) / 2.0 (plus equity) / 3.5 (plus equity at current valuations and compute).
# Earlier years: scaled back at 21%/yr, the census growth rate of technical safety FTEs.
LAB_FTE_2025 = 110
LAB_BASE_PAY = 300_000
LAB_CASES: dict[Estimate, tuple[float, float]] = {"low": (1, 1.4), "central": (2, 2.0), "high": (4, 3.5)}
LAB_GROWTH = 1.21

PHILANTHROPY = (
    "Coefficient Giving",
    "SFF (Jaan Tallinn and others)",
    "EA Funds (LTFF)",
    "EA Funds (other)",
    "Future of Life Institute",
)


@dataclass(frozen=True, slots=True)
class Prices:
    cpi: dict[int, float]  # annual mean CPI-U
    usd_per_gbp: dict[int, float]

    def real_usd(self, amount: float, currency: str, year: int) -> float:
        fx = self.usd_per_gbp.get(year, self.usd_per_gbp[max(self.usd_per_gbp)]) if currency == "GBP" else 1.0
        return amount * fx * self.cpi[BASE_YEAR] / self.cpi[year]


def prices() -> Prices:
    cpi = pd.read_csv(RAW / "fred/cpi_u.csv", parse_dates=["observation_date"])
    fx = pd.read_csv(RAW / "fred/usd_per_gbp.csv", parse_dates=["observation_date"])
    yearly = cpi.groupby(cpi.observation_date.dt.year).CPIAUCSL.mean()
    return Prices(
        cpi=dict(zip(yearly.index.tolist(), yearly.tolist(), strict=True)),
        usd_per_gbp=dict(zip(fx.observation_date.dt.year, fx.AEXUSUK, strict=True)),
    )


def grant_years(text: str, start: int, end: int) -> int:
    """Number of years a grant covers: NSF/UKRI give an end year; CG text says 'over two years' or 'over 18 months'."""
    m = re.search(r"over (\w+) (years|months)", text, re.IGNORECASE)
    if m is None:
        return max(1, end - start + 1)
    word = m.group(1).lower()
    n = int(word) if word.isdigit() else WORDS.get(word, 1)
    return max(1, round(n / 12) if m.group(2).lower() == "months" else n)


def group(source: str, funder: str) -> str:
    return {
        "coefficient_giving": "Coefficient Giving",
        "sff": "SFF (Jaan Tallinn and others)",
        "nsf": "US science (NSF)",
        "ukri": "UK science (UKRI)",
    }.get(source, "EA Funds (LTFF)" if "Long-Term" in funder else "EA Funds (other)")


def grants(p: Prices, view: View) -> pd.DataFrame:
    lab = pd.read_csv(CLEAN / "labeled.csv", dtype={"id": str})
    txt = pd.read_csv(CLEAN / "flows.csv", dtype={"id": str}, usecols=["id", "text"]).fillna("")
    df = lab[lab.kind == "safety"].merge(txt, on="id")
    rows = []
    for r in df.to_dict("records"):
        n = 1 if view == "committed" else grant_years(str(r["text"]), int(r["start_year"]), int(r["end_year"]))
        for k in range(n):
            y = int(r["start_year"]) + k
            rows.append(
                {
                    "year": y,
                    "group": group(str(r["source"]), str(r["funder"])),
                    "score": int(r["score"]),
                    "usd": p.real_usd(float(r["amount"]) / n, str(r["currency"]), min(y, max(p.cpi))),
                }
            )
    return pd.DataFrame(rows)


FUNDER_GROUP = {
    "NIST": "US government (NIST AISI/CAISI)",
    "DSIT": "UK government (AISI)",
    "Future of Life Institute": "Future of Life Institute",
}


def government(p: Prices) -> pd.DataFrame:
    """data/manual/government_lines.csv rows.

    The CAISI component overlaps the broad NIST AI line, so the broad line keeps only the remainder.
    """
    m = pd.read_csv(Path("data/manual/government_lines.csv"))
    m = m[(m.basis.str.startswith(("enacted", "bounded", "stated", "announced", "assumed")))].copy()
    broad = (m.line.str.startswith("NIST AI measurement")) & (m.year == 2026)  # noqa: PLR2004
    m.loc[broad, "amount"] -= m[(m.line == "CAISI component") & (m.year == 2026)].amount.sum()  # noqa: PLR2004
    return pd.DataFrame(
        {
            "year": m.year,
            "group": m.funder.map(FUNDER_GROUP),
            "score": m.score,
            "usd": [p.real_usd(a, c, y) for a, c, y in zip(m.amount, m.currency, m.year, strict=True)],
        }
    )


def cg_top_down(p: Prices, g: pd.DataFrame) -> pd.DataFrame:
    """Replace CG bottom-up with CG self-report from 2024 on (archive stops mid-2025 and misses unpublished grants).

    Score mix for low/high comes from the CG archive in that year (2026 uses 2025 mix).
    """
    cg = g[g.group == "Coefficient Giving"]
    rows = []
    for year, total in CG_SELF_REPORT.items():
        mix = cg[cg.year == min(year, 2025)].groupby("score").usd.sum()
        share = mix / mix[mix.index >= MIN_SCORE["central"]].sum()  # central = self-report
        rows += [
            {
                "year": year,
                "group": "Coefficient Giving",
                "score": int(s),
                "usd": p.real_usd(total * w, "USD", min(year, max(p.cpi))),
            }
            for s, w in zip(share.index.tolist(), share.tolist(), strict=True)
        ]
    keep = g[~((g.group == "Coefficient Giving") & g.year.isin(CG_SELF_REPORT))]
    return pd.concat([keep, pd.DataFrame(rows)])


def labs() -> pd.DataFrame:
    """Lab estimate as score layers so low/central/high fall out of the same score rule."""
    value = {e: LAB_FTE_2025 * fte_x * LAB_BASE_PAY * cost_x for e, (fte_x, cost_x) in LAB_CASES.items()}
    layers = {3: value["low"], 2: value["central"] - value["low"], 1: value["high"] - value["central"]}
    return pd.DataFrame(
        [
            {"year": y, "group": "AI labs internal (estimate)", "score": s, "usd": v * LAB_GROWTH ** (y - BASE_YEAR)}
            for y in YEARS
            for s, v in layers.items()
        ]
    )


def unrecorded(rows: pd.DataFrame, view: View) -> pd.DataFrame:
    """Score-1 line (high estimate only) for philanthropy missing from grant databases."""
    self_reported = (
        (rows.group == "Coefficient Giving") & rows.year.isin(CG_SELF_REPORT) & (view == "committed")
    )  # already includes unpublished grants
    phil = rows[rows.group.isin(PHILANTHROPY) & (rows.score >= MIN_SCORE["central"]) & ~self_reported].groupby("year").usd.sum()
    return pd.DataFrame(
        {
            "year": phil.index,
            "group": "Unrecorded donors (990 gap, high only)",
            "score": 1,
            "usd": phil.to_numpy() * (1 / DATA_COVERAGE_OF_990 - 1),
        }
    )


def annual(view: View) -> pd.DataFrame:
    p = prices()
    g = grants(p, view)
    g = cg_top_down(p, g) if view == "committed" else g
    allrows = pd.concat([g, government(p)])
    allrows = pd.concat([allrows, unrecorded(allrows, view), labs()])
    allrows = allrows[allrows.year.isin(YEARS)]
    out = [allrows[allrows.score >= MIN_SCORE[e]].groupby(["year", "group"]).usd.sum().rename(e) for e in ESTIMATES]
    return pd.concat(out, axis=1).fillna(0).reset_index().assign(view=view)


def main() -> None:
    df = pd.concat([annual("committed"), annual("disbursed")])
    df.to_csv(CLEAN / "annual.csv", index=False)
    tot = df.groupby(["view", "year"])[list(ESTIMATES)].sum().div(1e6).round(1)
    print(tot.to_string())


if __name__ == "__main__":
    main()
