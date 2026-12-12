# DECISIONS

## 2026-12-12 Scope US and UK only
- Decision: count US and UK money only.
- Alternatives: global.
- Why: raw data is much better for US and UK. User chose this. Global is a stated limitation.

## 2026-12-12 Taxonomy additions
- Decision: add Class 5 (general support), subdomain group H (field-building), Cooperative AI, Corrigibility, Eval Science, AI Security, a 1-3 score, counting rules, a source-type axis.
- Alternatives: use the user's paper taxonomy as is.
- Why: the user taxonomy classifies papers. Money also pays for training, overhead and security. Without these, large shares of grants have no class. The user taxonomy named a score but gave no scale.

## 2026-12-12 Score maps to the estimate range
- Decision: low = score 3 only, central = score 2+, high = score 1+.
- Alternatives: one point estimate.
- Why: the safety boundary is the largest source of uncertainty. This makes it visible.

## 2026-12-12 Python via uv, plotly for charts
- Decision: uv-managed Python 3.12 in a project venv. plotly for charts (user choice).
- Alternatives: system Python install, matplotlib.
- Why: no Python was on the machine. uv installs it without a global install.

## 2026-12-12 Strict lint
- Decision: mypy strict with exhaustive-match, ruff with ALL rules, max complexity 6.
- Alternatives: default rule sets.
- Why: user asked for strict typing and few branches. Complexity cap enforces few branches.
