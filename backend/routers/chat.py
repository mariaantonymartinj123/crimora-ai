from collections import defaultdict
from typing import Dict, List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.chat_schema import (
    ChatRequest,
    ChatResponse,
    ChatSource,
)
from backend.services.analytics_query_service import (
    process_analytics_question,
)
from backend.services.crime_search import (
    is_crime_related,
    search_crimes,
)
from backend.services.language_service import (
    translate_answer_to_kannada,
    translate_to_english,
)
from backend.services.ollama_service import (
    generate_ai_answer,
)
from backend.services.criminal_history_query_service import (
    answer_criminal_history_query,
    is_criminal_history_query,
)
from backend.services.investigation_query_service import (
    answer_complete_investigation_query,
    is_complete_investigation_query,
)

from backend.services.network_query_service import (
    answer_network_query,
    is_network_query,
)

from backend.services.behavioral_profile_query_service import (
    answer_behavioral_profile_query,
    is_behavioral_profile_query,
)

from backend.services.risk_alert_query_service import (
    answer_risk_alert_query,
    is_risk_alert_query,
)

from backend.services.crime_forecast_query_service import (
    answer_crime_forecast_query,
    is_crime_forecast_query,
)


router = APIRouter(
    prefix="/api/chat",
    tags=["Crime Intelligence Chat"],
)


CONVERSATION_HISTORY: Dict[
    str,
    List[dict],
] = defaultdict(list)

SESSION_CONTEXT: Dict[
    str,
    dict,
] = defaultdict(dict)

MAX_HISTORY_MESSAGES = 8


def is_short_follow_up(question: str) -> bool:
    normalized = question.lower().strip()

    follow_up_phrases = {
        "those",
        "them",
        "that",
        "these",
        "only",
        "what about",
        "which one",
        "show more",
        "their",
        "same",
        "closed ones",
        "open ones",
        "after",
        "before",
        "under",
        "over",
        "below",
        "above",
        "how many",
        "what percentage",
        "what percent",
        "average",
        "top",
        "highest",
        "lowest",
        "most",
        "least",
        "his history",
        "her history",
        "their history",
        "which firs",
        "what is the risk",
        "show details",
    }

    return any(
        phrase in normalized
        for phrase in follow_up_phrases
    )


def update_session_context(
    session_id: str,
    question: str,
) -> None:
    normalized = question.lower()

    context = SESSION_CONTEXT[
        session_id
    ]

    if "victim" in normalized:
        context["subject"] = "victims"

    elif "accused" in normalized:
        context["subject"] = "accused persons"

    elif (
        "offender" in normalized
        or "criminal" in normalized
    ):
        context["subject"] = "offenders"

    elif (
        "case" in normalized
        or "crime" in normalized
    ):
        context["subject"] = "crime records"


def update_context_from_result(
    session_id: str,
    result: dict,
) -> None:
    context = SESSION_CONTEXT[
        session_id
    ]

    data = result.get("data")

    if isinstance(data, list) and data:
        first = data[0]

        if isinstance(first, dict):
            for field_name in [
                "criminal_id",
                "criminal_name",
                "fir_number",
                "district",
                "crime_type",
            ]:
                value = first.get(
                    field_name
                )

                if value:
                    context[
                        field_name
                    ] = value

            if first.get(
                "criminal_name"
            ):
                context["subject"] = (
                    first["criminal_name"]
                )

    sources = result.get(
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
                "criminal_id",
                "criminal_name",
                "fir_number",
                "district",
                "crime_type",
            ]:
                value = first_source.get(
                    field_name
                )

                if value:
                    context[
                        field_name
                    ] = value


def build_contextual_question(
    session_id: str,
    question: str,
) -> str:
    history = CONVERSATION_HISTORY.get(
        session_id,
        [],
    )

    context = SESSION_CONTEXT.get(
        session_id,
        {},
    )

    if not history:
        return question

    if not is_short_follow_up(
        question
    ):
        return question

    criminal_id = context.get(
        "criminal_id"
    )

    criminal_name = context.get(
        "criminal_name"
    )

    fir_number = context.get(
        "fir_number"
    )

    subject = context.get(
        "subject"
    )

    if criminal_id:
        return (
            f"{question} for criminal "
            f"{criminal_id}"
        )

    if criminal_name:
        return (
            f"{question} for offender "
            f"{criminal_name}"
        )

    if fir_number:
        return (
            f"{question} for FIR "
            f"{fir_number}"
        )

    if subject:
        return (
            f"Previous subject: {subject}. "
            f"Current follow-up requirement: "
            f"{question}"
        )

    previous_user_questions = [
        item["content"]
        for item in history
        if item["role"] == "user"
    ]

    if not previous_user_questions:
        return question

    return (
        f"Previous question: "
        f"{previous_user_questions[-1]}. "
        f"Current follow-up requirement: "
        f"{question}"
    )


def save_history(
    session_id: str,
    question: str,
    answer: str,
) -> None:
    update_session_context(
        session_id=session_id,
        question=question,
    )

    CONVERSATION_HISTORY[
        session_id
    ].extend(
        [
            {
                "role": "user",
                "content": question,
            },
            {
                "role": "assistant",
                "content": answer[:1000],
            },
        ]
    )

    CONVERSATION_HISTORY[
        session_id
    ] = CONVERSATION_HISTORY[
        session_id
    ][-MAX_HISTORY_MESSAGES:]


def build_domain_restriction_answer(
    language: str,
) -> str:
    answer = (
        "I am Crimora AI, a specialised crime "
        "intelligence assistant. I can help with "
        "FIRs, crimes, accused persons, victims, "
        "evidence, investigations, crime hotspots, "
        "criminal networks, criminal histories, "
        "repeat offenders, risk levels, forecasting "
        "and law-enforcement analytics."
    )

    if language == "kn":
        return translate_answer_to_kannada(
            answer
        )

    return answer


def convert_history_sources(
    raw_sources: list,
) -> list[ChatSource]:
    sources: list[ChatSource] = []

    for index, source in enumerate(
        raw_sources,
        start=1,
    ):
        if not isinstance(source, dict):
            continue

        fir_number = str(
            source.get("fir_number") or ""
        )

        if not fir_number:
            continue

        sources.append(
            ChatSource(
                # Criminal-history source records do not contain
                # the main Crime table ID, so assign a safe ID.
                id=index,

                fir_number=fir_number,

                crime_type=str(
                    source.get("crime_type")
                    or "Not available"
                ),

                district=str(
                    source.get("district")
                    or "Not available"
                ),

                location=str(
                    source.get("location")
                    or source.get("district")
                    or "Not available"
                ),

                investigation_status=str(
                    source.get(
                        "investigation_status"
                    )
                    or source.get(
                        "arrest_status"
                    )
                    or "Criminal history record"
                ),
            )
        )

    return sources


@router.post(
    "/ask",
    response_model=ChatResponse,
)
def ask_crimora(
    request: ChatRequest,
    db: Session = Depends(get_db),
):
    english_question = translate_to_english(
        request.question
    )

    contextual_question = build_contextual_question(
        session_id=request.session_id,
        question=english_question,
    )

    # ========================================================
    # 1. UNIFIED FIR INVESTIGATION ROUTING
    # Must happen before criminal-history and crime search.
    # ========================================================

    if is_complete_investigation_query(
        contextual_question
    ):
        investigation_result = (
            answer_complete_investigation_query(
                db=db,
                question=contextual_question,
            )
        )

        answer = investigation_result.get(
            "answer",
            "No linked investigation information was found.",
        )

        if request.language == "kn":
            answer = translate_answer_to_kannada(
                answer
            )

        update_context_from_result(
            session_id=request.session_id,
            result=investigation_result,
        )

        fir_number = investigation_result.get(
            "fir_number"
        )

        if fir_number:
            SESSION_CONTEXT[
                request.session_id
            ]["fir_number"] = fir_number

            SESSION_CONTEXT[
                request.session_id
            ]["subject"] = (
                f"investigation for FIR {fir_number}"
            )

        save_history(
            session_id=request.session_id,
            question=english_question,
            answer=answer,
        )

        return ChatResponse(
            question=request.question,
            corrected_question=english_question,
            answer=answer,
            sources=[],
            records_found=investigation_result.get(
                "records_found",
                0,
            ),
            session_id=request.session_id,
            domain_allowed=True,
            language=request.language,
        )

    # ========================================================
    # 2. CRIMINAL NETWORK ROUTING
    # Must happen before criminal-history and general search.
    # ========================================================

    if is_network_query(
        contextual_question
    ):
        network_result = answer_network_query(
            db=db,
            question=contextual_question,
        )

        answer = network_result.get(
            "answer",
            "No criminal-network information was found.",
        )

        if request.language == "kn":
            answer = translate_answer_to_kannada(
                answer
            )

        fir_number = network_result.get(
            "fir_number"
        )

        if fir_number:
            SESSION_CONTEXT[
                request.session_id
            ]["fir_number"] = fir_number

            SESSION_CONTEXT[
                request.session_id
            ]["subject"] = (
                f"criminal network for FIR {fir_number}"
            )

        save_history(
            session_id=request.session_id,
            question=english_question,
            answer=answer,
        )

        return ChatResponse(
            question=request.question,
            corrected_question=english_question,
            answer=answer,
            sources=[],
            records_found=network_result.get(
                "records_found",
                0,
            ),
            session_id=request.session_id,
            domain_allowed=True,
            language=request.language,
        )

    # ========================================================
    # 3. BEHAVIORAL PROFILING ROUTING
    # Must happen before criminal-history and general search.
    # ========================================================

    if is_behavioral_profile_query(
        contextual_question
    ):
        profile_result = (
            answer_behavioral_profile_query(
                db=db,
                question=contextual_question,
            )
        )

        answer = profile_result.get(
            "answer",
            "No behavioral-profile information was found.",
        )

        if request.language == "kn":
            answer = translate_answer_to_kannada(
                answer
            )

        criminal_id = profile_result.get(
            "criminal_id"
        )

        if criminal_id:
            SESSION_CONTEXT[
                request.session_id
            ]["criminal_id"] = criminal_id

            SESSION_CONTEXT[
                request.session_id
            ]["subject"] = (
                f"behavioral profile of {criminal_id}"
            )

        save_history(
            session_id=request.session_id,
            question=english_question,
            answer=answer,
        )

        return ChatResponse(
            question=request.question,
            corrected_question=english_question,
            answer=answer,
            sources=[],
            records_found=profile_result.get(
                "records_found",
                0,
            ),
            session_id=request.session_id,
            domain_allowed=True,
            language=request.language,
        )

    # ========================================================
    # 4. PREVENTIVE INTELLIGENCE / RISK ALERT ROUTING
    # Must happen before criminal-history and general search.
    # ========================================================

    if is_risk_alert_query(
        contextual_question
    ):
        risk_result = answer_risk_alert_query(
            db=db,
            question=contextual_question,
        )

        answer = risk_result.get(
            "answer",
            "No risk-alert information was found.",
        )

        if request.language == "kn":
            answer = translate_answer_to_kannada(
                answer
            )

        fir_number = risk_result.get(
            "fir_number"
        )

        if fir_number:
            SESSION_CONTEXT[
                request.session_id
            ]["fir_number"] = fir_number

            SESSION_CONTEXT[
                request.session_id
            ]["subject"] = (
                f"risk alert for FIR {fir_number}"
            )

        save_history(
            session_id=request.session_id,
            question=english_question,
            answer=answer,
        )

        return ChatResponse(
            question=request.question,
            corrected_question=english_question,
            answer=answer,
            sources=[],
            records_found=risk_result.get(
                "records_found",
                0,
            ),
            session_id=request.session_id,
            domain_allowed=True,
            language=request.language,
        )

    # ========================================================
    # 5. CRIME FORECAST ROUTING
    # Must happen before criminal-history and general search.
    # ========================================================

    if is_crime_forecast_query(
        contextual_question
    ):
        forecast_result = (
            answer_crime_forecast_query(
                contextual_question
            )
        )

        answer = forecast_result.get(
            "answer",
            "No forecast information was found.",
        )

        if request.language == "kn":
            answer = translate_answer_to_kannada(
                answer
            )

        state = forecast_result.get("state")
        district = forecast_result.get("district")
        target_year = forecast_result.get("target_year")

        if state:
            SESSION_CONTEXT[
                request.session_id
            ]["state"] = state

        if district:
            SESSION_CONTEXT[
                request.session_id
            ]["district"] = district

        if target_year:
            SESSION_CONTEXT[
                request.session_id
            ]["target_year"] = target_year

        if state and district:
            SESSION_CONTEXT[
                request.session_id
            ]["subject"] = (
                f"crime forecast for {district}, {state}"
            )

        save_history(
            session_id=request.session_id,
            question=english_question,
            answer=answer,
        )

        return ChatResponse(
            question=request.question,
            corrected_question=english_question,
            answer=answer,
            sources=[],
            records_found=forecast_result.get(
                "records_found",
                0,
            ),
            session_id=request.session_id,
            domain_allowed=True,
            language=request.language,
        )

    # ========================================================
    # 6. CRIMINAL-HISTORY ROUTING
    # Must happen before general crime search.
    # ========================================================

    if is_criminal_history_query(
        contextual_question
    ):
        history_result = (
            answer_criminal_history_query(
                db=db,
                question=contextual_question,
            )
        )

        answer = history_result.get(
            "answer",
            "No criminal-history information was found.",
        )

        if request.language == "kn":
            answer = translate_answer_to_kannada(
                answer
            )

        update_context_from_result(
            session_id=request.session_id,
            result=history_result,
        )

        save_history(
            session_id=request.session_id,
            question=english_question,
            answer=answer,
        )

        history_sources = (
            convert_history_sources(
                history_result.get(
                    "sources",
                    [],
                )
            )
        )

        records_found = 0

        data = history_result.get(
            "data"
        )

        if isinstance(data, list):
            records_found = len(data)

        elif history_sources:
            records_found = len(
                history_sources
            )

        return ChatResponse(
            question=request.question,
            corrected_question=english_question,
            answer=answer,
            sources=history_sources,
            records_found=records_found,
            session_id=request.session_id,
            domain_allowed=True,
            language=request.language,
        )

    # ========================================================
    # 7. GENERAL CRIME-DOMAIN CHECK
    # ========================================================

    domain_allowed = is_crime_related(
        question=contextual_question,
        db=db,
    )

    if not domain_allowed:
        answer = build_domain_restriction_answer(
            request.language
        )

        return ChatResponse(
            question=request.question,
            corrected_question=english_question,
            answer=answer,
            sources=[],
            records_found=0,
            session_id=request.session_id,
            domain_allowed=False,
            language=request.language,
        )

    # ========================================================
    # 8. ANALYTICS ROUTING
    # ========================================================

    analytics_result = (
        process_analytics_question(
            db=db,
            question=contextual_question,
        )
    )

    if analytics_result.handled:
        answer = analytics_result.answer

        if request.language == "kn":
            answer = translate_answer_to_kannada(
                answer
            )

        save_history(
            session_id=request.session_id,
            question=english_question,
            answer=answer,
        )

        return ChatResponse(
            question=request.question,
            corrected_question=(
                analytics_result.corrected_question
            ),
            answer=answer,
            sources=[],
            records_found=(
                analytics_result.records_found
            ),
            session_id=request.session_id,
            domain_allowed=True,
            language=request.language,
        )

    # ========================================================
    # 9. GENERAL FIR / CRIME SEARCH
    # ========================================================

    search_result = search_crimes(
        db=db,
        question=contextual_question,
        limit=3,
    )

    sources = [
        ChatSource(
            id=crime.id,
            fir_number=crime.fir_number,
            crime_type=crime.crime_type,
            district=crime.district,
            location=crime.location,
            investigation_status=(
                crime.investigation_status
            ),
        )
        for crime in search_result.crimes
    ]

    # ========================================================
    # 10. OLLAMA RESPONSE
    # ========================================================

    answer = generate_ai_answer(
        question=english_question,
        crimes=search_result.crimes,
    )

    if request.language == "kn":
        answer = translate_answer_to_kannada(
            answer
        )

    save_history(
        session_id=request.session_id,
        question=english_question,
        answer=answer,
    )

    return ChatResponse(
        question=request.question,
        corrected_question=(
            search_result.corrected_question
        ),
        answer=answer,
        sources=sources,
        records_found=len(
            search_result.crimes
        ),
        session_id=request.session_id,
        domain_allowed=True,
        language=request.language,
    )


@router.get("/history/{session_id}")
def get_chat_history(
    session_id: str,
):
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


@router.delete("/history/{session_id}")
def clear_chat_history(
    session_id: str,
):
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
            "Conversation history cleared."
        ),
        "session_id": session_id,
    }


@router.get("/health")
def chat_health():
    return {
        "status": "ready",
        "criminal_history": True,
        "unified_investigation": True,
        "criminal_network": True,
        "behavioral_profile": True,
        "risk_alerts": True,
        "crime_forecast": True,
        "analytics": True,
        "crime_search": True,
        "ollama": True,
        "translation": True,
    }