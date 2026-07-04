from sqlalchemy.orm import Session

from app.ai.azure.client import EmbeddingConfigurationError
from app.ai.azure.embeddings import create_embeddings
from app.repository.document_chunk_repository import (
    create_document_chunks,
    delete_chunks_for_document,
    update_chunk_embeddings,
    update_chunk_vector_ids,
)
from app.services.chunking_service import chunk_text
from app.services.text_cleanup_service import clean_document_text
from app.services.vector_store_service import (
    VectorStoreUnavailable,
    delete_vectors_for_document,
    upsert_document_chunks,
)
from database.models.document_chunk import DocumentChunk


def process_document_for_rag(
    db: Session,
    text: str,
    document_type: str,
    extraction_source: str,
    job_id: int | None = None,
    jd_id: int | None = None,
    resume_id: int | None = None,
) -> tuple[str, list[DocumentChunk]]:
    cleaned_text = clean_document_text(text)
    chunks = chunk_text(cleaned_text, section=document_type)
    delete_chunks_for_document(db, document_type=document_type, jd_id=jd_id, resume_id=resume_id)
    try:
        delete_vectors_for_document(document_type=document_type, jd_id=jd_id, resume_id=resume_id)
    except VectorStoreUnavailable:
        pass

    if not chunks:
        return cleaned_text, []

    records = create_document_chunks(
        db=db,
        chunks=chunks,
        document_type=document_type,
        extraction_source=extraction_source,
        job_id=job_id,
        jd_id=jd_id,
        resume_id=resume_id,
    )

    try:
        vectors, embedding_model = create_embeddings([chunk.content for chunk in chunks])
    except (EmbeddingConfigurationError, RuntimeError, Exception):
        return cleaned_text, records

    records = update_chunk_embeddings(db, records, vectors, embedding_model)
    try:
        vector_ids_by_chunk_id = upsert_document_chunks(records)
        update_chunk_vector_ids(db, vector_ids_by_chunk_id)
    except VectorStoreUnavailable:
        pass

    return cleaned_text, records