"""Parse raw grant sources into one table: data/clean/flows.csv (one row per grant, nominal currency).

Usage: uv run python -m src.parse
"""

import csv
import html
import json
import re
from collections.abc import Iterator
from dataclasses import asdict, dataclass, fields
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

import pandas as pd

RAW = Path("data/raw")
OUT = Path("data/clean/flows.csv")

Source = Literal["coefficient_giving", "ea_funds", "sff", "nsf", "ukri"]
Currency = Literal["USD", "GBP"]


@dataclass(frozen=True, slots=True)
class Flow:
    source: Source
    id: str
    funder: str
    recipient: str
    program: str  # funder's own category (focus area, fund, NSF program, UKRI council)
    text: str  # title + description, used for classification
    amount: float
    currency: Currency
    start_year: int
    end_year: int


def money(text: str) -> float:
    """Sum every $ amount in a cell. SFF cells list several funders: '$29,000 +$277,000 and $1,541,000'."""
    return sum(float(m.replace(",", "")) for m in re.findall(r"\$([\d,]+(?:\.\d+)?)", text))


def year_ms(ms: object) -> int:
    return datetime.fromtimestamp(int(str(ms)) / 1000, tz=UTC).year


def coefficient_giving() -> Iterator[Flow]:
    df = pd.read_csv(RAW / "coefficient_giving/grants.csv").fillna("")
    for i, r in df.iterrows():
        year = datetime.strptime(str(r["Date"]), "%B %Y").replace(tzinfo=UTC).year
        yield Flow(
            "coefficient_giving",
            f"cg{i}",
            "Coefficient Giving",
            str(r["Organization Name"]),
            str(r["Focus Area"]),
            f"{r['Grant']}. {r['Details']}"[:2000],
            money(str(r["Amount"])),
            "USD",
            year,
            year,
        )


def ea_funds() -> Iterator[Flow]:
    df = pd.read_csv(RAW / "ea_funds/grants.csv", dtype=str).fillna("")
    for r in df.itertuples():
        yield Flow(
            "ea_funds",
            str(r.id),
            str(r.fund),
            str(r.grantee),
            str(r.fund),
            str(r.description),
            float(str(r.amount)),
            "USD",
            int(str(r.year)),
            int(str(r.year)),
        )


def sff() -> Iterator[Flow]:
    page = (RAW / "sff/recommendations.html").read_text(encoding="utf-8")
    for i, row in enumerate(re.findall(r"<tr>\s*<td.*?</tr>", page, flags=re.DOTALL)):
        rnd, funder, org, amount, charity, purpose = (
            html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", row, flags=re.DOTALL)
        )
        year = int(re.findall(r"20\d\d", rnd)[0])
        yield Flow("sff", f"sff{i}", funder, f"{org} ({charity})", rnd, f"{org}. {purpose}", money(amount), "USD", year, year)


def nsf() -> Iterator[Flow]:
    seen: set[str] = set()
    for f in sorted((RAW / "nsf").glob("*.json")):
        for a in json.loads(f.read_text(encoding="utf-8"))["response"].get("award", []):
            if a["id"] in seen:
                continue
            seen.add(a["id"])
            yield Flow(
                "nsf",
                a["id"],
                "NSF",
                a.get("awardeeName", ""),
                a.get("program", ""),
                f"{a.get('title', '')}. {a.get('abstractText', '')}"[:2000],
                float(a.get("estimatedTotalAmt") or 0),
                "USD",
                int(a["startDate"][-4:]),
                int(a.get("expDate", a["startDate"])[-4:]),
            )


def ukri() -> Iterator[Flow]:
    funds = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in (RAW / "ukri_gtr_funds").glob("*.json")}
    seen: set[str] = set()
    for f in sorted((RAW / "ukri_gtr").glob("*.json")):
        for p in json.loads(f.read_text(encoding="utf-8")).get("project", []):
            links: list[dict[str, Any]] = p["links"]["link"]
            fund_ids = [str(lk["href"]).rsplit("/", 1)[1] for lk in links if lk["rel"] == "FUND"]
            if p["id"] in seen or not fund_ids:
                continue
            seen.add(p["id"])
            fund = funds[fund_ids[0]]
            yield Flow(
                "ukri",
                p["id"],
                f"UKRI {p['leadFunder']}",
                "",
                str(p["leadFunder"]),
                f"{p['title']}. {p.get('abstractText') or ''}"[:2000],
                float(fund["valuePounds"]["amount"]),
                "GBP",
                year_ms(fund["start"]),
                year_ms(fund["end"]),
            )


def main() -> None:
    rows = [*coefficient_giving(), *ea_funds(), *sff(), *nsf(), *ukri()]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=[f.name for f in fields(Flow)])
        w.writeheader()
        w.writerows(asdict(r) for r in rows)
    print(pd.DataFrame(map(asdict, rows)).groupby("source").agg(n=("id", "size"), total=("amount", "sum")).to_string())


if __name__ == "__main__":
    main()
