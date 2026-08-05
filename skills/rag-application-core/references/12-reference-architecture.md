# Reference Architecture

## Knowledge preparation

```mermaid
flowchart LR
  S[Governed sources] --> A[Acquire and validate]
  A --> P[Parse / OCR / tables]
  P --> C[Semantic chunking]
  C --> M[Metadata and permissions]
  M --> R[Representation]
  R --> I[(Versioned index snapshot)]
  I --> Q[Quality gates]
```

## Query pipeline

```mermaid
flowchart LR
  U[User query] --> V[Validate identity and query]
  V --> F[Authorization and lifecycle filters]
  F --> R[Retrieve]
  R --> RR[Optional rerank and deduplicate]
  RR --> C[Context builder]
  C --> G[Grounded generator]
  G --> O[Schema and citation validation]
  O --> A[Answer or abstention]
```

## Evaluation pipeline

```mermaid
flowchart LR
  D[Versioned evaluation dataset] --> RE[Retrieval evaluation]
  D --> GE[Generation evaluation]
  RE --> E2E[End-to-end acceptance]
  GE --> E2E
  M[Version manifest] --> RE
  M --> GE
```

## End-to-end architecture

```mermaid
flowchart TB
  subgraph Offline[Knowledge preparation]
    S[Sources] --> ING[Ingestion and validation]
    ING --> PARSE[Parsing and semantic units]
    PARSE --> IDX[(Authorized versioned index)]
  end
  subgraph Runtime[Runtime query]
    Q[Query plus identity] --> AUTH[Authorization]
    AUTH --> RET[Retrieval]
    IDX --> RET
    RET --> CTX[ContextPackage]
    CTX --> GEN[Grounded generation]
    GEN --> VAL[Output and citation validation]
    VAL --> RESP[Answer or abstention]
  end
  subgraph Control[Control plane]
    VM[Version manifest]
    OBS[Observability]
    EVAL[Separate retrieval and generation evaluation]
  end
  VM --> Offline
  VM --> Runtime
  Runtime --> OBS
  Offline --> EVAL
  Runtime --> EVAL
```
