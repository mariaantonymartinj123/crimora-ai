from __future__ import annotations

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.services.chat_orchestrator import (
    ChatOrchestrator,
)


router = APIRouter(
    prefix="/api/chat",
    tags=["Crime Intelligence Chat"],
)


class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
    )
    language: str = "en"
    session_id: str = "default-session"


class ChatSource(BaseModel):
    name: str
    endpoint: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[ChatSource] = []
    intent: str = "general"
    entities: dict[str, str] = {}
    session_id: str


CONVERSATION_HISTORY: dict[
    str,
    list[dict[str, Any]],
] = {}

SESSION_CONTEXT: dict[
    str,
    dict[str, str],
] = {}

orchestrator = ChatOrchestrator()


@router.post(
    "/ask",
    response_model=ChatResponse,
)
async def ask_crimora(
    request: ChatRequest,
) -> ChatResponse:
    session_id = request.session_id.strip()

    history = CONVERSATION_HISTORY.setdefault(
        session_id,
        [],
    )

    context = SESSION_CONTEXT.setdefault(
        session_id,
        {},
    )

    result = await orchestrator.answer(
        question=request.question,
        language=request.language,
        session_context=context,
    )

    for key, value in result.entities.items():
        context[key] = value

    history.append(
        {
            "role": "user",
            "content": request.question,
        }
    )

    history.append(
        {
            "role": "assistant",
            "content": result.answer,
            "intent": result.intent,
            "sources": result.sources,
        }
    )

    return ChatResponse(
        answer=result.answer,
        sources=[
            ChatSource(
                name=source["name"],
                endpoint=source["endpoint"],
            )
            for source in result.sources
        ],
        intent=result.intent,
        entities=result.entities,
        session_id=session_id,
    )


@router.get(
    "/history/{session_id}",
)
def get_chat_history(
    session_id: str,
) -> dict[str, Any]:
    return {
        "session_id": session_id,
        "messages": CONVERSATION_HISTORY.get(
            session_id,
            [],
        ),
        "context": SESSION_CONTEXT.get(
            session_id,
            {},
        ),
    }


@router.delete(
    "/history/{session_id}",
)
def clear_chat_history(
    session_id: str,
) -> dict[str, Any]:
    CONVERSATION_HISTORY.pop(
        session_id,
        None,
    )

    SESSION_CONTEXT.pop(
        session_id,
        None,
    )

    return {
        "status": "success",
        "message": "Conversation history cleared.",
        "session_id": session_id,
    }


@router.get(
    "/health",
)
def chat_health() -> dict[str, Any]:
    return {
        "status": "healthy",
        "orchestrator": "available",
        "ollama_model": orchestrator.ollama_model,
        "internal_api": orchestrator.internal_api_base,
    }