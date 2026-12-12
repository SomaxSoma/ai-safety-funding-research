"""Chart data for the report. Reads data/clean/*.csv, writes report/index.html from report/template.html.

All numbers in the page come from here; the template only draws them (Plotly) and holds the prose.

Usage: uv run python -m src.report
"""

import json
from pathlib import Path

import pandas as pd

from src.careers import EMPLOYERS

CLEAN = Path("data/clean")
SHARE_FROM = 2022
OUT = Path("report")
M = 1e6
STACK = {  # source group -> chart series, in fixed colour order
    "Coefficient Giving": "Coefficient Giving",
    "AI labs internal (estimate)": "AI labs, internal (estimate)",
    "UK government (AISI)": "UK government",
    "SFF (Jaan Tallinn and others)": "SFF (Tallinn)",
    "US government (NIST AISI/CAISI)": "US government",
    "US science (NSF)": "Science funders (NSF, UKRI)",
    "UK science (UKRI)": "Science funders (NSF, UKRI)",
    "EA Funds (LTFF)": "Other philanthropy (EA Funds, FLI)",
    "EA Funds (other)": "Other philanthropy (EA Funds, FLI)",
    "Future of Life Institute": "Other philanthropy (EA Funds, FLI)",
}
PHRASES = {
    "large_language_model": "Large language model",
    "ai_governance": "AI governance",
    "ai_safety": "AI safety",
    "mechanistic_interpretability": "Mechanistic interpretability",
}
# McAleese, LessWrong "An overview of the AI safety funding situation" (updated Jan 2025); ours = nominal USD, central.
MCALEESE = [
    ("Open Phil / CG 2023", 46.0, 86.4),
    ("Open Phil / CG 2024", 63.6, 140.7),
    ("SFF 2023 + 2024", 43.2, 43.7),
    ("LTFF 2023", 4.3, 3.4),
    ("LTFF 2024", 4.0, 4.2),
    ("NSF 2024", 10.0, 14.2),
]


def rounded(df: pd.DataFrame) -> list[dict[str, object]]:
    return json.loads(df.round(1).to_json(orient="records"))  # type: ignore[no-any-return]


def build() -> dict[str, object]:
    a = pd.read_csv(CLEAN / "annual.csv")
    a = a[a.view == "committed"]
    total = a.groupby("year")[["low", "central", "high"]].sum().div(M).reset_index()
    stack = (
        a.assign(series=a.group.map(STACK))
        .dropna(subset=["series"])
        .groupby(["series", "year"])
        .central.sum()
        .div(M)
        .reset_index()
    )
    fc = pd.read_csv(CLEAN / "forecast.csv").set_index("estimate").to_dict("index")["central"]
    labs = float(fc["labs_2027"])
    bt = pd.read_csv(CLEAN / "backtest.csv")
    scores = bt.groupby("method").pct.agg(error=lambda s: s.abs().median(), bias="median").reset_index().sort_values("error")
    pay = pd.read_csv(CLEAN / "dol_pay.csv")
    pay = pay[pay.n >= 20].sort_values("pay_mid")  # noqa: PLR2004 - drops groups with too few filings
    h1b = pd.read_csv(CLEAN / "h1b.csv")
    nonprofit = h1b[
        h1b.file.map(EMPLOYERS).eq("Safety nonprofits and startups") & h1b.year.between(2019, 2026) & (h1b.salary > 0)
    ]
    papers = pd.read_csv(CLEAN / "papers.csv")
    papers = papers[papers.phrase.isin(PHRASES) & (papers.year >= 2018)].assign(label=lambda d: d.phrase.map(PHRASES))  # noqa: PLR2004
    per = pd.read_csv(CLEAN / "per_researcher.csv", index_col=0).iloc[:, 0].div(1e3)
    share = a[a.group == "Coefficient Giving"].groupby("year").central.sum() / a.groupby("year").central.sum()
    return {
        "total": rounded(total),
        "stack": rounded(stack),
        "series": list(dict.fromkeys(STACK.values())),
        "forecast": {
            "point": (fc["funded_2027_point"] + labs) / M,
            "p10": (fc["funded_2027_p10"] + labs) / M,
            "p50": (fc["funded_2027_p50"] + labs) / M,
            "p90": (fc["funded_2027_p90"] + labs) / M,
            "labs": labs / M,
        },
        "backtest": rounded(scores),
        "pay": rounded(
            pay.assign(
                pay_from=pay.pay_from / 1e3, pay_to=pay.pay_to / 1e3, pay_mid=pay.pay_mid / 1e3, prevailing=pay.prevailing / 1e3
            )
        ),
        "nonprofit_median": float(nonprofit.salary.median() / 1e3),
        "papers": rounded(papers[["label", "year", "papers"]]),
        "mcaleese": [{"row": r, "theirs": t, "ours": o} for r, t, o in MCALEESE],
        "per_fte": {k: round(float(v)) for k, v in per.items()},
        "cg_share": {
            int(y): round(float(v) * 100) for y, v in zip(share.index.tolist(), share.tolist(), strict=True) if y >= SHARE_FROM
        },
    }


def main() -> None:
    data = build()
    page = (OUT / "template.html").read_text(encoding="utf-8").replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))
    (OUT / "index.html").write_text(page, encoding="utf-8")
    print(json.dumps({k: data[k] for k in ("forecast", "per_fte", "cg_share", "nonprofit_median")}, indent=1))


if __name__ == "__main__":
    main()
