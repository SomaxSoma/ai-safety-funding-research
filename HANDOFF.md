# HANDOFF

## Goal
Measure US and UK AI safety funding 2015-2026 from raw data. Explain why it is at its level.
Project 2027 with a backtested model. Connect funding to jobs, pay and societal impact.
Deliver a reproducible repo, a markdown report and a plotly HTML report.

## Context
- Taxonomy: `TAXONOMY.md` (user Classes 1-4 plus additions). Only Class 4 counts as safety.
- Scope: US and UK only. Global is a stated limitation.
- Stack: Python 3.12 via uv (`uv sync`), pandas, plotly, httpx. `uv run mypy src` (strict) and `uv run ruff check src` (ALL rules) must pass.
- Code style: frozen dataclasses with Literal `kind` tags (discriminated unions), `match` with exhaustiveness. Linear pipeline, few branches.
- Planned raw sources: Open Philanthropy grants CSV, SFF lists, EA Funds/LTFF grants, ProPublica 990 API, NSF award API, UKRI Gateway to Research, UK AISI budget documents, SEC EDGAR capex, DOL H-1B LCA files, OpenAlex and arXiv APIs, BLS CPI.
- Cross-checks only: Stanford AI Index, CSET ETO, McAleese LessWrong overviews, Metaculus.
- User works step by step. Check in with the user after each step.

## Done
- 2026-12-12: Step 1. Repo, venv, strict lint config, taxonomy (`TAXONOMY.md`, `src/taxonomy.py`).

## Current state
- Setup works. mypy strict and ruff pass. No data downloaded yet.

## Next
- Step 2: fetch raw data into `data/raw/<source>/` with a manifest (URL, date, sha256).
- Then: clean, dedupe, classify; aggregate and validate; 2027 model and backtest; careers and impact; charts and report.
- Open: lab-internal safety spend has no public source. Plan is a headcount x salary estimate with a wide range.
