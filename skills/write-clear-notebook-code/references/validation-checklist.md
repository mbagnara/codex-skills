# Validation Checklist

## Structure

- Notebook JSON parses successfully.
- Every edited code cell has one clear objective.
- Cell order supports top-to-bottom execution.
- Cell boundaries match conceptual responsibilities.
- Section markdown still describes the implementation beneath it.

## Functions

- Every function has a concise docstring.
- Inputs, outputs, and side effects remain clear.
- Downstream callers still match signatures and return shapes.
- Error messages identify the invalid input or missing prerequisite.

## Behavior

- Required variables, columns, keys, metadata, and files are preserved.
- Refactored code matches representative prior results.
- Important transformations expose compact diagnostics.
- External calls and writes remain within user authorization.

## Saved notebook state

- No unintended error outputs remain.
- Outputs do not expose secrets or unnecessary absolute local paths.
- Large tables and logs are summarized.
- Execution counts and outputs are cleared only when requested or necessary.

## Handoff

- State what changed and what was preserved.
- State which checks ran successfully.
- Distinguish JSON/static validation from full runtime execution.
- Identify any unexecuted path or accepted warning.
