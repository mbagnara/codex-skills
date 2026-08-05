# Architecture Checklist

## Business fit

- [ ] Restate one measurable, bounded business objective.
- [ ] Identify actors, inputs, outputs, external systems, constraints, and irreversible effects.
- [ ] Explain why deterministic software is or is not sufficient.
- [ ] Identify the meaningful execution choice controlled by the LLM.
- [ ] Choose deterministic software, fixed LLM workflow, Single Agent, or hybrid workflow.

## Controller boundary

- [ ] Define exactly one primary controller.
- [ ] Define its allowed action schema.
- [ ] Define its prohibited actions.
- [ ] Separate recommendation from execution.
- [ ] Keep authorizations and irreversible controls outside the LLM.
- [ ] Avoid full Chain-of-Thought requirements.

## State

- [ ] Use explicit run state rather than conversation history.
- [ ] Include request identity, necessary business data, observations, decision fields, counters, status, and errors.
- [ ] Exclude secrets and unnecessary personal data.
- [ ] Define valid state transitions and terminal statuses.

## Tools

- [ ] Give every tool one business responsibility.
- [ ] Define typed inputs and outputs.
- [ ] Document side effects and permissions.
- [ ] Define timeouts, idempotency, and failure behavior where relevant.
- [ ] Reject unrestricted SQL, shell, URL, filesystem, and code-execution tools.
- [ ] Return structured observations instead of ambiguous prose.

## Step classification

Classify every step with exactly one primary owner:

| Class | Typical responsibility |
| --- | --- |
| Probabilistic | Extraction, interpretation, classification, ambiguity resolution, bounded tool selection |
| Deterministic | Validation, calculations, policy limits, permissions, schemas, idempotency |
| External action | Database write, notification, ticket creation, payment request |
| Human decision | Exception approval, policy conflict, low-confidence or high-impact authorization |

## Loop and control

- [ ] Define the initial action.
- [ ] Define how observations update state.
- [ ] Set a maximum iteration count.
- [ ] Set retry limits by failure type.
- [ ] Define completion, failure, and cancellation conditions.
- [ ] Escalate iteration exhaustion rather than continuing indefinitely.

## Human escalation

Escalate on:

- repeated validation failure;
- low confidence below the stated threshold;
- conflicting or missing authoritative evidence;
- policy ambiguity;
- permission or authorization failure;
- tool failure with no safe fallback;
- a requested irreversible or prohibited action;
- exhausted iterations or retries.

## Educational implementation

- [ ] Use Python type hints and `TypedDict`.
- [ ] Keep the controller interface replaceable.
- [ ] Run without credentials or third-party dependencies.
- [ ] Separate probabilistic and deterministic functions.
- [ ] Simulate email, payment, and other external effects.
- [ ] Include errors, retry limits, iteration limits, and escalation.
- [ ] State whether the executable simulation is an actual LLM agent or only a stand-in.

## Required response check

Confirm the final response includes:

1. Business objective
2. Is a Single Agent justified?
3. Agent responsibility
4. Boundaries and prohibitions
5. State schema
6. Tool catalog
7. Step classification
8. Workflow
9. Completion conditions
10. Human escalation conditions
11. Minimal implementation
12. Production gaps

## Production-gap boundary

List only the major gaps: authentication and authorization, privacy and security, durable state, observability, evaluation, Human-in-the-Loop operations, idempotency, resilience, compliance, deployment, and change management. Do not perform a full production-readiness audit or design a multi-agent system.
