# Knowledge Lifecycle and Provenance

## Lifecycle

Represent document versions with stable document IDs, immutable version IDs, checksums, effective dates, and one of these states:

- `ACTIVE`: eligible for authorized retrieval.
- `SUPERSEDED`: replaced by a newer authoritative version.
- `EXPIRED`: outside its validity window.
- `REVOKED`: immediately ineligible due to policy or integrity concerns.
- `DELETED`: removed and propagated to indexes according to retention rules.

Define acquisition, approval, activation, update, reindexing, expiration, supersession, revocation, deletion, propagation, reconciliation, and audit procedures. Failed propagation must alert operators and prevent stale content from remaining silently retrievable.

## Stable identity

Use stable source and document IDs. Derive version and chunk IDs deterministically. Do not reuse a version ID after content changes. Store the knowledge snapshot identifier with every response.

## Provenance chain

Preserve:

```text
claim -> citation -> chunk -> document -> document version -> original location
```

Each citation must resolve to the exact retrieved version and authorized source location. Record parser version, checksum, ingestion time, index snapshot, and transformations needed to reproduce the indexed record.

Audit lifecycle changes and verify that revocation and deletion propagate to every retrievable representation.
