from dataclasses import dataclass

from app.core.config import settings


@dataclass
class TextChunk:
    chunk_index: int
    content: str
    token_count: int
    section: str | None = None
    page_number: int | None = None


def _word_count(text: str) -> int:
    return len(text.split())


def chunk_text(text: str, section: str | None = None) -> list[TextChunk]:
    words = text.split()
    if not words:
        return []

    chunk_size = max(settings.RAG_CHUNK_SIZE, 1)
    overlap = max(min(settings.RAG_CHUNK_OVERLAP, chunk_size - 1), 0)
    step = chunk_size - overlap

    chunks: list[TextChunk] = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        content = " ".join(words[start:end]).strip()
        if content:
            chunks.append(
                TextChunk(
                    chunk_index=len(chunks),
                    content=content,
                    token_count=_word_count(content),
                    section=section,
                )
            )
        if end == len(words):
            break
        start += step

    return chunks