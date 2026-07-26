import re

import requests


OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3.2:3b"


KANNADA_TO_ENGLISH = {
    "ಅಪರಾಧ": "crime",
    "ಅಪರಾಧಗಳು": "crimes",
    "ಕೊಲೆ": "homicide",
    "ಹತ್ಯೆ": "homicide",
    "ಕಳ್ಳತನ": "theft",
    "ದರೋಡೆ": "robbery",
    "ಅಪಹರಣ": "kidnapping",
    "ವಂಚನೆ": "fraud",
    "ಆರೋಪಿ": "accused",
    "ಶಂಕಿತ": "suspect",
    "ಬಲಿಪಶು": "victim",
    "ಸಾಕ್ಷ್ಯ": "evidence",
    "ತನಿಖೆ": "investigation",
    "ಮುಚ್ಚಿದ": "closed",
    "ಬಾಕಿ": "under investigation",
    "ಬೆಂಗಳೂರು": "Bangalore",
    "ಮೈಸೂರು": "Mysuru",
    "ಮಂಗಳೂರು": "Mangalore",
    "ಹುಬ್ಬಳ್ಳಿ": "Hubballi",
    "ಧಾರವಾಡ": "Dharwad",
    "ಬೆಳಗಾವಿ": "Belagavi",
    "ಚೆನ್ನೈ": "Chennai",
    "ಪುಣೆ": "Pune",
    "ಮುಂಬೈ": "Mumbai",
}


def contains_kannada(text: str) -> bool:
    return bool(re.search(r"[\u0C80-\u0CFF]", text))


def dictionary_translate(text: str) -> str:
    translated = text

    for kannada, english in KANNADA_TO_ENGLISH.items():
        translated = translated.replace(kannada, english)

    return translated


def translate_to_english(text: str) -> str:
    if not contains_kannada(text):
        return text

    fallback = dictionary_translate(text)

    payload = {
        "model": OLLAMA_MODEL,
        "stream": False,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Translate the Kannada police or crime-related query "
                    "into concise English. Return only the translation. "
                    "Do not explain anything."
                ),
            },
            {
                "role": "user",
                "content": text,
            },
        ],
        "options": {
            "temperature": 0,
            "num_predict": 100,
        },
    }

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=45,
        )

        response.raise_for_status()

        translation = (
            response.json()
            .get("message", {})
            .get("content", "")
            .strip()
        )

        return translation or fallback

    except requests.exceptions.RequestException:
        return fallback


def translate_answer_to_kannada(answer: str) -> str:
    payload = {
        "model": OLLAMA_MODEL,
        "stream": False,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Translate the supplied crime intelligence response "
                    "into professional Kannada. Preserve all FIR numbers, "
                    "dates, names and legal section numbers exactly. "
                    "Return only the Kannada response."
                ),
            },
            {
                "role": "user",
                "content": answer,
            },
        ],
        "options": {
            "temperature": 0.1,
            "num_predict": 350,
        },
    }

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=120,
        )

        response.raise_for_status()

        translated = (
            response.json()
            .get("message", {})
            .get("content", "")
            .strip()
        )

        return translated or answer

    except requests.exceptions.RequestException:
        return answer