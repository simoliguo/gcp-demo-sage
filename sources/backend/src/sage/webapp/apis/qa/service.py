"""Orchestrates retrieval-augmented answering for a single question."""

import asyncio
import time

from sage.domain.qa.generation import generate_answer
from sage.domain.qa.retrieval import retrieve_relevant_chunks
from sage.integrations.bigquery.question_log import log_question
from sage.integrations.storage.instructions import load_instruction
from sage.webapp.apis.qa.schemas import AskResponse, SourceChunk


async def ask_question(question: str, persona: str | None = None) -> AskResponse:
    start = time.monotonic()

    chunks = await retrieve_relevant_chunks(question)
    instructions = await asyncio.to_thread(load_instruction, persona)
    answer = await generate_answer(question, chunks, instructions=instructions)

    latency_ms = int((time.monotonic() - start) * 1000)

    await asyncio.to_thread(log_question, question, chunks, latency_ms)

    return AskResponse(
        answer=answer,
        sources=[
            SourceChunk(source=chunk.source, section=chunk.section, chunk_index=chunk.chunk_index)
            for chunk in chunks
        ],
    )