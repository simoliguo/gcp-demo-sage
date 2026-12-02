"""Orchestrates retrieval-augmented answering for a single question."""

import asyncio
import time

from sage.domain.qa.generation import generate_answer
from sage.domain.qa.retrieval import retrieve_relevant_chunks
from sage.integrations.bigquery.question_log import log_question
from sage.integrations.firestore.conversations import (
    append_message,
    load_conversation_messages,
)
from sage.integrations.storage.instructions import load_instruction
from sage.webapp.apis.qa.schemas import AskResponse, SourceChunk


async def ask_question(
    question: str,
    conversation_id: str,
    persona: str | None = None,
) -> AskResponse:
    start = time.monotonic()

    history = await asyncio.to_thread(load_conversation_messages, conversation_id)
    print(f"[DEBUG_HISTORY] conversation_id={conversation_id} messages_loaded={len(history)}")
    chunks = await retrieve_relevant_chunks(question)
    instructions = await asyncio.to_thread(load_instruction, persona)
    answer = await generate_answer(
        question,
        chunks,
        instructions=instructions,
        history=history,
    )

    await asyncio.to_thread(append_message, conversation_id, "user", question)
    await asyncio.to_thread(append_message, conversation_id, "assistant", answer)

    latency_ms = int((time.monotonic() - start) * 1000)

    await asyncio.to_thread(log_question, question, chunks, latency_ms)

    return AskResponse(
        answer=answer,
        sources=[
            SourceChunk(source=chunk.source, section=chunk.section, chunk_index=chunk.chunk_index)
            for chunk in chunks
        ],
    )