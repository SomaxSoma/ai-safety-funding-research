"""Download raw data into data/raw/<source>/ and log every file in data/raw/manifest.csv.

Usage: uv run python -m src.fetch [source ...]   (no args = all sources)
Files that exist are kept. Raw files are never edited.
"""

import csv
import hashlib
import re
import sys
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal
from urllib.parse import quote

import httpx

RAW = Path("data/raw")
UA = "Mozilla/5.0 (ai-safety-funding-research; contact via repo)"
SEC_UA = "ai-safety-funding-research research-script contact@example.org"


@dataclass(frozen=True, slots=True)
class Static:
    """One URL, one file."""

    source: str
    url: str
    file: str
    kind: Literal["static"] = "static"


@dataclass(frozen=True, slots=True)
class Paged:
    """URL with {page}. Pages are fetched until the body contains `empty` or the server returns 404."""

    source: str
    url: str
    file: str  # must contain {page}
    empty: str
    first: int = 1
    step: int = 1
    kind: Literal["paged"] = "paged"


@dataclass(frozen=True, slots=True)
class Linked:
    """URLs matched by `pattern` in files already saved under `parent`."""

    source: str
    parent: str
    pattern: str
    kind: Literal["linked"] = "linked"


Job = Static | Paged | Linked


def q(text: str) -> str:
    return quote(text, safe="")


# --- source lists -------------------------------------------------------------

EINS = {
    "miri": 582565917,
    "cais": 881751310,
    "cais_action": 932442608,
    "far_ai": 920692207,
    "redwood": 871702255,
    "metr": 991219864,
    "arc": 863605182,
    "mats": 990648563,
    "beri": 814820272,
    "fli": 471052538,
    "lightcone": 920861538,
    "caip": 932050941,
    "palisade": 931591014,
    "epoch": 994050541,
    "govai_us": 994000294,
    "apollo_us": 994122618,
    "fri": 920693558,
    "ai_futures": 994320292,
    "secure_ai": 332394289,
    "ev_usa": 471988398,
    "longview_us": 932664730,
    "rethink": 843896318,
    "fmf": 933755892,
    "convergence": 832842233,
    "ai_standards_lab": 992511636,
    "iaps": 320839313,
    "ari": 933248564,
}

GRANT_PHRASES = [
    "AI safety",
    "AI alignment",
    "safe AI",
    "AI governance",
    "interpretability",
    "trustworthy AI",
    "responsible AI",
    "large language model safety",
    "adversarial robustness",
]

PAPER_PHRASES = [
    "AI safety",
    "AI alignment",
    "mechanistic interpretability",
    "sparse autoencoder",
    "jailbreak",
    "red teaming",
    "scalable oversight",
    "reward hacking",
    "deceptive alignment",
    "AI governance",
    "dangerous capabilities",
    "machine unlearning",
    "prompt injection",
    "large language model",
    "deep learning",
]

H1B_EMPLOYERS = [
    "Anthropic",
    "OpenAI",
    "Google DeepMind",
    "DeepMind Technologies",
    "Scale AI",
    "xAI",
    "Safe Superintelligence",
    "Goodfire",
    "Redwood Research",
    "FAR AI",
    "Apollo Research",
    "Model Evaluation and Threat Research",
    "Center for AI Safety",
    "Machine Intelligence Research",
    "X.AI Corp",
]
H1B_EMPLOYER_TITLES = [("Google LLC", "Research Scientist"), ("Google LLC", "Research Engineer")]
H1B_TITLES = ["ALIGNMENT", "AI SAFETY", "INTERPRETABILITY", "TRUST AND SAFETY", "RED TEAM"]

SEC_CIKS = {"msft": 789019, "googl": 1652044, "meta": 1326801, "amzn": 1018724}

# Primary documents with no API (government budgets, funder self-reports).
# Numbers are read from these by hand into data/manual/government_lines.csv.
DOCS = {
    "uk_aisi_about.html": "https://www.aisi.gov.uk/about",
    "uk_aisi_grants.html": "https://www.aisi.gov.uk/grants",
    "uk_aisi_intro_2023.html": "https://www.gov.uk/government/publications/ai-safety-institute-overview/introducing-the-ai-safety-institute",
    "uk_taskforce_100m_2023.html": "https://www.gov.uk/government/news/initial-100-million-for-expert-taskforce-to-help-uk-build-and-adopt-next-generation-of-safe-ai",
    "uk_alignment_project.html": "https://alignmentproject.aisi.gov.uk/",
    "uk_85m_challenge_fund.html": "https://www.gov.uk/government/news/cutting-edge-research-on-ai-security-bolstered-with-new-challenge-fund-to-ramp-up-public-trust-and-adoption",
    "us_crs_nist_fy2027.html": "https://www.everycrsreport.com/files/2026-11-18_IF13355_e582ee3e9ac20ecd8f6f41263f7fd78ad0accc77.html",
    "us_nist_vcat_budget_2024_06.pdf": "https://www.nist.gov/system/files/documents/2024/06/07/10.VCAT%20Budget%20slides-June2024.pdf",
    "us_nist_vcat_budget_2025_06.pdf": "https://www.nist.gov/system/files/documents/2025/06/11/08_Szakal_Budget%20Session_June%202025%20VCAT.pdf",
    "us_nist_vcat_budget_2026_06.pdf": "https://www.nist.gov/document/budget-updates-and-discussion-vcat-62026",
    "us_house_sst_charter_2026_07.pdf": "https://www.congress.gov/119/meeting/house/119484/documents/HHRG-119-SY00-20260722-SD002.pdf",
    "cg_urgently_scaling_2026.html": "https://coefficientgiving.org/research/were-urgently-scaling-our-work-on-ai-and-biosecurity/",
    "cg_approach_ai_safety_2025.html": "https://coefficientgiving.org/research/our-approach-to-ai-safety-and-security/",
    "cg_fund_ntai.html": "https://coefficientgiving.org/funds/navigating-transformative-ai/",
}


def jobs() -> list[Job]:
    oa = "https://api.openalex.org/works?group_by=publication_year&filter="
    oa_geo = ",institutions.country_code:US|GB,publication_year:2015-2026"
    nsf = "https://api.nsf.gov/services/v1/awards.json?rpp=25&keyword="
    gtr = "https://gtr.ukri.org/gtr/api/projects.json?s=100&q="
    h1b = "https://h1bdata.info/index.php?year=All+Years&city="
    sec = "https://data.sec.gov/api/xbrl/companyconcept/CIK{:010d}/us-gaap/{}.json"
    return [
        Static(
            "coefficient_giving",
            "https://coefficientgiving.org/wp-content/uploads/Coefficient-Giving-Grants-Archive.csv",
            "grants.csv",
        ),
        Static("ea_funds", "https://funds.effectivealtruism.org/api/grants", "grants.csv"),
        Static("sff", "https://survivalandflourishing.fund/recommendations", "recommendations.html"),
        Static("fred", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCSL", "cpi_u.csv"),
        Static("fred", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=AEXUSUK", "usd_per_gbp.csv"),
        Static("epoch", "https://epoch.ai/data/notable_ai_models.csv", "notable_ai_models.csv"),
        Static("epoch", "https://epoch.ai/data/ai_companies.csv", "ai_companies.csv"),
        *[
            Static("propublica_990", f"https://projects.propublica.org/nonprofits/api/v2/organizations/{ein}.json", f"{k}.json")
            for k, ein in EINS.items()
        ],
        *[
            Paged("nsf", f"{nsf}{q(f'"{p}"')}&offset={{page}}", f"{slug(p)}_{{page}}.json", '"award":[]', first=1, step=25)
            for p in GRANT_PHRASES
        ],
        *[Paged("ukri_gtr", f"{gtr}{q(f'"{p}"')}&p={{page}}", f"{slug(p)}_{{page}}.json", '"project":[]') for p in GRANT_PHRASES],
        Linked("ukri_gtr_funds", "ukri_gtr", r"https?://gtr\.ukri\.org/gtr/api/funds/[0-9A-F-]{36}"),
        *[Static("openalex", f"{oa}title_and_abstract.search:{q(f'"{p}"')}{oa_geo}", f"{slug(p)}.json") for p in PAPER_PHRASES],
        Static("openalex", f"{oa}publication_year:2015-2026{oa_geo}", "all_us_gb.json"),
        *[Static("h1b", f"{h1b}&job=&em={q(e)}", f"em_{slug(e)}.html") for e in H1B_EMPLOYERS],
        *[Static("h1b", f"{h1b}&em=&job={q(t)}", f"job_{slug(t)}.html") for t in H1B_TITLES],
        *[Static("h1b", f"{h1b}&em={q(e)}&job={q(t)}", f"em_{slug(e)}_{slug(t)}.html") for e, t in H1B_EMPLOYER_TITLES],
        *[
            Static("sec", sec.format(cik, "PaymentsToAcquirePropertyPlantAndEquipment"), f"{k}_capex.json")
            for k, cik in SEC_CIKS.items()
        ],
        *[Static("sec", sec.format(cik, "ResearchAndDevelopmentExpense"), f"{k}_rnd.json") for k, cik in SEC_CIKS.items()],
        *[Static("docs", url, file) for file, url in DOCS.items()],
    ]


# --- engine -------------------------------------------------------------------


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def save(client: httpx.Client, source: str, url: str, file: str) -> bytes:
    path = RAW / source / file
    if path.exists():
        return path.read_bytes()
    headers = {"User-Agent": SEC_UA if "sec.gov" in url else UA, "Accept": "application/json, */*"}
    resp = client.get(url, headers=headers)
    if resp.status_code == httpx.codes.NOT_FOUND:  # past the last page
        return b""
    resp.raise_for_status()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(resp.content)
    log(source, file, url, resp.content)
    time.sleep(0.3)  # be polite to public APIs
    return resp.content


def log(source: str, file: str, url: str, body: bytes) -> None:
    manifest = RAW / "manifest.csv"
    new = not manifest.exists()
    with manifest.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["source", "file", "url", "bytes", "sha256", "fetched_utc"])
        w.writerow(
            [source, file, url, len(body), hashlib.sha256(body).hexdigest(), datetime.now(UTC).isoformat(timespec="seconds")]
        )


def run(client: httpx.Client, job: Job) -> int:
    match job:
        case Static(source, url, file):
            save(client, source, url, file)
            return 1
        case Paged(source, url, file, empty, first, step):
            page = first
            while (body := save(client, source, url.format(page=page), file.format(page=page))) and empty not in body.decode():
                page += step
            return (page - first) // step + 1
        case Linked(source, parent, pattern):
            texts = (p.read_text(encoding="utf-8") for p in (RAW / parent).glob("*"))
            urls = sorted({u.replace("http://", "https://") for t in texts for u in re.findall(pattern, t)})
            for u in urls:
                save(client, source, u, u.rsplit("/", 1)[1] + ".json")
            return len(urls)


def main(selected: list[str]) -> None:
    with httpx.Client(timeout=60, follow_redirects=True) as client:
        for job in jobs():
            if selected and job.source not in selected:
                continue
            print(f"{job.source}: {run(client, job)} file(s)")


if __name__ == "__main__":
    main(sys.argv[1:])
