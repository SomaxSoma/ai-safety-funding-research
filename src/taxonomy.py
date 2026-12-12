"""Typed taxonomy. See TAXONOMY.md. Only Class 4 rows count toward the safety total."""

from dataclasses import dataclass
from typing import Literal

Subdomain = Literal[
    "interpretability",
    "monitoring",
    "multi_agent_safety",
    "scalable_oversight",
    "cooperative_ai",
    "agent_foundations",
    "corrigibility",
    "scheming_deception",
    "dangerous_capability_evals",
    "biorisk",
    "safeguards",
    "model_organisms",
    "control",
    "eval_science",
    "alignment_training",
    "red_teaming",
    "adversarial_robustness",
    "ai_security",
    "policy_governance",
    "strategy_forecasting",
    "ai_welfare",
    "field_building",
]
Score = Literal[1, 2, 3]
Confidence = Literal["high", "medium", "low"]


@dataclass(frozen=True, slots=True)
class Ethics:
    kind: Literal["ethics"] = "ethics"


@dataclass(frozen=True, slots=True)
class Reliability:
    kind: Literal["reliability"] = "reliability"


@dataclass(frozen=True, slots=True)
class Capabilities:
    kind: Literal["capabilities"] = "capabilities"


@dataclass(frozen=True, slots=True)
class Safety:
    subdomain: Subdomain
    score: Score
    kind: Literal["safety"] = "safety"


@dataclass(frozen=True, slots=True)
class GeneralSupport:
    org: str  # split later by data/clean/org_splits.csv
    kind: Literal["general_support"] = "general_support"


Label = Ethics | Reliability | Capabilities | Safety | GeneralSupport
Estimate = Literal["low", "central", "high"]

MIN_SCORE: dict[Estimate, Score] = {"low": 3, "central": 2, "high": 1}


def counts_as_safety(label: Label, estimate: Estimate) -> bool:
    match label:
        case Safety(score=s):
            return s >= MIN_SCORE[estimate]
        case Ethics() | Reliability() | Capabilities() | GeneralSupport():
            return False
