from collections import defaultdict
from typing import Any

from sqlalchemy.orm import Session

from backend.models.crime import Crime


SYNTHETIC_OFFENDERS = [
    "Ravi Kumar",
    "Arjun Rao",
    "Manoj Singh",
    "Imran Khan",
    "Karthik Reddy",
    "Vikram Das",
    "Sanjay Patel",
    "Rahul Verma",
]

SYNTHETIC_VICTIMS = [
    "Suresh Babu",
    "Priya Sharma",
    "Anita Rao",
    "Kiran Kumar",
    "Meena Devi",
    "Arun Prakash",
]


def make_id(prefix: str, value: str) -> str:
    safe_value = (
        value.lower()
        .strip()
        .replace(" ", "-")
        .replace("/", "-")
        .replace("\\", "-")
    )

    return f"{prefix}:{safe_value}"


def extract_weapon(evidence: str | None) -> str | None:
    if not evidence:
        return None

    prefix = "Weapon information recorded:"

    if prefix not in evidence:
        return None

    weapon = (
        evidence
        .split(prefix, 1)[1]
        .split(".", 1)[0]
        .strip()
    )

    return weapon or None


def build_network(
    db: Session,
    limit: int = 25,
) -> dict[str, Any]:
    crimes = (
        db.query(Crime)
        .order_by(Crime.id.asc())
        .limit(limit)
        .all()
    )

    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []

    seen_nodes: set[str] = set()
    offender_case_count: dict[str, int] = defaultdict(int)

    def add_node(
        node_id: str,
        label: str,
        node_type: str,
        **extra: Any,
    ) -> None:
        if node_id in seen_nodes:
            return

        seen_nodes.add(node_id)

        nodes.append(
            {
                "id": node_id,
                "label": label,
                "type": node_type,
                **extra,
            }
        )

    for index, crime in enumerate(crimes):
        fir_number = crime.fir_number or f"UNKNOWN-{crime.id}"
        fir_id = make_id("fir", fir_number)

        add_node(
            fir_id,
            fir_number,
            "fir",
            crime_type=crime.crime_type or "Unknown Crime",
            district=crime.district or "Unknown",
            status=crime.investigation_status or "Unknown",
        )

        accused_name = (
            crime.accused_name
            or SYNTHETIC_OFFENDERS[
                index % len(SYNTHETIC_OFFENDERS)
            ]
        )

        victim_name = (
            crime.victim_name
            or SYNTHETIC_VICTIMS[
                index % len(SYNTHETIC_VICTIMS)
            ]
        )

        city_name = crime.district or "Unknown"
        crime_type_name = crime.crime_type or "Unknown Crime"

        offender_id = make_id(
            "offender",
            accused_name,
        )

        victim_id = make_id(
            "victim",
            victim_name,
        )

        city_id = make_id(
            "city",
            city_name,
        )

        crime_type_id = make_id(
            "crime-type",
            crime_type_name,
        )

        offender_case_count[accused_name] += 1

        add_node(
            offender_id,
            accused_name,
            "offender",
            case_count=offender_case_count[accused_name],
        )

        add_node(
            victim_id,
            victim_name,
            "victim",
        )

        add_node(
            city_id,
            city_name,
            "city",
        )

        add_node(
            crime_type_id,
            crime_type_name,
            "crime_type",
        )

        edges.extend(
            [
                {
                    "source": offender_id,
                    "target": fir_id,
                    "relation": "named in",
                },
                {
                    "source": fir_id,
                    "target": victim_id,
                    "relation": "involves victim",
                },
                {
                    "source": fir_id,
                    "target": city_id,
                    "relation": "occurred in",
                },
                {
                    "source": fir_id,
                    "target": crime_type_id,
                    "relation": "classified as",
                },
            ]
        )

        weapon = extract_weapon(crime.evidence)

        if weapon:
            weapon_id = make_id(
                "weapon",
                weapon,
            )

            add_node(
                weapon_id,
                weapon,
                "weapon",
            )

            edges.append(
                {
                    "source": fir_id,
                    "target": weapon_id,
                    "relation": "weapon recorded",
                }
            )

    repeat_offenders = [
        {
            "name": name,
            "case_count": count,
            "risk_level": (
                "High"
                if count >= 4
                else "Medium"
                if count >= 2
                else "Low"
            ),
        }
        for name, count in sorted(
            offender_case_count.items(),
            key=lambda item: item[1],
            reverse=True,
        )
    ]

    return {
        "nodes": nodes,
        "edges": edges,
        "repeat_offenders": repeat_offenders,
        "summary": {
            "total_nodes": len(nodes),
            "total_edges": len(edges),
            "total_cases": len(crimes),
            "repeat_offenders": sum(
                1
                for offender in repeat_offenders
                if offender["case_count"] > 1
            ),
        },
    }