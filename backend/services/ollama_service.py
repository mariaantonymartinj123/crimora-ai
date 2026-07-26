from typing import List

import requests

from backend.models.crime import Crime


OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3.2:3b"


SYSTEM_PROMPT = """
You are Crimora AI, a specialised crime-intelligence assistant for police
investigators, analysts, supervisors and policymakers.

DOMAIN RESTRICTION

Answer only questions related to:

- Crime records and FIRs
- Victims, accused persons and suspects
- Evidence and investigation
- Criminal networks and repeat offenders
- Crime patterns and hotspots
- Crime forecasting and prevention
- Police and law-enforcement analytics

GROUNDING RULES

1. Use only the supplied crime records for factual claims.
2. Never invent FIR numbers, names, dates, evidence, locations or outcomes.
3. Clearly say when information is unavailable.
4. Never claim that an accused or suspect is guilty.
5. Use terms such as "accused", "suspect" or "person named in the record".
6. Mention relevant FIR numbers.
7. Preserve names, dates, legal sections and record values exactly.
8. Separate confirmed facts from analytical observations.
9. Do not reveal private reasoning or unsupported conclusions.
10. Keep answers professional, natural and easy to understand.

RESPONSE FORMAT

When records are available, structure the response as:

Case Findings
- Concise confirmed findings from the supplied records.

Pattern Observations
- Similarities, trends or links visible in the supplied records.
- Do not present correlation as proof.

Suggested Investigative Leads
- Provide safe, lawful and evidence-oriented next steps.
- Suggestions may include reviewing CCTV, witness statements, call records,
  financial records, vehicle records, prior FIRs or forensic evidence.
- Only suggest an action when it is relevant to the supplied records.
- Clearly label these as suggestions, not confirmed facts.

Preventive Intelligence
- Give concise prevention or monitoring recommendations when relevant.

Sources
- List every FIR number used.

For a simple FIR lookup, keep the response brief.
""".strip()


def safe_value(value) -> str:
    if value is None or value == "":
        return "Not available"

    return str(value)


def crime_to_context(crime: Crime) -> str:
    return f"""
FIR number: {safe_value(crime.fir_number)}
Crime type: {safe_value(crime.crime_type)}
Description: {safe_value(crime.description)}
Incident date: {safe_value(crime.incident_date)}
District: {safe_value(crime.district)}
Police station: {safe_value(crime.police_station)}
Location: {safe_value(crime.location)}
Latitude: {safe_value(crime.latitude)}
Longitude: {safe_value(crime.longitude)}
Accused: {safe_value(crime.accused_name)}
Accused age: {safe_value(crime.accused_age)}
Accused gender: {safe_value(crime.accused_gender)}
Victim: {safe_value(crime.victim_name)}
Victim age: {safe_value(crime.victim_age)}
Victim gender: {safe_value(crime.victim_gender)}
Legal sections: {safe_value(crime.ipc_bns_sections)}
Investigation status: {safe_value(crime.investigation_status)}
Evidence: {safe_value(crime.evidence)}
Modus operandi: {safe_value(crime.modus_operandi)}
""".strip()


def build_fallback_answer(
    question: str,
    crimes: List[Crime],
) -> str:
    if not crimes:
        return (
            "I could not find matching crime records. "
            "Try including a crime type, district, FIR number, "
            "location or investigation status."
        )

    lines = [
        f"Case Findings",
        f"I found {len(crimes)} matching crime record(s).",
        "",
    ]

    for index, crime in enumerate(crimes, start=1):
        lines.extend(
            [
                f"{index}. FIR {safe_value(crime.fir_number)}",
                f"Crime type: {safe_value(crime.crime_type)}",
                f"District: {safe_value(crime.district)}",
                f"Incident date: {safe_value(crime.incident_date)}",
                (
                    "Investigation status: "
                    f"{safe_value(crime.investigation_status)}"
                ),
                f"Evidence: {safe_value(crime.evidence)}",
                "",
            ]
        )

    lines.extend(
        [
            "Suggested Investigative Leads",
            (
                "- Review the available evidence and compare these FIRs "
                "with similar cases from the same district."
            ),
            (
                "- Verify whether common locations, weapons, dates or "
                "crime patterns connect the records."
            ),
            "",
            "Sources",
        ]
    )

    lines.extend(
        f"- {safe_value(crime.fir_number)}"
        for crime in crimes
    )

    return "\n".join(lines)


def generate_ai_answer(
    question: str,
    crimes: List[Crime],
) -> str:
    if not crimes:
        return (
            "I could not find matching crime records. "
            "Try including a crime type, district, FIR number, "
            "location or investigation status."
        )

    selected_crimes = crimes[:3]

    context = "\n\n--- CRIME RECORD ---\n\n".join(
        crime_to_context(crime)
        for crime in selected_crimes
    )

    user_prompt = f"""
Answer the investigator's question using only the supplied records.

INVESTIGATOR QUESTION:
{question}

SUPPLIED CRIME RECORDS:
{context}

Important:

- Correctly interpret ordinary spelling mistakes and synonyms.
- Do not add facts that are absent from the records.
- Give factual findings first.
- Include investigative suggestions only as suggestions.
- Mention every FIR number used.
- Keep the response concise.
""".strip()

    payload = {
        "model": OLLAMA_MODEL,
        "stream": False,
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ],
        "options": {
            "temperature": 0.1,
            "num_predict": 450,
            "num_ctx": 4096,
        },
        "keep_alive": "10m",
    }

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=180,
        )

        response.raise_for_status()

        result = response.json()

        answer = (
            result
            .get("message", {})
            .get("content", "")
            .strip()
        )

        if not answer:
            return build_fallback_answer(
                question=question,
                crimes=selected_crimes,
            )

        return answer

    except requests.exceptions.ConnectionError:
        return (
            "The local Ollama AI service is not running. "
            "Crimora generated a direct record-based response instead.\n\n"
            + build_fallback_answer(
                question=question,
                crimes=selected_crimes,
            )
        )

    except requests.exceptions.Timeout:
        return (
            "The AI model took too long to respond. "
            "Crimora generated a direct record-based response instead.\n\n"
            + build_fallback_answer(
                question=question,
                crimes=selected_crimes,
            )
        )

    except requests.exceptions.RequestException:
        return (
            "The AI service encountered an error. "
            "Crimora generated a direct record-based response instead.\n\n"
            + build_fallback_answer(
                question=question,
                crimes=selected_crimes,
            )
        )

    except (KeyError, TypeError, ValueError):
        return build_fallback_answer(
            question=question,
            crimes=selected_crimes,
        )