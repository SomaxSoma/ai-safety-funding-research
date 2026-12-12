"""Label every flow with the taxonomy. Output: data/clean/labeled.csv.

Order of evidence, strongest first:
  1. manual override (data/manual/overrides.csv, each with a reason)
  2. transfer to a funder whose own grants are in the data
  3. known recipient org (ORGS: primary focus of the org)
  4. text keywords, read with the funder's intent (safety funder vs general science funder)

Usage: uv run python -m src.classify
"""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import pandas as pd

from src.taxonomy import Capabilities, Ethics, Label, NotAI, Reliability, Safety, Score, Subdomain, Transfer

FLOWS = Path("data/clean/flows.csv")
OVERRIDES = Path("data/manual/overrides.csv")
OUT = Path("data/clean/labeled.csv")
Method = Literal["override", "transfer", "org", "keyword", "funder_intent"]


@dataclass(frozen=True, slots=True)
class Row:
    source: str
    recipient: str
    program: str
    text: str


def rx(pattern: str) -> re.Pattern[str]:
    return re.compile(pattern, re.IGNORECASE)


TRANSFER = rx(r"^(Effective Altruism Funds|EA Funds|National Science Foundation)$|^Long-Term Future Fund")

# recipient -> (subdomain, score). Score reflects how much of the org's work is Class 4.
ORGS: list[tuple[re.Pattern[str], Subdomain, Score]] = [
    (rx(r"Center for Security and Emerging Technology|Center for a New American Security"), "policy_governance", 1),
    (rx(r"^OpenAI$"), "alignment_training", 1),
    (rx(r"^RAND|Wilson Center|Foundation for American Innovation"), "policy_governance", 2),
    (
        rx(
            r"Governance of AI|Institute for AI Policy|AI Policy Institute|Americans for Responsible Innovation|"
            r"Center for AI Policy"
        ),
        "policy_governance",
        3,
    ),
    (rx(r"Long-Term Resilience|Oxford China Policy|Secure AI Project|Encode"), "policy_governance", 2),
    (rx(r"^FAR AI"), "adversarial_robustness", 3),
    (rx(r"Redwood Research"), "control", 3),
    (rx(r"Model Evaluation|METR|Palisade"), "dangerous_capability_evals", 3),
    (rx(r"Apollo Research"), "scheming_deception", 3),
    (rx(r"Alignment Research Center|Machine Intelligence Research|Topos"), "agent_foundations", 3),
    (rx(r"Center on Long-Term Risk|Cooperative AI"), "cooperative_ai", 3),
    (rx(r"Epoch|AI Futures Project|AI Impacts|Forecasting Research"), "strategy_forecasting", 3),
    (rx(r"Future of Humanity Institute|Rethink Priorities"), "strategy_forecasting", 2),
    (rx(r"OpenMined|Atlas Computing"), "eval_science", 2),
    (rx(r"Eleuther|Goodfire|Transluce|Timaeus|Apart Research|Simplex"), "interpretability", 2),
    (rx(r"^Center for AI Safety"), "unspecified", 3),
    (
        rx(
            r"MATS|BlueDot|Constellation|AI Safety Support|Open Phil AI Fellowship|Cambridge Boston Alignment|London Initiative "
            r"for Safe AI|^ERA$|Arcadia Impact|Tarbell|AI Safety Hub|Lightcone|Alignment Foundation"
        ),
        "field_building",
        3,
    ),
    (rx(r"Berkeley Existential Risk Initiative"), "field_building", 2),
]

# Class 4 topic keywords, specific before general. First match wins.
TOPICS: list[tuple[re.Pattern[str], Subdomain]] = [
    (rx(r"chain.of.thought monitor|CoT monitor|activation monitor"), "monitoring"),
    (rx(r"mechanistic|interpretab|sparse autoencoder|circuit|probing|representation engineering"), "interpretability"),
    (rx(r"model organism|sleeper agent"), "model_organisms"),
    (rx(r"\bAI control\b|untrusted (model|AI)"), "control"),
    (rx(r"schem|decepti|sandbag"), "scheming_deception"),
    (rx(r"scalable oversight|\bdebate\b|weak.to.strong|sycophan|reward hack|amplification"), "scalable_oversight"),
    (rx(r"jailbreak|red.team"), "red_teaming"),
    (rx(r"adversarial|robustness|prompt injection|backdoor|poison"), "adversarial_robustness"),
    (rx(r"weight security|information security|infosec|hardware security|flexHEG|chip|compute verification"), "ai_security"),
    (rx(r"bio(weapon|risk|security|logical)"), "biorisk"),
    (rx(r"dangerous capabilit|evaluation|\bevals?\b|benchmark"), "dangerous_capability_evals"),
    (rx(r"unlearning|RLHF|preference learning|value alignment|reward model"), "alignment_training"),
    (rx(r"agent foundations|decision theory|embedded agen|corrigib"), "agent_foundations"),
    (rx(r"multi.agent|cooperative AI"), "cooperative_ai"),
    (rx(r"AI welfare|moral patient|sentien|digital minds"), "ai_welfare"),
    (rx(r"forecast|timelines|takeoff|scenario"), "strategy_forecasting"),
    (
        rx(r"governance|policy|regulat|legislat|government|standards|export control|think tank|journalis|congress"),
        "policy_governance",
    ),
    (
        rx(
            r"fellowship|scholar|course|training program|mentor|career|communit|student|university group|conference|workshop|"
            r"field.?building|talent|bootcamp|office|hub\b|outreach|video|book|podcast|upskill"
        ),
        "field_building",
    ),
]

AI = rx(
    r"\bAI\b|artificial intelligence|machine learning|\bML\b|align(ment|able)|interpretab|language model|\bLLMs?\b|"
    r"superintelligen|transformative|deep learning|neural net|foundation model|frontier model|AGI\b"
)
STRONG = rx(
    r"AI safety|AI alignment|align(ing|ed)? (AI|advanced|models?|language)|existential|catastroph|loss of control|"
    r"frontier (AI|model)|superintelligen|AGI\b|transformative AI|jailbreak|red.team|mechanistic interpretab|"
    r"scalable oversight|dangerous capabilit|AI governance|prompt injection|(LLM|language model)s? safety|"
    r"safe(ty of)? (large )?language model|misalign|deceptive|power.seeking|advanced AI"
)
ETHICS = rx(r"fairness|\bbias|ethic|privacy|copyright|watermark|discriminat|equit|toxic|misinformation|disinformation")
RELIABILITY = rx(
    r"explainab|\bXAI\b|SHAP|saliency|hallucinat|calibrat|out.of.distribution|reliab|trustworth|deepfake|"
    r"verif|certif|uncertainty"
)
# Science abstracts use "catastrophic", "existential", "advanced AI" loosely. Science funders need these core terms.
CORE = rx(
    r"AI safety|AI alignment|align(ing|ed)? (AI|advanced|models?|language)|loss of control|frontier (AI|model)|"
    r"superintelligen|jailbreak|red.team|mechanistic interpretab|scalable oversight|dangerous capabilit|AI governance|"
    r"prompt injection|(LLM|language model)s? safety|safe(ty of)? (large )?language model|misalign"
)
# User boundary rule: general-purpose interpretability is Class 4; domain-only interpretability is Class 2.
GENERAL_INTERP = rx(
    r"interpretab.*(language model|LLM|transformer|foundation model)|"
    r"(language model|LLM|transformer|foundation model).*interpretab|mechanistic interpretab"
)
SAFETY_FUNDER_PROGRAMS = rx(r"^Navigating Transformative AI$|Potential Risks from Advanced AI")
# CG programs where AI grants can sit. Grants in other programs (animal welfare, health, ...) are never AI safety.
AI_ELIGIBLE_PROGRAMS = rx(r"Catastrophic|Navigating Transformative AI|Potential Risks|Forecasting|Effective Giving|Other Areas")


def topic(text: str) -> Subdomain:
    return next((s for p, s in TOPICS if p.search(text)), "unspecified")


def org(recipient: str) -> tuple[Subdomain, Score] | None:
    return next(((s, sc) for p, s, sc in ORGS if p.search(recipient)), None)


def science(r: Row) -> Label:
    """NSF, UKRI: general science funders. Class 4 needs a core safety term in the title, or NSF's SLES safety program.

    Abstracts mention safety in passing too often (audit 2026-12-12), so only the title counts.
    """
    title = r.text.split(". ", 1)[0]
    if CORE.search(title) or GENERAL_INTERP.search(title):
        return Safety(topic(r.text), 3)
    if "SLES" in title:  # NSF Safe Learning-Enabled Systems: safety-motivated, mostly narrow autonomy
        return Safety(topic(r.text), 2)
    return Ethics() if ETHICS.search(r.text) else Reliability() if RELIABILITY.search(r.text) else Capabilities()


def philanthropy(r: Row) -> tuple[Label, Method]:
    """Safety funders: an AI link inside an AI-eligible program is enough for Class 4."""
    known = org(r.recipient)
    eligible = r.source != "coefficient_giving" or bool(AI_ELIGIBLE_PROGRAMS.search(r.program))
    if not (SAFETY_FUNDER_PROGRAMS.search(r.program) or (eligible and (known or AI.search(r.text)))):
        return NotAI(), "keyword"
    if known:
        return Safety(*known), "org"
    return (Safety(topic(r.text), 3), "keyword") if STRONG.search(r.text) else (Safety(topic(r.text), 2), "funder_intent")


def classify(r: Row) -> tuple[Label, Method]:
    if TRANSFER.search(r.recipient):
        return Transfer(), "transfer"
    return (science(r), "keyword") if r.source in {"nsf", "ukri"} else philanthropy(r)


def main() -> None:
    flows = pd.read_csv(FLOWS, dtype={"id": str}).fillna("")
    labels = [classify(Row(str(r.source), str(r.recipient), str(r.program), str(r.text))) for r in flows.itertuples()]
    flows["kind"] = [lb.kind for lb, _ in labels]
    flows["subdomain"] = [lb.subdomain if isinstance(lb, Safety) else "" for lb, _ in labels]
    flows["score"] = [lb.score if isinstance(lb, Safety) else 0 for lb, _ in labels]
    flows["method"] = [m for _, m in labels]
    flows["reason"] = ""
    if OVERRIDES.exists():
        ov = pd.read_csv(OVERRIDES, dtype={"id": str}).fillna("").set_index("id")
        hit = flows.id.isin(ov.index)
        for col in ("kind", "subdomain", "score", "reason"):
            flows.loc[hit, col] = flows.loc[hit, "id"].map(ov[col])
        flows.loc[hit, "method"] = "override"
    flows.drop(columns="text").to_csv(OUT, index=False)
    print(flows.pivot_table(index="kind", columns="source", values="amount", aggfunc="sum", fill_value=0).round(-5).to_string())


if __name__ == "__main__":
    main()
