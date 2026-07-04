from datetime import datetime

from sqlalchemy.orm import Session

from app.services.chunking_service import TextChunk
from database.models.document_chunk import DocumentChunk


def delete_chunks_for_document(
    db: Session, document_type: str, jd_id: int | None = None, resume_id: int | None = None
) -> None:
    query = db.query(DocumentChunk).filter(DocumentChunk.document_type == document_type)
    if jd_id is not None:
        query = query.filter(DocumentChunk.jd_id == jd_id)
    if resume_id is not None:
        query = query.filter(DocumentChunk.resume_id == resume_id)
    query.delete(synchronize_session=False)
    db.commit()


def create_document_chunks(
    db: Session,
    chunks: list[TextChunk],
    document_type: str,
    extraction_source: str,
    job_id: int | None = None,
    jd_id: int | None = None,
    resume_id: int | None = None,
    embeddings: list[list[float]] | None = None,
    embedding_model: str | None = None,
) -> list[DocumentChunk]:
    records: list[DocumentChunk] = []
    embeddings = embeddings or []
    embedded_at = datetime.utcnow() if embeddings and embedding_model else None

    for index, chunk in enumerate(chunks):
        embedding = embeddings[index] if index < len(embeddings) else None
        records.append(
            DocumentChunk(
                document_type=document_type,
                job_id=job_id,
                jd_id=jd_id,
                resume_id=resume_id,
                chunk_index=chunk.chunk_index,
                page_number=chunk.page_number,
                section=chunk.section,
                content=chunk.content,
                token_count=chunk.token_count,
                extraction_source=extraction_source,
                embedding=embedding,
                embedding_model=embedding_model,
                embedded_at=embedded_at,
            )
        )

    db.add_all(records)
    db.commit()
    for record in records:
        db.refresh(record)
    return records


def update_chunk_embeddings(
    db: Session,
    records: list[DocumentChunk],
    embeddings: list[list[float]],
    embedding_model: str,
) -> list[DocumentChunk]:
    embedded_at = datetime.utcnow()
    for record, embedding in zip(records, embeddings):
        record.embedding = embedding
        record.embedding_model = embedding_model
        record.embedded_at = embedded_at
    db.commit()
    for record in records:
        db.refresh(record)
    return records


def update_chunk_vector_ids(db: Session, vector_ids_by_chunk_id: dict[int, str]) -> None:
    if not vector_ids_by_chunk_id:
        return
    records = db.query(DocumentChunk).filter(DocumentChunk.id.in_(vector_ids_by_chunk_id.keys())).all()
    for record in records:
        record.vector_store_id = vector_ids_by_chunk_id[record.id]
    db.commit()


def get_chunks_for_resume(db: Session, resume_id: int) -> list[DocumentChunk]:
    return (
        db.query(DocumentChunk)
        .filter(DocumentChunk.document_type == "resume", DocumentChunk.resume_id == resume_id)
        .order_by(DocumentChunk.chunk_index.asc())
        .all()
    )


def get_chunks_for_resume_and_jd(db: Session, resume_id: int, jd_id: int) -> list[DocumentChunk]:
    return (
        db.query(DocumentChunk)
        .filter(
            DocumentChunk.document_type == "resume",
            DocumentChunk.resume_id == resume_id,
            DocumentChunk.jd_id == jd_id,
        )
        .order_by(DocumentChunk.chunk_index.asc())
        .all()
    )