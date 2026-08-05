---
name: write-clear-notebook-code
description: Generate, extend, simplify, review, refactor, document, and validate Python code inside Jupyter notebooks using small purpose-driven cells, single-responsibility functions, explicit cell objectives, concise docstrings, logical block comments, visible intermediate states, and reproducible execution. Use when Codex is asked to implement or modify code in an .ipynb file, add or change notebook functions, split complex cells, simplify notebook code, preserve existing section objectives and downstream contracts, or make notebook code easier to understand and debug.
---

# Write Clear Notebook Code

Treat a notebook as an executable explanation. Make each code cell a useful debugging stop rather than an arbitrary container for lines.

## Select the operating mode

- **Generate:** add new code that fits the notebook's existing sections and conventions.
- **Extend:** add behavior while preserving public names, inputs, outputs, and downstream consumers.
- **Simplify:** reduce nesting, duplication, hidden state, or mixed responsibilities without changing required behavior.
- **Refactor:** split or reorganize code while preserving its observable contract and execution order.
- **Review:** inspect clarity, boundaries, dependencies, outputs, and risks without editing unless requested.

## Follow the workflow

1. Inspect the target section, nearby markdown, preceding definitions, and downstream consumers.
2. State the functional contract: required inputs, produced state or return value, side effects, and invariants.
3. Map the responsibilities before choosing cell boundaries.
4. Preserve the section objective, notebook order, user constraints, and existing external behavior.
5. Implement the smallest coherent cells and functions that make the flow easy to inspect.
6. Validate notebook structure, code contracts, saved outputs, and downstream references.
7. Summarize what changed, what was preserved, and what was verified.

For detailed cell rules, read [references/cell-design.md](references/cell-design.md). For function work, read [references/function-design.md](references/function-design.md). For a behavior-preserving split or cleanup, also read [references/refactoring-patterns.md](references/refactoring-patterns.md).

## Design each cell as a debugging stop

- Start every edited or new Python code cell with `# Cell objective: <verb-led result>.`; when a required `%%` cell-magic header must be first, place the objective immediately after it.
- Give each cell one primary responsibility and one meaningful observable result.
- Separate configuration, function definitions, execution, validation, display, and persistence when the separation improves understanding.
- Keep related constants together; do not fragment a simple operation merely to reduce line count.
- Add comments before logical blocks to explain purpose, assumptions, or transitions. Do not narrate obvious syntax line by line.
- Prefer a compact diagnostic, assertion, preview, or summary after important transformations.
- Aim for roughly 10–30 lines. Review cells over 40 lines, but split only at conceptual boundaries.
- Avoid hidden reliance on stale outputs or execution order that is not visible from preceding cells.

## Design functions for rapid comprehension

- Give each function one responsibility and a stable input-to-output contract.
- Add a concise docstring immediately after every function definition.
- Use descriptive names and type hints when they clarify the contract.
- Validate risky inputs early and raise actionable errors.
- Make side effects explicit in the name or docstring.
- Prefer consistent return shapes over mode-dependent return values.
- Aim for fewer than 30 lines and no more than three nested control levels; treat these as review signals, not mechanical limits.
- Keep definition and invocation in separate cells when independent testing or reuse adds value.

## Preserve behavior while editing

- Search for every downstream use of variables, functions, columns, metadata keys, file paths, and return fields before changing them.
- Preserve names, types, return shapes, side effects, ordering, and exception behavior unless the user explicitly authorizes a contract change.
- Do not remove outputs, diagnostics, or explanatory markdown that support the notebook's objective without explaining why.
- Do not change raw input data or perform external API calls unless the request authorizes it.
- Respect instructions such as “do not add cells,” “do not execute,” or “change only this section” over default skill preferences.

## Inspect and validate

Run the bundled scripts from the skill directory or with absolute paths:

```bash
python3 scripts/inspect_notebook.py path/to/notebook.ipynb
python3 scripts/validate_notebook_code.py path/to/notebook.ipynb
```

Use `inspect_notebook.py` before significant work to understand structure and hotspots. Use `validate_notebook_code.py` after edits. Read [references/validation-checklist.md](references/validation-checklist.md) before finalizing a non-trivial change.

Treat validator results as follows:

- Fix `FAIL` findings before handoff unless the failure is an intentional saved artifact.
- Review `WARN` findings with judgment; do not optimize for a perfect report at the expense of readability.
- Compare behavior before and after refactoring with focused assertions or representative execution when execution is safe and authorized.

## Report the result

- Lead with the implemented or reviewed outcome.
- Name the notebook and affected sections or cells.
- Distinguish structural validation from runtime validation.
- Report anything not executed, any remaining warning, and any contract intentionally changed.
