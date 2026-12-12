# AI safety funding in the US and UK, 2015-2027

Interactive version with Plotly charts: `report/index.html` (build: `uv run python -m src.report`).
Built 2026-12-12. All money in constant 2025 US dollars, by award year, US and UK funders only.

## Findings
1. AI safety funding passed $1 billion in 2026: central $1.26B (range $0.90-1.77B), including an estimate of lab-internal spend.
2. It grew about 47% a year from 2020 ($88M) to 2025 ($608M).
3. One funder dominates. Coefficient Giving (formerly Open Philanthropy) gave 39% of the central total in 2024, 58% in 2025 and 77% in 2026.
4. 2027 forecast: about $1.53B (80% range $1.53-2.88B). The method was tested on past years and was 35% too low on average, so this is probably low.
5. People limit the field more than money. Central funding per counted researcher is $556k in 2025, above the $160-420k full cost of one researcher.
6. Top labs pay more than twice what safety nonprofits pay (OpenAI filed range midpoint $355k; nonprofit median $150k base).
7. Safety papers from US and UK institutions grew about 17x from 2021 to 2026, at the same pace as large-language-model papers.

## Totals ($M 2025, committed)
| Year | Low | Central | High |
|---|---|---|---|
| 2020 | 44 | 88 | 235 |
| 2021 | 67 | 139 | 402 |
| 2022 | 98 | 187 | 880 |
| 2023 | 106 | 364 | 685 |
| 2024 | 258 | 441 | 751 |
| 2025 | 424 | 608 | 970 |
| 2026 | 895 | 1,260 | 1,768 |
| 2027 forecast | | 1,528 | p10 1,527, p90 2,875 |

- Low = only grants with safety score 3. Central = score 2 and up. High = score 1 and up, plus unrecorded donors.
- 2022 high includes about $379M that FLI moved to affiliated entities after its 2021 crypto gift.
- 2023 central includes the UK Frontier AI Taskforce (£100M).
- Full data: `data/clean/annual.csv`.

## Detail
- Validation: `research/validation.md`
- Lab-internal estimate and forecast: `research/labs_and_forecast.md`
- Careers, papers, drivers, impact: `research/careers_and_impact.md`
- Classification audit: `research/classification_audit.md`
- Taxonomy: `docs/taxonomy.md`
- Leads from X (not used as data): `research/x_signals.md`

## Limits
- US and UK funders only. Other countries are out of scope.
- Lab-internal spend is an estimate with a 10x range. Labs publish no figure.
- 2026 rests mostly on one commitment (Coefficient Giving, over $1B), not on money spent.
- Venture money into safety startups is not counted.
- Pay data covers H-1B visa holders only. The raw DOL file covers one quarter.
- Phrase searches miss papers that do safety work without the phrase.
