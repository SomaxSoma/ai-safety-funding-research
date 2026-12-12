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
