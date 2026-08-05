# Knowledge Preparation Pipeline

Design preparation as a reproducible pipeline separate from runtime queries.

```text
acquire -> validate source -> parse/OCR -> normalize -> segment
        -> enrich metadata -> represent -> index -> quality checks -> publish snapshot
```

## Required stages

1. Acquire from approved locations and record source identity.
2. Verify integrity, format, authority, and access metadata.
3. Parse text and structure; use OCR only when needed and record OCR quality.
4. Extract tables with headers and relationships intact.
5. Normalize encoding, whitespace, dates, and identifiers without erasing meaning.
6. Chunk according to semantic units; preserve parent and positional metadata.
7. Add ownership, lifecycle, sensitivity, tenant, authorization, language, and version metadata.
8. Choose lexical terms, sparse vectors, dense embeddings, structured fields, or a combination according to evaluation needs.
9. Deduplicate while preserving legitimate versions and source relationships.
10. Index into a staging snapshot, run quality gates, then publish atomically.
11. Quarantine failures; never silently omit failed documents.

## Ingestion modes

- Use batch ingestion for periodic snapshots and controlled rebuilds.
- Use incremental ingestion for changed documents with stable IDs and checksums.
- Use event-driven ingestion when freshness requirements justify operational complexity.

Validate parse coverage, metadata completeness, chunk traceability, permission propagation, duplicate rate, index counts, and representative retrieval before publishing.
