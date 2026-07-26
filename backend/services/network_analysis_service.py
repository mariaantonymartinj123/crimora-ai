from __future__ import annotations

from collections import defaultdict

from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models.call_detail_record import CallDetailRecord
from backend.models.cctv_record import CCTVRecord
from backend.models.financial_transaction import FinancialTransaction
from backend.models.vehicle import Vehicle
from backend.models.victim import Victim


def add_node(
    nodes: dict[str, dict],
    node_id: str,
    label: str,
    node_type: str,
    **properties,
) -> None:
    if node_id not in nodes:
        nodes[node_id] = {
            "id": node_id,
            "label": label,
            "type": node_type,
            **properties,
        }


def add_edge(
    edges: list[dict],
    source: str,
    target: str,
    relationship: str,
    **properties,
) -> None:
    edges.append(
        {
            "source": source,
            "target": target,
            "relationship": relationship,
            **properties,
        }
    )


def build_fir_network(
    db: Session,
    fir_number: str,
) -> dict:
    normalized_fir = fir_number.strip().lower()
    display_fir = fir_number.strip().upper()

    nodes: dict[str, dict] = {}
    edges: list[dict] = []

    fir_node_id = f"fir:{display_fir}"

    add_node(
        nodes=nodes,
        node_id=fir_node_id,
        label=display_fir,
        node_type="fir",
    )

    victims = (
        db.query(Victim)
        .filter(
            func.lower(Victim.fir_number)
            == normalized_fir
        )
        .all()
    )

    for victim in victims:
        victim_node_id = (
            f"victim:{victim.victim_id}"
        )

        label = (
            "Protected Victim"
            if victim.identity_protected
            else victim.victim_name
        )

        add_node(
            nodes=nodes,
            node_id=victim_node_id,
            label=label,
            node_type="victim",
            victim_id=victim.victim_id,
            age=victim.age,
            gender=victim.gender,
            vulnerability_type=(
                victim.vulnerability_type
            ),
            identity_protected=(
                victim.identity_protected
            ),
        )

        add_edge(
            edges=edges,
            source=victim_node_id,
            target=fir_node_id,
            relationship="victim_of",
        )

    vehicles = (
        db.query(Vehicle)
        .filter(
            func.lower(Vehicle.fir_number)
            == normalized_fir
        )
        .all()
    )

    for vehicle in vehicles:
        vehicle_node_id = (
            f"vehicle:{vehicle.vehicle_id}"
        )

        owner_key = (
            vehicle.owner_name.lower()
            .strip()
            .replace(" ", "_")
        )

        owner_node_id = f"person:{owner_key}"

        add_node(
            nodes=nodes,
            node_id=vehicle_node_id,
            label=vehicle.registration_number,
            node_type="vehicle",
            vehicle_id=vehicle.vehicle_id,
            manufacturer=vehicle.manufacturer,
            model=vehicle.model,
            color=vehicle.color,
            status=vehicle.vehicle_status,
        )

        add_node(
            nodes=nodes,
            node_id=owner_node_id,
            label=vehicle.owner_name,
            node_type="person",
            role="vehicle_owner",
        )

        add_edge(
            edges=edges,
            source=vehicle_node_id,
            target=fir_node_id,
            relationship="linked_to_fir",
            involvement_type=(
                vehicle.involvement_type
            ),
        )

        add_edge(
            edges=edges,
            source=owner_node_id,
            target=vehicle_node_id,
            relationship="owns",
        )

    cctv_records = (
        db.query(CCTVRecord)
        .filter(
            func.lower(CCTVRecord.fir_number)
            == normalized_fir
        )
        .all()
    )

    for record in cctv_records:
        cctv_node_id = (
            f"cctv:{record.cctv_id}"
        )

        add_node(
            nodes=nodes,
            node_id=cctv_node_id,
            label=record.cctv_id,
            node_type="cctv",
            detection_type=record.detection_type,
            camera_location=record.camera_location,
            confidence_score=record.confidence_score,
            evidence_status=record.evidence_status,
            footage_path=record.footage_path,
            snapshot_path=record.snapshot_path,
        )

        add_edge(
            edges=edges,
            source=cctv_node_id,
            target=fir_node_id,
            relationship="evidence_for",
        )

    transactions = (
        db.query(FinancialTransaction)
        .filter(
            func.lower(
                FinancialTransaction.fir_number
            )
            == normalized_fir
        )
        .all()
    )

    for transaction in transactions:
        transaction_node_id = (
            f"transaction:"
            f"{transaction.transaction_id}"
        )

        sender_node_id = (
            f"account:{transaction.sender_account}"
        )

        receiver_node_id = (
            f"account:{transaction.receiver_account}"
        )

        add_node(
            nodes=nodes,
            node_id=transaction_node_id,
            label=transaction.transaction_id,
            node_type="transaction",
            amount=transaction.amount,
            transaction_type=(
                transaction.transaction_type
            ),
            risk_level=transaction.risk_level,
            is_suspicious=transaction.is_suspicious,
        )

        add_node(
            nodes=nodes,
            node_id=sender_node_id,
            label=transaction.sender_name,
            node_type="bank_account",
            account_number=(
                transaction.sender_account
            ),
            bank=transaction.sender_bank,
            upi_id=transaction.sender_upi_id,
        )

        add_node(
            nodes=nodes,
            node_id=receiver_node_id,
            label=transaction.receiver_name,
            node_type="bank_account",
            account_number=(
                transaction.receiver_account
            ),
            bank=transaction.receiver_bank,
            upi_id=transaction.receiver_upi_id,
        )

        add_edge(
            edges=edges,
            source=sender_node_id,
            target=transaction_node_id,
            relationship="sent",
        )

        add_edge(
            edges=edges,
            source=transaction_node_id,
            target=receiver_node_id,
            relationship="received_by",
        )

        add_edge(
            edges=edges,
            source=transaction_node_id,
            target=fir_node_id,
            relationship="linked_to_fir",
        )

    calls = (
        db.query(CallDetailRecord)
        .filter(
            func.lower(
                CallDetailRecord.fir_number
            )
            == normalized_fir
        )
        .all()
    )

    phone_call_counts: dict[
        tuple[str, str],
        int,
    ] = defaultdict(int)

    phone_duration_totals: dict[
        tuple[str, str],
        int,
    ] = defaultdict(int)

    for call in calls:
        caller_node_id = (
            f"phone:{call.caller_number}"
        )

        receiver_node_id = (
            f"phone:{call.receiver_number}"
        )

        add_node(
            nodes=nodes,
            node_id=caller_node_id,
            label=call.caller_name,
            node_type="phone",
            phone_number=call.caller_number,
            imei_number=call.imei_number,
            network_provider=call.network_provider,
        )

        add_node(
            nodes=nodes,
            node_id=receiver_node_id,
            label=call.receiver_name,
            node_type="phone",
            phone_number=call.receiver_number,
        )

        pair = (
            caller_node_id,
            receiver_node_id,
        )

        phone_call_counts[pair] += 1
        phone_duration_totals[pair] += (
            call.duration_seconds
        )

        add_edge(
            edges=edges,
            source=caller_node_id,
            target=fir_node_id,
            relationship="linked_to_fir",
        )

        add_edge(
            edges=edges,
            source=receiver_node_id,
            target=fir_node_id,
            relationship="linked_to_fir",
        )

    for pair, count in phone_call_counts.items():
        source, target = pair

        add_edge(
            edges=edges,
            source=source,
            target=target,
            relationship="called",
            call_count=count,
            total_duration_seconds=(
                phone_duration_totals[pair]
            ),
        )

    node_type_counts: dict[str, int] = (
        defaultdict(int)
    )

    for node in nodes.values():
        node_type_counts[
            node["type"]
        ] += 1

    suspicious_transactions = sum(
        1
        for transaction in transactions
        if transaction.is_suspicious
    )

    suspicious_calls = sum(
        1
        for call in calls
        if call.is_suspicious
    )

    return {
        "fir_number": display_fir,
        "summary": {
            "total_nodes": len(nodes),
            "total_edges": len(edges),
            "node_types": dict(
                node_type_counts
            ),
            "suspicious_transactions": (
                suspicious_transactions
            ),
            "suspicious_calls": (
                suspicious_calls
            ),
        },
        "nodes": list(nodes.values()),
        "edges": edges,
    }