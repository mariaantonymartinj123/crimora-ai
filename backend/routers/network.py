from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.services.network_service import build_network


router = APIRouter(
    prefix="/api/network",
    tags=["Criminal Network"],
)


@router.get("/")
def get_network(
    limit: int = Query(
        default=25,
        ge=5,
        le=100,
    ),
    db: Session = Depends(get_db),
):
    return build_network(
        db=db,
        limit=limit,
    )