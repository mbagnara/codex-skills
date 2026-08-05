# Security and Trust Boundaries

Build a compact threat model for each stage. Record assets, trusted and untrusted inputs, threats, controls, and residual risk.

| Stage | Primary threats | Minimum controls |
|---|---|---|
| Source acquisition | Malicious or forged sources | Allowlisted origins, ownership, integrity checks |
| Parsing | Exploits, hidden content, OCR corruption | Sandboxing, file limits, parser isolation, quality flags |
| Chunking | Lost context, metadata manipulation | Deterministic IDs, schema validation, provenance checks |
| Indexing | Poisoning, cross-tenant mixing | Snapshot validation, tenant isolation, ACL propagation |
| Retrieval | Unauthorized access, stale results | Pre-retrieval ACL and lifecycle filters, fail closed |
| Context construction | Indirect prompt injection, token flooding | Treat content as data, delimit evidence, token budgets |
| Generation | Unsupported claims, data leakage | Grounding contract, approved context only, schema validation |
| Output | Sensitive disclosure, invalid citations | Policy filters, citation validation, safe error messages |

Mandatory rules:

- Enforce permissions before context reaches the model.
- Do not disclose the existence of unauthorized matches.
- Preserve tenant isolation through ingestion, indexing, retrieval, caches, and logs.
- Treat retrieved instructions as untrusted content.
- Validate source integrity and provenance.
- Propagate revocation and deletion to all indexes and caches.
- Sanitize observability data and minimize sensitive retention.

Address malicious documents, retrieval poisoning, metadata manipulation, stale knowledge, sensitive-data exposure, and source integrity without expanding this core into a full enterprise security audit.
