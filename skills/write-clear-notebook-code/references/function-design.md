# Function Design

## Function contract

Before writing or changing a function, identify:

- accepted inputs and important types;
- returned value and stable shape;
- mutated state or external side effects;
- validation and error behavior;
- downstream callers that rely on the contract.

## Preferred form

```python
def normalize_identifier(value: str) -> str:
    """Return a stripped, uppercase identifier and reject empty input."""
    normalized = value.strip().upper()
    if not normalized:
        raise ValueError("Identifier cannot be empty.")
    return normalized
```

The docstring states the guarantee. It does not merely repeat “normalize an identifier.”

## Responsibility

Keep one dominant reason for a function to change. Separate concerns when a function simultaneously:

- loads and transforms data;
- computes and displays results;
- calls an API and persists output;
- routes, retrieves, formats, and evaluates;
- validates unrelated schemas or modes.

Do not extract a function for a trivial one-use expression unless naming the concept materially improves understanding.

## Readability signals

- Prefer early returns and early validation to deep nesting.
- Prefer named intermediate values to dense expressions.
- Replace boolean switches with separate functions when modes have substantially different behavior.
- Keep return types consistent across branches.
- Pass required state explicitly instead of relying on distant globals when practical.
- Use pure functions for transformations when possible; isolate I/O and mutation.

## Notebook placement

Keep a function definition in its own cell when the reader benefits from testing it independently. Put tightly coupled private helpers together only when separating them would obscure their relationship.

Follow a definition with a small invocation, assertion, or example when this provides useful evidence without expensive or irreversible work.
