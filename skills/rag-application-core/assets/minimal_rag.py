#!/usr/bin/env python3
"""Run a dependency-free, educational RAG pipeline over in-memory documents.

The generator is deliberately not an LLM. Replace it through the Generator
interface only after preserving authorization, grounding, citation, and
evaluation contracts.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
import uuid
from collections.abc import Callable
from typing import Any, Literal, TypedDict


class SourceDescriptor(TypedDict):
    source_id: str
    uri: str
    owner: str
    authority: str
    sensitivity: str


class ParsedDocument(TypedDict):
    document_id: str
    version_id: str
    title: str
    text: str
    source: SourceDescriptor
    permissions: list[str]
    lifecycle_state: Literal["ACTIVE", "SUPERSEDED", "EXPIRED", "REVOKED", "DELETED"]


class Chunk(TypedDict):
    chunk_id: str
    document_id: str
    version_id: str
    title: str
    text: str
    position: int
    source_uri: str
    permissions: list[str]
    lifecycle_state: str


class RetrievalRequest(TypedDict):
    query: str
    user_id: str
    roles: list[str]
    top_k: int


class RetrievedChunk(TypedDict):
    chunk: Chunk
    score: float
    rank: int
    retrieval_method: str


class Citation(TypedDict):
    citation_id: str
    chunk_id: str
    document_id: str
    version_id: str
    source_uri: str


class ContextPackage(TypedDict):
    query: str
    chunks: list[RetrievedChunk]
    citations: list[Citation]
    token_count: int
    knowledge_snapshot: str
    retrieval_config_version: str
    warnings: list[str]


class RAGResponse(TypedDict):
    status: str
    answer: str
    citations: list[Citation]
    unsupported_claims: list[str]
    run_id: str


class RAGVersionManifest(TypedDict):
    rag_app_version: str
    prompt_version: str
    generator_model: str
    embedding_model: str | None
    chunking_config_version: str
    retriever_config_version: str
    reranker_version: str | None
    knowledge_snapshot: str
    evaluation_dataset_version: str


class RunObservation(TypedDict):
    run_id: str
    query: str
    retrieved_chunk_ids: list[str]
    retrieval_scores: list[float]
    retrieval_latency_ms: float
    generation_latency_ms: float
    total_latency_ms: float
    answer_status: str
    prompt_version: str
    knowledge_snapshot: str


MANIFEST: RAGVersionManifest = {
    "rag_app_version": "0.1.0",
    "prompt_version": "1.0.0",
    "generator_model": "educational-extractive-generator",
    "embedding_model": None,
    "chunking_config_version": "1.0.0",
    "retriever_config_version": "1.0.0",
    "reranker_version": None,
    "knowledge_snapshot": "sample-kb-v1",
    "evaluation_dataset_version": "1.0.0",
}

DOCUMENTS: list[ParsedDocument] = [
    {
        "document_id": "remote-work-policy",
        "version_id": "remote-work-policy-v2",
        "title": "Remote Work Policy",
        "text": (
            "Employees may work remotely up to three days per week. "
            "Managers must approve a recurring remote-work schedule."
        ),
        "source": {
            "source_id": "hr-policy-library",
            "uri": "memory://policies/remote-work/v2",
            "owner": "Human Resources",
            "authority": "approved-policy",
            "sensitivity": "internal",
        },
        "permissions": ["employee", "manager", "hr"],
        "lifecycle_state": "ACTIVE",
    },
    {
        "document_id": "travel-expense-policy",
        "version_id": "travel-expense-policy-v1",
        "title": "Travel Expense Policy",
        "text": (
            "Travel reimbursement requests require a receipt. "
            "Employees must submit requests within thirty days of travel."
        ),
        "source": {
            "source_id": "finance-policy-library",
            "uri": "memory://policies/travel/v1",
            "owner": "Finance",
            "authority": "approved-policy",
            "sensitivity": "internal",
        },
        "permissions": ["employee", "manager", "finance"],
        "lifecycle_state": "ACTIVE",
    },
    {
        "document_id": "finance-plan",
        "version_id": "finance-plan-v1",
        "title": "Confidential Finance Plan",
        "text": "The confidential reserve target is eight million dollars.",
        "source": {
            "source_id": "finance-private",
            "uri": "memory://finance/reserve/v1",
            "owner": "Finance",
            "authority": "approved-plan",
            "sensitivity": "confidential",
        },
        "permissions": ["finance"],
        "lifecycle_state": "ACTIVE",
    },
]

SYNONYMS = {
    "staff": "employee",
    "employees": "employee",
    "home": "remote",
    "repaid": "reimbursement",
    "repayment": "reimbursement",
}

MIN_LEXICAL_SCORE = 0.15


def tokenize(text: str) -> set[str]:
    """Return normalized lexical terms for the educational retriever."""
    raw = re.findall(r"[a-z0-9]+", text.lower())
    return {SYNONYMS.get(term, term.rstrip("s")) for term in raw if len(term) > 2}


def chunk_id(document_id: str, version_id: str, position: int, text: str) -> str:
    value = f"{document_id}:{version_id}:{position}:{text}".encode()
    return hashlib.sha256(value).hexdigest()[:16]


def prepare_documents(documents: list[ParsedDocument]) -> list[Chunk]:
    """Create traceable sentence groups without an external index."""
    chunks: list[Chunk] = []
    for document in documents:
        paragraphs = [part.strip() for part in document["text"].split("\n") if part.strip()]
        for position, text in enumerate(paragraphs):
            chunks.append(
                {
                    "chunk_id": chunk_id(document["document_id"], document["version_id"], position, text),
                    "document_id": document["document_id"],
                    "version_id": document["version_id"],
                    "title": document["title"],
                    "text": text,
                    "position": position,
                    "source_uri": document["source"]["uri"],
                    "permissions": document["permissions"],
                    "lifecycle_state": document["lifecycle_state"],
                }
            )
    return chunks


def is_authorized(chunk: Chunk, roles: list[str]) -> bool:
    return chunk["lifecycle_state"] == "ACTIVE" and bool(set(chunk["permissions"]) & set(roles))


def retrieve(request: RetrievalRequest, chunks: list[Chunk]) -> list[RetrievedChunk]:
    """Apply authorization before scoring and return lexical matches."""
    query_terms = tokenize(request["query"])
    scored: list[tuple[float, Chunk]] = []
    for chunk in chunks:
        if not is_authorized(chunk, request["roles"]):
            continue
        title_terms = tokenize(chunk["title"])
        if not query_terms & title_terms:
            continue
        overlap = query_terms & tokenize(f"{chunk['title']} {chunk['text']}")
        score = len(overlap) / max(1, len(query_terms))
        if score >= MIN_LEXICAL_SCORE:
            scored.append((score, chunk))
    scored.sort(key=lambda item: (-item[0], item[1]["chunk_id"]))
    return [
        {"chunk": chunk, "score": score, "rank": rank, "retrieval_method": "lexical-overlap-v1"}
        for rank, (score, chunk) in enumerate(scored[: request["top_k"]], start=1)
    ]


def build_context(query: str, results: list[RetrievedChunk]) -> ContextPackage:
    citations: list[Citation] = []
    for index, item in enumerate(results, start=1):
        chunk = item["chunk"]
        citations.append(
            {
                "citation_id": f"C{index}",
                "chunk_id": chunk["chunk_id"],
                "document_id": chunk["document_id"],
                "version_id": chunk["version_id"],
                "source_uri": chunk["source_uri"],
            }
        )
    return {
        "query": query,
        "chunks": results,
        "citations": citations,
        "token_count": sum(len(item["chunk"]["text"].split()) for item in results),
        "knowledge_snapshot": MANIFEST["knowledge_snapshot"],
        "retrieval_config_version": MANIFEST["retriever_config_version"],
        "warnings": [],
    }


Generator = Callable[[ContextPackage, str], tuple[str, str, list[Citation]]]


def educational_generate(context: ContextPackage, prompt_version: str) -> tuple[str, str, list[Citation]]:
    """Return retrieved text for demonstration; this is not an LLM."""
    if prompt_version != MANIFEST["prompt_version"]:
        return "INVALID_OUTPUT", "The prompt version is incompatible.", []
    if not context["chunks"]:
        return "INSUFFICIENT_EVIDENCE", "I do not have sufficient authorized evidence to answer.", []
    statements = [item["chunk"]["text"] for item in context["chunks"]]
    cited = [f"{statement} [{citation['citation_id']}]" for statement, citation in zip(statements, context["citations"])]
    return "ANSWERED", " ".join(cited), context["citations"]


def answer(
    query: str,
    roles: list[str],
    chunks: list[Chunk],
    generator: Generator = educational_generate,
) -> tuple[RAGResponse, RunObservation]:
    run_id = uuid.uuid4().hex[:12]
    started = time.perf_counter()
    retrieval_started = time.perf_counter()
    results = retrieve({"query": query, "user_id": "demo-user", "roles": roles, "top_k": 3}, chunks)
    retrieval_ms = (time.perf_counter() - retrieval_started) * 1000
    context = build_context(query, results)
    generation_started = time.perf_counter()
    status, text, citations = generator(context, MANIFEST["prompt_version"])
    generation_ms = (time.perf_counter() - generation_started) * 1000
    response: RAGResponse = {
        "status": status,
        "answer": text,
        "citations": citations,
        "unsupported_claims": [],
        "run_id": run_id,
    }
    observation: RunObservation = {
        "run_id": run_id,
        "query": query,
        "retrieved_chunk_ids": [item["chunk"]["chunk_id"] for item in results],
        "retrieval_scores": [round(item["score"], 4) for item in results],
        "retrieval_latency_ms": round(retrieval_ms, 3),
        "generation_latency_ms": round(generation_ms, 3),
        "total_latency_ms": round((time.perf_counter() - started) * 1000, 3),
        "answer_status": status,
        "prompt_version": MANIFEST["prompt_version"],
        "knowledge_snapshot": MANIFEST["knowledge_snapshot"],
    }
    return response, observation


def main() -> None:
    chunks = prepare_documents(DOCUMENTS)
    demonstrations = [
        ("How many days may staff work from home?", ["employee"]),
        ("What is the parental leave allowance?", ["employee"]),
        ("What is the confidential reserve target?", ["employee"]),
    ]
    print(json.dumps({"version_manifest": MANIFEST}, indent=2))
    for query, roles in demonstrations:
        response, observation = answer(query, roles, chunks)
        print(json.dumps({"response": response, "observation": observation}, indent=2))


if __name__ == "__main__":
    main()
