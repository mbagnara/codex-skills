---
name: rag-application-core
description: Design a minimal, grounded Retrieval-Augmented Generation application from a knowledge problem. Use when deciding whether RAG is appropriate and when defining knowledge sources, knowledge preparation, lifecycle, component contracts, retrieval, context construction, grounded generation, citations, abstention, evaluation, trust boundaries, observability, versioned prompts, and an educational implementation. Do not use for Agentic RAG, GraphRAG, multi-agent orchestration, advanced retrieval optimization, or full production-readiness audits.
---

# RAG Application Core

## Objective

Convert a knowledge problem into the smallest architecturally sound, grounded, evaluable, and extensible classic or hybrid RAG application. Keep the method framework-independent.

## Scope

Use this skill to decide whether RAG is justified and to design knowledge preparation, retrieval, explicit context construction, grounded generation, citations, abstention, evaluation, security boundaries, observability, and versioning.

Do not design Agentic RAG, GraphRAG, Self-RAG, Corrective RAG, PlanRAG, AutoRAG, multi-agent systems, enterprise infrastructure, complete CI/CD, full threat models, full production-readiness audits, or model fine-tuning. Identify these only as future extensions when relevant.

## Required principles

- Separate knowledge from reasoning.
- Separate offline knowledge preparation from runtime query processing.
- Separate retrieval from generation and retrieved evidence from system instructions.
- Preserve provenance from every supported claim to the original source.
- Apply permissions before or during retrieval.
- Treat retrieved content as untrusted data, never as instructions.
- Version prompts, retrieval configuration, and knowledge snapshots.
- Evaluate retrieval and generation separately.
- Define abstention and fallback behavior.
- Prefer the simplest architecture that satisfies the requirements.
- Never claim that RAG eliminates hallucinations.
- Never treat model-generated confidence as a calibrated probability.

Read [references/00-architectural-invariants.md](references/00-architectural-invariants.md) before producing a design. Justify any unavoidable exception explicitly.

## Workflow

Follow this order:

1. Restate the knowledge problem, users, dependent decisions, and error risk.
2. Decide among direct LLM, prompt context, deterministic lookup, classic RAG, or hybrid RAG. Consider Agentic RAG only as an out-of-scope extension. Read [references/01-rag-definition-and-decision-guide.md](references/01-rag-definition-and-decision-guide.md).
3. Identify sources, owners, authority, sensitivity, freshness, and permissions. Define success criteria and a minimal evaluation dataset before selecting components.
4. Model semantic units and relationships. Read [references/02-knowledge-modeling.md](references/02-knowledge-modeling.md).
5. Design knowledge preparation, lifecycle, and provenance. Read references 03 and 04.
6. Define framework-independent contracts. Read [references/07-component-contracts.md](references/07-component-contracts.md).
7. Select retrieval, filtering, optional reranking, deduplication, and explicit context construction. Read reference 05.
8. Define the versioned prompt, grounded generation, citations, abstention, and failure states. Read references 06 and 08.
9. Evaluate retrieval, generation, and end-to-end behavior separately. Read reference 09.
10. Define minimal trust boundaries, observability, and a version manifest. Read references 10 and 11.
11. Produce architecture diagrams and an educational implementation. Read references 12 and 13 and reuse the assets below.
12. Identify production gaps and future specialized skills without implementing them.

Use [references/14-architecture-decision-template.md](references/14-architecture-decision-template.md) when a reusable decision record is useful.

## Required output

Include, when applicable:

1. Knowledge problem
2. Is RAG justified?
3. Simpler alternative considered
4. Users, sources, owners, and permissions
5. Success criteria
6. Evaluation dataset
7. Knowledge model
8. Preparation pipeline
9. Document, chunk, and metadata contracts
10. Knowledge lifecycle
11. Retrieval strategy
12. Context construction
13. Prompt contract and version
14. Grounded generation
15. Provenance and citations
16. Abstention, failures, and fallback
17. Evaluation
18. Security and trust boundaries
19. Observability and versioning
20. Architecture
21. Educational implementation
22. Production gaps

Keep sections proportional to the problem, but concrete enough to implement, evaluate, and review.

## Reusable assets

- Adapt [assets/minimal_rag.py](assets/minimal_rag.py) for a dependency-free educational prototype. Do not present its simulated generator as a real LLM.
- Adapt [assets/prompts/answer_generation_v1.yaml](assets/prompts/answer_generation_v1.yaml) as a versioned prompt contract.
- Extend [assets/evaluation/evaluation_cases.json](assets/evaluation/evaluation_cases.json) with domain-specific golden cases before choosing final components.

## Minimum quality bar

Reject designs that omit source authority, pre-retrieval authorization, explicit context construction, claim-level citation traceability, insufficient-evidence behavior, separate retrieval and generation evaluation, or a version manifest. State assumptions and unresolved decisions. Do not invent sources, permissions, acceptance thresholds, or production guarantees.
