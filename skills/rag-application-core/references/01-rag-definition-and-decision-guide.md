# RAG Definition and Decision Guide

## Definition

A RAG application combines a knowledge problem, governed external sources, knowledge preparation, a retrievable representation, a query pipeline, evidence retrieval, explicit context construction, grounded generation, provenance and citations, abstention and fallback, separate evaluation, versioning, and observability.

## Choose the simplest adequate pattern

| Pattern | Use when | Avoid when |
|---|---|---|
| Direct LLM | Knowledge is general and stable; no private sources or citations are required | Facts are private, changing, specialized, or must be evidenced |
| Prompt with context | All relevant content is small enough to include directly | Content exceeds the context budget or requires repeated selection |
| Lexical search | Exact terms, identifiers, or distinctive phrases dominate | Semantic paraphrases are common and lexical evaluation is poor |
| SQL or API | Data is structured and exact filters, keys, or calculations are required | The problem requires synthesis across unstructured evidence |
| Classic RAG | Knowledge is private, specialized, large, changing, or citation-sensitive | A simpler lookup or direct context solves the problem |
| Hybrid RAG | Documents and structured data must be combined, or lexical, dense, metadata, SQL, and API retrieval have distinct value | Complexity is not supported by evaluation gains |
| Agentic RAG | Source choice is dynamic, retrieval is multi-hop, or planning and tools are necessary | Classic or hybrid RAG is sufficient; treat this as an external extension |

## Decision test

1. Define the decision the answer supports and the cost of error.
2. Ask whether all necessary evidence already fits in the request.
3. Ask whether a deterministic query can return the exact answer.
4. Require RAG only when evidence must be selected from governed external knowledge.
5. Require hybrid RAG only when distinct retrieval modes solve distinct subproblems.
6. Validate the decision against an evaluation dataset.

## Complexity warnings

- Do not assume that RAG requires embeddings or a vector database.
- Do not index structured records merely to avoid writing SQL or using an API.
- Do not add query rewriting, reranking, or multiple indexes without measured benefit.
- Do not use generation when displaying deterministic results is sufficient.
- Do not recommend Agentic RAG merely because several sources exist.
