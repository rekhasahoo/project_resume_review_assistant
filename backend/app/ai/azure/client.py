import json
from openai import APIError, AzureOpenAI, BadRequestError, NotFoundError, OpenAI, OpenAIError
from app.core.config import settings


class EmbeddingConfigurationError(RuntimeError):
    pass


class ChatModelConfigurationError(RuntimeError):
    pass

_client: AzureOpenAI | OpenAI | None = None


def get_client() -> AzureOpenAI | OpenAI:
    """Lazily initialize the configured OpenAI client.

    Prefer plain OpenAI when OPENAI_API_KEY is configured. Fall back to Azure
    OpenAI for existing deployments that still use the original settings.
    """
    global _client
    if _client is None:
        if settings.OPENAI_API_KEY:
            _client = OpenAI(api_key=settings.OPENAI_API_KEY)
        else:
            _client = AzureOpenAI(
                azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
                api_key=settings.AZURE_OPENAI_API_KEY,
                api_version=settings.AZURE_OPENAI_API_VERSION,
            )
    return _client


def get_chat_model() -> str:
    if settings.OPENAI_API_KEY:
        return settings.OPENAI_CHAT_MODEL
    return settings.AZURE_OPENAI_DEPLOYMENT or settings.AZURE_OPENAI_CHAT_DEPLOYMENT


def get_embedding_model() -> str:
    if settings.OPENAI_API_KEY:
        return settings.OPENAI_EMBEDDING_MODEL
    if settings.AZURE_OPENAI_EMBEDDING_DEPLOYMENT:
        return settings.AZURE_OPENAI_EMBEDDING_DEPLOYMENT
    raise EmbeddingConfigurationError(
        "Embedding model is not configured. Set OPENAI_API_KEY with "
        "OPENAI_EMBEDDING_MODEL=text-embedding-3-small, or set a real "
        "AZURE_OPENAI_EMBEDDING_DEPLOYMENT. Do not use a chat model for embeddings."
    )


def call_llm_json(system_prompt: str, user_prompt: str) -> dict:
    """Calls Azure OpenAI chat completions with forced JSON output."""
    client = get_client()
    model = get_chat_model()
    try:
        response = client.chat.completions.create(
            model=model,
            response_format={"type": "json_object"},
            temperature=0,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
    except NotFoundError as exc:
        raise ChatModelConfigurationError(
            f"Chat deployment '{model}' was not found. Set AZURE_OPENAI_DEPLOYMENT "
            "or AZURE_OPENAI_CHAT_DEPLOYMENT "
            "to the exact Azure OpenAI chat deployment name, not the model name."
        ) from exc
    except OpenAIError as exc:
        raise ChatModelConfigurationError(f"Chat model request failed for deployment '{model}'.") from exc
    content = response.choices[0].message.content
    return json.loads(content)


def call_embeddings(texts: list[str]) -> list[list[float]]:
    client = get_client()
    model = get_embedding_model()
    try:
        response = client.embeddings.create(model=model, input=texts)
        return [item.embedding for item in response.data]
    except (BadRequestError, NotFoundError) as exc:
        raise EmbeddingConfigurationError(
            f"The configured embedding model/deployment '{model}' cannot be used for embeddings. "
            "Set AZURE_OPENAI_EMBEDDING_DEPLOYMENT to the exact Azure OpenAI embedding deployment name."
        ) from exc
    except APIError as exc:
        raise RuntimeError(f"Embedding request failed for model/deployment '{model}'.") from exc
    except OpenAIError as exc:
        raise RuntimeError(f"Embedding request failed for model/deployment '{model}'.") from exc
