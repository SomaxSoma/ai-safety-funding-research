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

## 2026-12-12 Fetch design: one typed script, three job kinds
- Decision: `src/fetch.py` with a union of Static, Paged, Linked jobs. Every file goes into a manifest with sha256. Existing files are never re-downloaded or edited.
- Alternatives: one script per source; notebooks.
- Why: one engine, three cases, about 200 lines. The manifest makes every number traceable to a URL and a byte hash.

## 2026-12-12 h1bdata.info instead of raw DOL LCA files
- Decision: use h1bdata.info employer and title pages.
- Alternatives: DOL quarterly xlsx files.
- Why: dol.gov returns 403 to scripts. h1bdata republishes the same filings with DOL case numbers, so rows stay traceable.

## 2026-12-12 X used for leads only
- Decision: X posts go to `research/x_signals.md` as leads. A number enters the data only after a primary source confirms it.
- Alternatives: cite X posts directly.
- Why: posts are high signal but not records. Primary sources can be checked.

## 2026-12-12 Did not register for an OpenAlex API key
- Decision: use the free shared budget.
- Alternatives: register a key with the user's email.
- Why: the needed queries are few (16). Registering would send the user's email to a third party.

## 2026-12-12 Gap fixes
- Decision: CAISI numbers come from CRS IF13355 (FY2026 enacted AI measurement $56M; FY2027 request $73M incl. $16M CAISI; House FY2027 up to $15M CAISI). Senate FY26 summary gives NIST total only ($1.605B), no CAISI line. Amazon tech expense is not in SEC XBRL, so Amazon uses capex only.
- Alternatives: NIST FY2026 budget PDF (commerce.gov sits behind a Cloudflare human check); spoofed browser downloads (refused).
- Why: CRS is a primary congressional source and covers the lines needed.

## 2026-12-12 General support uses the org's primary focus, not % splits
- Decision: a general-support grant takes the recipient org's main subdomain and a score for how much of the org is Class 4 (ORGS in `src/classify.py`).
- Alternatives: per-org percentage splits from 990 program descriptions (the original Class 5 plan).
- Why: 990s describe programs in prose, not dollars by topic. Splits would be invented precision. Score 1-3 captures the main uncertainty (e.g. CSET and CNAS score 1, so they count only in the high estimate).

## 2026-12-12 Scope is the funder's country
- Decision: count money from US and UK funders, wherever it goes.
- Alternatives: count by recipient country.
- Why: the question is how much money flows into AI safety. All funders in the data are US or UK. Grants to Canada (MILA) or Israel are small and are noted.

## 2026-12-12 Science funders need safety words in the title
- Decision: NSF and UKRI grants are Class 4 only with a core safety term or general interpretability in the title, or NSF SLES (score 2).
- Alternatives: search the full abstract.
- Why: the audit found abstracts use safety words loosely (adult education, cyber workforce, cell biology).

## 2026-12-12 Coefficient Giving 2025-2026 from self-report
- Decision: use CG's own published commitments as the top-down figure where the public archive stops (after June 2025).
- Alternatives: extrapolate the archive.
- Why: CG publishes no individual grants after mid-2025. Its 2024 self-report ($168M) matches the archive within 16% ($140.7M), so the self-report is credible.

## 2026-12-12 US AISI/CAISI series from NIST primary documents
- Decision: FY2024 $10.0M (NIST VCAT Jun 2024), FY2025 $10M central with range $10M-$18M (NIST VCAT Jun 2025: $18M of $857M for AI and quantum, no AISI split), FY2026 $11.0M (NIST VCAT Jun 2026 and House SST charter agree), FY2027 request $28.0M (NIST) or $27M (House charter).
- Alternatives: secondary blog figure ($10M FY2026); FY2026 budget justification (no CAISI line in 92 pages).
- Why: two primary sources agree for FY2026. FY2025 has no published split, so it is a bounded estimate.

## 2026-12-12 Committed view is the headline
- Decision: headline numbers use the award year (committed). A disbursed view (multi-year grants spread) is kept as a check.
- Alternatives: disbursed as headline.
- Why: funders report commitments, and 2025-2026 CG data exists only as commitments.

## 2026-12-12 Unrecorded donors go in the high estimate only
- Decision: high estimate adds bottom-up philanthropy x (1/0.59 - 1), from the 990 coverage check.
- Alternatives: apply to central; ignore.
- Why: the gap is measured, but part of it is timing and unpublished CG grants (already in CG self-report from 2024). Central stays on recorded money.

## 2026-12-12 FLI counted from 990 expenses
- Decision: FLI total functional expenses, score 2; 2022 ($379M, mostly transfers to affiliates) score 1.
- Alternatives: leave FLI out (no grant database).
- Why: FLI is a large AI safety funder with no public grant data. Its 990 is the only raw record.

## 2026-12-12 Lab-internal spend from census headcount x pay
- Decision: McAleese 2025 census FTE (110) x multipliers 1/2/4, x $300k H-1B base x loaded 1.4/2.0/3.5.
- Alternatives: reuse McAleese 2023 $32M; lab headcount share of total staff; leave labs out.
- Why: census is the only org-by-org count; H-1B filings are primary pay data. Wide range shows the real uncertainty.

## 2026-12-12 Forecast method chosen by backtest
- Decision: pick the method with lowest median absolute error over 2018-2023 origins; bootstrap last five log growth rates for the band.
- Alternatives: fixed CAGR; ARIMA; Monte Carlo on named scenarios.
- Why: 12 data points do not support ARIMA. A backtest shows how wrong each method was, which a fixed choice does not.

## 2026-12-12 Talent vs money tested as funding per census FTE
- Decision: divide 2025 total funding by the McAleese census FTE count and compare with loaded cost per researcher.
- Alternatives: rely on insider statements from X only.
- Why: statements are leads; the ratio is a number from sources already in the study. Both views are reported.

## 2026-12-12 python-calamine to read the DOL file
- Decision: add python-calamine (project venv only) and read the xlsx with pandas.
- Alternatives: openpyxl (slower on 80 MB); stdlib zip/xml parser (more code); skip the file.
- Why: user approved; fastest reader, one line of code. Raw file shows pay ranges that h1bdata hides.

## 2026-12-12 Report as one HTML page drawn by Plotly.js from embedded data
- Decision: Python writes the numbers as JSON into a template; Plotly.js draws charts and follows the viewer's light/dark theme.
- Alternatives: Python plotly figures exported to HTML (one theme, heavy files); static PNGs via kaleido (needs a browser install, no hover).
- Why: one source of numbers, interactive hover, theme-aware, small file. REPORT.md carries the same findings as text.

## 2026-12-12 Repo made public, with noreply commit emails
- Decision: rewrite all commit emails to the GitHub noreply address, force-push, then make the repo public.
- Alternatives: make it public as is (personal email exposed); keep it private.
- Why: user asked for a public repo and chose to hide the personal email first.

## 2026-12-12 Repo layout: raw / manual / clean, one pipeline command
- Decision: hand-entered numbers live in data/manual/, generated files in data/clean/; every generated file comes from src/; src/run.py runs all steps.
- Alternatives: keep hand inputs in data/clean; a Makefile.
- Why: a reader must see which numbers were typed by a person and which were computed. A Python runner needs no extra tool on Windows.

## 2026-12-12 Licenses: MIT for code, CC BY 4.0 for data and text
- Decision: MIT for src/; CC BY 4.0 for data/manual, data/clean, research, docs and reports; data/raw excluded.
- Alternatives: no license; one license for all; CC0 for data.
- Why: user chose MIT + CC BY. data/raw is other organizations' material and cannot be relicensed.
