"""Generation step of the RAG pipeline: build the grounded prompt, call the LLM."""

from pathlib import Path

from sage.domain.qa.models import Chunk
from sage.integrations.firestore.conversations import ConversationMessage
from sage.integrations.llm.generate import generate_text

_PROMPT_TEMPLATE = (Path(__file__).parent / "prompts" / "answer_prompt.txt").read_text(
    encoding="utf-8"
)
_NO_DOCUMENTS_CONTEXT = (
    "Nessun documento disponibile (base di conoscenza non ancora popolata o non configurata)."
)


def _format_history(history: list[ConversationMessage] | None) -> str:
    if not history:
        return ""
    lines = ["Cronologia della conversazione:"]
    for msg in history:
        label = "Utente" if msg.role == "user" else "Assistente"
        lines.append(f"{label}: {msg.text}")
    return "\n".join(lines) + "\n\n"


def build_prompt(
    question: str,
    chunks: list[Chunk],
    instructions: str = "",
    history: list[ConversationMessage] | None = None,
) -> str:
    context = (
        "\n\n".join(f"[{chunk.source}] {chunk.text}" for chunk in chunks)
        if chunks
        else _NO_DOCUMENTS_CONTEXT
    )
    formatted_instructions = (
        f"\nIstruzioni di stile / personaggio:\n{instructions.strip()}\n"
        if instructions.strip()
        else ""
    )
    formatted_history = _format_history(history)
    question_with_history = f"{formatted_history}Domanda: {question}"

    return _PROMPT_TEMPLATE.format(
        instructions=formatted_instructions,
        context=context,
        question=question_with_history,
    )


async def generate_answer(
    question: str,
    chunks: list[Chunk],
    instructions: str = "",
    history: list[ConversationMessage] | None = None,
) -> str:
    prompt = build_prompt(question, chunks, instructions=instructions, history=history)
    return await generate_text(prompt)