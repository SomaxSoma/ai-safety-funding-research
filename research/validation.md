# Validation (2026-12-12)

Totals: `uv run python -m src.aggregate` -> `data/clean/annual.csv`. All values constant 2025 USD unless marked nominal.

## Headline series (committed view, US + UK funders, $M 2025)
| Year | Low | Central | High |
|---|---|---|---|
| 2019 | 9 | 13 | 90 |
| 2020 | 27 | 37 | 56 |
| 2021 | 46 | 77 | 174 |
| 2022 | 72 | 112 | 619 |
| 2023 | 74 | 274 | 358 |
| 2024 | 219 | 332 | 357 |
| 2025 | 378 | 476 | 508 |
| 2026 | 839 | 1,100 | 1,209 |

- Lab-internal safety spend is NOT in these numbers yet (next step).
- 2023 central jump: UK Frontier AI Taskforce £100M (score 2).
- 2022 high: FLI moved ~$379M to affiliated entities after its 2021 crypto gift (score 1, high only).
- 2024-2026 Coefficient Giving uses its self-reported commitments; 2026 is "on track for over $1B".
- Disbursed view (multi-year grants spread) is lower after 2024 because 2025-2026 CG commitments have no grant records to spread. Use committed view for 2025-2026.

## Check 1: grant archive vs funder self-report
CG public archive, 2024 central: $140.7M nominal. CG self-report 2024: $168M. Coverage 84%.

## Check 2: grants given vs contributions received (IRS 990)
13 safety nonprofits, 33 org-years (2019-2024), `data/clean/validation_990.csv`.
- Pooled: grants in our data = 59% of 990 contributions.
- Largest gaps: MIRI 2021 ($25.8M received, crypto donors), METR 2024 ($13.6M received, $0.2M in data).
- Single-year ratios above 1 come from multi-year grants booked in the award year.
- Action: high estimate adds an "unrecorded donors" line = bottom-up philanthropy x (1/0.59 - 1). Not applied to CG self-reported years.

## Check 3: independent estimate (McAleese, LessWrong, updated Jan 2025)
Source: https://www.lesswrong.com/posts/WGpFFJo2uFe5ssgEb/an-overview-of-the-ai-safety-funding-situation (post text and author comment table).

| Funder | Year | McAleese | Ours (nominal) | Verdict |
|---|---|---|---|---|
| Open Phil / CG | 2023 | $46M | low $51.0M, central $86.4M | match at low |
| Open Phil / CG | 2024 | $63.6M | technical-only $53.2M, central $140.7M | gap is definition |
| SFF | 2023 | $30M | $19.4M | timing |
| SFF | 2024 | $13.2M | $24.3M | timing |
| SFF | 2023+2024 | $43.2M | $43.7M | match |
| LTFF | 2023 | $4.3M | $3.4M | match |
| LTFF | 2024 | $4.0M | $4.2M | match |
| NSF (SLES) | 2023, 2024 | ~$10M/yr | $8.9M, $14.2M | match |

Why CG differs: McAleese counts research "focused on reducing risks from advanced AI" and mostly technical work.
The user taxonomy also counts governance (group G: $44.1M in CG 2024) and field-building (group H: $43.5M).
His total for 2024 ($111.2M) excludes government institutes and labs. Ours includes UK AISI (~$88M/yr) and US CAISI.

His lab estimate ($32M/yr, range $19-54M) uses 2023 team sizes of 5-40 per lab. It is out of date and is not reused.

## What these checks do not cover
- Lab-internal spend (no public source; estimate next).
- Venture funding of safety startups (Goodfire, etc.): not in scope of the totals yet.
- Grants in other countries (scope limit).
