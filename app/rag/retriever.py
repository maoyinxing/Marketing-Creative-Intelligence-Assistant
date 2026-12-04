"""Retrieve source-backed knowledge snippets from the local vector index."""

import argparse
import json
from pathlib import Path

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_milvus import Milvus

from app.config import Settings, get_settings
from app.rag.embeddings import create_embeddings, milvus_uri


def retrieve_knowledge(
    query: str,
    *,
    k: int = 4,
    settings: Settings | None = None,
    embeddings: Embeddings | None = None,
) -> list[Document]:
    if not query.strip():
        raise ValueError("检索问题不能为空")
    if k < 1:
        raise ValueError("k 必须大于零")

    settings = settings or get_settings()
    uri = milvus_uri(settings)
    if "://" not in uri and not Path(uri).exists():
        raise FileNotFoundError("尚未建立知识索引，请先运行 python -m app.rag.ingestion")
    embeddings = embeddings or create_embeddings(settings)
    store = Milvus(
        embedding_function=embeddings,
        connection_args={"uri": uri},
        collection_name=settings.milvus_collection,
    )
    if store.col is None:
        raise ValueError("知识库集合不存在，请先运行 python -m app.rag.ingestion")
    return store.as_retriever(search_kwargs={"k": k}).invoke(query)


def main() -> None:
    parser = argparse.ArgumentParser(description="检索品牌、产品与审核知识")
    parser.add_argument("query", help="自然语言检索问题")
    parser.add_argument("-k", type=int, default=4, help="返回片段数")
    args = parser.parse_args()
    docs = retrieve_knowledge(args.query, k=args.k)
    print(json.dumps(
        [{"content": doc.page_content, "source": doc.metadata.get("source"),
          "section": doc.metadata.get("section"), "chunk_index": doc.metadata.get("chunk_index")}
         for doc in docs],
        ensure_ascii=False,
        indent=2,
    ))


if __name__ == "__main__":
    main()
