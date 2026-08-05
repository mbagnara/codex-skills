# Knowledge Modeling

Model the knowledge before designing chunks.

## Inventory each source

Record:

- stable source and document identifiers;
- meaning and business purpose;
- source owner and accountable steward;
- authority level and conflict precedence;
- effective, expiry, and review dates;
- structure, format, language, and relationships;
- sensitivity, tenant, audience, and access policy;
- update mechanism and frequency;
- questions the source may and may not answer.

## Define semantic units

Identify the smallest unit that retains enough meaning to support a claim: policy clause, procedure step, table row with headers, product section, ticket, or record. Preserve headings, table context, definitions, and parent-child relationships.

Choose chunking after identifying these units. Do not let a token-count utility define the knowledge model. Use deterministic chunk IDs derived from document version and semantic position.

## Resolve authority

Define how to handle duplicates, conflicting sources, superseded versions, drafts, and unofficial copies. Retrieval eligibility must include lifecycle and authorization rules, not only relevance.

## Deliverables

Produce a source inventory, authority matrix, semantic-unit definition, relationship map, metadata requirements, permitted question set, and known knowledge gaps.
