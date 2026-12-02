"""Read and write conversation history in Firestore (`conversations/{id}/messages`)."""

from dataclasses import dataclass
from datetime import datetime, timezone

from google.cloud import firestore

from sage.integrations.firestore.client import get_firestore_client

_CONVERSATIONS_COLLECTION = "conversations"
_MESSAGES_SUBCOLLECTION = "messages"


@dataclass(frozen=True)
class ConversationMessage:
    role: str
    text: str
    created_at: datetime


def _messages_collection(conversation_id: str):
    db = get_firestore_client()
    return (
        db.collection(_CONVERSATIONS_COLLECTION)
        .document(conversation_id)
        .collection(_MESSAGES_SUBCOLLECTION)
    )


def ensure_conversation(conversation_id: str) -> None:
    db = get_firestore_client()
    doc_ref = db.collection(_CONVERSATIONS_COLLECTION).document(conversation_id)
    if not doc_ref.get().exists:
        doc_ref.set({"created_at": datetime.now(timezone.utc)})


def load_conversation_messages(conversation_id: str) -> list[ConversationMessage]:
    query = _messages_collection(conversation_id).order_by(
        "created_at", direction=firestore.Query.ASCENDING
    )
    messages: list[ConversationMessage] = []
    for doc in query.stream():
        data = doc.to_dict() or {}
        messages.append(
            ConversationMessage(
                role=str(data.get("role", "")),
                text=str(data.get("text", "")),
                created_at=data.get("created_at") or datetime.now(timezone.utc),
            )
        )
    return messages


def append_message(conversation_id: str, role: str, text: str) -> None:
    ensure_conversation(conversation_id)
    _messages_collection(conversation_id).add(
        {
            "role": role,
            "text": text,
            "created_at": datetime.now(timezone.utc),
        }
    )