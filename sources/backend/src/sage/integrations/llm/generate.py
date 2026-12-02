"""Thin async wrapper around the Gemini text-generation call."""

from functools import lru_cache

from google import genai

from sage.config import get_app_config


@lru_cache
def _get_client() -> genai.Client:
    config = get_app_config()
    return genai.Client(
        vertexai=True,
        project=config.project_id,
        location="europe-west1",
    )


async def generate_text(prompt: str) -> str:
    config = get_app_config()
    client = _get_client()
    response = await client.aio.models.generate_content(
        model=config.chat_model,
        contents=prompt,
    )
    return response.text or ""