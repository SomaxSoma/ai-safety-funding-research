# Classification audit (2026-12-12)

Pipeline: `src/parse.py` -> `data/clean/flows.csv` (6,333 grants) -> `src/classify.py` -> `data/clean/labeled.csv`.

## Evidence used for safety dollars
| Method | Share of safety $ |
|---|---|
| Known org (primary focus of recipient) | 69.1% |
| Keyword (strong safety terms) | 14.8% |
| Funder intent (AI grant inside a safety program) | 8.5% |
| Manual override with written reason | 7.6% |

77% of safety dollars rest on org identity or manual review. 8.3% have subdomain "unspecified".

## Manual review
- Reviewed the 80 largest safety grants (63% of safety dollars) by hand. 13 overrides, each with a reason in `data/manual/overrides.csv`.
- Reviewed every NSF/UKRI row labeled safety (93 rows).

## Random audit (seed 7, 40 philanthropy rows)
- Class correct: 36 of 40 (90%).
- Misses fixed by rule: Timaeus (org added), "Alignable Structures" workshop (regex widened).
- False positive fixed: LLM replication games (override).
- Open ambiguous cases: Institute for Security and Technology (AI is one of several topics), CG "Early-Career Funding" (not AI specific). Left as not_ai.
- Subdomain accuracy is lower than class accuracy. Subdomain charts are indicative only.

## Rule changes forced by the audit
1. Science funders (NSF, UKRI): abstracts use "catastrophic", "existential", "advanced AI" loosely. Rule now needs a core safety term in the title.
2. Interpretability in a title counts only with language model / transformer / foundation model, per the user boundary rule. Domain-only interpretability goes to Class 2.
3. NSF SLES (Safe Learning-Enabled Systems) grants get score 2: safety-motivated, mostly narrow autonomy.

## External validation: Coefficient Giving
| Year | Bottom-up central (public archive) | CG self-reported commitments | Coverage |
|---|---|---|---|
| 2024 | $140.7M | $168M | 84% |
| 2025 | $196.4M (Jan-Jun only) | $351M (full year) | archive ends mid-2025 |
| 2026 | no grant records | "on track for over $1B" | top-down only |

Source of self-report: `data/raw/docs/cg_urgently_scaling_2026.html`. "Committed" means formally recommended grants.
CG's category (technical AI safety, security, fieldbuilding) is close to Class 4 but not identical.

## Known limits
- Keyword rules cannot read intent. The largest grants were reviewed; the long tail was not.
- NSF/UKRI data covers only grants that match 9 search phrases. Class 1-3 totals from them are partial context, not the full federal AI budget.
