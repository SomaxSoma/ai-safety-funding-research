"""Typed taxonomy. See docs/taxonomy.md. Only Safety rows count toward the safety total."""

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
    "unspecified",  # Class 4 by funder intent, topic not stated
]
Score = Literal[1, 2, 3]
Estimate = Literal["low", "central", "high"]
MIN_SCORE: dict[Estimate, Score] = {"low": 3, "central": 2, "high": 1}


@dataclass(frozen=True, slots=True)
class Ethics:  # Class 1
    kind: Literal["ethics"] = "ethics"


@dataclass(frozen=True, slots=True)
class Reliability:  # Class 2
    kind: Literal["reliability"] = "reliability"


@dataclass(frozen=True, slots=True)
class Capabilities:  # Class 3
    kind: Literal["capabilities"] = "capabilities"


@dataclass(frozen=True, slots=True)
class Safety:  # Class 4
    subdomain: Subdomain
    score: Score
    kind: Literal["safety"] = "safety"


@dataclass(frozen=True, slots=True)
class NotAI:  # outside the AI taxonomy (animal welfare, global health, ...)
    kind: Literal["not_ai"] = "not_ai"


@dataclass(frozen=True, slots=True)
class Transfer:  # funder-to-funder money; counted once at the final recipient
    kind: Literal["transfer"] = "transfer"


Label = Ethics | Reliability | Capabilities | Safety | NotAI | Transfer


def counts_as_safety(label: Label, estimate: Estimate) -> bool:
    match label:
        case Safety(score=s):
            return s >= MIN_SCORE[estimate]
        case Ethics() | Reliability() | Capabilities() | NotAI() | Transfer():
            return False
