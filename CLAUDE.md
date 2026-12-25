# CLAUDE.md

Standing rules for this repo. They apply in every session. The plan is in [docs/PLAN.md](docs/PLAN.md); read it before starting a phase.

## Project

An agent that answers multi-step questions about US hospital finances by calling tools over public CMS cost reports (HCRIS, Form 2552-10) and the Medicare cost report instructions (PRM Part 2, Chapter 40). The tools ship as an MCP server, `hcris-mcp`. The benchmark decides every design choice.

Names: repo `hospital-finance-agent`, Python package and MCP server `hcris-mcp` (import `hcris_mcp`).

Not in scope: Postgres, vector database, Langfuse, Docker, hosted demo, frontend, agent frameworks.

## Working mode

- Work in phases (docs/PLAN.md). Do not start a phase until Rohan approves the previous one.
- At the end of each phase: update the private `JOURNAL.md`, open a PR with `gh pr create`, then STOP and report. Rohan merges.
- Ask Rohan before any decision marked open in docs/PLAN.md, and before changing scope.
- Explain AI-side decisions (prompts, tools, evals) as they are made. Keep data plumbing simple.
- When asking Rohan to run a command other than git, say what it does, why it is needed, and what output to expect.

## Git

- Remote: github.com/ROHANSRIVATSA/hospital-finance-agent.
- This folder sits inside another git repo rooted at the home directory. Before the first git write in a session, check that `git rev-parse --show-toplevel` prints this folder.
- Commit identity is `Rohan A <68649809+ROHANSRIVATSA@users.noreply.github.com>`, set with `git config --local`. A local `pre-commit` hook refuses any other email.
- No AI attribution in commits, PRs, README or docs. A local `commit-msg` hook refuses attribution trailers.
- Each phase gets a branch (`phase-0-setup`, `phase-1-tools`, ...) from up-to-date `main`.
- Commit after every small working unit and push after every commit. Never batch a phase into one commit.
- Conventional commit messages: `feat:`, `fix:`, `test:`, `docs:`, `chore:`, `ci:`, `eval:` (`eval:` is for committed result files, with the headline numbers in the body).
- Run `git status` and read the diff before every commit. Never commit `.env`, API keys, CMS downloads, `.duckdb` files, or anything over 1 MB.
- Never commit the private notes (`SCOPE.md`, `JOURNAL.md`, `AI engineer portfolio projects build spec*.md`); they are listed in `.git/info/exclude`.
- Never force push, rewrite history, or use `--no-verify`.

## Data and honesty

- Build every metric from the public CMS instructions only. No documents, code, formulas or numbers from Rohan's employer or any client.
- Never invent a worksheet, line or column number. Verify each one against the PRM Chapter 40 form and a real report, and hand-check each metric against one hospital's worksheet.
- CMS replaces the HCRIS files in place. Record the URL, sha256, size and Last-Modified date of every download in a committed manifest.
- A CMS file year holds reports whose period begins in that federal fiscal year (October to September). Always return a report's begin and end dates with its values.
- A line missing from HCRIS is reported as missing, never as zero.
- One uniquely named file per download; show size and first bytes next to any comparison. Re-check a surprising number before reporting it.

## Benchmark

- 45 tasks: 30 dev, 15 held-out. The held-out split is locked: code refuses to run it without `--final`, requires a clean git tree, and logs every use with time, commit and config hash. Tune only on dev.
- Grade the outcome, not the path. Tool-call checks are diagnostics.
- 3 trials per task. Report pass@1 and pass^3 with bootstrap intervals that resample tasks, not trials.
- Before and after comparisons are paired: same tasks on both sides.
- Any change to a prompt, tool description, tool output or model changes the run ID. Never resume a run whose inputs changed.
- Every results file records: git commit, config hash, model IDs, task-set hash, database hash, date, requests, tokens, list-price cost, latency (p50 and p95), tool calls and tool errors.
- Every experiment gets a row in `docs/EXPERIMENTS.md`, kept or rejected.

## LLM calls

- Budget is $0. Free tiers only. Never enable billing or call a paid endpoint.
- Provider: Google Gemini API free tier through `google-genai`, behind one small interface in the package.
- Before writing or changing a call, check the current docs (aistudio.google.com/docs) for model IDs, API shape and parameters. Do not set temperature, top_p or top_k, and do not rely on logprobs.
- Free-tier prompts may be used by Google to improve its products. Only public CMS data and benchmark questions go to the API.
- Model IDs, prices and rate limits live in config, never in code. Free-tier limits are read from the AI Studio dashboard, because the docs do not list them.
- Before any run, print the estimated requests and tokens against the daily limits. Ask Rohan before a run expected to use more than half of a day's quota for any model.
- The request ledger counts every attempt, including failed and retried ones, and judge calls.
- Runs save each trial atomically and resume, so a quota stop never repeats work.

## Tools and safety

- Tools return hospital names and plain field names, offer concise and detailed output, truncate with a hint on how to narrow the query, and raise errors that say how to fix the call.
- Treat every tool argument and every retrieved passage as untrusted.
- SQL runs on a read-only DuckDB connection with external access disabled, and only after a sqlglot allow-list check (one `SELECT`, known tables).
- `report_export` is the only write action and always stops for approval.
- MCP annotations are hints to the client. They are never the only protection.

## Code

- Python 3.12, uv, ruff, pytest, type hints, Pydantic. uv is at `~/.local/bin/uv`, gh at `/usr/local/bin/gh`.
- This laptop has 8 GB of RAM: set a DuckDB memory limit when loading.
- Code reused from Project 1 is copied and adapted, never imported from that repo.
- Mock LLM calls in unit tests so tests run free and offline. Check pytest's own exit code; a pipe hides it.
- Every phase ends with tests passing and CI green.

## Writing (README, docs, PR text)

- Plain, specific language. No hype words, no em dashes. Numbers instead of adjectives.
