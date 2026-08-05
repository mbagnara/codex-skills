# Reimbursement Example

## Contents

1. Business objective
2. Architecture decision
3. Responsibility and prohibitions
4. Example state
5. Tool catalog
6. Step classification
7. Workflow
8. Completion and escalation
9. Educational implementation
10. Production gaps

## Business objective

Turn an employee receipt and reimbursement request into a policy-grounded recommendation and draft notification. Keep payment authorization outside the LLM and escalate ambiguous or repeatedly invalid cases to Finance.

## Architecture decision

Use a hybrid workflow, not a fully autonomous agent:

- receipt extraction and category interpretation may be probabilistic;
- schema validation, policy limits, past-utilization checks, and reimbursement calculations are deterministic;
- one bounded controller may decide which missing evidence or narrow tool is needed next;
- Finance owns exceptions and payment authorization;
- notification creation is a draft; delivery is a separately controlled external effect.

## Responsibility and prohibitions

The controller may gather evidence, select approved read tools, request validation retry, produce a recommendation, create a draft, or escalate. It may not change policy, approve or transfer funds, run arbitrary SQL, contact arbitrary URLs, send real email, or suppress conflicting evidence.

## Example state

```python
class ReimbursementState(TypedDict, total=False):
    request_id: str
    user_input: str
    extracted_data: dict[str, object]
    retrieved_context: dict[str, object]
    tool_results: list[dict[str, object]]
    decision: dict[str, object]
    evidence: list[str]
    rationale: str
    confidence: float
    retry_count: int
    iteration_count: int
    status: str
    errors: list[str]
```

## Tool catalog

| Tool | Input | Output | Side effect | Permission | Failure behavior |
| --- | --- | --- | --- | --- | --- |
| `extract_receipt_data` | Receipt text or image reference | Structured receipt candidate | None | Read supplied receipt | Retry once, then escalate |
| `get_reimbursement_policy` | Employee role and category | Versioned policy evidence | None | Policy read | Escalate missing/conflicting policy |
| `get_past_utilization` | Employee, category, period | Used amount and evidence | None | Reimbursement-history read | Stop recommendation if unavailable |
| `calculate_reimbursement` | Validated amount, cap, utilization | Deterministic calculation | None | Local computation | Fail closed on invalid numeric input |
| `create_reimbursement_draft` | Recommendation and evidence | Draft notification | Draft only | Draft creation | Preserve recommendation if drafting fails |
| `request_human_review` | State summary and reason | Review case identifier | Creates review request | Finance-review permission | Stop and report inability to escalate |

## Step classification

| Step | Class |
| --- | --- |
| Extract receipt fields | Probabilistic |
| Classify expense category | Probabilistic |
| Validate receipt schema | Deterministic |
| Retrieve policy | External action through a read-only tool |
| Retrieve past utilization | External action through a read-only tool |
| Calculate eligible amount | Deterministic |
| Recommend approve, partial, reject, or review | Probabilistic decision bounded by calculation |
| Authorize payment | Human or separately authorized deterministic system |
| Draft notification | Probabilistic |
| Send notification | Controlled external action |

## Workflow

```mermaid
flowchart TD
    A[Receipt and request] --> B[Probabilistic extraction]
    B --> C{Deterministic validation}
    C -- retryable --> B
    C -- repeated failure --> H[Finance review]
    C -- valid --> D[Policy and utilization lookup]
    D --> E[Deterministic calculation]
    E --> F{Bounded recommendation}
    F -- ambiguous or exception --> H
    F -- supported --> G[Create notification draft]
    G --> I[Controlled delivery]
    F -. no payment authority .-> J[External authorization]
```

## Completion and escalation

Complete only when a structured recommendation contains validated inputs, policy evidence, utilization evidence, deterministic calculation, concise rationale, and confidence. A draft may be produced, but payment remains pending external authorization.

Escalate after repeated extraction or validation failure, missing policy, unavailable utilization, conflicting evidence, low confidence, an exception request, permission failure, or iteration exhaustion.

## Educational implementation

Use `assets/minimal_single_agent.py`. It provides a standard-library demonstration with a replaceable controller boundary. Its deterministic simulation makes it executable without credentials; replace that boundary with a structured-output LLM to demonstrate actual bounded agentic tool selection.

## Production gaps

- authenticated identity and least-privilege authorization;
- durable, encrypted, privacy-aware state;
- policy versioning and authoritative data contracts;
- idempotent external actions and reconciliation;
- traceable observations, metrics, alerts, and audit logs;
- evaluated extraction, tool selection, and escalation thresholds;
- operational Finance review queues and service-level objectives;
- adversarial testing, compliance review, deployment, and rollback controls.
