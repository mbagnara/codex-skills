# Observability and Versioning

Record enough data to reproduce and diagnose each run without leaking sensitive content.

## Per-run record

Capture:

- run ID and sanitized user or tenant context;
- original and transformed queries;
- authorization and metadata filters;
- retrieved document and chunk IDs, scores, and ranks;
- reranking results and selected or discarded chunks;
- context token count;
- retrieval, generation, and total latency;
- token usage and cost when applicable;
- answer status, citations, and abstention reason;
- safe errors;
- prompt and model versions;
- embedding, chunking, retriever, and reranker versions;
- knowledge snapshot.

Do not log secrets, raw credentials, or unnecessary sensitive content. Correlate preparation, retrieval, generation, and evaluation events with stable IDs.

## Version manifest

```json
{
  "rag_app_version": "0.1.0",
  "prompt_version": "1.0.0",
  "generator_model": "replaceable-model",
  "embedding_model": "replaceable-embedding-model",
  "chunking_config_version": "1.0.0",
  "retriever_config_version": "1.0.0",
  "reranker_version": null,
  "knowledge_snapshot": "sample-kb-v1",
  "evaluation_dataset_version": "1.0.0"
}
```

Attach the manifest to evaluation results and production traces. Use immutable knowledge snapshots or reproducible revision references.
