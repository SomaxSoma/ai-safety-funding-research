# HANDOFF

## Goal
Measure US and UK AI safety funding 2015-2026 from raw data. Explain why it is at its level.
Project 2027 with a backtested model. Connect funding to jobs, pay and societal impact.
Deliver a reproducible repo, a markdown report and a plotly HTML report.

## Context
- Taxonomy: `docs/taxonomy.md` (user Classes 1-4 plus additions). Only Class 4 counts as safety.
- Scope: US and UK only. Global is a stated limitation.
- Stack: Python 3.12 via uv (`uv sync`), pandas, plotly, httpx. `uv run mypy src` (strict) and `uv run ruff check src` (ALL rules) must pass.
- Code style: frozen dataclasses with Literal `kind` tags (discriminated unions), `match` with exhaustiveness. Linear pipeline, few branches.
- Planned raw sources: Open Philanthropy grants CSV, SFF lists, EA Funds/LTFF grants, ProPublica 990 API, NSF award API, UKRI Gateway to Research, UK AISI budget documents, SEC EDGAR capex, DOL H-1B LCA files, OpenAlex and arXiv APIs, BLS CPI.
- Cross-checks only: Stanford AI Index, CSET ETO, McAleese LessWrong overviews, Metaculus.
- User works step by step. Check in with the user after each step.

## Done
- 2026-12-12: Step 1. Repo, venv, strict lint config, taxonomy (`docs/taxonomy.md`, `src/taxonomy.py`).
- 2026-12-12: Step 2. Raw data fetched by `uv run python -m src.fetch` (537 files, 22 MB, `data/raw/manifest.csv` has URL + sha256). X leads in `research/x_signals.md`.
- 2026-12-12: Gap fixes. CAISI numbers from CRS. CG self-reported totals saved (2024 $168M, 2025 $351M, 2026 >$1B). DOL raw LCA file waits on a manual save in the browser pane.
- 2026-12-12: Step 3. `src/parse.py` (6,333 grants, 5 sources) and `src/classify.py` (taxonomy labels, transfers removed, 13 manual overrides). Audit in `research/classification_audit.md`: 90% class accuracy on a random sample; CG bottom-up 2024 = 84% of CG self-report.
- 2026-12-12: Government lines in `data/manual/government_lines.csv` (file + page per figure). US CAISI: FY24 $10.0M, FY25 $10M (range 10-18), FY26 $11.0M, FY27 request $27-28M. UK AISI £66m/yr; Taskforce £100m (2023).
- 2026-12-12: Step 4. `src/aggregate.py` -> `data/clean/annual.csv` (committed and disbursed views; low/central/high; 2025 USD). FLI added from 990s. Validation in `research/validation.md`: 990 coverage 59%; matches McAleese on SFF, LTFF, NSF; CG gap is definitional. Central: 2024 $332M, 2025 $476M, 2026 $1.1B (excl. labs).
- 2026-12-12: Step 5. Lab-internal estimate (census FTE x H-1B pay x loaded cost; 2025 central $132M). `src/forecast.py`: backtest picks log-linear (MdAPE 40%, bias -35%). 2027 central total ~$1.5B point, funded p10-p90 $1.3-2.7B. Notes in `research/labs_and_forecast.md`. DOL LCA FY2026 Q4 xlsx saved by user, in manifest, not committed (gitignored, 80 MB).
- 2026-12-12: Step 6. `src/careers.py`: H-1B pay by employer group, OpenAlex paper counts, funding per census FTE ($556k central 2025). Notes in `research/careers_and_impact.md`.
- 2026-12-12: DOL LCA FY2026 Q4 parsed with python-calamine (user approved). Lab pay ranges: OpenAI $250-460k, Anthropic $193-350k. Confirms $300k base in lab estimate. Needs the xlsx in data/raw/dol_lca/ to rerun (not in git).
- 2026-12-12: Step 7. `src/report.py` + `report/template.html` -> `report/index.html` (Plotly 2.35.2 from CDN). `REPORT.md` summary. Published as private artifact https://claude.ai/artifact/7pPuZGsEASNdBhdyMXDy5A. Fixed bug: FLI rows were labelled US government (totals unaffected; high estimate moved slightly). Nonprofit median pay corrected to $150k.

## Current state
Raw data on disk (rows):
- Coefficient Giving (ex Open Philanthropy) grants CSV: 2,714 grants, 355 in "Navigating Transformative AI".
- EA Funds grants: 1,694 (LTFF 700).
- SFF recommendations: 588 rows, rounds 2019-Q3 to 2026.
- ProPublica 990: 27 orgs. Latest filing year is 2024. 2025-2026 need other sources.
- NSF: 951 unique awards (9 phrases). UKRI GtR: 388 projects with 388 fund records.
- OpenAlex: paper counts by year, US+GB, 15 phrases plus all-works baseline.
- H-1B (h1bdata.info, mirrors DOL LCA filings with case IDs): Anthropic 433, OpenAI 497, small orgs 0-20.
- SEC: capex for MSFT/GOOGL/META/AMZN, R&D for 3 (Amazon uses another tag).
- Epoch: notable models, AI companies. FRED: CPI-U, USD/GBP.
- gov_docs: 6 UK pages, 1 CRS NIST page.

Known gaps:
- DOL raw LCA xlsx and commerce.gov / senate.gov PDFs return 403 to scripts.
- h1bdata has no rows for Google DeepMind (files as Google LLC) or xAI (X.AI Corp).
- No public source for lab-internal safety spend.

## Next
- 2026-12-12: Commit emails rewritten to GitHub noreply (local git config set to it). Repo made public: https://github.com/SomaxSoma/ai-safety-funding-research
- 2026-12-12: Repo restructured: README.md; hand-entered inputs moved to data/manual/; taxonomy to docs/taxonomy.md; h1b parsing and 990 check moved into src (careers.h1b, src/validate.py); `uv run python -m src.run` rebuilds all outputs (verified identical). Old email history purged locally (backup branch, refs/original, reflog, gc).
- 2026-12-12: Licenses added: LICENSE (MIT, code), LICENSE-DATA.md (CC BY 4.0, data and text; data/raw excluded).
- All planned steps done. Open: global scope; earlier DOL quarters; venture funding of safety startups; verify X leads (OpenAI Foundation grants). aggregate and validate; 2027 model and backtest; careers and impact; charts and report.
- Open: lab-internal safety spend has no public source. Plan is a headcount x salary estimate with a wide range.
