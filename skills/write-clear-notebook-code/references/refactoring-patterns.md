# Refactoring Patterns

## Preserve the contract first

Record before editing:

- variables created by the cell;
- function signatures and callers;
- return types and dictionary keys;
- DataFrame columns and index expectations;
- files, APIs, displays, or global state affected;
- expected exceptions and saved outputs.

Refactor internals only after this inventory.

## Split a monolithic cell

Use this sequence when applicable:

1. Configuration and constants.
2. Pure helper definitions.
3. I/O or expensive execution.
4. Validation and diagnostics.
5. Compact display or persistence.

Ensure top-to-bottom execution still works. Never create a forward dependency on a later cell.

## Extend a function safely

1. Find all callers.
2. Keep current parameters valid.
3. Add optional behavior with a safe default when compatibility matters.
4. Preserve the return shape or migrate every consumer in the same change.
5. Add a focused example for both existing and new behavior.

## Simplify branching

- Extract repeated transformations.
- Use guard clauses for invalid or exceptional cases.
- Replace nested conditionals with named decisions.
- Separate selection/planning from execution.
- Avoid clever comprehensions when a short explicit loop communicates intent better.

## Move code without losing pedagogy

Retain the explanation next to the code it explains. Update cell objectives after moving responsibilities. Preserve section-level markdown and add cells only when authorized.

## Validate equivalence

Compare representative inputs before and after. Check values, types, shapes, ordering, metadata, and side effects—not only whether the code runs.
