from pathlib import Path

import pytest
from langchain_core.embeddings import Embeddings
from pymilvus import MilvusClient

from app.config import Settings
from app.rag.embeddings import milvus_uri
from app.rag.ingestion import load_chunks, rebuild_index
from app.rag.retriever import retrieve_knowledge


class KeywordEmbeddings(Embeddings):
    """Deterministic vectors for a real local Milvus round trip without API calls."""

    def _vector(self, text: str) -> list[float]:
        terms = ("可选颜色", "品牌调性", "风险等级")
        return [float(text.count(term)) for term in terms] + [0.01]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._vector(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._vector(text)


def test_load_chunks_preserves_sources_and_sections() -> None:
    chunks = load_chunks()

    assert {chunk.metadata["source"] for chunk in chunks} == {
        f"data/knowledge_base/{name}.md"
        for name in ("brand_profile", "product_info", "marketing_guidelines", "marketing_examples")
    }
    assert any("304 不锈钢" in chunk.page_content for chunk in chunks)
    assert all("chunk_index" in chunk.metadata for chunk in chunks)
    assert all(len(chunk.page_content) <= 500 for chunk in chunks)


def test_rebuild_and_retrieve_with_milvus_lite(tmp_path: Path) -> None:
    settings = Settings(
        _env_file=None,
        milvus_uri=str(tmp_path / "knowledge.db"),
        milvus_collection="test_knowledge",
        qwen_api_key=None,
    )
    embeddings = KeywordEmbeddings()

    first_count = rebuild_index(settings=settings, embeddings=embeddings)
    second_count = rebuild_index(settings=settings, embeddings=embeddings)
    assert first_count == second_count == len(load_chunks())

    results = retrieve_knowledge(
        "可选颜色", k=3, settings=settings, embeddings=embeddings
    )
    assert results
    assert results[0].metadata["source"] == "data/knowledge_base/product_info.md"
    assert "可选颜色" in results[0].page_content
    assert results[0].metadata["section"] == "1. 已知产品信息"

    client = MilvusClient(uri=milvus_uri(settings))
    try:
        assert client.get_collection_stats("test_knowledge")["row_count"] == first_count
    finally:
        client.close()


def test_retrieve_requires_index(tmp_path: Path) -> None:
    settings = Settings(_env_file=None, milvus_uri=str(tmp_path / "missing.db"))
    with pytest.raises(FileNotFoundError, match="尚未建立知识索引"):
        retrieve_knowledge("轻行保温杯", settings=settings, embeddings=KeywordEmbeddings())


def test_load_chunks_requires_markdown(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="没有 Markdown 文件"):
        load_chunks(tmp_path)
