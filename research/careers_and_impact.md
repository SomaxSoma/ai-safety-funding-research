# Careers, research output, drivers and impact (2026-12-12)

Script: `uv run python -m src.careers` -> `data/clean/pay.csv`, `papers.csv`, `per_researcher.csv`.

## 1. Pay (US H-1B wage filings, base pay only, 2019-2026)
Source: h1bdata.info mirror of DOL LCA disclosure data. Base pay excludes equity and bonus.

| Employer group | Filings | p25 | Median | p75 |
|---|---|---|---|---|
| OpenAI | 495 | $240k | $280k | $342k |
| Anthropic | 433 | $172k | $214k | $300k |
| Google Research Engineer | 168 | $182k | $196k | $225k |
| Google Research Scientist | 890 | $169k | $187k | $206k |
| Safety nonprofits and startups (FAR, Redwood, MIRI, METR, CAIS, Goodfire) | 72 | $114k | $150k | $192k |

- Safety nonprofits pay about 46% less base than OpenAI at the median ($150k vs $280k), and lose more on equity.
- The nonprofit median rose from $75-110k (2019-2021) to $180k (2025-2026). Money growth raised pay.
- Anthropic median fell in 2025-2026 ($320k to $188-195k). Filings rose from 55 to 159-199. Hiring widened to non-research roles. This is a mix effect, not a pay cut.
- Labs file almost every researcher as "Member of Technical Staff". Filings cannot separate safety staff from others.
- Most filings with "safety" in the title are Trust and Safety (content moderation). That is not AI safety in the taxonomy.
- Anthropic Fellows pay about $3,850/week (X lead #9, not verified).

### 1b. Raw DOL file (FY2026 Q4, filings received mostly Jun-Sep 2026, certified, annual pay)
Source: `data/raw/dol_lca/LCA_Disclosure_Data_FY2026_Q4.xlsx` (sha256 in manifest; not in git). Output `data/clean/dol_pay.csv`.

| Employer | Filings | Pay range low (median) | Pay range high (median) | Midpoint | Prevailing wage | Level IV share |
|---|---|---|---|---|---|---|
| OpenAI | 72 | $250k | $460k | $355k | $162k | 6% |
| Anthropic | 46 | $193k | $350k | $280k | $181k | 41% |
| Meta | 888 | $224k | $224k | $224k | $166k | 40% |
| xAI | 24 | $213k | $220k | $215k | $150k | 17% |
| Google | 1,592 | $213k | $213k | $213k | $187k | 34% |
| Microsoft | 976 | $179k | $179k | $179k | $149k | 16% |
| FAR AI + Goodfire | 2 | $186k | $265k | $225k | $185k | 50% |

- New finding: OpenAI and Anthropic file wide pay ranges. h1bdata shows only the low end. So section 1 understates lab pay.
- Midpoints ($280k, $355k) average about $317k. The lab estimate uses $300k base. The assumption holds; no change.
- OpenAI pays about 2.2x the government prevailing wage at the midpoint. Big tech pays 1.1-1.35x.
- h1bdata had only 2 of 52 Anthropic and 0 of 73 OpenAI filings from Jun-Sep 2026. It lags by months.
- Only one quarter is in this file. Earlier quarters would need more DOL files.

## 2. Research output (OpenAlex, US + UK institutions, phrase in title or abstract)
| Phrase | 2021 | 2023 | 2025 | 2026 |
|---|---|---|---|---|
| "AI safety" | 27 | 52 | 251 | 466 |
| "AI alignment" | 3 | 21 | 134 | 229 |
| "mechanistic interpretability" | 9 | 22 | 164 | 479 |
| "reward hacking" | 5 | 5 | 80 | 289 |
| "AI governance" | 26 | 82 | 601 | 1,521 |
| "jailbreak" | 1 | 24 | 313 | 523 |
| "prompt injection" | 0 | 11 | 182 | 703 |
| "large language model" | 67 | 3,765 | 22,207 | 30,913 |

- Safety-phrase papers grew about 17x from 2021 to 2026.
- Core safety phrases are 2-5% of LLM papers since 2023. Safety research grows with the field, not faster.
- 2026 counts are from mid-December. Indexing lag makes 2026 a little low.
- "sparse autoencoder" is not used: the term had non-AI uses before 2023.

## 3. Money vs people (the main driver question)
- 2025 central funding (incl. labs) $608M. Census FTE 2025: 604 technical + 489 non-technical = 1,093.
- Funding per FTE: low $388k, central $556k, high $888k.
- Loaded cost of one researcher: $160-420k (nonprofit median $157k x 1.4 up to lab median $300k x 1.4).
- So central funding already covers every counted person at full cost, with money left over.
- Caveat: the census is global and our funding is US + UK only. Per-FTE money is therefore an underestimate.
- In 2026 funding roughly doubled (CG > $1B). Headcount grows about 21%/yr (census). Money per person rises fast.

This supports the claim that people and organizations, not money, limit the field now (X leads #5, #7).
The counter-view (lead #8) is that the limit is senior mentors and good projects, not people in general. Both views fit the data.

## 4. What drives the money
| Driver | Evidence | Direction |
|---|---|---|
| Wealth of a few donors | CG (Moskovitz) is 39% (2024), 58% (2025), 77% (2026) of central funding incl. labs; SFF (Tallinn) next | Up, but fragile |
| Lab wealth and recapitalization | OpenAI Foundation ~$130B equity (lead #1); Anthropic staff donors | Up from 2027 |
| Government institutes | UK AISI ~£66M/yr; US CAISI $10-11M/yr, FY2027 request $28M | Flat UK, small up US |
| Capability jumps (ChatGPT, 2022-2023) | Safety papers and funding both turn up in 2023 | Up |
| Policy politics | US shift from "safety" to "standards and innovation" (AISI renamed CAISI, 2025) | Down risk in US government |

## 5. What holds it back
- Absorptive capacity: few orgs and senior researchers can take large grants (section 3).
- Pay gap: nonprofits pay ~45% less base than labs, plus no equity.
- Concentration: one funder dominates. A change in its strategy moves the whole field.
- Measurement: labs do not publish safety spend; the estimate range is 10x.

## 6. Societal impact, advantages, disadvantages
These are reasoned from the data, not measured outcomes. No dataset measures risk reduction.

Advantages:
- Third-party evaluation exists now (METR, Apollo, UK AISI) and labs pay for it (lead #10).
- Field-building money (MATS, BlueDot) created a training pipeline; 21%/yr headcount growth.
- Open research output (interpretability, jailbreak, prompt-injection papers) also improves security of deployed AI.

Disadvantages and risks:
- Concentration on one or two donors gives them large influence over research agendas.
- Safety work inside labs can also improve capabilities (dual use). Our taxonomy scores it lower for this reason.
- Fast money growth with fixed senior talent can lower the average quality of funded work.
- Lab safety spend is unaudited. Public claims cannot be checked.

## Limits
- H-1B data covers only visa holders, about a minority of US staff. Pay of US citizens may differ.
- Phrase search misses papers that do safety work without the phrase.
- The DOL raw file covers one quarter only. Safety nonprofits have 2 filings in it.
