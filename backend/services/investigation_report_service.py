from __future__ import annotations

from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from sqlalchemy.orm import Session

from backend.services.investigation_service import (
    get_complete_investigation,
)
from backend.services.network_analysis_service import (
    build_fir_network,
)
from backend.services.risk_alert_service import (
    build_fir_risk_alert,
)


REPORT_DIRECTORY = Path("reports/investigations")


def safe_text(value) -> str:
    if value is None:
        return "Not available"

    return str(value)


def create_key_value_table(
    rows: list[tuple[str, object]],
) -> Table:
    table_data = [
        [
            Paragraph(
                f"<b>{safe_text(key)}</b>",
            ),
            Paragraph(
                safe_text(value),
            ),
        ]
        for key, value in rows
    ]

    table = Table(
        table_data,
        colWidths=[
            55 * mm,
            120 * mm,
        ],
        repeatRows=0,
    )

    table.setStyle(
        TableStyle(
            [
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.4,
                    colors.grey,
                ),
                (
                    "BACKGROUND",
                    (0, 0),
                    (0, -1),
                    colors.HexColor("#E8EEF7"),
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP",
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    5,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    5,
                ),
            ]
        )
    )

    return table


def add_section_title(
    story: list,
    title: str,
    style,
) -> None:
    story.append(
        Spacer(1, 8)
    )
    story.append(
        Paragraph(
            title,
            style,
        )
    )
    story.append(
        Spacer(1, 6)
    )


def generate_investigation_pdf(
    db: Session,
    fir_number: str,
) -> Path:
    investigation = get_complete_investigation(
        db=db,
        fir_number=fir_number,
    )

    if investigation["records_found"] == 0:
        raise ValueError(
            f"No linked records found for FIR {fir_number}."
        )

    risk_alert = build_fir_risk_alert(
        db=db,
        fir_number=fir_number,
    )

    network = build_fir_network(
        db=db,
        fir_number=fir_number,
    )

    REPORT_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )

    safe_fir = (
        fir_number.upper()
        .replace("/", "-")
        .replace(" ", "-")
    )

    output_path = (
        REPORT_DIRECTORY
        / f"{safe_fir}_investigation_report.pdf"
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=18,
        leading=22,
        spaceAfter=12,
    )

    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#444444"),
    )

    section_style = ParagraphStyle(
        "SectionTitle",
        parent=styles["Heading2"],
        fontSize=13,
        leading=16,
        textColor=colors.HexColor("#123B69"),
        spaceBefore=8,
        spaceAfter=5,
    )

    normal_style = ParagraphStyle(
        "ReportNormal",
        parent=styles["BodyText"],
        fontSize=9,
        leading=13,
    )

    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=16 * mm,
        leftMargin=16 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title=(
            f"Investigation Report - {fir_number}"
        ),
        author="Crimora AI",
    )

    story: list = []

    story.append(
        Paragraph(
            "CRIMORA AI",
            title_style,
        )
    )

    story.append(
        Paragraph(
            "Unified Crime Intelligence and Investigation Report",
            subtitle_style,
        )
    )

    story.append(
        Spacer(1, 10)
    )

    story.append(
        create_key_value_table(
            [
                ("FIR Number", investigation["fir_number"]),
                (
                    "Generated At",
                    datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ),
                ),
                (
                    "Total Linked Records",
                    investigation["records_found"],
                ),
                (
                    "Risk Score",
                    f"{risk_alert['risk_score']}/100",
                ),
                (
                    "Alert Level",
                    risk_alert["alert_level"],
                ),
            ]
        )
    )

    add_section_title(
        story,
        "1. Investigation Overview",
        section_style,
    )

    summary = investigation["summary"]

    story.append(
        create_key_value_table(
            [
                ("Victims", summary["victims"]),
                (
                    "Timeline Events",
                    summary["timeline_events"],
                ),
                ("Vehicles", summary["vehicles"]),
                (
                    "CCTV Records",
                    summary["cctv_records"],
                ),
                (
                    "Financial Transactions",
                    summary["transactions"],
                ),
                (
                    "Call Detail Records",
                    summary["call_records"],
                ),
                (
                    "Suspicious Transactions",
                    summary["suspicious_transactions"],
                ),
                (
                    "Suspicious Calls",
                    summary["suspicious_calls"],
                ),
                (
                    "Verified CCTV Evidence",
                    summary["verified_cctv_evidence"],
                ),
            ]
        )
    )

    add_section_title(
        story,
        "2. Risk Alerts",
        section_style,
    )

    for reason in risk_alert.get(
        "alert_reasons",
        [],
    ):
        story.append(
            Paragraph(
                f"- {safe_text(reason)}",
                normal_style,
            )
        )

    add_section_title(
        story,
        "3. Recommended Actions",
        section_style,
    )

    for action in risk_alert.get(
        "recommended_actions",
        [],
    ):
        story.append(
            Paragraph(
                f"- {safe_text(action)}",
                normal_style,
            )
        )

    add_section_title(
        story,
        "4. Victim Intelligence",
        section_style,
    )

    victims = investigation.get(
        "victims",
        [],
    )

    if not victims:
        story.append(
            Paragraph(
                "No linked victim records found.",
                normal_style,
            )
        )

    for victim in victims:
        victim_name = (
            "Protected Identity"
            if victim.get("identity_protected")
            else victim.get(
                "victim_name",
                "Unknown",
            )
        )

        story.append(
            create_key_value_table(
                [
                    (
                        "Victim ID",
                        victim.get("victim_id"),
                    ),
                    ("Name", victim_name),
                    ("Age", victim.get("age")),
                    (
                        "Gender",
                        victim.get("gender"),
                    ),
                    (
                        "Injury Level",
                        victim.get("injury_level"),
                    ),
                    (
                        "Status",
                        victim.get("victim_status"),
                    ),
                    (
                        "Vulnerability",
                        victim.get(
                            "vulnerability_type"
                        ),
                    ),
                ]
            )
        )
        story.append(
            Spacer(1, 6)
        )

    story.append(
        PageBreak()
    )

    add_section_title(
        story,
        "5. Investigation Timeline",
        section_style,
    )

    timeline_rows = [
        [
            "Date",
            "Event",
            "Status",
            "Officer",
        ]
    ]

    for event in investigation.get(
        "timeline",
        [],
    ):
        timeline_rows.append(
            [
                safe_text(
                    event.get("event_date")
                ),
                safe_text(
                    event.get("event_name")
                ),
                safe_text(
                    event.get("event_status")
                ),
                safe_text(
                    event.get("assigned_officer")
                ),
            ]
        )

    timeline_table = Table(
        timeline_rows,
        colWidths=[
            28 * mm,
            62 * mm,
            28 * mm,
            57 * mm,
        ],
        repeatRows=1,
    )

    timeline_table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#123B69"),
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white,
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.4,
                    colors.grey,
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP",
                ),
                (
                    "FONTSIZE",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
            ]
        )
    )

    story.append(
        timeline_table
    )

    add_section_title(
        story,
        "6. Vehicle Intelligence",
        section_style,
    )

    for vehicle in investigation.get(
        "vehicles",
        [],
    ):
        story.append(
            create_key_value_table(
                [
                    (
                        "Vehicle ID",
                        vehicle.get("vehicle_id"),
                    ),
                    (
                        "Registration",
                        vehicle.get(
                            "registration_number"
                        ),
                    ),
                    (
                        "Vehicle",
                        (
                            f"{safe_text(vehicle.get('manufacturer'))} "
                            f"{safe_text(vehicle.get('model'))}"
                        ),
                    ),
                    (
                        "Owner",
                        vehicle.get("owner_name"),
                    ),
                    (
                        "Status",
                        vehicle.get(
                            "vehicle_status"
                        ),
                    ),
                    (
                        "Involvement",
                        vehicle.get(
                            "involvement_type"
                        ),
                    ),
                    (
                        "Image Path",
                        vehicle.get(
                            "vehicle_image_path"
                        ),
                    ),
                ]
            )
        )
        story.append(
            Spacer(1, 6)
        )

    add_section_title(
        story,
        "7. CCTV Evidence",
        section_style,
    )

    for record in investigation.get(
        "cctv",
        [],
    ):
        story.append(
            create_key_value_table(
                [
                    (
                        "CCTV ID",
                        record.get("cctv_id"),
                    ),
                    (
                        "Location",
                        record.get(
                            "camera_location"
                        ),
                    ),
                    (
                        "Captured At",
                        record.get("captured_at"),
                    ),
                    (
                        "Detection",
                        record.get(
                            "detection_type"
                        ),
                    ),
                    (
                        "Confidence",
                        (
                            f"{safe_text(record.get('confidence_score'))}%"
                        ),
                    ),
                    (
                        "Evidence Status",
                        record.get(
                            "evidence_status"
                        ),
                    ),
                    (
                        "Footage",
                        record.get("footage_path"),
                    ),
                    (
                        "Snapshot",
                        record.get(
                            "snapshot_path"
                        ),
                    ),
                ]
            )
        )
        story.append(
            Spacer(1, 6)
        )

    story.append(
        PageBreak()
    )

    add_section_title(
        story,
        "8. Suspicious Financial Transactions",
        section_style,
    )

    suspicious_transactions = [
        transaction
        for transaction in investigation.get(
            "transactions",
            [],
        )
        if transaction.get("is_suspicious")
    ]

    if not suspicious_transactions:
        story.append(
            Paragraph(
                "No suspicious financial transactions found.",
                normal_style,
            )
        )

    for transaction in suspicious_transactions:
        story.append(
            create_key_value_table(
                [
                    (
                        "Transaction ID",
                        transaction.get(
                            "transaction_id"
                        ),
                    ),
                    (
                        "Time",
                        transaction.get(
                            "transaction_time"
                        ),
                    ),
                    (
                        "Amount",
                        (
                            f"INR "
                            f"{safe_text(transaction.get('amount'))}"
                        ),
                    ),
                    (
                        "Sender",
                        transaction.get(
                            "sender_name"
                        ),
                    ),
                    (
                        "Receiver",
                        transaction.get(
                            "receiver_name"
                        ),
                    ),
                    (
                        "Risk Level",
                        transaction.get(
                            "risk_level"
                        ),
                    ),
                    (
                        "Status",
                        transaction.get(
                            "transaction_status"
                        ),
                    ),
                ]
            )
        )
        story.append(
            Spacer(1, 6)
        )

    add_section_title(
        story,
        "9. Suspicious Call Detail Records",
        section_style,
    )

    suspicious_calls = [
        record
        for record in investigation.get(
            "call_detail_records",
            [],
        )
        if record.get("is_suspicious")
    ]

    if not suspicious_calls:
        story.append(
            Paragraph(
                "No suspicious call records found.",
                normal_style,
            )
        )

    for record in suspicious_calls:
        story.append(
            create_key_value_table(
                [
                    (
                        "Call ID",
                        record.get("call_id"),
                    ),
                    (
                        "Time",
                        record.get("call_time"),
                    ),
                    (
                        "Caller",
                        (
                            f"{safe_text(record.get('caller_name'))} "
                            f"({safe_text(record.get('caller_number'))})"
                        ),
                    ),
                    (
                        "Receiver",
                        (
                            f"{safe_text(record.get('receiver_name'))} "
                            f"({safe_text(record.get('receiver_number'))})"
                        ),
                    ),
                    (
                        "Duration",
                        (
                            f"{safe_text(record.get('duration_seconds'))} "
                            "seconds"
                        ),
                    ),
                    (
                        "Tower",
                        record.get(
                            "tower_location"
                        ),
                    ),
                    (
                        "Risk Level",
                        record.get("risk_level"),
                    ),
                ]
            )
        )
        story.append(
            Spacer(1, 6)
        )

    add_section_title(
        story,
        "10. Criminal Network Summary",
        section_style,
    )

    network_summary = network.get(
        "summary",
        {},
    )

    story.append(
        create_key_value_table(
            [
                (
                    "Total Nodes",
                    network_summary.get(
                        "total_nodes",
                        0,
                    ),
                ),
                (
                    "Total Relationships",
                    network_summary.get(
                        "total_edges",
                        0,
                    ),
                ),
                (
                    "Suspicious Transactions",
                    network_summary.get(
                        "suspicious_transactions",
                        0,
                    ),
                ),
                (
                    "Suspicious Calls",
                    network_summary.get(
                        "suspicious_calls",
                        0,
                    ),
                ),
            ]
        )
    )

    story.append(
        Spacer(1, 12)
    )

    story.append(
        Paragraph(
            (
                "<b>Important:</b> This report is an AI-assisted "
                "decision-support document generated from linked "
                "records. All findings must be verified by an "
                "authorized investigating officer."
            ),
            normal_style,
        )
    )

    document.build(
        story
    )

    return output_path