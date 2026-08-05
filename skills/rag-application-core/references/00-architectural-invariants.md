# Architectural Invariants

Treat these rules as the constitution of every design. If a design violates one, identify the exception, justify it, record its risk, and obtain the appropriate approval.

1. Separate knowledge from reasoning.
2. Separate knowledge preparation from runtime query processing.
3. Separate retrieval from generation.
4. Separate retrieved evidence from system instructions.
5. Preserve provenance from the response to the original source.
6. Define explicit contracts between components.
7. Version prompts.
8. Version retrieval configuration.
9. Version knowledge snapshots or revisions.
10. Evaluate retrieval and generation separately.
11. Define behavior for insufficient evidence.
12. Define trust boundaries.
13. Keep the design reproducible.
14. Keep the design observable.
15. Keep the design evaluable.
16. Apply permissions before or during retrieval, not only after generation.
17. Treat retrieved content as untrusted data, not trusted instructions.
18. Choose the simplest architecture that meets the requirements.
19. Do not claim that RAG eliminates hallucinations.
20. Do not use LLM-generated confidence as a calibrated probability.

Remember:

- Knowledge is not reasoning.
- Retrieval is not generation.
- RAG is not training.
- A vector database alone is not a RAG application.
- Uploading documents does not teach the model those documents.
- The retriever supplies evidence; the model reasons over that evidence.
