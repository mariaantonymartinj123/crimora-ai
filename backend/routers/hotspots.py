from collections import Counter

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.crime import Crime


router = APIRouter(
    prefix="/api/hotspots",
    tags=["Crime Hotspots"],
)


CITY_COORDINATES = {
    "Ahmedabad": (23.0225, 72.5714),
    "Bengaluru": (12.9716, 77.5946),
    "Bangalore": (12.9716, 77.5946),
    "Bhopal": (23.2599, 77.4126),
    "Chennai": (13.0827, 80.2707),
    "Delhi": (28.6139, 77.2090),
    "Hyderabad": (17.3850, 78.4867),
    "Indore": (22.7196, 75.8577),
    "Jaipur": (26.9124, 75.7873),
    "Kanpur": (26.4499, 80.3319),
    "Kochi": (9.9312, 76.2673),
    "Kolkata": (22.5726, 88.3639),
    "Lucknow": (26.8467, 80.9462),
    "Ludhiana": (30.9010, 75.8573),
    "Mumbai": (19.0760, 72.8777),
    "Nagpur": (21.1458, 79.0882),
    "Patna": (25.5941, 85.1376),
    "Pune": (18.5204, 73.8567),
    "Surat": (21.1702, 72.8311),
}


def get_risk_level(count: int, maximum_count: int) -> str:
    if maximum_count <= 0:
        return "Low"

    ratio = count / maximum_count

    if ratio >= 0.67:
        return "High"

    if ratio >= 0.34:
        return "Medium"

    return "Low"


@router.get("/")
def get_hotspots(db: Session = Depends(get_db)):
    district_rows = (
        db.query(Crime.district)
        .filter(Crime.district.isnot(None))
        .all()
    )

    district_counts = Counter(
        row[0].strip()
        for row in district_rows
        if row[0] and row[0].strip()
    )

    maximum_count = max(
        district_counts.values(),
        default=0,
    )

    hotspots = []

    for city, count in district_counts.most_common():
        coordinates = CITY_COORDINATES.get(city)

        if coordinates is None:
            continue

        latitude, longitude = coordinates

        hotspots.append(
            {
                "city": city,
                "latitude": latitude,
                "longitude": longitude,
                "crime_count": count,
                "risk_level": get_risk_level(
                    count=count,
                    maximum_count=maximum_count,
                ),
            }
        )

    return {
        "total_hotspots": len(hotspots),
        "hotspots": hotspots,
    }