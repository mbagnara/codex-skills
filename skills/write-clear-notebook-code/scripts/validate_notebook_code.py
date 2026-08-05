#!/usr/bin/env python3
"""Validate notebook code conventions and fail on structural errors."""

from __future__ import annotations

import argparse
from pathlib import Path

from inspect_notebook import analyze_notebook, print_report


def main() -> int:
    """Validate one notebook and return a CI-friendly exit code."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notebook", type=Path)
    parser.add_argument("--max-cell-lines", type=int, default=40)
    parser.add_argument("--max-function-lines", type=int, default=40)
    parser.add_argument(
        "--warnings-as-errors",
        action="store_true",
        help="Return a failure when review warnings are present.",
    )
    args = parser.parse_args()

    report = analyze_notebook(args.notebook, args.max_cell_lines, args.max_function_lines)
    print_report(report)

    failures = report.get("failures", [])
    warnings = report.get("warnings", [])
    if failures or (args.warnings_as_errors and warnings):
        print(f"\nValidation failed: {len(failures)} failure(s), {len(warnings)} warning(s).")
        return 1

    print(f"\nValidation passed with {len(warnings)} review warning(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
