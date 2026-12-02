"""Loads persona instruction files (<persona>.md) from Cloud Storage."""

import logging

from google.api_core.exceptions import GoogleAPIError, NotFound

from sage.config import get_app_config
from sage.integrations.storage.client import get_storage_client

logger = logging.getLogger(__name__)


def load_instruction(persona: str | None) -> str:
    """Fetches `<persona>.md` from the instructions bucket.

    Returns an empty string if `persona` is None/empty or if the file/bucket cannot be read.
    """
    if not persona:
        return ""

    clean_name = persona.strip().lower().removesuffix(".md")
    if not clean_name:
        return ""

    config = get_app_config()
    blob_name = f"{clean_name}.md"

    try:
        client = get_storage_client()
        bucket = client.bucket(config.instructions_bucket)
        blob = bucket.blob(blob_name)
        return blob.download_as_text(encoding="utf-8").strip()
    except NotFound:
        logger.warning(
            "Instruction file %s not found in bucket %s",
            blob_name,
            config.instructions_bucket,
        )
        return ""
    except GoogleAPIError as exc:
        logger.warning(
            "Failed to read instruction %s from bucket %s: %s",
            blob_name,
            config.instructions_bucket,
            exc,
        )
        return ""