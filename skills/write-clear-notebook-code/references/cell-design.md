# Cell Design

## Core contract

Make each cell answer four questions quickly:

1. What does this cell accomplish?
2. What existing state does it require?
3. What new state or output does it produce?
4. Where should a reader look if it fails?

Start new or edited Python cells with:

```python
# Cell objective: Load and validate the customer records.
```

Use a verb-led outcome. Avoid vague objectives such as “Process data” or “Utilities.”

## Preferred boundaries

Split at transitions such as:

- dependencies → configuration;
- configuration → helper definition;
- helper definition → execution;
- raw loading → normalization;
- transformation → validation;
- evaluation → presentation;
- in-memory result → persistence.

Keep a short transformation and its immediate validation together when separating them would hide cause and effect.

## Comments

Comment logical blocks, assumptions, and non-obvious decisions:

```python
# Normalize identifiers once so later joins use a stable key.
normalized_ids = raw_ids.str.strip().str.upper()
```

Avoid comments that merely translate syntax:

```python
# Loop through rows.
for row in rows:
```

## Observable state

After consequential work, expose a compact result:

- shape or record count;
- schema or selected columns;
- validation summary;
- first few representative rows;
- configuration values;
- explicit success message.

Avoid dumping large DataFrames, full documents, secrets, or noisy debug logs.

## Size signals

- 10–30 lines: common healthy range.
- Over 40 lines: inspect for mixed responsibilities.
- Multiple functions: consider one function per cell when they can be tested independently.
- Large literals or test-case lists: keep together when they form one coherent configuration artifact.

Line count is evidence, not the objective. Conceptual clarity is the objective.
