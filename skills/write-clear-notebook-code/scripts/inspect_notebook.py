#!/usr/bin/env python3
"""Inspect a Jupyter notebook for code-clarity and debugging signals."""

from __future__ import annotations

import argparse
import ast
import json
import re
from pathlib import Path
from typing import Any


OBJECTIVE_PREFIX = "# Cell objective:"
ABSOLUTE_PATH_PATTERN = re.compile(r"(?:/Users/|/home/|[A-Za-z]:\\\\Users\\\\)")
PYTHON_CELL_MAGICS = {"%%capture", "%%debug", "%%prun", "%%time", "%%timeit"}


def _source_text(cell: dict[str, Any]) -> str:
    """Return cell source as text for either list or string notebook encodings."""
    source = cell.get("source", "")
    return "".join(source) if isinstance(source, list) else str(source)


def _first_nonempty_line(source: str) -> str:
    """Return the first non-empty source line or an empty string."""
    return next((line.strip() for line in source.splitlines() if line.strip()), "")


def _objective_line(source: str) -> str:
    """Return the line where a cell objective is allowed to appear."""
    lines = [line.strip() for line in source.splitlines() if line.strip()]
    if lines and lines[0].startswith("%%"):
        return lines[1] if len(lines) > 1 else ""
    return lines[0] if lines else ""


def _parse_python(source: str) -> tuple[ast.AST | None, str | None]:
    """Parse Python around line magics while excluding non-Python notebook syntax."""
    lines = source.splitlines()
    stripped = [line.lstrip() for line in lines]
    cell_magic_indexes = [index for index, line in enumerate(stripped) if line.startswith("%%")]
    python_cell_magic_index: int | None = None
    if cell_magic_indexes:
        magic_index = cell_magic_indexes[0]
        magic_name = stripped[magic_index].split(maxsplit=1)[0]
        if magic_name not in PYTHON_CELL_MAGICS:
            return None, "non-Python or unsupported cell magic not parsed as Python"
        python_cell_magic_index = magic_index
    has_line_command = any(
        line.startswith("%") or (line.startswith("!") and not line.startswith("!="))
        for line in stripped if line
    )
    sanitized_lines: list[str] = []
    in_command_continuation = False
    for original, line in zip(lines, stripped):
        index = len(sanitized_lines)
        is_command = (
            index == python_cell_magic_index
            or line.startswith("%")
            or (line.startswith("!") and not line.startswith("!="))
        )
        if in_command_continuation or is_command:
            sanitized_lines.append("")
            in_command_continuation = original.rstrip().endswith("\\")
        else:
            sanitized_lines.append(original)
    sanitized = "\n".join(sanitized_lines)
    try:
        tree = ast.parse(sanitized)
        if python_cell_magic_index is not None:
            note = "Python cell-magic header excluded while its body was analyzed"
        else:
            note = "notebook line magic or shell command excluded from Python analysis" if has_line_command else None
        return tree, note
    except SyntaxError as exc:
        return None, f"syntax not parsed: {exc.msg} (line {exc.lineno})"


def _max_control_depth(node: ast.AST) -> int:
    """Return maximum nested control-flow depth below an AST node."""
    control_nodes = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.Try, ast.With, ast.AsyncWith, ast.Match)

    def walk(current: ast.AST, depth: int) -> int:
        next_depth = depth + 1 if isinstance(current, control_nodes) else depth
        return max([next_depth, *(walk(child, next_depth) for child in ast.iter_child_nodes(current))])

    return walk(node, 0)


def analyze_notebook(path: Path, max_cell_lines: int = 40, max_function_lines: int = 40) -> dict[str, Any]:
    """Return notebook statistics plus actionable failures and warnings."""
    try:
        notebook = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {"path": str(path), "failures": [f"Notebook could not be read: {exc}"], "warnings": []}

    cells = notebook.get("cells")
    if not isinstance(cells, list):
        return {"path": str(path), "failures": ["Notebook has no valid cells list."], "warnings": []}

    code_cells = 0
    markdown_cells = 0
    functions: list[dict[str, Any]] = []
    failures: list[str] = []
    warnings: list[str] = []
    code_line_counts: list[int] = []
    cells_with_outputs = 0

    for index, cell in enumerate(cells):
        cell_type = cell.get("cell_type")
        source = _source_text(cell)
        if cell_type == "markdown":
            markdown_cells += 1
            continue
        if cell_type != "code":
            warnings.append(f"Cell {index}: unsupported cell type {cell_type!r}.")
            continue

        code_cells += 1
        line_count = len(source.splitlines())
        code_line_counts.append(line_count)
        first_line = _first_nonempty_line(source)
        objective_line = _objective_line(source)

        if not first_line:
            warnings.append(f"Cell {index}: empty code cell.")
        elif not objective_line.startswith(OBJECTIVE_PREFIX):
            warnings.append(f"Cell {index}: missing leading '{OBJECTIVE_PREFIX}'.")
        if line_count > max_cell_lines:
            warnings.append(f"Cell {index}: {line_count} lines exceeds review threshold {max_cell_lines}.")
        if ABSOLUTE_PATH_PATTERN.search(source):
            warnings.append(f"Cell {index}: source contains a user-specific absolute path.")

        outputs = cell.get("outputs", []) or []
        if outputs:
            cells_with_outputs += 1
        for output in outputs:
            if output.get("output_type") == "error":
                failures.append(f"Cell {index}: saved error output {output.get('ename', 'Error')}: {output.get('evalue', '')}")
            output_text = json.dumps(output, ensure_ascii=False)
            if ABSOLUTE_PATH_PATTERN.search(output_text):
                warnings.append(f"Cell {index}: saved output contains a user-specific absolute path.")

        tree, parse_note = _parse_python(source)
        if parse_note:
            warnings.append(f"Cell {index}: {parse_note}.")
        if tree is None:
            continue

        cell_functions = [
            node for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        ]
        if len(cell_functions) > 1:
            warnings.append(f"Cell {index}: defines {len(cell_functions)} functions; review whether each is independently testable.")

        for node in cell_functions:
            end_line = getattr(node, "end_lineno", node.lineno)
            function_lines = end_line - node.lineno + 1
            docstring = ast.get_docstring(node, clean=False)
            depth = _max_control_depth(node)
            functions.append({
                "name": node.name,
                "cell": index,
                "lines": function_lines,
                "has_docstring": bool(docstring),
                "control_depth": depth,
            })
            if not docstring:
                failures.append(f"Cell {index}: function '{node.name}' has no docstring.")
            if function_lines > max_function_lines:
                warnings.append(
                    f"Cell {index}: function '{node.name}' has {function_lines} lines; review threshold is {max_function_lines}."
                )
            if depth > 3:
                warnings.append(f"Cell {index}: function '{node.name}' has control-flow depth {depth}.")

    stats = {
        "total_cells": len(cells),
        "code_cells": code_cells,
        "markdown_cells": markdown_cells,
        "functions": len(functions),
        "cells_with_outputs": cells_with_outputs,
        "code_lines_min": min(code_line_counts, default=0),
        "code_lines_max": max(code_line_counts, default=0),
        "code_lines_average": round(sum(code_line_counts) / len(code_line_counts), 1) if code_line_counts else 0,
    }
    return {
        "path": str(path),
        "stats": stats,
        "functions": functions,
        "failures": failures,
        "warnings": warnings,
    }


def print_report(report: dict[str, Any]) -> None:
    """Print a compact human-readable inspection report."""
    print(f"Notebook: {report['path']}")
    stats = report.get("stats")
    if stats:
        print(
            "Summary: "
            f"{stats['total_cells']} cells | {stats['code_cells']} code | "
            f"{stats['markdown_cells']} markdown | {stats['functions']} functions | "
            f"code lines avg/max {stats['code_lines_average']}/{stats['code_lines_max']}"
        )
    findings = [("FAIL", item) for item in report.get("failures", [])]
    findings.extend(("WARN", item) for item in report.get("warnings", []))
    if not findings:
        print("PASS  No structural clarity findings.")
        return
    for level, message in findings:
        print(f"{level:<5} {message}")


def main() -> int:
    """Run notebook inspection from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notebook", type=Path)
    parser.add_argument("--max-cell-lines", type=int, default=40)
    parser.add_argument("--max-function-lines", type=int, default=40)
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args()

    report = analyze_notebook(args.notebook, args.max_cell_lines, args.max_function_lines)
    if args.as_json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print_report(report)
    return 1 if report.get("failures") else 0


if __name__ == "__main__":
    raise SystemExit(main())
