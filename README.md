# Hospital Finance Agent and MCP Server

An agent that answers multi-step questions about US hospital finances by calling tools over public CMS cost report data, and `hcris-mcp`, the MCP server that provides those tools. A benchmark with repeated trials measures how often the agent is right.

**Status:** setup only. The server, agent and benchmark are not built yet, and there are no results to report. The phases are in [docs/PLAN.md](docs/PLAN.md).

## Data

- [CMS HCRIS hospital cost reports](https://www.cms.gov/data-research/statistics-trends-and-reports/cost-reports/hospital-2552-2010-form) (Form CMS-2552-10): the worksheet values each hospital reports to Medicare.
- [Provider Reimbursement Manual, Part 2](https://www.cms.gov/regulations-and-guidance/guidance/manuals/paper-based-manuals-items/cms021935), Chapter 40: the instructions that define each worksheet line.

Both are public. The cost reports hold totals per hospital; they contain no patient records.

## Development

Requires [uv](https://docs.astral.sh/uv/). uv installs Python 3.12 if it is missing.

```sh
uv sync
uv run hcris-mcp --version
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

## License

MIT
