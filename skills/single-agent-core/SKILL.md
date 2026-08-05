---
name: single-agent-core
description: Design a minimal, bounded Single Agent system from a business use case. Use when deciding whether a problem needs an agent and when defining its objective, state, tools, execution loop, stop conditions, human escalation, and educational implementation. Do not use for multi-agent orchestration or full production-readiness audits.
---

# Single Agent Core

Start from the business problem, not a framework. Recommend the smallest architecture that handles the actual uncertainty and risk.

## Follow the workflow

1. Restate the bounded business objective.
2. Identify actors, inputs, outputs, external systems, constraints, and irreversible effects.
3. Choose one architecture: deterministic software, fixed LLM workflow, Single Agent, or hybrid workflow.
4. Explain why a Single Agent is or is not justified. Do not call a fixed function sequence an agent when an LLM controls no meaningful execution choice.
5. Define the single controller's exact responsibility and prohibited actions.
6. Define explicit business state. Do not substitute full conversation history for state.
7. Define narrow, typed, single-purpose tools.
8. Classify each step as probabilistic, deterministic, external action, or human decision.
9. Define the decision policy and execution loop.
10. Set maximum iterations and per-operation retries.
11. Define completion, failure, and human-escalation conditions.
12. Draw a small Mermaid or ASCII diagram.
13. Produce a minimal educational Python implementation.
14. Identify concise production gaps without turning the response into a production-readiness audit.

Read [references/single-agent-definition.md](references/single-agent-definition.md) when selecting the architecture or defining controller boundaries. Read [references/architecture-checklist.md](references/architecture-checklist.md) before finalizing any design. Read [references/reimbursement-example.md](references/reimbursement-example.md) for reimbursement work or when a concrete hybrid example is useful. Reuse or adapt [assets/minimal_single_agent.py](assets/minimal_single_agent.py) for an executable standard-library example.

## Apply architecture rules

- Prefer deterministic software when order and branches are fully predictable.
- Use a fixed LLM workflow when semantic interpretation is useful but execution order remains fixed.
- Use a Single Agent only when one LLM controller must select or sequence bounded tools dynamically.
- Prefer a hybrid workflow when probabilistic steps require deterministic validation, policy, calculation, authorization, or irreversible controls.
- Prefer hybrid designs in financial, regulated, safety-sensitive, or otherwise high-impact domains.
- Treat LangGraph, LangChain, and similar frameworks as implementation options, not architecture definitions.

Use deterministic code for calculations, policy limits, permissions, schema validation, financial rules, idempotency, and irreversible controls. Use the LLM for interpretation, classification, ambiguity handling, bounded planning, and controlled tool selection.

## Bound autonomy

- Separate recommendation from execution.
- Never grant an LLM authority over payment, money movement, account access, or another irreversible financial action.
- Require external or human authorization for high-impact actions.
- Reject generic tools such as `run_any_sql`, `execute_any_command`, `call_any_url`, unrestricted shell access, or arbitrary code execution.
- Do not request or expose full Chain-of-Thought. Provide evidence, a concise rationale, a decision, and confidence when useful.
- Do not use real credentials, payment systems, or email delivery in educational examples.
- Escalate repeated validation failure, tool conflict, insufficient evidence, low confidence, policy ambiguity, permission failure, or iteration exhaustion.

## Define state and tools

Use `TypedDict` by default for the educational state. Include only fields needed to execute and control one run, such as:

`request_id`, `user_input`, `extracted_data`, `retrieved_context`, `tool_results`, `decision`, `evidence`, `rationale`, `confidence`, `retry_count`, `status`, and `errors`.

For every tool, define:

- name and single business responsibility;
- typed input and output schemas;
- side effects;
- required permissions;
- failure behavior.

## Produce the required output

Include every heading below, even when the conclusion is that no agent is needed:

1. **Business objective**
2. **Is a Single Agent justified?**
3. **Agent responsibility**
4. **Boundaries and prohibitions**
5. **State schema**
6. **Tool catalog**
7. **Step classification**
8. **Workflow**
9. **Completion conditions**
10. **Human escalation conditions**
11. **Minimal implementation**
12. **Production gaps**

If deterministic software is the correct choice, keep agent-specific sections short and mark them not applicable rather than inventing an agent.

## Keep the implementation educational

- Use Python type hints and `TypedDict`.
- Make the controller boundary replaceable so the example runs without credentials.
- Separate probabilistic decisions from deterministic functions.
- Show explicit observations, error handling, retry limits, iteration limits, and escalation.
- Simulate external effects; do not send email or initiate payment.
- State explicitly that a deterministic controller simulation is not itself an LLM agent until replaced by a model that makes bounded execution choices.

Mention security, observability, evaluation, Human-in-the-Loop infrastructure, deployment, production readiness, and multi-agent systems only as complementary future work when relevant.
