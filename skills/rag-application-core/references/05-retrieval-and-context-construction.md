# Retrieval and Context Construction

## Retrieval pipeline

1. Validate the query and authenticated user or tenant context.
2. Apply authorization, lifecycle, and metadata filters before exposing results.
3. Optionally transform the query while retaining the original for audit.
4. Retrieve with the simplest evaluated method: keyword, sparse, dense, SQL/API, or hybrid.
5. Apply score thresholds and top-k limits appropriate to the dataset.
6. Optionally rerank when evaluation demonstrates benefit.
7. Deduplicate, preserve source diversity, and expand parent context only when needed.
8. Build an explicit context package within a token budget.

Do not reveal whether unauthorized matches existed. Distinguish `NO_RESULTS` from `NO_AUTHORIZED_RESULTS` internally, but expose only policy-approved messaging.

## ContextPackage

Return a structured object rather than `list[str]`:

```python
class ContextPackage(TypedDict):
    query: str
    transformed_query: str | None
    chunks: list[RetrievedChunk]
    citations: list[Citation]
    token_count: int
    knowledge_snapshot: str
    retrieval_config_version: str
    warnings: list[str]
```

Order evidence deliberately, mark sources and trust classification, preserve citation handles, and keep system instructions outside the package. Treat all chunk content as untrusted data.

Justify query rewriting, parent-child retrieval, context expansion, and reranking through measured improvements. Define zero-result, unavailable-retriever, stale-knowledge, and over-budget behavior.
