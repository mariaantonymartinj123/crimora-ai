from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.services.cctv_service import *

router = APIRouter(
    prefix="/api/cctv",
    tags=["CCTV Intelligence"],
)


@router.get("/summary")
def summary(
    db: Session = Depends(get_db),
):
    return get_cctv_summary(db)


@router.get("/fir/{fir_number}")
def by_fir(
    fir_number: str,
    db: Session = Depends(get_db),
):
    records = get_cctv_by_fir(
        db,
        fir_number,
    )

    return {
        "total": len(records),
        "records": records,
    }


@router.get("/search/{keyword}")
def search(
    keyword: str,
    db: Session = Depends(get_db),
):
    records = search_cctv(
        db,
        keyword,
    )

    return {
        "total": len(records),
        "records": records,
    }


@router.get("/{cctv_id}")
def by_id(
    cctv_id: str,
    db: Session = Depends(get_db),
):

    record = get_cctv_by_id(
        db,
        cctv_id,
    )

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Record not found",
        )

    return record