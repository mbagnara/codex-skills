# Single Agent Definition

## Contents

1. Architectural definition
2. Architecture selection
3. Controller contract
4. Explicit state
5. Tool and observation contract
6. Execution loop
7. Autonomy boundary
8. Workflow patterns

## 1. Architectural definition

A Single Agent consists of:

```text
one primary decision controller
+ one bounded business objective
+ explicit state
+ tools
+ tool observations
+ a decision policy
+ completion conditions
+ escalation conditions
+ autonomy limits
```

The controller must make a meaningful execution choice, such as selecting a tool, deciding whether more evidence is needed, or choosing between completion and escalation. A fixed sequence of functions is deterministic software even if an LLM appears inside one step.

## 2. Architecture selection

| Architecture | Select when | Avoid when |
| --- | --- | --- |
| Deterministic software | Inputs, order, branches, and rules are fully specified | Semantic ambiguity materially changes the path |
| Fixed LLM workflow | One or more semantic transformations are needed in a fixed pipeline | The model must choose tools or alter the path |
| Single Agent | One controller must dynamically choose among bounded tools | The path is fixed or the required authority is unsafe |
| Hybrid workflow | Probabilistic choices are surrounded by deterministic controls | A simpler deterministic workflow is sufficient |

Ask these questions in order:

1. Can deterministic code complete the task reliably?
2. If not, is the LLM used only inside a fixed sequence?
3. If not, what execution choice must the model control?
4. Can that choice be bounded by narrow tools, explicit state, limits, and escalation?
5. Which controls must remain deterministic or human-owned?

If question 3 has no concrete answer, do not recommend an agent.

## 3. Controller contract

Define one primary controller with:

- a bounded objective;
- the state fields it may read;
- the actions or tools it may select;
- the structured action schema it must return;
- the evidence it must cite from observations;
- the maximum iterations it may consume;
- forbidden actions and data;
- completion and escalation decisions.

The controller must not directly perform tool side effects. It proposes a typed action; deterministic dispatch validates the action, permissions, arguments, and current state before execution.

## 4. Explicit state

Use state as the run's business record and control surface. Prefer a small `TypedDict` for educational examples.

Separate these concerns:

- request identity and user input;
- extracted or interpreted data;
- retrieved policy or contextual evidence;
- tool observations;
- current decision, rationale, and confidence;
- retry and iteration counters;
- status and errors.

Do not store secrets, unrestricted conversation history, hidden reasoning, or unnecessary personal data. Treat state transitions as observable events that can be validated and tested.

## 5. Tool and observation contract

Use tools with one business responsibility. Define each tool's input, output, permissions, side effects, timeouts, failure modes, and idempotency expectations.

Prefer:

- `get_reimbursement_policy`
- `get_past_utilization`
- `calculate_reimbursement`
- `create_reimbursement_draft`
- `request_human_review`

Reject:

- `run_sql`
- `execute_command`
- `call_arbitrary_api`
- unrestricted filesystem or shell access
- arbitrary code execution

Return observations as structured data. Do not let the controller infer a successful side effect from a tool call attempt.

## 6. Execution loop

Use this bounded loop:

```text
initialize state
while status is running and iterations remain:
    controller selects one allowed action
    deterministic dispatcher validates the action
    execute one narrow tool
    append the structured observation
    validate the state transition
    complete, continue, retry, or escalate
if the iteration limit is exhausted:
    escalate
```

Define retry limits per failure type. Do not retry permission failures, policy conflicts, or irreversible effects blindly.

## 7. Autonomy boundary

The agent may interpret evidence, request bounded information, produce a recommendation, and create a draft. It must not approve payments, move money, alter authoritative policy, bypass authorization, silently resolve conflicting evidence, or perform another irreversible action without an external control.

Use concise rationale rather than Chain-of-Thought. A useful decision record contains:

```text
evidence + concise rationale + decision + confidence
```

## 8. Workflow patterns

### Deterministic workflow

Use fixed functions and explicit branches. Do not add an agent label merely because an LLM library is available.

### ReAct-style Single Agent

Use when the controller must alternate between bounded reasoning and tool observations. Expose only narrow tools, require structured actions, and enforce iteration limits outside the model.

### Hybrid graph

Place deterministic intake, validation, policy, calculation, authorization, and side-effect nodes around one or more tightly bounded agentic decisions. For financial or regulated use cases, default to this pattern unless evidence supports a simpler design.
