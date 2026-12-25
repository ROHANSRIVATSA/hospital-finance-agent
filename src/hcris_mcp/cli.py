"""Command line entry point. Commands are added phase by phase (see docs/PLAN.md)."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from hcris_mcp import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hcris-mcp",
        description="US hospital finances from public CMS cost reports.",
    )
    parser.add_argument("--version", action="version", version=f"hcris-mcp {__version__}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    parser.parse_args(argv)
    parser.print_help()
    return 0
