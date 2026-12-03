"""Standalone script: chunk the markdown documents in data/ and load them into Firestore.

Usage:
    uv run python utils/ingest_documents.py [--data-dir data] [--collection chunks_gcp]
"""

import argparse
import logging
from pathlib import Path

import sage  # noqa: F401  (triggers the .env bootstrap in sage/__init__.py)
from sage.config import get_app_config
from sage.domain.qa.chunking import split_into_chunks
from sage.integrations.firestore.chunks import add_chunk, delete_chunks_for_source
from sage.integrations.llm.embeddings import embed_text

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("ingest_documents")


def ingest_file(path: Path, collection_name: str | None = None) -> int:
    config = get_app_config()
    source = path.name
    text = path.read_text(encoding="utf-8")
    chunks = split_into_chunks(text, max_chars=config.chunk_max_chars)

    delete_chunks_for_source(source, collection_name=collection_name)

    for chunk in chunks:
        embedding = embed_text(chunk.text)
        add_chunk(
            chunk_id=f"{source}-{chunk.chunk_index}",
            text=chunk.text,
            embedding=embedding,
            source=source,
            section=chunk.section,
            chunk_index=chunk.chunk_index,
            collection_name=collection_name,
        )

    log.info(
        "Indicizzato %s in %s: %d chunk",
        source,
        collection_name or config.firestore_collection,
        len(chunks),
    )
    return len(chunks)


def main() -> None:
    config = get_app_config()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default="data", help="Cartella con i file .md da indicizzare")
    parser.add_argument(
        "--collection",
        default=config.firestore_collection,
        help="Nome della collection Firestore di destinazione (es. chunks oppure chunks_gcp)",
    )
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    md_files = sorted(p for p in data_dir.glob("*.md") if p.name.lower() != "readme.md")
    if not md_files:
        log.warning("Nessun file .md trovato in %s", data_dir)
        return

    total_chunks = sum(ingest_file(path, collection_name=args.collection) for path in md_files)
    log.info(
        "Completato su %s: %d file, %d chunk totali",
        args.collection,
        len(md_files),
        total_chunks,
    )


if __name__ == "__main__":
    main()
