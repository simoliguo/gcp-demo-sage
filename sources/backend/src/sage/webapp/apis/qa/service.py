"""Orchestrates retrieval-augmented answering for a single question."""

import asyncio
import time

from sage.domain.qa.generation import generate_answer
from sage.domain.qa.retrieval import retrieve_relevant_chunks
from sage.integrations.bigquery.question_log import log_question
<<<<<<< HEAD
=======
from sage.integrations.firestore.conversations import (
    append_message,
    load_conversation_messages,
)
>>>>>>> 4d76402 (Implementa memoria conversazione su Firestore)
from sage.integrations.storage.instructions import load_instruction
from sage.webapp.apis.qa.schemas import AskResponse, SourceChunk


<<<<<<< HEAD
async def ask_question(question: str, persona: str | None = None) -> AskResponse:
=======
async def ask_question(
    question: str,
    conversation_id: str,
    persona: str | None = None,
) -> AskResponse:
>>>>>>> 4d76402 (Implementa memoria conversazione su Firestore)
    start = time.monotonic()

    history = await asyncio.to_thread(load_conversation_messages, conversation_id)
    chunks = await retrieve_relevant_chunks(question)
    instructions = await asyncio.to_thread(load_instruction, persona)
<<<<<<< HEAD
    answer = await generate_answer(question, chunks, instructions=instructions)
=======
    answer = await generate_answer(
        question,
        chunks,
        instructions=instructions,
        history=history,
    )

    await asyncio.to_thread(append_message, conversation_id, "user", question)
    await asyncio.to_thread(append_message, conversation_id, "assistant", answer)
>>>>>>> 4d76402 (Implementa memoria conversazione su Firestore)

    latency_ms = int((time.monotonic() - start) * 1000)

    await asyncio.to_thread(log_question, question, chunks, latency_ms)

    return AskResponse(
        answer=answer,
        sources=[
            SourceChunk(source=chunk.source, section=chunk.section, chunk_index=chunk.chunk_index)
            for chunk in chunks
        ],
    )