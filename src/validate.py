"""Check 2 of research/validation.md: grants given (our data) vs contributions received (IRS Form 990).

For each safety nonprofit and tax year, sum the grants in data/clean/labeled.csv whose recipient matches the org,
and divide by 990 total contributions (totcntrbgfts). Output: data/clean/validation_990.csv.

Usage: uv run python -m src.validate
"""

import json
from pathlib import Path

import pandas as pd

RAW = Path("data/raw/propublica_990")
CLEAN = Path("data/clean")
FIRST_YEAR = 2019
ORGS = {  # 990 file stem -> recipient name pattern in grant data
    "miri": "Machine Intelligence Research",
    "redwood": "Redwood Research",
    "far_ai": r"^FAR\.? ?AI",
    "metr": r"Model Evaluation|METR",
    "cais": r"^Center for AI Safety",
    "arc": "Alignment Research Center",
    "mats": "MATS",
    "lightcone": "Lightcone",
    "epoch": r"^Epoch",
    "palisade": "Palisade",
    "govai_us": "Governance of AI",
    "beri": "Berkeley Existential Risk",
    "fri": "Forecasting Research Institute",
}


def coverage() -> pd.DataFrame:
    grants = pd.read_csv(CLEAN / "labeled.csv")
    grants = grants[grants.currency == "USD"]
    rows = []
    for org, pattern in ORGS.items():
        received = grants[grants.recipient.str.contains(pattern, case=False, na=False, regex=True)]
        for f in json.loads((RAW / f"{org}.json").read_text(encoding="utf-8")).get("filings_with_data", []):
            year, contrib = f["tax_prd_yr"], f.get("totcntrbgfts") or 0
            given = received[received.start_year == year].amount.sum()
            rows.append(
                {
                    "org": org,
                    "year": year,
                    "contrib_990": contrib,
                    "grants_in_data": given,
                    "ratio": given / contrib if contrib else None,
                }
            )
    v = pd.DataFrame(rows).sort_values(["org", "year"])
    return v[v.year >= FIRST_YEAR]


def main() -> None:
    v = coverage()
    v.to_csv(CLEAN / "validation_990.csv", index=False)
    s = v[v.contrib_990 > 0]
    print(f"pooled grants/contributions: {s.grants_in_data.sum() / s.contrib_990.sum():.2f} over {len(s)} org-years")


if __name__ == "__main__":
    main()
