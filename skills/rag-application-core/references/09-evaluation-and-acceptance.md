# Evaluation and Acceptance

Define acceptance criteria and a versioned golden dataset before selecting final chunking, representations, retrievers, rerankers, generators, or prompts. Thresholds must be specific to the use case and risk; never present universal values.

## Golden case schema

Require `case_id`, `question`, `expected_answer`, `relevant_document_ids`, `expected_status`, `user_context`, and `tags`.

Include normal, unanswerable, ambiguous, contradictory, multilingual, synonym, stale, unauthorized, indirect prompt-injection, revoked/deleted, exact deterministic-query, and multi-document cases.

## Measure separately

Retrieval:

- Recall@k, Precision@k, Hit Rate, MRR, and NDCG when appropriate.
- Authorization-filter correctness.
- Revoked and deleted content exclusion.

Generation:

- Faithfulness, relevance, correctness, completeness.
- Citation correctness and claim support.
- Abstention correctness and unsupported claim rate.
- Structured-output validity.

End-to-end:

- Task success, p95 latency, cost, user satisfaction, and failure rate.

## Acceptance process

1. Freeze the evaluation dataset and version manifest.
2. Run deterministic retrieval evaluation independently of generation.
3. Evaluate generation on both ideal and actual retrieved contexts.
4. Analyze failures by stage and risk category.
5. Compare candidates against predefined criteria.
6. Record tradeoffs and reject improvements that break authorization or provenance.
