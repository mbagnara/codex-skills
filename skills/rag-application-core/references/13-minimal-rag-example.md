# Minimal RAG Example

Use `assets/minimal_rag.py` to demonstrate architectural boundaries without external dependencies.

The example:

- defines framework-independent `TypedDict` contracts;
- prepares governed in-memory documents into traceable chunks;
- filters by lifecycle and permissions before retrieval;
- performs simple lexical retrieval;
- constructs an explicit `ContextPackage`;
- uses a clearly labeled educational generator rather than a real LLM;
- returns structured citations or abstention;
- records a version manifest and basic observability;
- runs answerable, unsupported, and unauthorized demonstrations.

Run:

```bash
python3 assets/minimal_rag.py
```

Replace components only after evaluation justifies the change:

- Replace token sets with embeddings when semantic retrieval materially improves retrieval metrics.
- Replace the in-memory list with a governed vector, lexical, or hybrid index at the `retrieve` boundary.
- Replace `educational_generate` with a real model client that implements the same prompt and response contracts.
- Add a reranker only when it improves the defined acceptance criteria.

The example is not a production service. It omits durable storage, enterprise identity, model integration, operational deployment, and comprehensive security controls.
