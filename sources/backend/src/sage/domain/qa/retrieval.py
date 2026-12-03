"""Retrieval step of the RAG pipeline: embed the question, fetch the nearest chunks."""

import asyncio
import logging

from google.api_core.exceptions import GoogleAPICallError

from sage.domain.qa.models import Chunk
from sage.integrations.firestore.chunks import find_nearest_chunks
from sage.integrations.llm.embeddings import embed_text

log = logging.getLogger(__name__)


async def retrieve_relevant_chunks(
    question: str,
    collection_name: str | None = None,
) -> list[Chunk]:
    embedding = await asyncio.to_thread(embed_text, question)

    try:
        chunks = await asyncio.to_thread(
            find_nearest_chunks,
            embedding,
            collection_name=collection_name,
        )
    except GoogleAPICallError:
        log.warning(
            "Firestore non raggiungibile o indice mancante: rispondo senza contesto documentale",
            exc_info=True,
        )
        return []

    log.info("Recuperati %d chunk da Firestore (%s)", len(chunks), collection_name or "default")
    return chunks
