"""Embedding and Milvus connection settings shared by indexing and search."""

from pathlib import Path

from langchain_openai import OpenAIEmbeddings

from app.config import Settings

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def create_embeddings(settings: Settings) -> OpenAIEmbeddings:
    api_key = settings.qwen_api_key
    if api_key is None or not api_key.get_secret_value().strip():
        raise ValueError("请先在 .env 中设置 APP_QWEN_API_KEY")

    return OpenAIEmbeddings(
        model=settings.embedding_model,
        base_url=settings.qwen_base_url,
        api_key=api_key,
        check_embedding_ctx_length=False,
        chunk_size=10,
        timeout=60,
        max_retries=2,
    )


def milvus_uri(settings: Settings) -> str:
    """Resolve local databases consistently from the project root."""
    uri = settings.milvus_uri
    if "://" in uri:
        return uri
    return str((PROJECT_ROOT / uri).resolve())
