"""Load the Markdown knowledge base and rebuild its Milvus Lite index."""

import argparse
from collections import defaultdict
from pathlib import Path

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_milvus import Milvus
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

from app.config import Settings, get_settings
from app.rag.embeddings import PROJECT_ROOT, create_embeddings, milvus_uri

KNOWLEDGE_DIR = PROJECT_ROOT / "data" / "knowledge_base"


def load_chunks(directory: Path = KNOWLEDGE_DIR) -> list[Document]:
    """Split each Markdown section and retain its source and section metadata."""
    paths = sorted(directory.glob("*.md"))
    if not paths:
        raise ValueError(f"知识库目录中没有 Markdown 文件：{directory}")

    header_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[("#", "title"), ("##", "section"), ("###", "subsection")],
        strip_headers=False,
    )
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=80)
    chunks: list[Document] = []
    chunk_numbers: dict[str, int] = defaultdict(int)
    for path in paths:
        content = path.read_text(encoding="utf-8").strip()
        if not content:
            continue
        try:
            source = str(path.resolve().relative_to(PROJECT_ROOT))
        except ValueError:
            source = str(path.resolve())
        for section in header_splitter.split_text(content):
            section.metadata["source"] = source
            for chunk in text_splitter.split_documents([section]):
                if not chunk.page_content.strip():
                    continue
                # Milvus infers scalar fields from the first document. Keep
                # every metadata key present even on the title-only chunk.
                for key in ("title", "section", "subsection"):
                    chunk.metadata.setdefault(key, "")
                chunk.metadata["chunk_index"] = chunk_numbers[source]
                chunk_numbers[source] += 1
                chunks.append(chunk)

    if not chunks:
        raise ValueError(f"知识库目录中的 Markdown 文件均为空：{directory}")
    return chunks


def rebuild_index(
    *,
    settings: Settings | None = None,
    embeddings: Embeddings | None = None,
    directory: Path = KNOWLEDGE_DIR,
) -> int:
    """Replace only this project's collection with current Markdown content."""
    settings = settings or get_settings()
    chunks = load_chunks(directory)
    embeddings = embeddings or create_embeddings(settings)
    uri = milvus_uri(settings)
    if "://" not in uri:
        Path(uri).parent.mkdir(parents=True, exist_ok=True)
    Milvus.from_documents(
        documents=chunks,
        embedding=embeddings,
        connection_args={"uri": uri},
        collection_name=settings.milvus_collection,
        drop_old=True,
    )
    return len(chunks)


def main() -> None:
    parser = argparse.ArgumentParser(description="重建 Markdown 知识库的 Milvus Lite 索引")
    parser.add_argument("--directory", type=Path, default=KNOWLEDGE_DIR, help="Markdown 知识库目录")
    args = parser.parse_args()
    count = rebuild_index(directory=args.directory)
    print(f"已写入 {count} 个知识片段。")


if __name__ == "__main__":
    main()
