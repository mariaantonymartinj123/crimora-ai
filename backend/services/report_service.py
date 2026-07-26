from datetime import datetime
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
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

from backend.models.crime import Crime
from backend.services.forecast_service import build_forecast_summary


REPORTS_DIRECTORY = Path("reports")
REPORTS_DIRECTORY.mkdir(parents=True, exist_ok=True)


def safe_text(value: Any) -> str:
    if value is None or value == "":
        return "Not available"

    return str(value)


def create_case_report(
    db: Session,
    crime_id: int,
) -> Path:
    crime = (
        db.query(Crime)
        .filter(Crime.id == crime_id)
        .first()
    )

    if crime is None:
        raise ValueError("Crime record not found.")

    filename = (
        f"case_report_{crime.fir_number}_"
        f"{datetime.now():%Y%m%d_%H%M%S}.pdf"
    )

    output_path = REPORTS_DIRECTORY / filename

    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )

    styles = getSampleStyleSheet()

    story = [
        Paragraph("Crimora AI — Case Intelligence Report", styles["Title"]),
        Spacer(1, 8),
        Paragraph(
            f"Generated: {datetime.now():%d %B %Y, %I:%M %p}",
            styles["Normal"],
        ),
        Spacer(1, 16),
    ]

    rows = [
        ["FIR Number", safe_text(crime.fir_number)],
        ["Crime Type", safe_text(crime.crime_type)],
        ["Incident Date", safe_text(crime.incident_date)],
        ["District", safe_text(crime.district)],
        ["Police Station", safe_text(crime.police_station)],
        ["Location", safe_text(crime.location)],
        ["Accused", safe_text(crime.accused_name)],
        ["Victim", safe_text(crime.victim_name)],
        ["Legal Sections", safe_text(crime.ipc_bns_sections)],
        ["Investigation Status", safe_text(crime.investigation_status)],
        ["Evidence", safe_text(crime.evidence)],
        ["Modus Operandi", safe_text(crime.modus_operandi)],
        ["Description", safe_text(crime.description)],
    ]

    table = Table(
        rows,
        colWidths=[48 * mm, 118 * mm],
        repeatRows=0,
    )

    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#DCEAF7")),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#111827")),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )

    story.append(table)
    story.append(Spacer(1, 18))
    story.append(
        Paragraph(
            "Disclaimer: This prototype report is generated from the "
            "records available in the Crimora AI demonstration database.",
            styles["Italic"],
        )
    )

    document.build(story)

    return output_path


def create_analytics_report(
    db: Session,
) -> Path:
    crimes = db.query(Crime).all()

    total = len(crimes)
    closed = sum(
        crime.investigation_status == "Closed"
        for crime in crimes
    )
    open_cases = total - closed

    filename = (
        f"crime_analytics_report_"
        f"{datetime.now():%Y%m%d_%H%M%S}.pdf"
    )

    output_path = REPORTS_DIRECTORY / filename

    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )

    styles = getSampleStyleSheet()

    story = [
        Paragraph("Crimora AI — Crime Analytics Report", styles["Title"]),
        Spacer(1, 12),
        Paragraph(
            f"Generated: {datetime.now():%d %B %Y, %I:%M %p}",
            styles["Normal"],
        ),
        Spacer(1, 18),
    ]

    summary_rows = [
        ["Metric", "Value"],
        ["Total crime records", f"{total:,}"],
        ["Open cases", f"{open_cases:,}"],
        ["Closed cases", f"{closed:,}"],
        [
            "Closure rate",
            f"{((closed / total) * 100 if total else 0):.2f}%",
        ],
    ]

    summary_table = Table(
        summary_rows,
        colWidths=[90 * mm, 70 * mm],
    )

    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0EA5E9")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )

    story.append(summary_table)
    story.append(PageBreak())

    recent_crimes = crimes[:30]

    case_rows = [
        [
            "FIR",
            "Crime",
            "District",
            "Date",
            "Status",
        ]
    ]

    for crime in recent_crimes:
        case_rows.append(
            [
                safe_text(crime.fir_number),
                safe_text(crime.crime_type),
                safe_text(crime.district),
                safe_text(crime.incident_date),
                safe_text(crime.investigation_status),
            ]
        )

    case_table = Table(
        case_rows,
        colWidths=[
            38 * mm,
            38 * mm,
            32 * mm,
            28 * mm,
            32 * mm,
        ],
        repeatRows=1,
    )

    case_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0EA5E9")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )

    story.append(
        Paragraph(
            "Sample Crime Records",
            styles["Heading2"],
        )
    )
    story.append(Spacer(1, 8))
    story.append(case_table)

    document.build(story)

    return output_path


def create_forecast_report() -> Path:
    data = build_forecast_summary(limit=20)

    filename = (
        f"crime_forecast_report_"
        f"{datetime.now():%Y%m%d_%H%M%S}.pdf"
    )

    output_path = REPORTS_DIRECTORY / filename

    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=14 * mm,
        leftMargin=14 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
    )

    styles = getSampleStyleSheet()
    summary = data["summary"]

    story = [
        Paragraph("Crimora AI — Crime Forecast Report", styles["Title"]),
        Spacer(1, 10),
        Paragraph(
            f"Forecast year: {safe_text(summary.get('forecast_year'))}",
            styles["Heading2"],
        ),
        Paragraph(
            f"High-risk districts: "
            f"{safe_text(summary.get('high_risk_districts'))}",
            styles["Normal"],
        ),
        Spacer(1, 16),
    ]

    rows = [
        [
            "State",
            "District",
            "Latest",
            "Predicted",
            "Growth",
            "Risk",
        ]
    ]

    for item in data["district_forecasts"]:
        rows.append(
            [
                item["state"],
                item["district"],
                str(item["latest_cases"]),
                str(item["predicted_cases"]),
                f"{item['expected_growth_percentage']}%",
                item["risk_level"],
            ]
        )

    table = Table(
        rows,
        colWidths=[
            35 * mm,
            35 * mm,
            25 * mm,
            25 * mm,
            25 * mm,
            22 * mm,
        ],
        repeatRows=1,
    )

    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0EA5E9")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )

    story.append(table)
    story.append(Spacer(1, 14))
    story.append(
        Paragraph(
            "Forecasts are prototype estimates based on historical "
            "district-level trends and should support—not replace—"
            "investigative and policy judgement.",
            styles["Italic"],
        )
    )

    document.build(story)

    return output_path