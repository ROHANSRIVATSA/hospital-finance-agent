# Project plan

An agent that answers multi-step questions about US hospital finances with tools over public CMS cost reports, a benchmark that measures how reliable it is, and an MCP server (`hcris-mcp`) that other people can install.

Each phase ends with a PR and a stop for review.

## Phases

### Phase 0: setup

Repo, uv project, ruff, pytest, CI, standing rules, this plan. Done when CI is green on the PR.

### Phase 1: data and tools

- Load 3 fiscal years of HCRIS into one DuckDB file, opened read-only by the server.
- About 10 metrics built from the public CMS instructions, each hand-checked against one hospital's worksheet.
- The Chapter 40 instructions split by section and searched with BM25. Every passage carries its section number.
- Six MCP tools with unit tests:

| Tool | Purpose |
|---|---|
| `hcris_find_hospitals` | Search by name, state, type or size |
| `hcris_get_financials` | Chosen metrics for chosen hospitals and years in one call |
| `hcris_compare_hospitals` | Rank hospitals on a metric, with totals |
| `cms_manual_search` | Passages from the instructions with section citations |
| `hcris_run_sql` | Read-only SQL, for questions the other tools cannot answer |
| `report_export` | Write a report file; the only write action, needs approval |

Done when the server works from Claude Code.

### Phase 2: benchmark and baseline

- 45 tasks (30 dev, 15 held-out and locked) in 8 categories, 3 to 6 tasks each: single lookup, multi-year trend, comparison or ranking, policy question, data plus policy, should abstain, ambiguous, injection.
- Code graders that run a reference query for every numeric task. One LLM judge for policy explanations and ambiguous tasks, calibrated on about 30 hand labels (true positive and true negative rates).
- A runner: 3 trials per task, pass@1, pass^3, tokens, cost, latency, tool calls. JSONL traces.
- A plain-loop agent: call the model, run the tool it asks for, repeat until it answers.

Done when the baseline results on dev are committed.

### Phase 3: error analysis and tool design

Read and group the baseline failures. Compare the raw SQL tool alone with the workflow tools on success, tool errors and tokens per task.

### Phase 4: patterns

One experiment each, with a before and after on the dev tasks it targets, logged in `docs/EXPERIMENTS.md` as kept or rejected: context management, reflection (a verifier), planning, routing, multi-agent.

### Phase 5: safety

Read-only connection, SQL allow-list, strict argument schemas, tool annotations, approval before `report_export`, and 6 injection tasks with planted instructions. Attack success rate with defenses off and on.

### Phase 6: release and users

One held-out run, README with results, PyPI and MCP Registry, 3 to 5 users. Questions the agent gets wrong become benchmark tasks, and one release ships from their feedback.

## Corrections from checking current sources (2026-12-24)

### HCRIS data

- **Location.** The hospital form page moved to [cms.gov/data-research/.../hospital-2552-2010-form](https://www.cms.gov/data-research/statistics-trends-and-reports/cost-reports/hospital-2552-2010-form). Files are at `https://downloads.cms.gov/FILES/HCRIS/HOSP10FY<year>.ZIP`. Years 2010 to 2026 exist. The current files are dated 2026-10-05, and CMS replaces them in place, so the build records a sha256 per file.
- **Layout.** Each zip holds three CSVs with no header row: `HOSP10_<year>_rpt.csv` (one row per report), `_nmrc.csv` (numeric cells) and `_alpha.csv` (text cells), joined on the report record number. A cell is addressed by worksheet code, line and column, for example `G300000, 00300, 00100`. Column names come from the data dictionary in [hospital2010-documentation.zip](https://www.cms.gov/files/zip/hospital2010-documentation.zip), which dates from 2012 to 2015.
- **Size.** 2023 is 137 MB zipped and 825 MB unzipped: 6,109 reports, 19.6 million numeric cells, 3.8 million text cells. Its numeric table loads into DuckDB in 4 seconds on this laptop and takes 170 MB. Three years of every worksheet would be over 500 MB; worksheets S and G, A, and the main C and E parts are about 22% of the numeric rows.
- **What a file year means.** The 2023 file holds reports whose period begins from October 2022 to September 2023. A hospital whose year ends in June calls the report starting July 2023 "FY 2024". Tools return the period dates, and the benchmark needs tasks that test this.
- **More than one report per hospital.** 62 of 6,046 providers in 2023 have two or more reports, usually short periods. The metrics need a stated rule for these.
- **Report status differs by year.** 70% of 2023 reports are settled or reopened, against 25% for 2024; the rest are as submitted or amended by the hospital. Newer numbers can still change.
- **Hospital names.** The report table has no names. They come from Worksheet S-2 Part I in the text table (line 3, column 1). CMS also ships `HOSP10_PRVDR_ID_INFO.CSV`, but it covers only each hospital's latest report and its `FYB` and `FYE` headers are swapped.

### Chapter 40 instructions

- **Source.** The hhs.gov guidance link returns 403 to scripts. The CMS [PRM Part 2 page](https://www.cms.gov/regulations-and-guidance/guidance/manuals/paper-based-manuals-items/cms021935) links `p152_40.zip`, which holds Transmittal 25 (February 2026).
- **Newest version.** Transmittal 26 (June 30, 2026) is out as [r26p240i.pdf](https://www.cms.gov/files/document/r26p240i.pdf) (instructions) and `r26p240f.pdf` (forms). It is the full chapter, not only the changed pages: 648 pages with a text layer, 86 numbered sections found by a first pattern match. Use Transmittal 26.
- **Long sections.** 1.8 million characters over 86 sections averages about 21,000 per section, so sections are split further by worksheet line, and each passage keeps its section number.
- **Version mismatch.** Transmittal 26 mainly applies to periods ending on or after June 30, 2026, after the years loaded here. Citations name the transmittal.

### MCP Python SDK

- Current version is 2.4.1. Version 2 renamed `FastMCP` to `MCPServer` (`from mcp.server import MCPServer`), and the old import path is gone. Pin `mcp>=2.4,<3`.
- Annotations are snake_case in Python: `ToolAnnotations(read_only_hint=True)`. The docs call them hints, not security.
- Only a `ToolError` message reaches the model. Any other exception shows a generic error, so fix-your-call messages must be raised as `ToolError`.
- Approval for `report_export`: `ctx.elicit()` fails on connections using the 2026-07-28 protocol. Use the resolver form (`Resolve` and `Elicit`), and refuse the write when the client does not support elicitation.
- Tests can call the server in memory with `mcp.Client(server)`.

### MCP Registry

- Still in preview; the docs warn of breaking changes or data resets before general availability.
- The name must start with `io.github.<username>/`. The registry source compares this prefix case-sensitively, so use `io.github.ROHANSRIVATSA/hcris-mcp`.
- The PyPI README must contain `mcp-name: io.github.ROHANSRIVATSA/hcris-mcp`. The description is limited to 100 characters.
- A published version cannot be changed, and entries can be hidden but not fully removed.
- `mcp-publisher` has an Intel Mac binary. GitHub Actions can publish with OIDC and no stored secret.
- `hcris-mcp` is free on PyPI, and a registry search for "hcris" returns nothing.

### Gemini free tier

- `gemini-3.5-flash-lite` and `gemini-3.8-flash` are both stable, on the free tier, and support function calling. No shutdown date is announced for either.
- The docs do not publish free-tier limits for these models. Last read from AI Studio on 2026-12-22: Flash-Lite 15 requests a minute and 500 a day, 3.8 Flash 5 a minute and 20 a day. Limits are per project, so Project 1 and this repo share them if they use the same Google project. They reset at midnight Pacific.
- The Interactions API is now the recommended interface for new projects. `generateContent`, which Project 1 used, is called legacy but still fully supported.
- In a stateless tool loop, the model's steps, including thought signatures, must be sent back unchanged, with each tool result carrying its call ID and name.
- 3.8 Flash list price doubles on 2027-01-01, from $0.75 / $3.75 to $1.50 / $7.50 per million input / output tokens. Reference costs must state the date of the price.

### Effects on the plan

- **A full dev run nearly fills a day.** 30 tasks x 3 trials x about 4 calls is 360 requests. Project 1 saw 41 and 53 failed calls on two 150-document runs, which is about 30% extra. At that rate 360 becomes about 470 of 500, before any judge calls. Plan one full dev run per day with nothing else on Flash-Lite, and expect some to need a second day. Each one also passes half the daily quota, so each needs approval.
- **Routing cannot use 3.8 Flash as planned.** 20 requests a day is about 5 agent trials.
- **Users do not need an API key for the server.** In Claude Desktop or Claude Code, the host's model calls the tools. Only the agent and benchmark in this repo need a Gemini key.
- **A PyPI install does not include the data.** The database is too large for the package, so the server needs a way to get it on first use.

## Open decisions

Each has a recommendation; none is settled.

| Decision | Needed by | Recommendation |
|---|---|---|
| Which 3 fiscal years | Phase 1 | 2022, 2023 and 2024. The 2025 file has 3,805 reports against about 6,100 in a full year. |
| How users get the data | Phase 1 (affects the build) | Load only the worksheets the metrics and SQL tool need, and publish the DuckDB file as a GitHub Release asset with a sha256 that the server checks. The alternative is a build command that downloads about 409 MB from CMS. |
| Gemini API | Phase 2 | Interactions API with `store=false`, behind the provider interface, so the loop owns its history. |
| Strong model for routing | Phase 4 | Read the limits of the other free models in AI Studio first. If none allows about 100 requests a day, route between thinking levels of Flash-Lite, or reject routing on quota and say so. |
