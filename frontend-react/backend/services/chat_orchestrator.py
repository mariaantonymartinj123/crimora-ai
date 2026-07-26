from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from typing import Any

import httpx


INTERNAL_API_BASE = os.getenv(
    "CRIMORA_INTERNAL_API_URL",
    "http://127.0.0.1:8000",
).rstrip("/")

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://127.0.0.1:11434",
).rstrip("/")

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "llama3.2:3b",
)


FIR_PATTERN = re.compile(
    r"\bIND-CRIME-\d{7}\b",
    re.IGNORECASE,
)

CRIMINAL_ID_PATTERN = re.compile(
    r"\bCR-\d{5}\b",
    re.IGNORECASE,
)

VICTIM_ID_PATTERN = re.compile(
    r"\bVIC-\d+\b",
    re.IGNORECASE,
)

VEHICLE_ID_PATTERN = re.compile(
    r"\bVEH-\d+\b",
    re.IGNORECASE,
)

TRANSACTION_ID_PATTERN = re.compile(
    r"\bTXN-\d+\b",
    re.IGNORECASE,
)

CALL_ID_PATTERN = re.compile(
    r"\bCALL-\d+\b",
    re.IGNORECASE,
)


@dataclass
class RetrievedSource:
    name: str
    endpoint: str
    data: Any


@dataclass
class OrchestratorResult:
    answer: str
    sources: list[dict[str, Any]] = field(
        default_factory=list
    )
    intent: str = "general"
    entities: dict[str, str] = field(
        default_factory=dict
    )


class ChatOrchestrator:
    """
    Cross-dataset retrieval and grounded answer generation.

    The orchestrator:
    1. Detects intent and identifiers.
    2. Retrieves data from existing Crimora endpoints.
    3. Builds one grounded context.
    4. Sends only that context to Ollama.
    """

    def __init__(self) -> None:
        self.internal_api_base = (
            INTERNAL_API_BASE
        )
        self.ollama_base_url = OLLAMA_BASE_URL
        self.ollama_model = OLLAMA_MODEL

    async def answer(
        self,
        question: str,
        language: str = "en",
        session_context: dict[str, Any] | None = None,
    ) -> OrchestratorResult:
        clean_question = question.strip()

        if not clean_question:
            return OrchestratorResult(
                answer="Please enter a question.",
            )

        entities = self.extract_entities(
            clean_question
        )

        if session_context:
            for key, value in session_context.items():
                entities.setdefault(
                    key,
                    str(value),
                )

        intent = self.detect_intent(
            clean_question,
            entities,
        )

        sources = await self.retrieve(
            question=clean_question,
            intent=intent,
            entities=entities,
        )

        if not sources:
            return OrchestratorResult(
                answer=(
                    "I could not find this information "
                    "in the connected Crimora datasets."
                ),
                sources=[],
                intent=intent,
                entities=entities,
            )

        context = self.build_context(
            sources
        )

        answer = await self.generate_answer(
            question=clean_question,
            context=context,
            language=language,
        )

        return OrchestratorResult(
            answer=answer,
            sources=[
                {
                    "name": source.name,
                    "endpoint": source.endpoint,
                }
                for source in sources
            ],
            intent=intent,
            entities=entities,
        )

    def extract_entities(
        self,
        question: str,
    ) -> dict[str, str]:
        entities: dict[str, str] = {}

        fir_match = FIR_PATTERN.search(
            question
        )
        if fir_match:
            entities["fir_number"] = (
                fir_match.group(0).upper()
            )

        criminal_match = (
            CRIMINAL_ID_PATTERN.search(
                question
            )
        )
        if criminal_match:
            entities["criminal_id"] = (
                criminal_match.group(0).upper()
            )

        victim_match = (
            VICTIM_ID_PATTERN.search(
                question
            )
        )
        if victim_match:
            entities["victim_id"] = (
                victim_match.group(0).upper()
            )

        vehicle_match = (
            VEHICLE_ID_PATTERN.search(
                question
            )
        )
        if vehicle_match:
            entities["vehicle_id"] = (
                vehicle_match.group(0).upper()
            )

        transaction_match = (
            TRANSACTION_ID_PATTERN.search(
                question
            )
        )
        if transaction_match:
            entities["transaction_id"] = (
                transaction_match.group(0).upper()
            )

        call_match = CALL_ID_PATTERN.search(
            question
        )
        if call_match:
            entities["call_id"] = (
                call_match.group(0).upper()
            )

        return entities

    def detect_intent(
        self,
        question: str,
        entities: dict[str, str],
    ) -> str:
        text = question.lower()

        if (
            "everything" in text
            or "complete fir" in text
            or "complete investigation" in text
            or "all linked" in text
        ) and "fir_number" in entities:
            return "complete_investigation"

        if any(
            word in text
            for word in (
                "criminal history",
                "repeat offender",
                "offender profile",
                "previous fir",
            )
        ):
            return "criminal_history"

        if any(
            word in text
            for word in (
                "victim",
                "repeat victim",
            )
        ):
            return "victim"

        if any(
            word in text
            for word in (
                "timeline",
                "investigation event",
                "pending case",
                "case progress",
            )
        ):
            return "timeline"

        if any(
            word in text
            for word in (
                "vehicle",
                "registration number",
                "number plate",
                "license plate",
            )
        ):
            return "vehicle"

        if any(
            word in text
            for word in (
                "cctv",
                "camera",
                "footage",
            )
        ):
            return "cctv"

        if any(
            word in text
            for word in (
                "transaction",
                "bank",
                "financial",
                "money",
            )
        ):
            return "transaction"

        if any(
            word in text
            for word in (
                "cdr",
                "call record",
                "phone call",
                "frequent contact",
            )
        ):
            return "cdr"

        if any(
            word in text
            for word in (
                "network",
                "relationship",
                "associate",
                "link between",
            )
        ):
            return "network"

        if any(
            word in text
            for word in (
                "risk alert",
                "risk score",
                "preventive action",
                "high risk",
            )
        ):
            return "risk_alert"

        if any(
            word in text
            for word in (
                "forecast",
                "predict crime",
                "prediction",
                "future crime",
            )
        ):
            return "forecast"

        if any(
            word in text
            for word in (
                "analytics",
                "statistics",
                "top crime",
                "crime type",
                "district statistics",
                "closure rate",
            )
        ):
            return "analytics"

        if any(
            word in text
            for word in (
                "behavioral profile",
                "behavioural profile",
                "criminal profile",
            )
        ):
            return "behavioral_profile"

        if "fir_number" in entities:
            return "complete_investigation"

        return "general"

    async def retrieve(
        self,
        question: str,
        intent: str,
        entities: dict[str, str],
    ) -> list[RetrievedSource]:
        sources: list[RetrievedSource] = []

        async with httpx.AsyncClient(
            base_url=self.internal_api_base,
            timeout=45.0,
        ) as client:
            fir_number = entities.get(
                "fir_number"
            )
            criminal_id = entities.get(
                "criminal_id"
            )

            if intent == "complete_investigation":
                if fir_number:
                    await self._add(
                        client,
                        sources,
                        "Unified FIR Investigation",
                        (
                            "/api/investigation/fir/"
                            f"{fir_number}"
                        ),
                    )
                    await self._add(
                        client,
                        sources,
                        "FIR Risk Alert",
                        (
                            "/api/risk-alerts/fir/"
                            f"{fir_number}"
                        ),
                    )
                    await self._add(
                        client,
                        sources,
                        "FIR Network",
                        (
                            "/api/network/fir/"
                            f"{fir_number}"
                        ),
                    )

            elif intent == "criminal_history":
                if criminal_id:
                    await self._add(
                        client,
                        sources,
                        "Offender Profile",
                        (
                            "/api/criminal-history/"
                            f"offender/{criminal_id}"
                        ),
                    )
                    await self._add(
                        client,
                        sources,
                        "Behavioral Profile",
                        (
                            "/api/behavioral-profile/"
                            f"{criminal_id}"
                        ),
                    )
                elif "repeat offender" in question.lower():
                    await self._add(
                        client,
                        sources,
                        "Repeat Offenders",
                        (
                            "/api/criminal-history/"
                            "repeat-offenders"
                        ),
                    )
                else:
                    await self._add(
                        client,
                        sources,
                        "Criminal History Search",
                        "/api/criminal-history/search",
                        params={
                            "q": question,
                        },
                    )

            elif intent == "victim":
                if fir_number:
                    await self._add(
                        client,
                        sources,
                        "Victims by FIR",
                        (
                            "/api/victims/fir/"
                            f"{fir_number}"
                        ),
                    )
                elif "repeat victim" in question.lower():
                    await self._add(
                        client,
                        sources,
                        "Repeat Victims",
                        "/api/victims/repeat-victims",
                    )
                else:
                    await self._add(
                        client,
                        sources,
                        "Victim Search",
                        "/api/victims/search",
                        params={
                            "q": question,
                        },
                    )

            elif intent == "timeline":
                if fir_number:
                    await self._add(
                        client,
                        sources,
                        "Timeline by FIR",
                        (
                            "/api/timeline/fir/"
                            f"{fir_number}"
                        ),
                    )
                elif "pending" in question.lower():
                    await self._add(
                        client,
                        sources,
                        "Pending Cases",
                        "/api/timeline/pending-cases",
                    )
                else:
                    await self._add(
                        client,
                        sources,
                        "Timeline Search",
                        "/api/timeline/search",
                        params={
                            "q": question,
                        },
                    )

            elif intent == "vehicle":
                if fir_number:
                    await self._add(
                        client,
                        sources,
                        "Vehicles by FIR",
                        (
                            "/api/vehicles/fir/"
                            f"{fir_number}"
                        ),
                    )
                elif entities.get("vehicle_id"):
                    await self._add(
                        client,
                        sources,
                        "Vehicle Profile",
                        (
                            "/api/vehicles/"
                            f"{entities['vehicle_id']}"
                        ),
                    )
                else:
                    await self._add(
                        client,
                        sources,
                        "Vehicle Search",
                        "/api/vehicles/search",
                        params={
                            "q": question,
                        },
                    )

            elif intent == "cctv":
                if fir_number:
                    await self._add(
                        client,
                        sources,
                        "CCTV by FIR",
                        (
                            "/api/cctv/fir/"
                            f"{fir_number}"
                        ),
                    )
                else:
                    keyword = self._search_keyword(
                        question
                    )
                    await self._add(
                        client,
                        sources,
                        "CCTV Search",
                        (
                            "/api/cctv/search/"
                            f"{keyword}"
                        ),
                    )

            elif intent == "transaction":
                if fir_number:
                    await self._add(
                        client,
                        sources,
                        "Transactions by FIR",
                        (
                            "/api/transactions/fir/"
                            f"{fir_number}"
                        ),
                    )
                elif "suspicious" in question.lower():
                    await self._add(
                        client,
                        sources,
                        "Suspicious Transactions",
                        (
                            "/api/transactions/"
                            "suspicious"
                        ),
                    )
                else:
                    await self._add(
                        client,
                        sources,
                        "Transaction Search",
                        "/api/transactions/search",
                        params={
                            "q": question,
                        },
                    )

            elif intent == "cdr":
                if fir_number:
                    await self._add(
                        client,
                        sources,
                        "CDR by FIR",
                        (
                            "/api/cdr/fir/"
                            f"{fir_number}"
                        ),
                    )
                elif "frequent" in question.lower():
                    await self._add(
                        client,
                        sources,
                        "Frequent Contact Links",
                        "/api/cdr/frequent-links",
                    )
                elif "suspicious" in question.lower():
                    await self._add(
                        client,
                        sources,
                        "Suspicious Calls",
                        "/api/cdr/suspicious",
                    )
                else:
                    await self._add(
                        client,
                        sources,
                        "CDR Search",
                        "/api/cdr/search",
                        params={
                            "q": question,
                        },
                    )

            elif intent == "network":
                if fir_number:
                    await self._add(
                        client,
                        sources,
                        "FIR Network",
                        (
                            "/api/network/fir/"
                            f"{fir_number}"
                        ),
                    )
                else:
                    await self._add(
                        client,
                        sources,
                        "Global Criminal Network",
                        "/api/network/",
                    )

            elif intent == "risk_alert":
                if fir_number:
                    await self._add(
                        client,
                        sources,
                        "FIR Risk Alert",
                        (
                            "/api/risk-alerts/fir/"
                            f"{fir_number}"
                        ),
                    )

            elif intent == "forecast":
                await self._add(
                    client,
                    sources,
                    "Forecast Summary",
                    "/api/forecast/summary",
                )
                await self._add(
                    client,
                    sources,
                    "Forecast Filters",
                    "/api/forecast/filters",
                )

            elif intent == "analytics":
                await self._add(
                    client,
                    sources,
                    "Analytics Summary",
                    "/api/analytics/summary",
                )
                await self._add(
                    client,
                    sources,
                    "Crime Type Statistics",
                    "/api/analytics/crime-types",
                )
                await self._add(
                    client,
                    sources,
                    "District Statistics",
                    "/api/analytics/districts",
                )
                await self._add(
                    client,
                    sources,
                    "Status Statistics",
                    "/api/analytics/status",
                )

            elif intent == "behavioral_profile":
                if criminal_id:
                    await self._add(
                        client,
                        sources,
                        "Behavioral Profile",
                        (
                            "/api/behavioral-profile/"
                            f"{criminal_id}"
                        ),
                    )

            else:
                await self._add(
                    client,
                    sources,
                    "Analytics Summary",
                    "/api/analytics/summary",
                )

        return sources

    async def _add(
        self,
        client: httpx.AsyncClient,
        sources: list[RetrievedSource],
        name: str,
        endpoint: str,
        params: dict[str, Any] | None = None,
    ) -> None:
        try:
            response = await client.get(
                endpoint,
                params=params,
            )

            if response.status_code >= 400:
                return

            data = response.json()

            if self._has_content(data):
                sources.append(
                    RetrievedSource(
                        name=name,
                        endpoint=endpoint,
                        data=data,
                    )
                )
        except (
            httpx.HTTPError,
            ValueError,
        ):
            return

    def _has_content(
        self,
        data: Any,
    ) -> bool:
        if data is None:
            return False

        if isinstance(data, dict):
            return bool(data)

        if isinstance(data, list):
            return bool(data)

        return True

    def build_context(
        self,
        sources: list[RetrievedSource],
    ) -> str:
        sections: list[str] = []

        for source in sources:
            serialized = json.dumps(
                source.data,
                ensure_ascii=False,
                default=str,
                indent=2,
            )

            sections.append(
                (
                    f"DATASET: {source.name}\n"
                    f"ENDPOINT: {source.endpoint}\n"
                    f"RECORDS:\n{serialized}"
                )
            )

        return "\n\n---\n\n".join(
            sections
        )

    async def generate_answer(
        self,
        question: str,
        context: str,
        language: str,
    ) -> str:
        language_instruction = (
            "Answer in Kannada."
            if language == "kn"
            else "Answer in English."
        )

        prompt = f"""
You are Crimora AI, a police crime-intelligence assistant.

STRICT RULES:
1. Use only the supplied Crimora dataset context.
2. Never invent names, dates, FIRs, scores, evidence, locations or relationships.
3. If the context does not support the answer, say:
   "I could not find this information in the connected Crimora datasets."
4. Mention FIR numbers and record identifiers when available.
5. Clearly separate confirmed facts from recommendations.
6. Keep the response professional and investigation-focused.
7. Use concise headings and bullets when useful.
8. {language_instruction}

USER QUESTION:
{question}

CONNECTED CRIMORA DATA:
{context}

ANSWER:
""".strip()

        try:
            async with httpx.AsyncClient(
                timeout=90.0,
            ) as client:
                response = await client.post(
                    (
                        f"{self.ollama_base_url}"
                        "/api/generate"
                    ),
                    json={
                        "model": self.ollama_model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "temperature": 0.1,
                        },
                    },
                )

                response.raise_for_status()

                payload = response.json()

                answer = str(
                    payload.get("response", "")
                ).strip()

                if answer:
                    return answer
        except (
            httpx.HTTPError,
            ValueError,
        ):
            pass

        return self.fallback_summary(
            question=question,
            context=context,
        )

    def fallback_summary(
        self,
        question: str,
        context: str,
    ) -> str:
        trimmed = context[:8000]

        return (
            "Crimora retrieved matching records, "
            "but the Ollama response service was unavailable.\n\n"
            f"Question: {question}\n\n"
            "Retrieved dataset context:\n"
            f"{trimmed}"
        )

    def _search_keyword(
        self,
        question: str,
    ) -> str:
        cleaned = re.sub(
            r"[^a-zA-Z0-9\- ]",
            "",
            question,
        ).strip()

        return (
            cleaned[:80]
            or "evidence"
        )