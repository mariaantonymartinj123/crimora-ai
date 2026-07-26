from __future__ import annotations

from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models.vehicle import Vehicle


def get_vehicle_by_id(
    db: Session,
    vehicle_id: str,
) -> Vehicle | None:
    return (
        db.query(Vehicle)
        .filter(
            func.lower(Vehicle.vehicle_id)
            == vehicle_id.strip().lower()
        )
        .first()
    )


def get_vehicle_by_registration(
    db: Session,
    registration_number: str,
) -> Vehicle | None:
    normalized = (
        registration_number
        .replace(" ", "")
        .replace("-", "")
        .strip()
        .lower()
    )

    return (
        db.query(Vehicle)
        .filter(
            func.lower(
                func.replace(
                    func.replace(
                        Vehicle.registration_number,
                        " ",
                        "",
                    ),
                    "-",
                    "",
                )
            )
            == normalized
        )
        .first()
    )


def get_vehicles_by_fir(
    db: Session,
    fir_number: str,
    limit: int = 100,
) -> list[Vehicle]:
    return (
        db.query(Vehicle)
        .filter(
            func.lower(Vehicle.fir_number)
            == fir_number.strip().lower()
        )
        .order_by(Vehicle.vehicle_id.asc())
        .limit(limit)
        .all()
    )


def search_vehicles(
    db: Session,
    query: str | None = None,
    district: str | None = None,
    crime_type: str | None = None,
    vehicle_type: str | None = None,
    manufacturer: str | None = None,
    color: str | None = None,
    owner_name: str | None = None,
    involvement_type: str | None = None,
    vehicle_status: str | None = None,
    insurance_valid: bool | None = None,
    gps_available: bool | None = None,
    minimum_year: int | None = None,
    maximum_year: int | None = None,
    limit: int = 50,
) -> tuple[int, list[Vehicle]]:
    vehicle_query = db.query(Vehicle)

    if query:
        pattern = f"%{query.strip().lower()}%"

        vehicle_query = vehicle_query.filter(
            func.lower(
                Vehicle.registration_number
            ).like(pattern)
            | func.lower(
                Vehicle.vehicle_id
            ).like(pattern)
            | func.lower(
                Vehicle.fir_number
            ).like(pattern)
            | func.lower(
                Vehicle.owner_name
            ).like(pattern)
        )

    if district:
        vehicle_query = vehicle_query.filter(
            func.lower(Vehicle.district).like(
                f"%{district.strip().lower()}%"
            )
        )

    if crime_type:
        vehicle_query = vehicle_query.filter(
            func.lower(Vehicle.crime_type).like(
                f"%{crime_type.strip().lower()}%"
            )
        )

    if vehicle_type:
        vehicle_query = vehicle_query.filter(
            func.lower(Vehicle.vehicle_type)
            == vehicle_type.strip().lower()
        )

    if manufacturer:
        vehicle_query = vehicle_query.filter(
            func.lower(Vehicle.manufacturer).like(
                f"%{manufacturer.strip().lower()}%"
            )
        )

    if color:
        vehicle_query = vehicle_query.filter(
            func.lower(Vehicle.color)
            == color.strip().lower()
        )

    if owner_name:
        vehicle_query = vehicle_query.filter(
            func.lower(Vehicle.owner_name).like(
                f"%{owner_name.strip().lower()}%"
            )
        )

    if involvement_type:
        vehicle_query = vehicle_query.filter(
            func.lower(Vehicle.involvement_type).like(
                f"%{involvement_type.strip().lower()}%"
            )
        )

    if vehicle_status:
        vehicle_query = vehicle_query.filter(
            func.lower(Vehicle.vehicle_status)
            == vehicle_status.strip().lower()
        )

    if insurance_valid is not None:
        vehicle_query = vehicle_query.filter(
            Vehicle.insurance_valid
            == insurance_valid
        )

    if gps_available is not None:
        vehicle_query = vehicle_query.filter(
            Vehicle.gps_available
            == gps_available
        )

    if minimum_year is not None:
        vehicle_query = vehicle_query.filter(
            Vehicle.manufacturing_year
            >= minimum_year
        )

    if maximum_year is not None:
        vehicle_query = vehicle_query.filter(
            Vehicle.manufacturing_year
            <= maximum_year
        )

    total = vehicle_query.count()

    records = (
        vehicle_query
        .order_by(Vehicle.vehicle_id.asc())
        .limit(limit)
        .all()
    )

    return total, records


def get_vehicle_summary(
    db: Session,
) -> dict:
    total_vehicles = (
        db.query(func.count(Vehicle.id))
        .scalar()
        or 0
    )

    seized_vehicles = (
        db.query(func.count(Vehicle.id))
        .filter(
            func.lower(Vehicle.vehicle_status)
            == "seized"
        )
        .scalar()
        or 0
    )

    stolen_vehicles = (
        db.query(func.count(Vehicle.id))
        .filter(
            func.lower(Vehicle.vehicle_status)
            == "stolen"
        )
        .scalar()
        or 0
    )

    recovered_vehicles = (
        db.query(func.count(Vehicle.id))
        .filter(
            func.lower(Vehicle.vehicle_status)
            == "recovered"
        )
        .scalar()
        or 0
    )

    suspected_vehicles = (
        db.query(func.count(Vehicle.id))
        .filter(
            func.lower(Vehicle.vehicle_status)
            == "suspected"
        )
        .scalar()
        or 0
    )

    gps_enabled = (
        db.query(func.count(Vehicle.id))
        .filter(
            Vehicle.gps_available.is_(True)
        )
        .scalar()
        or 0
    )

    insurance_expired = (
        db.query(func.count(Vehicle.id))
        .filter(
            Vehicle.insurance_valid.is_(False)
        )
        .scalar()
        or 0
    )

    distinct_firs = (
        db.query(
            func.count(
                func.distinct(
                    Vehicle.fir_number
                )
            )
        )
        .scalar()
        or 0
    )

    return {
        "total_vehicles": total_vehicles,
        "linked_firs": distinct_firs,
        "seized_vehicles": seized_vehicles,
        "stolen_vehicles": stolen_vehicles,
        "recovered_vehicles": recovered_vehicles,
        "suspected_vehicles": suspected_vehicles,
        "gps_enabled": gps_enabled,
        "insurance_expired": insurance_expired,
    }