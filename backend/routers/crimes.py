from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.crime import Crime
from backend.models.schema import CrimeCreate, CrimeResponse, CrimeUpdate


router = APIRouter(
    prefix="/api/crimes",
    tags=["Crime Records"],
)


@router.post(
    "/",
    response_model=CrimeResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_crime(crime_data: CrimeCreate, db: Session = Depends(get_db)):
    existing_crime = (
        db.query(Crime)
        .filter(Crime.fir_number == crime_data.fir_number)
        .first()
    )

    if existing_crime:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A crime record with this FIR number already exists.",
        )

    new_crime = Crime(**crime_data.model_dump())

    db.add(new_crime)
    db.commit()
    db.refresh(new_crime)

    return new_crime


@router.get("/", response_model=List[CrimeResponse])
def get_all_crimes(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    return db.query(Crime).offset(skip).limit(limit).all()


@router.get("/{crime_id}", response_model=CrimeResponse)
def get_crime(crime_id: int, db: Session = Depends(get_db)):
    crime = db.query(Crime).filter(Crime.id == crime_id).first()

    if not crime:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Crime record not found.",
        )

    return crime


@router.put("/{crime_id}", response_model=CrimeResponse)
def update_crime(
    crime_id: int,
    crime_data: CrimeUpdate,
    db: Session = Depends(get_db),
):
    crime = db.query(Crime).filter(Crime.id == crime_id).first()

    if not crime:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Crime record not found.",
        )

    update_values = crime_data.model_dump(exclude_unset=True)

    for field, value in update_values.items():
        setattr(crime, field, value)

    db.commit()
    db.refresh(crime)

    return crime


@router.delete("/{crime_id}")
def delete_crime(crime_id: int, db: Session = Depends(get_db)):
    crime = db.query(Crime).filter(Crime.id == crime_id).first()

    if not crime:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Crime record not found.",
        )

    db.delete(crime)
    db.commit()

    return {
        "message": "Crime record deleted successfully.",
        "crime_id": crime_id,
    }