from app.core.config import settings
from database.models.document_chunk import DocumentChunk


class VectorStoreUnavailable(RuntimeError):
    pass


def _provider_enabled() -> bool:
    return settings.VECTOR_STORE_PROVIDER.lower() == "chroma"


def _get_collection():
    if not _provider_enabled():
        raise VectorStoreUnavailable("Vector store provider is not set to chroma")
    try:
        import chromadb
    except ImportError as exc:
        raise VectorStoreUnavailable("chromadb is not installed") from exc

    client = chromadb.PersistentClient(path=settings.VECTOR_STORE_PATH)
    return client.get_or_create_collection(
        name=settings.VECTOR_STORE_COLLECTION,
        metadata={"hnsw:space": "cosine"},
    )


def _metadata_filter(
    document_type: str,
    jd_id: int | None = None,
    resume_id: int | None = None,
) -> dict:
    filters: list[dict] = [{"document_type": document_type}]
    if jd_id is not None:
        filters.append({"jd_id": jd_id})
    if resume_id is not None:
        filters.append({"resume_id": resume_id})
    if len(filters) == 1:
        return filters[0]
    return {"$and": filters}


def delete_vectors_for_document(
    document_type: str,
    jd_id: int | None = None,
    resume_id: int | None = None,
) -> None:
    collection = _get_collection()
    where = _metadata_filter(document_type=document_type, jd_id=jd_id, resume_id=resume_id)
    try:
        collection.delete(where=where)
    except Exception as exc:
        raise VectorStoreUnavailable("Could not delete vectors from Chroma") from exc


def upsert_document_chunks(records: list[DocumentChunk]) -> dict[int, str]:
    records_with_embeddings = [record for record in records if record.embedding]
    if not records_with_embeddings:
        return {}

    collection = _get_collection()
    ids = [f"chunk:{record.id}" for record in records_with_embeddings]
    metadatas = [
        {
            "chunk_id": record.id,
            "document_type": record.document_type,
            "job_id": record.job_id or 0,
            "jd_id": record.jd_id or 0,
            "resume_id": record.resume_id or 0,
            "chunk_index": record.chunk_index,
            "extraction_source": record.extraction_source or "",
            "embedding_model": record.embedding_model or "",
        }
        for record in records_with_embeddings
    ]

    try:
        collection.upsert(
            ids=ids,
            embeddings=[record.embedding for record in records_with_embeddings],
            documents=[record.content for record in records_with_embeddings],
            metadatas=metadatas,
        )
    except Exception as exc:
        raise VectorStoreUnavailable("Could not upsert vectors into Chroma") from exc

    return {record.id: vector_id for record, vector_id in zip(records_with_embeddings, ids)}


def query_resume_chunks(
    query_embedding: list[float],
    resume_id: int,
    jd_id: int,
    top_k: int,
) -> list[dict]:
    collection = _get_collection()
    try:
        result = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=_metadata_filter(document_type="resume", jd_id=jd_id, resume_id=resume_id),
            include=["documents", "metadatas", "distances"],
        )
    except Exception as exc:
        raise VectorStoreUnavailable("Could not query Chroma") from exc

    documents = result.get("documents", [[]])[0]
    metadatas = result.get("metadatas", [[]])[0]
    distances = result.get("distances", [[]])[0]

    rows: list[dict] = []
    for document, metadata, distance in zip(documents, metadatas, distances):
        rows.append(
            {
                "resume_chunk_id": int(metadata.get("chunk_id")),
                "snippet": document[:900],
                "similarity": round(1 - float(distance), 6),
                "vector_store_id": f"chunk:{metadata.get('chunk_id')}",
            }
        )
    return rows