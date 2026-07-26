from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models.cctv_record import CCTVRecord


def get_cctv_summary(db: Session):

    total = db.query(CCTVRecord).count()

    verified = db.query(CCTVRecord).filter(
        func.lower(CCTVRecord.evidence_status) == "verified"
    ).count()

    faces = db.query(CCTVRecord).filter(
        CCTVRecord.face_detected == True
    ).count()

    vehicles = db.query(CCTVRecord).filter(
        CCTVRecord.vehicle_detected == True
    ).count()

    plates = db.query(CCTVRecord).filter(
        CCTVRecord.number_plate_detected == True
    ).count()

    return {
        "total_records": total,
        "verified_records": verified,
        "face_detections": faces,
        "vehicle_detections": vehicles,
        "number_plate_detections": plates,
    }


def get_cctv_by_fir(
    db: Session,
    fir_number: str,
):
    return (
        db.query(CCTVRecord)
        .filter(CCTVRecord.fir_number == fir_number)
        .all()
    )


def get_cctv_by_id(
    db: Session,
    cctv_id: str,
):
    return (
        db.query(CCTVRecord)
        .filter(CCTVRecord.cctv_id == cctv_id)
        .first()
    )


def search_cctv(
    db: Session,
    keyword: str,
):
    keyword = f"%{keyword.lower()}%"

    return (
        db.query(CCTVRecord)
        .filter(
            func.lower(
                CCTVRecord.camera_location
            ).like(keyword)
            |
            func.lower(
                CCTVRecord.detection_type
            ).like(keyword)
            |
            func.lower(
                CCTVRecord.district
            ).like(keyword)
        )
        .all()
    )