from collections import OrderedDict
import re

from sqlalchemy.orm import Session

from app.ai.azure.client import EmbeddingConfigurationError
from app.ai.azure.embeddings import create_embeddings
from app.core.config import settings
from app.repository.document_chunk_repository import get_chunks_for_resume_and_jd
from app.services.vector_store_service import VectorStoreUnavailable, query_resume_chunks


_WORD_PATTERN = re.compile(r"[a-z0-9][a-z0-9+#.\-/]*")
_STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "be",
    "by",
    "for",
    "from",
    "in",
    "into",
    "is",
    "of",
    "on",
    "or",
    "our",
    "the",
    "to",
    "using",
    "with",
    "work",
    "will",
    "you",
}


def _normalize_text(value: object) -> str:
    text = str(value or "").lower()
    text = text.replace("c#", "csharp").replace("c++", "cplusplus")
    return " ".join(_WORD_PATTERN.findall(text))


def _tokens(value: object) -> set[str]:
    return {
        token
        for token in _normalize_text(value).split()
        if len(token) > 1 and token not in _STOP_WORDS
    }


def _phrase_tokens(value: object) -> set[str]:
    normalized = _normalize_text(value)
    tokens = _tokens(normalized)
    if normalized and len(normalized) <= 80:
        tokens.add(normalized)
    return tokens


def _build_requirement_queries(jd_data: dict) -> list[dict]:
    queries: list[dict] = []
    for skill in jd_data.get("required_skills", []) or []:
        queries.append(
            {
                "requirement": skill,
                "type": "required_skill",
                "query": f"Required skill: {skill}",
                "terms": _phrase_tokens(skill),
            }
        )
    for skill in jd_data.get("preferred_skills", []) or []:
        queries.append(
            {
                "requirement": skill,
                "type": "preferred_skill",
                "query": f"Preferred skill: {skill}",
                "terms": _phrase_tokens(skill),
            }
        )
    for responsibility in jd_data.get("key_responsibilities", []) or []:
        queries.append(
            {
                "requirement": responsibility,
                "type": "responsibility",
                "query": f"Role responsibility evidence: {responsibility}",
                "terms": _tokens(responsibility),
            }
        )
    if not queries:
        queries.append(
            {
                "requirement": "overall fit",
                "type": "general",
                "query": str(jd_data),
                "terms": _tokens(jd_data),
            }
        )
    return queries


def _score_chunk(query_item: dict, chunk_content: str) -> tuple[float, list[str]]:
    query_terms = set(query_item.get("terms") or [])
    if not query_terms:
        return 0.0, []

    normalized_chunk = _normalize_text(chunk_content)
    chunk_tokens = set(normalized_chunk.split())
    matched_terms: list[str] = []
    score = 0.0

    normalized_requirement = _normalize_text(query_item.get("requirement"))
    if normalized_requirement and normalized_requirement in normalized_chunk:
        matched_terms.append(str(query_item.get("requirement")))
        score += 0.65 if query_item.get("type") != "responsibility" else 0.45

    token_matches = sorted(term for term in query_terms if term in chunk_tokens)
    if token_matches:
        matched_terms.extend(token_matches)
        overlap = len(token_matches) / max(len(query_terms), 1)
        score += min(overlap, 1.0) * 0.35

    if query_item.get("type") in {"required_skill", "preferred_skill"} and token_matches:
        score += 0.15

    return min(score, 1.0), matched_terms


def _keyword_retrieve(chunks: list, queries: list[dict], top_k: int) -> list[dict]:
    ranked_by_id: OrderedDict[int, dict] = OrderedDict()
    for query_item in queries:
        scored = []
        for chunk in chunks:
            score, matched_terms = _score_chunk(query_item, chunk.content)
            if score <= 0:
                continue
            scored.append((score, matched_terms, chunk))

        scored.sort(key=lambda item: (item[0], item[2].token_count or 0), reverse=True)
        for score, matched_terms, chunk in scored[:top_k]:
            existing = ranked_by_id.get(chunk.id)
            payload = {
                "resume_chunk_id": chunk.id,
                "requirement": query_item["requirement"],
                "requirement_type": query_item["type"],
                "similarity": round(float(score), 6),
                "snippet": chunk.content[:900],
                "vector_store_id": chunk.vector_store_id,
                "matched_terms": matched_terms[:10],
            }
            if existing is None or payload["similarity"] > existing["similarity"]:
                ranked_by_id[chunk.id] = payload

    return sorted(ranked_by_id.values(), key=lambda item: item["similarity"], reverse=True)[:top_k]


def _embedding_retrieve(
    chunks: list,
    queries: list[dict],
    resume_id: int,
    jd_id: int,
    top_k: int,
) -> tuple[list[dict], dict]:
    embedded_chunks = [chunk for chunk in chunks if chunk.embedding]
    if not embedded_chunks:
        return [], {"error": "no_embedded_chunks"}

    query_embeddings, embedding_model = create_embeddings([item["query"] for item in queries])
    ranked_by_id: OrderedDict[int, dict] = OrderedDict()
    retrieval_strategy = "chroma"
    fallback_chunks_by_id = {chunk.id: chunk for chunk in embedded_chunks}

    for query_item, query_embedding in zip(queries, query_embeddings):
        try:
            retrieved = query_resume_chunks(query_embedding, resume_id, jd_id, top_k)
        except VectorStoreUnavailable:
            retrieval_strategy = "sql_embedding_fallback"
            retrieved = _sql_embedding_retrieve(query_embedding, embedded_chunks, top_k)
        if not retrieved:
            retrieval_strategy = "sql_embedding_fallback"
            retrieved = _sql_embedding_retrieve(query_embedding, embedded_chunks, top_k)

        for item in retrieved:
            chunk_id = item["resume_chunk_id"]
            chunk = fallback_chunks_by_id.get(chunk_id)
            existing = ranked_by_id.get(chunk_id)
            payload = {
                "resume_chunk_id": chunk_id,
                "requirement": query_item["requirement"],
                "requirement_type": query_item["type"],
                "similarity": item["similarity"],
                "snippet": item.get("snippet") or (chunk.content[:900] if chunk else ""),
                "vector_store_id": item.get("vector_store_id") or (chunk.vector_store_id if chunk else None),
            }
            if existing is None or payload["similarity"] > existing["similarity"]:
                ranked_by_id[chunk_id] = payload

    evidence = sorted(ranked_by_id.values(), key=lambda item: item["similarity"], reverse=True)[:top_k]
    return evidence, {
        "strategy": retrieval_strategy,
        "requires_embeddings": True,
        "embedding_model": embedding_model,
        "embedded_chunk_count": len(embedded_chunks),
    }


def _cosine_similarity(left: list[float], right: list[float]) -> float:
    if not left or not right or len(left) != len(right):
        return 0.0
    dot = sum(a * b for a, b in zip(left, right))
    left_norm = sum(a * a for a in left) ** 0.5
    right_norm = sum(b * b for b in right) ** 0.5
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return dot / (left_norm * right_norm)


def _sql_embedding_retrieve(query_embedding: list[float], chunks: list, top_k: int) -> list[dict]:
    scored = sorted(
        ((_cosine_similarity(query_embedding, chunk.embedding), chunk) for chunk in chunks),
        key=lambda item: item[0],
        reverse=True,
    )[:top_k]
    return [
        {
            "resume_chunk_id": chunk.id,
            "similarity": round(float(score), 6),
            "snippet": chunk.content[:900],
            "vector_store_id": chunk.vector_store_id,
        }
        for score, chunk in scored
    ]


def retrieve_resume_evidence(db: Session, resume_id: int, jd_id: int, jd_data: dict) -> tuple[list[dict], dict]:
    chunks = get_chunks_for_resume_and_jd(db, resume_id, jd_id)
    if not chunks:
        return [], {
            "strategy": "no_chunks",
            "query_count": 0,
            "top_k": settings.RAG_TOP_K,
            "candidate_chunk_count": 0,
            "returned_chunk_count": 0,
        }

    queries = _build_requirement_queries(jd_data)
    fallback_reason = None
    try:
        evidence, strategy_metadata = _embedding_retrieve(
            chunks, queries, resume_id, jd_id, settings.RAG_TOP_K
        )
    except (EmbeddingConfigurationError, RuntimeError, VectorStoreUnavailable, Exception) as exc:
        evidence = []
        strategy_metadata = {}
        fallback_reason = exc.__class__.__name__

    if not evidence:
        evidence = _keyword_retrieve(chunks, queries, settings.RAG_TOP_K)
        strategy_metadata = {
            "strategy": "rag_lite_keyword_fallback",
            "requires_embeddings": False,
            "fallback_reason": fallback_reason or strategy_metadata.get("error") or "no_embedding_results",
        }

    metadata = {
        "query_count": len(queries),
        "top_k": settings.RAG_TOP_K,
        "candidate_chunk_count": len(chunks),
        "returned_chunk_count": len(evidence),
        **strategy_metadata,
    }
    return evidence, metadata
