from app.ai.azure.client import call_embeddings, get_embedding_model


def create_embeddings(texts: list[str]) -> tuple[list[list[float]], str]:
    if not texts:
        return [], get_embedding_model()
    return call_embeddings(texts), get_embedding_model()
