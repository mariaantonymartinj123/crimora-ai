import re
from dataclasses import dataclass
from typing import List, Optional

from rapidfuzz import fuzz, process
from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from backend.models.crime import Crime


CRIME_SYNONYMS = {
    "murder": "homicide",
    "killing": "homicide",
    "kill": "homicide",
    "bike theft": "vehicle stolen",
    "car theft": "vehicle stolen",
    "vehicle theft": "vehicle stolen",
    "stealing": "theft",
    "stolen": "theft",
    "robry": "robbery",
    "robary": "robbery",
    "burglery": "burglary",
    "kidnaping": "kidnapping",
    "cyber crime": "cybercrime",
    "cyber fraud": "cybercrime",
}

LOCATION_ALIASES = {
    "banglore": "Bangalore",
    "bengaluru": "Bangalore",
    "mysore": "Mysuru",
    "chenai": "Chennai",
    "madras": "Chennai",
    "bombay": "Mumbai",
    "calcutta": "Kolkata",
}

STATUS_ALIASES = {
    "closed": "Closed",
    "solved": "Closed",
    "completed": "Closed",
    "open": "Under Investigation",
    "pending": "Under Investigation",
    "under investigation": "Under Investigation",
    "investigating": "Under Investigation",
}

DOMAIN_WORDS = {
    "crime",
    "criminal",
    "fir",
    "case",
    "cases",
    "police",
    "offender",
    "offenders",
    "accused",
    "suspect",
    "victim",
    "evidence",
    "weapon",
    "murder",
    "homicide",
    "theft",
    "robbery",
    "burglary",
    "kidnapping",
    "fraud",
    "cybercrime",
    "assault",
    "investigation",
    "hotspot",
    "forecast",
    "district",
    "arrest",
    "court",
    "conviction",
    "chargesheet",
    "vehicle",
    "stolen",
    "gang",
    "network",
}

GENERAL_CRIME_QUESTIONS = {
    "what can you do",
    "help",
    "show options",
    "available features",
}

STOP_WORDS = {
    "a",
    "about",
    "all",
    "an",
    "and",
    "are",
    "case",
    "cases",
    "crime",
    "crimes",
    "find",
    "for",
    "from",
    "give",
    "in",
    "information",
    "is",
    "me",
    "of",
    "on",
    "record",
    "records",
    "show",
    "tell",
    "the",
    "to",
    "what",
    "with",
    "please",
    "only",
}


@dataclass
class SearchResult:
    crimes: List[Crime]
    corrected_question: str
    crime_type: Optional[str]
    district: Optional[str]
    status: Optional[str]
    fir_number: Optional[str]


def normalize_text(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9\-\s]", " ", value)
    return re.sub(r"\s+", " ", value)


def is_crime_related(question: str, db: Session) -> bool:
    normalized = normalize_text(question)

    if any(
        phrase in normalized
        for phrase in GENERAL_CRIME_QUESTIONS
    ):
        return True

    if any(
        word in normalized.split()
        for word in DOMAIN_WORDS
    ):
        return True

    database_terms = set()

    crime_types = (
        db.query(Crime.crime_type)
        .filter(Crime.crime_type.isnot(None))
        .distinct()
        .all()
    )

    districts = (
        db.query(Crime.district)
        .filter(Crime.district.isnot(None))
        .distinct()
        .all()
    )

    for row in crime_types + districts:
        if row[0]:
            database_terms.add(normalize_text(row[0]))

    for term in database_terms:
        if term in normalized:
            return True

    words = normalized.split()

    for word in words:
        match = process.extractOne(
            word,
            DOMAIN_WORDS,
            scorer=fuzz.ratio,
        )

        if match and match[1] >= 80:
            return True

    return False


def apply_known_corrections(question: str) -> str:
    corrected = normalize_text(question)

    replacements = {
        "homiside": "homicide",
        "homicde": "homicide",
        "homocide": "homicide",
        "murdr": "murder",
        "muder": "murder",
        "robry": "robbery",
        "robary": "robbery",
        "burglery": "burglary",
        "kidnaping": "kidnapping",
        "offnder": "offender",
        "offenderes": "offenders",
        "chenai": "chennai",
        "banglore": "bangalore",
        "mysore": "mysuru",
        "investgation": "investigation",
        "evidance": "evidence",
        "wepon": "weapon",
    }

    for wrong, correct in replacements.items():
        corrected = re.sub(
            rf"\b{re.escape(wrong)}\b",
            correct,
            corrected,
        )

    return corrected


def get_database_values(
    db: Session,
    column,
) -> List[str]:
    rows = (
        db.query(column)
        .filter(column.isnot(None))
        .distinct()
        .all()
    )

    return sorted(
        {
            str(row[0]).strip()
            for row in rows
            if row[0] and str(row[0]).strip()
        }
    )


def fuzzy_extract_value(
    question: str,
    values: List[str],
    score_cutoff: int = 78,
) -> Optional[str]:
    normalized_question = normalize_text(question)

    for value in sorted(values, key=len, reverse=True):
        if normalize_text(value) in normalized_question:
            return value

    words = normalized_question.split()

    candidates = list(words)

    for size in (2, 3):
        candidates.extend(
            " ".join(words[index:index + size])
            for index in range(len(words) - size + 1)
        )

    best_value = None
    best_score = 0

    for candidate in candidates:
        match = process.extractOne(
            candidate,
            values,
            scorer=fuzz.WRatio,
        )

        if match and match[1] > best_score:
            best_value = match[0]
            best_score = match[1]

    if best_score >= score_cutoff:
        return best_value

    return None


def extract_fir_number(question: str) -> Optional[str]:
    match = re.search(
        r"\b(?:KSP|IND-CRIME)[A-Z0-9\-]*\b",
        question,
        flags=re.IGNORECASE,
    )

    return match.group(0).upper() if match else None


def extract_status(question: str) -> Optional[str]:
    normalized = normalize_text(question)

    for phrase, value in STATUS_ALIASES.items():
        if phrase in normalized:
            return value

    return None


def extract_keywords(question: str) -> List[str]:
    words = re.findall(
        r"[a-zA-Z0-9\-]+",
        question.lower(),
    )

    return [
        word
        for word in words
        if len(word) >= 3 and word not in STOP_WORDS
    ]


def search_crimes(
    db: Session,
    question: str,
    limit: int = 5,
) -> SearchResult:
    corrected_question = apply_known_corrections(question)

    for phrase, replacement in CRIME_SYNONYMS.items():
        if phrase in corrected_question:
            corrected_question = corrected_question.replace(
                phrase,
                replacement,
            )

    for alias, official_name in LOCATION_ALIASES.items():
        if alias in corrected_question:
            corrected_question = corrected_question.replace(
                alias,
                official_name.lower(),
            )

    crime_types = get_database_values(
        db,
        Crime.crime_type,
    )

    districts = get_database_values(
        db,
        Crime.district,
    )

    crime_type = fuzzy_extract_value(
        corrected_question,
        crime_types,
        score_cutoff=75,
    )

    district = fuzzy_extract_value(
        corrected_question,
        districts,
        score_cutoff=76,
    )

    status = extract_status(corrected_question)
    fir_number = extract_fir_number(corrected_question)

    filters = []

    if fir_number:
        filters.append(
            Crime.fir_number.ilike(f"%{fir_number}%")
        )

    if crime_type:
        filters.append(
            Crime.crime_type.ilike(f"%{crime_type}%")
        )

    if district:
        filters.append(
            Crime.district.ilike(f"%{district}%")
        )

    if status:
        filters.append(
            Crime.investigation_status == status
        )

    query = db.query(Crime)

    if filters:
        crimes = (
            query
            .filter(and_(*filters))
            .order_by(Crime.incident_date.desc())
            .limit(limit)
            .all()
        )

        return SearchResult(
            crimes=crimes,
            corrected_question=corrected_question,
            crime_type=crime_type,
            district=district,
            status=status,
            fir_number=fir_number,
        )

    keywords = extract_keywords(corrected_question)

    if not keywords:
        crimes = (
            query
            .order_by(Crime.incident_date.desc())
            .limit(limit)
            .all()
        )
    else:
        searchable_columns = [
            Crime.fir_number,
            Crime.crime_type,
            Crime.description,
            Crime.district,
            Crime.police_station,
            Crime.location,
            Crime.accused_name,
            Crime.victim_name,
            Crime.ipc_bns_sections,
            Crime.investigation_status,
            Crime.evidence,
            Crime.modus_operandi,
        ]

        keyword_groups = []

        for keyword in keywords:
            keyword_groups.append(
                or_(
                    *[
                        column.ilike(f"%{keyword}%")
                        for column in searchable_columns
                    ]
                )
            )

        crimes = (
            query
            .filter(or_(*keyword_groups))
            .order_by(Crime.incident_date.desc())
            .limit(limit)
            .all()
        )

    return SearchResult(
        crimes=crimes,
        corrected_question=corrected_question,
        crime_type=crime_type,
        district=district,
        status=status,
        fir_number=fir_number,
    )