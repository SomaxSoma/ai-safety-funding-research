"""Careers and research output. Output in data/clean: h1b.csv, pay.csv, dol_pay.csv, papers.csv, per_researcher.csv.

Pay: US H-1B wage filings (h1bdata.info mirror of DOL LCA data, parsed into data/clean/h1b.csv by h1b()). Base pay only.
Papers: OpenAlex works by year, institutions in US or GB, phrase in title or abstract.
Funding per researcher: central funding / McAleese census FTE for 2025 (technical 604 active + non-technical 489).

Usage: uv run python -m src.careers
"""

import html
import json
import re
from pathlib import Path

import pandas as pd

RAW = Path("data/raw")
CLEAN = Path("data/clean")
YEARS = range(2019, 2027)
EMPLOYERS = {
    "em_anthropic.html": "Anthropic",
    "em_openai.html": "OpenAI",
    "em_google_llc_research_scientist.html": "Google Research Scientist",
    "em_google_llc_research_engineer.html": "Google Research Engineer",
    **dict.fromkeys(
        [
            f"em_{s}.html"
            for s in (
                "far_ai",
                "redwood_research",
                "machine_intelligence_research",
                "model_evaluation_and_threat_research",
                "center_for_ai_safety",
                "goodfire",
            )
        ],
        "Safety nonprofits and startups",
    ),
}
SAFETY_PHRASES = (
    "ai_safety",
    "ai_alignment",
    "mechanistic_interpretability",
    "scalable_oversight",
    "reward_hacking",
    "deceptive_alignment",
    "dangerous_capabilities",
)
DOL_FILE = RAW / "dol_lca/LCA_Disclosure_Data_FY2026_Q4.xlsx"  # filings received mostly Jun-Sep 2026; not in git (80 MB)
DOL_EMPLOYERS = {
    "OPENAI": "OpenAI",
    "ANTHROPIC": "Anthropic",
    "X.AI": "xAI",
    "GOOGLE LLC": "Google",
    "META PLATFORMS": "Meta",
    "MICROSOFT CORP": "Microsoft",
    "FAR AI|GOODFIRE": "Safety orgs",
}
CENSUS_FTE_2025 = 604 + 489  # technical active + non-technical, all countries (census does not split US/UK)


def h1b() -> pd.DataFrame:
    """One row per filing from the saved h1bdata.info result pages; duplicates across pages dropped by case id."""
    rows = []
    for f in sorted((RAW / "h1b").glob("*.html")):
        for tr in re.findall(r"<tr><td>.*?</tr>", f.read_text(encoding="utf-8", errors="ignore"), flags=re.DOTALL):
            cells = [
                html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, flags=re.DOTALL)
            ]
            case = re.search(r"details\.php\?id=([\w-]+)", tr)
            if len(cells) >= 6 and case:  # noqa: PLR2004 - employer, title, salary, location, submit, start
                rows.append(
                    {
                        "employer": cells[0],
                        "title": cells[1],
                        "salary": float(cells[2].replace(",", "") or 0),
                        "location": cells[3],
                        "submit": cells[4],
                        "start": cells[5],
                        "case": case.group(1),
                        "file": f.name,
                    }
                )
    d = pd.DataFrame(rows).drop_duplicates("case")
    return d.assign(year=pd.to_datetime(d.submit, format="%m/%d/%Y", errors="coerce").dt.year)


def pay() -> pd.DataFrame:
    d = pd.read_csv(CLEAN / "h1b.csv").assign(group=lambda x: x.file.map(EMPLOYERS))
    d = d[d.group.notna() & d.year.isin(YEARS) & (d.salary > 0)]
    return (
        d.groupby(["group", "year"])
        .salary.agg(n="count", p25=lambda s: s.quantile(0.25), median="median", p75=lambda s: s.quantile(0.75))
        .reset_index()
    )


def dol() -> pd.DataFrame:
    """Raw DOL LCA file: wage range (h1bdata shows only the lower end), prevailing wage, wage level."""
    d = pd.read_excel(
        DOL_FILE,
        engine="calamine",
        usecols=[
            "CASE_STATUS",
            "EMPLOYER_NAME",
            "WAGE_RATE_OF_PAY_FROM",
            "WAGE_RATE_OF_PAY_TO",
            "WAGE_UNIT_OF_PAY",
            "PREVAILING_WAGE",
            "PW_WAGE_LEVEL",
        ],
    )
    d = d[(d.CASE_STATUS == "Certified") & (d.WAGE_UNIT_OF_PAY == "Year")]
    name = d.EMPLOYER_NAME.str.upper()
    d = d.assign(group=None, top=d.WAGE_RATE_OF_PAY_TO.fillna(d.WAGE_RATE_OF_PAY_FROM))
    for pattern, group in DOL_EMPLOYERS.items():
        d.loc[name.str.contains(pattern, na=False) & ~name.str.contains("UPSCALE", na=False), "group"] = group
    d = d[d.group.notna()].assign(mid=lambda x: (x.WAGE_RATE_OF_PAY_FROM + x.top) / 2)
    return (
        d.groupby("group")
        .agg(
            n=("mid", "size"),
            pay_from=("WAGE_RATE_OF_PAY_FROM", "median"),
            pay_to=("top", "median"),
            pay_mid=("mid", "median"),
            prevailing=("PREVAILING_WAGE", "median"),
            level_iv_share=("PW_WAGE_LEVEL", lambda s: (s == "IV").mean()),
        )
        .reset_index()
    )


def papers() -> pd.DataFrame:
    def counts(path: Path) -> dict[int, int]:
        return {int(g["key"]): int(g["count"]) for g in json.loads(path.read_text(encoding="utf-8"))["group_by"]}

    total = counts(RAW / "openalex/all_us_gb.json")
    rows = [
        {"phrase": p.stem, "year": y, "papers": n, "per_million": n / total[y] * 1e6}
        for p in sorted((RAW / "openalex").glob("*.json"))
        if p.stem != "all_us_gb"
        for y, n in counts(p).items()
    ]
    return pd.DataFrame(rows).sort_values(["phrase", "year"])


def main() -> None:
    h1b().to_csv(CLEAN / "h1b.csv", index=False)
    p, w, lca = pay(), papers(), dol()
    lca.to_csv(CLEAN / "dol_pay.csv", index=False)
    print(lca.round(2).to_string(index=False))
    p.to_csv(CLEAN / "pay.csv", index=False)
    w.to_csv(CLEAN / "papers.csv", index=False)
    print(p.pivot_table(index="year", columns="group", values="median").round(-3).to_string())
    print(p.groupby("group").n.sum().to_string())
    wide = w.pivot_table(index="year", columns="phrase", values="papers").fillna(0).astype(int)
    print(wide.loc[2019:].to_string())
    safety = w[w.phrase.isin(SAFETY_PHRASES)].groupby("year").papers.sum()
    llm = w[w.phrase == "large_language_model"].set_index("year").papers
    print("core safety papers / LLM papers:", (safety / llm).loc[2021:].round(3).to_dict())

    a = pd.read_csv(CLEAN / "annual.csv")
    total25 = a[(a.view == "committed") & (a.year == 2025)][["low", "central", "high"]].sum()  # noqa: PLR2004
    per = (total25 / CENSUS_FTE_2025).rename("usd_per_fte_2025")
    per.to_csv(CLEAN / "per_researcher.csv")
    print((per / 1e3).round(0).to_string())


if __name__ == "__main__":
    main()
