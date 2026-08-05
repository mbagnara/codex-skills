# Component Contracts

Use explicit, framework-independent contracts. Extend these fields only when the domain requires it.

```python
from typing import Any, Literal, TypedDict

class SourceDescriptor(TypedDict):
    source_id: str; uri: str; owner: str; authority: str; sensitivity: str

class ParsedDocument(TypedDict):
    document_id: str; version_id: str; text: str; structure: dict[str, Any]
    metadata: dict[str, Any]; checksum: str

class KnowledgeRecord(TypedDict):
    document_id: str; version_id: str; lifecycle_state: str
    effective_at: str; source: SourceDescriptor; permissions: list[str]

class Chunk(TypedDict):
    chunk_id: str; document_id: str; version_id: str; text: str
    position: int; metadata: dict[str, Any]; permissions: list[str]

class IndexedRecord(TypedDict):
    chunk: Chunk; representation: dict[str, Any]; index_snapshot: str

class RetrievalRequest(TypedDict):
    query: str; user_id: str; tenant_id: str; roles: list[str]
    filters: dict[str, Any]; top_k: int

class RetrievedChunk(TypedDict):
    chunk: Chunk; score: float; rank: int; retrieval_method: str

class Citation(TypedDict):
    citation_id: str; chunk_id: str; document_id: str
    version_id: str; source_uri: str

class ContextPackage(TypedDict):
    query: str; chunks: list[RetrievedChunk]; citations: list[Citation]
    token_count: int; knowledge_snapshot: str; warnings: list[str]

class RAGResponse(TypedDict):
    status: str; answer: str; citations: list[Citation]
    unsupported_claims: list[str]; run_id: str

class RAGError(TypedDict):
    code: str; stage: str; safe_message: str; retryable: bool

class RAGEvaluationCase(TypedDict):
    case_id: str; question: str; expected_answer: str | None
    relevant_document_ids: list[str]; expected_status: str
    user_context: dict[str, Any]; tags: list[str]

class RAGVersionManifest(TypedDict):
    rag_app_version: str; prompt_version: str; generator_model: str
    embedding_model: str | None; chunking_config_version: str
    retriever_config_version: str; reranker_version: str | None
    knowledge_snapshot: str; evaluation_dataset_version: str
```

Responsibilities:

- Describe governed origins with `SourceDescriptor`.
- Preserve parsed structure with `ParsedDocument` and lifecycle authority with `KnowledgeRecord`.
- Make chunks traceable and permission-aware.
- Separate retrieval requests, scored results, citations, and context assembly.
- Return explicit success or failure states.
- Bind every run to an evaluation case and version manifest when evaluating.
