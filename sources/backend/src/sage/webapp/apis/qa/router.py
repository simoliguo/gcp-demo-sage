"""HTTP boundary for the question-answering endpoint. No business logic here: the router
only calls the service and translates domain errors into HTTPException.
"""

from fastapi import APIRouter, HTTPException

from sage.domain.qa.exceptions import SageError
from sage.webapp.apis.qa.schemas import AskRequest, AskResponse
from sage.webapp.apis.qa.service import ask_question

router = APIRouter(tags=["qa"])

_KNOWLEDGE_TO_COLLECTION = {
    "sage": "chunks",
    "gcp": "chunks_gcp",
}


@router.post("/ask", response_model=AskResponse)
async def ask(request: AskRequest) -> AskResponse:
    knowledge_key = "sage" if request.knowledge is None else request.knowledge
    collection_name = _KNOWLEDGE_TO_COLLECTION.get(knowledge_key)
    if collection_name is None:
        raise HTTPException(
            status_code=400,
            detail="Valore non valido per 'knowledge': usa 'sage' o 'gcp'.",
        )
    try:
        return await ask_question(
            request.question,
            conversation_id=request.conversation_id,
            persona=request.persona,
            collection_name=collection_name,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except SageError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
