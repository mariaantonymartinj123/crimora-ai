from __future__ import annotations

import inspect
import re
from importlib import import_module
from typing import Any, Callable

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.services.criminal_history_query_service import (
    answer_criminal_history_query,
    is_criminal_history_query,
)


router = APIRouter(
    prefix="/api/chat",
    tags=["Crime Intelligence Chat"],
)


# ============================================================
# REQUEST AND RESPONSE SCHEMAS
# ============================================================

class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=4000,
    )

    language: str = "English"

    session_id: str = "default"


class ChatResponse(BaseModel):
    answer: str
    sources: list[dict[str, Any]] = []
    intent: str = "general"
    language: str = "English"
    data: Any | None = None


# ============================================================
# SIMPLE IN-MEMORY CONVERSATION CONTEXT
# ============================================================

CONVERSATION_HISTORY: dict[
    str,
    list[dict[str, str]],
] = {}

SESSION_CONTEXT: dict[
    str,
    dict[str, Any],
] = {}


MAX_HISTORY_MESSAGES = 12


# ============================================================
# OPTIONAL SERVICE LOADING
# ============================================================

def load_function(
    module_name: str,
    possible_names: list[str],
) -> Callable[..., Any] | None:
    """
    Load the first available function from a module.

    This allows chat.py to work even if existing service
    function names differ slightly.
    """

    try:
        module = import_module(
            module_name
        )

    except Exception:
        return None

    for function_name in possible_names:
        function = getattr(
            module,
            function_name,
            None,
        )

        if callable(function):
            return function

    return None


ANALYTICS_DETECTOR = load_function(
    "backend.services.analytics_query_service",
    [
        "is_analytics_query",
        "is_analytical_query",
        "detect_analytics_query",
        "should_handle_analytics",
    ],
)


ANALYTICS_ANSWERER = load_function(
    "backend.services.analytics_query_service",
    [
        "answer_analytics_query",
        "process_analytics_query",
        "handle_analytics_query",
        "execute_analytics_query",
        "run_analytics_query",
    ],
)


CRIME_SEARCHER = load_function(
    "backend.services.crime_search",
    [
        "search_crimes",
        "search_crime_records",
        "search_crime_data",
        "retrieve_crimes",
        "find_crimes",
        "crime_search",
    ],
)


OLLAMA_ANSWERER = load_function(
    "backend.services.ollama_service",
    [
        "generate_answer",
        "ask_ollama",
        "generate_response",
        "chat_with_ollama",
        "get_ollama_response",
        "answer_question",
    ],
)


TRANSLATOR = load_function(
    "backend.services.language_service",
    [
        "translate_text",
        "translate_answer",
        "translate_response",
        "translate_to_language",
    ],
)


# ============================================================
# GENERIC FUNCTION CALLER
# ============================================================

def call_service(
    function: Callable[..., Any],
    *,
    question: str,
    db: Session,
    context: Any = None,
    language: str = "English",
    session_id: str = "default",
) -> Any:
    """
    Call an existing service using only the arguments that
    its function signature supports.
    """

    signature = inspect.signature(
        function
    )

    available_values = {
        "question": question,
        "query": question,
        "message": question,
        "user_question": question,
        "text": question,

        "db": db,
        "database": db,
        "session": db,

        "context": context,
        "records": context,
        "crime_records": context,
        "retrieved_records": context,

        "language": language,
        "target_language": language,

        "session_id": session_id,

        "limit": 20,
    }

    keyword_arguments: dict[
        str,
        Any,
    ] = {}

    for parameter_name, parameter in (
        signature.parameters.items()
    ):
        if parameter_name in available_values:
            value = available_values[
                parameter_name
            ]

            if (
                value is not None
                or parameter.default
                is inspect.Parameter.empty
            ):
                keyword_arguments[
                    parameter_name
                ] = value

    return function(
        **keyword_arguments
    )


# ============================================================
# RESPONSE NORMALIZATION
# ============================================================

def normalize_sources(
    sources: Any,
) -> list[dict[str, Any]]:
    if not sources:
        return []

    normalized: list[
        dict[str, Any]
    ] = []

    seen_firs: set[str] = set()

    if not isinstance(
        sources,
        (list, tuple),
    ):
        sources = [sources]

    for source in sources:
        if isinstance(
            source,
            dict,
        ):
            item = dict(source)

        else:
            item = {}

            for field_name in [
                "fir_number",
                "crime_type",
                "district",
                "location",
                "incident_date",
                "criminal_id",
                "criminal_name",
            ]:
                if hasattr(
                    source,
                    field_name,
                ):
                    item[field_name] = getattr(
                        source,
                        field_name,
                    )

        fir_number = str(
            item.get(
                "fir_number",
                "",
            )
            or ""
        ).strip()

        if (
            fir_number
            and fir_number in seen_firs
        ):
            continue

        if fir_number:
            seen_firs.add(
                fir_number
            )

        if item:
            normalized.append(
                item
            )

    return normalized


def normalize_service_result(
    result: Any,
    *,
    default_intent: str,
    language: str,
) -> dict[str, Any]:
    if result is None:
        return {
            "answer": "",
            "sources": [],
            "intent": default_intent,
            "language": language,
        }

    if isinstance(
        result,
        str,
    ):
        return {
            "answer": result,
            "sources": [],
            "intent": default_intent,
            "language": language,
        }

    if isinstance(
        result,
        dict,
    ):
        answer = (
            result.get("answer")
            or result.get("response")
            or result.get("reply")
            or result.get("message")
            or ""
        )

        sources = (
            result.get("sources")
            or result.get("records")
            or []
        )

        return {
            "answer": str(answer),
            "sources": normalize_sources(
                sources
            ),
            "intent": result.get(
                "intent",
                default_intent,
            ),
            "language": result.get(
                "language",
                language,
            ),
            "data": result.get(
                "data"
            ),
        }

    if isinstance(
        result,
        (list, tuple),
    ):
        return {
            "answer": "",
            "sources": normalize_sources(
                result
            ),
            "intent": default_intent,
            "language": language,
            "data": result,
        }

    return {
        "answer": str(result),
        "sources": [],
        "intent": default_intent,
        "language": language,
    }


# ============================================================
# QUERY DETECTION
# ============================================================

ANALYTICS_KEYWORDS = (
    "how many",
    "count",
    "total",
    "average",
    "percentage",
    "percent",
    "statistics",
    "analysis",
    "analytics",
    "trend",
    "top crime",
    "top district",
    "most common",
    "least common",
    "distribution",
    "victims under",
    "victims below",
    "victims above",
    "victims over",
    "accused under",
    "accused below",
    "accused above",
    "accused over",
)


def fallback_is_analytics_query(
    question: str,
) -> bool:
    normalized = question.lower()

    return any(
        keyword in normalized
        for keyword in ANALYTICS_KEYWORDS
    )


def should_use_analytics(
    question: str,
    db: Session,
) -> bool:
    if ANALYTICS_DETECTOR:
        try:
            result = call_service(
                ANALYTICS_DETECTOR,
                question=question,
                db=db,
            )

            return bool(result)

        except Exception:
            pass

    return fallback_is_analytics_query(
        question
    )


# ============================================================
# CONTEXT MANAGEMENT
# ============================================================

def extract_context(
    question: str,
) -> dict[str, Any]:
    context: dict[
        str,
        Any,
    ] = {}

    fir_match = re.search(
        r"\b(?:IND-CRIME-\d{5,8}|"
        r"KSP-[A-Z]+-\d{4}-\d+)\b",
        question,
        flags=re.IGNORECASE,
    )

    if fir_match:
        context["fir_number"] = (
            fir_match.group(0).upper()
        )

    criminal_match = re.search(
        r"\bCR[-\s]?\d{1,6}\b",
        question,
        flags=re.IGNORECASE,
    )

    if criminal_match:
        digits = re.search(
            r"\d+",
            criminal_match.group(0),
        )

        if digits:
            context["criminal_id"] = (
                f"CR-{int(digits.group()):05d}"
            )

    return context


def apply_follow_up_context(
    question: str,
    session_id: str,
) -> str:
    """
    Add the previous subject to short follow-up questions.
    """

    previous_context = SESSION_CONTEXT.get(
        session_id,
        {},
    )

    normalized = question.lower().strip()

    follow_up_phrases = (
        "what about",
        "how many",
        "show more",
        "give details",
        "its history",
        "his history",
        "her history",
        "their history",
        "which firs",
        "what is the risk",
        "what happened",
    )

    is_short_follow_up = (
        len(question.split()) <= 8
        and any(
            phrase in normalized
            for phrase in follow_up_phrases
        )
    )

    if not is_short_follow_up:
        return question

    criminal_id = previous_context.get(
        "criminal_id"
    )

    fir_number = previous_context.get(
        "fir_number"
    )

    subject = previous_context.get(
        "subject"
    )

    if criminal_id:
        return (
            f"{question} for criminal "
            f"{criminal_id}"
        )

    if fir_number:
        return (
            f"{question} for FIR "
            f"{fir_number}"
        )

    if subject:
        return (
            f"{question} regarding "
            f"{subject}"
        )

    return question


def update_session_context(
    session_id: str,
    question: str,
    response: dict[str, Any],
) -> None:
    existing = SESSION_CONTEXT.setdefault(
        session_id,
        {},
    )

    existing.update(
        extract_context(
            question
        )
    )

    data = response.get(
        "data"
    )

    if isinstance(data, list) and data:
        first = data[0]

        if isinstance(
            first,
            dict,
        ):
            for field_name in [
                "criminal_id",
                "criminal_name",
                "fir_number",
                "district",
                "crime_type",
            ]:
                if first.get(
                    field_name
                ):
                    existing[
                        field_name
                    ] = first[
                        field_name
                    ]

            if first.get(
                "criminal_name"
            ):
                existing["subject"] = (
                    first["criminal_name"]
                )

    sources = response.get(
        "sources",
        [],
    )

    if sources:
        first_source = sources[0]

        if isinstance(
            first_source,
            dict,
        ):
            for field_name in [
                "fir_number",
                "criminal_id",
                "criminal_name",
                "district",
                "crime_type",
            ]:
                if first_source.get(
                    field_name
                ):
                    existing[
                        field_name
                    ] = first_source[
                        field_name
                    ]


def save_history(
    session_id: str,
    question: str,
    answer: str,
) -> None:
    history = CONVERSATION_HISTORY.setdefault(
        session_id,
        [],
    )

    history.append(
        {
            "role": "user",
            "content": question,
        }
    )

    history.append(
        {
            "role": "assistant",
            "content": answer,
        }
    )

    if len(history) > MAX_HISTORY_MESSAGES:
        CONVERSATION_HISTORY[
            session_id
        ] = history[
            -MAX_HISTORY_MESSAGES:
        ]


# ============================================================
# CRIME SEARCH FALLBACK
# ============================================================

def serialize_crime_record(
    record: Any,
) -> dict[str, Any]:
    if isinstance(
        record,
        dict,
    ):
        return record

    result: dict[
        str,
        Any,
    ] = {}

    fields = [
        "id",
        "fir_number",
        "crime_type",
        "description",
        "incident_date",
        "district",
        "police_station",
        "location",
        "latitude",
        "longitude",
        "accused_name",
        "accused_age",
        "accused_gender",
        "victim_name",
        "victim_age",
        "victim_gender",
        "ipc_bns_sections",
        "investigation_status",
        "evidence",
        "modus_operandi",
    ]

    for field_name in fields:
        if hasattr(
            record,
            field_name,
        ):
            value = getattr(
                record,
                field_name,
            )

            if value is not None:
                result[
                    field_name
                ] = value

    return result


def build_retrieval_context(
    records: Any,
) -> tuple[
    str,
    list[dict[str, Any]],
]:
    if not records:
        return "", []

    if isinstance(
        records,
        dict,
    ):
        raw_records = (
            records.get("records")
            or records.get("results")
            or records.get("data")
            or records.get("sources")
            or []
        )

    elif isinstance(
        records,
        (list, tuple),
    ):
        raw_records = records

    else:
        raw_records = [records]

    serialized_records = [
        serialize_crime_record(
            item
        )
        for item in raw_records
    ]

    serialized_records = [
        item
        for item in serialized_records
        if item
    ]

    context_sections: list[
        str
    ] = []

    for index, record in enumerate(
        serialized_records[:20],
        start=1,
    ):
        lines = [
            f"Record {index}",
        ]

        for key, value in record.items():
            if value not in (
                None,
                "",
            ):
                readable_key = key.replace(
                    "_",
                    " ",
                ).title()

                lines.append(
                    f"{readable_key}: {value}"
                )

        context_sections.append(
            "\n".join(lines)
        )

    return (
        "\n\n".join(
            context_sections
        ),
        normalize_sources(
            serialized_records
        ),
    )


def fallback_record_answer(
    records: list[dict[str, Any]],
) -> str:
    if not records:
        return (
            "I could not find information matching "
            "that question."
        )

    lines = [
        f"Found {len(records)} relevant crime record(s).",
        "",
    ]

    for index, record in enumerate(
        records[:10],
        start=1,
    ):
        lines.append(
            f"{index}. FIR: "
            f"{record.get('fir_number', 'Not available')}"
        )

        lines.append(
            "Crime: "
            f"{record.get('crime_type', 'Not available')}"
        )

        lines.append(
            "District: "
            f"{record.get('district', 'Not available')}"
        )

        lines.append(
            "Date: "
            f"{record.get('incident_date', 'Not available')}"
        )

        lines.append(
            "Status: "
            f"{record.get('investigation_status', 'Not available')}"
        )

        if record.get(
            "accused_name"
        ):
            lines.append(
                "Accused: "
                f"{record['accused_name']}"
            )

        if record.get(
            "victim_name"
        ):
            lines.append(
                "Victim: "
                f"{record['victim_name']}"
            )

        lines.append("")

    return "\n".join(
        lines
    ).strip()


# ============================================================
# TRANSLATION
# ============================================================

def translate_if_needed(
    answer: str,
    language: str,
    db: Session,
) -> str:
    normalized_language = (
        language.lower().strip()
    )

    if normalized_language in {
        "",
        "english",
        "en",
    }:
        return answer

    if not TRANSLATOR:
        return answer

    try:
        translated = call_service(
            TRANSLATOR,
            question=answer,
            db=db,
            context=answer,
            language=language,
        )

        if isinstance(
            translated,
            dict,
        ):
            return str(
                translated.get("translated_text")
                or translated.get("translation")
                or translated.get("answer")
                or answer
            )

        if translated:
            return str(
                translated
            )

    except Exception:
        pass

    return answer


# ============================================================
# CHAT ENDPOINT
# ============================================================

@router.post(
    "/ask",
    response_model=ChatResponse,
)
def ask_question(
    request: ChatRequest,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    original_question = (
        request.question.strip()
    )

    if not original_question:
        raise HTTPException(
            status_code=400,
            detail="Please enter a question.",
        )

    session_id = (
        request.session_id.strip()
        or "default"
    )

    language = (
        request.language.strip()
        or "English"
    )

    question = apply_follow_up_context(
        question=original_question,
        session_id=session_id,
    )

    try:
        # ----------------------------------------------------
        # 1. CRIMINAL-HISTORY QUESTIONS
        # ----------------------------------------------------

        if is_criminal_history_query(
            question
        ):
            result = (
                answer_criminal_history_query(
                    db=db,
                    question=question,
                )
            )

            response = normalize_service_result(
                result,
                default_intent="criminal_history",
                language=language,
            )

        # ----------------------------------------------------
        # 2. ANALYTICS QUESTIONS
        # ----------------------------------------------------

        elif (
            should_use_analytics(
                question=question,
                db=db,
            )
            and ANALYTICS_ANSWERER
        ):
            result = call_service(
                ANALYTICS_ANSWERER,
                question=question,
                db=db,
                language=language,
                session_id=session_id,
            )

            response = normalize_service_result(
                result,
                default_intent="analytics",
                language=language,
            )

        # ----------------------------------------------------
        # 3. GENERAL CRIME RETRIEVAL AND OLLAMA
        # ----------------------------------------------------

        else:
            search_result: Any = []

            if CRIME_SEARCHER:
                search_result = call_service(
                    CRIME_SEARCHER,
                    question=question,
                    db=db,
                    language=language,
                    session_id=session_id,
                )

            context_text, sources = (
                build_retrieval_context(
                    search_result
                )
            )

            if OLLAMA_ANSWERER:
                ollama_result = call_service(
                    OLLAMA_ANSWERER,
                    question=question,
                    db=db,
                    context=context_text,
                    language=language,
                    session_id=session_id,
                )

                response = normalize_service_result(
                    ollama_result,
                    default_intent="crime_search",
                    language=language,
                )

                if not response.get(
                    "sources"
                ):
                    response[
                        "sources"
                    ] = sources

            else:
                response = {
                    "answer": fallback_record_answer(
                        sources
                    ),
                    "sources": sources,
                    "intent": "crime_search",
                    "language": language,
                }

        answer = str(
            response.get(
                "answer",
                "",
            )
        ).strip()

        if not answer:
            answer = (
                "I could not find information "
                "matching that question."
            )

        answer = translate_if_needed(
            answer=answer,
            language=language,
            db=db,
        )

        response["answer"] = answer
        response["language"] = language

        response.setdefault(
            "sources",
            [],
        )

        response.setdefault(
            "intent",
            "general",
        )

        update_session_context(
            session_id=session_id,
            question=question,
            response=response,
        )

        save_history(
            session_id=session_id,
            question=original_question,
            answer=answer,
        )

        return response

    except HTTPException:
        raise

    except Exception as error:
        print(
            "Chat processing error:",
            type(error).__name__,
            str(error),
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Crimora AI could not process the question. "
                f"{type(error).__name__}: {error}"
            ),
        ) from error


# ============================================================
# CONVERSATION MANAGEMENT
# ============================================================

@router.get(
    "/history/{session_id}",
)
def get_conversation_history(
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
def clear_conversation_history(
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
        "message": (
            "Conversation history cleared successfully."
        ),
        "session_id": session_id,
    }


@router.get(
    "/health",
)
def chat_health() -> dict[str, Any]:
    return {
        "status": "ready",
        "criminal_history_service": True,
        "analytics_service": (
            ANALYTICS_ANSWERER is not None
        ),
        "crime_search_service": (
            CRIME_SEARCHER is not None
        ),
        "ollama_service": (
            OLLAMA_ANSWERER is not None
        ),
        "translation_service": (
            TRANSLATOR is not None
        ),
    }