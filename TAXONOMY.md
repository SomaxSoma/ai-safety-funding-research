# Taxonomy

This file defines what counts as AI safety money. Every dollar in the dataset gets one class.
Only Class 4 is summed into the "AI safety" total. Classes 1 to 3 are kept for context and comparison.

Source: user taxonomy (Classes 1 to 4, boundary rules, subdomains A to G).
Additions marked **[ADDED]** are changes for funding analysis. The user taxonomy was built to classify papers.
Money also pays for things that are not papers: training, org overhead, security. The additions cover those.

## Classes

| Class | Name | In safety total |
|---|---|---|
| 1 | Ethics and Fairness | No (context) |
| 2 | Truthfulness, Reliability and XAI | No (context) |
| 3 | General Capabilities | No (denominator) |
| 4 | AI Safety (Frontier and Misalignment) | **Yes** |
| 5 | **[ADDED]** Unallocated general support | Split by rule, see below |

Class definitions, examples and the critical boundary rules are the user's, unchanged.
Full text: `docs/taxonomy_user_original.md`. Typed version: `src/taxonomy.py`.

## Class 4 subdomains

| Group | Subdomains |
|---|---|
| A Interpretability and Understanding | Interpretability, Monitoring |
| B Scalable Oversight and Value Learning | Multi-Agent Safety, Scalable Oversight, **[ADDED]** Cooperative AI (theory and mechanism design between AIs) |
| C Agent Foundations and Alignment Theory | Agent Foundations, **[ADDED]** Corrigibility (shutdownability, goal-content theory) |
| D Threat Modeling, Elicitation and Evaluations | Scheming and Deception, Dangerous Capability Evals, Biorisk, Safeguards, Model Organisms, Control, **[ADDED]** Evaluation Science and Infrastructure (eval tooling, third-party audit capacity) |
| E Capability Control and Unlearning | Alignment Training |
| F Robustness, Defense and Systemic Control | Red-Teaming, Adversarial Robustness, **[ADDED]** AI Security (model weight security, lab infosec, insider threat) |
| G Technical Governance and Policy | Policy and Governance, Strategy and Forecasting, AI Welfare |
| **[ADDED]** H Field-Building and Talent | Training programs (MATS, fellowships), university groups, career advising, conferences |

## [ADDED] Score (Class 4 only)

The user taxonomy says Class 4 "requires a score" but gives no scale. Proposed scale:

| Score | Meaning |
|---|---|
| 3 | Safety is the primary stated goal |
| 2 | Safety is a main goal and capability gain is a co-benefit |
| 1 | Safety-adjacent. The safety link is real but secondary |

Central estimate sums scores 2 and 3. High estimate adds score 1. Low estimate uses score 3 only.

## [ADDED] Counting rules for money

1. **One dollar, one count.** A regrant is counted once, at the last recipient. Funder-to-fund transfers are removed.
2. **Smallest unit wins.** Classify at the grant level if a description exists. Else at the org level.
3. **Class 5 split.** A general-support grant takes the recipient org's split. The org split comes from its
   own reports (990 program descriptions, annual reports). Each split is written in `data/clean/org_splits.csv`
   with its source.
4. **Multi-topic grants.** Split equally across named subdomains unless the source gives shares.
5. **Year.** The year the grant was awarded, not paid. Multi-year grants are spread evenly over stated years.
6. **Dollars.** All values in constant 2025 USD (BLS CPI-U annual average). GBP converted at the annual average
   rate of the award year, then deflated.
7. **Confidence.** Every row gets high, medium or low classification confidence.

## [ADDED] Funding source axis

Every row also gets a source type. This is a separate axis from the class.

| Source type | Example |
|---|---|
| Philanthropy | Open Philanthropy, SFF, LTFF |
| Government | UK AISI, NSF, US CAISI |
| Nonprofit own spend | MIRI, METR (from 990 expenses) |
| Lab internal (estimated) | Anthropic, OpenAI, Google DeepMind safety teams |
| Venture | Safety-focused startups |

## Scope limit

US and UK only. Money from other countries is out of scope. This is a stated limitation of the report.
