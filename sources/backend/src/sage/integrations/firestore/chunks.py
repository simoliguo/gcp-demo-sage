"""Reads and writes on the `chunks` collection: vector search at request time, and the
writes used by utils/ingest_documents.py to populate the knowledge base.
"""

from functools import lru_cache

from google.cloud import firestore
from google.cloud.firestore_v1.base_vector_query import DistanceMeasure
from google.cloud.firestore_v1.vector import Vector

from sage.config import get_app_config
from sage.domain.qa.models import Chunk


@lru_cache
def _get_db() -> firestore.Client:
    config = get_app_config()
    return firestore.Client(
        project=config.project_id,
        database=config.firestore_database,
    )


def _get_collection():
    config = get_app_config()
    return _get_db().collection(config.firestore_collection)


def find_nearest_chunks(embedding: list[float]) -> list[Chunk]:
    config = get_app_config()
    vector_query = _get_collection().find_nearest(
        vector_field="embedding",
        query_vector=Vector(embedding),
        distance_measure=DistanceMeasure.COSINE,
        limit=config.top_k,
    )
    results: list[Chunk] = []
    for doc in vector_query.stream():
        data = doc.to_dict() or {}
        results.append(
            Chunk(
                id=doc.id,
                text=data.get("text", ""),
                source=data.get("source", ""),
                section=data.get("section"),
                chunk_index=int(data.get("chunk_index", 0)),
            )
        )
    return results


def delete_chunks_for_source(source: str) -> None:
    """Remove existing chunks for a document, so re-running the ingestion script is safe."""
    docs = _get_collection().where("source", "==", source).stream()
    for doc in docs:
        doc.reference.delete()


def add_chunk(
    chunk_id: str,
    text: str,
    embedding: list[float],
    source: str,
    section: str | None,
    chunk_index: int,
) -> None:
    _get_collection().document(chunk_id).set(
        {
            "text": text,
            "embedding": Vector(embedding),
            "source": source,
            "section": section,
            "chunk_index": chunk_index,
        }
    )