"""
Router Trainers: GET semua trainers dan GET trainer berdasarkan trainer_id.
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Trainer
from app.schemas import TrainerResponse

router = APIRouter(prefix="/api/trainers", tags=["Trainers"])


@router.get("", response_model=List[TrainerResponse], summary="Get semua trainers")
def get_all_trainers(db: Session = Depends(get_db)):
    stmt = select(Trainer).order_by(Trainer.trainer_id)
    return db.execute(stmt).scalars().all()


@router.get(
    "/{trainer_id}",
    response_model=TrainerResponse,
    summary="Get trainer berdasarkan trainer_id",
)
def get_trainer(trainer_id: int, db: Session = Depends(get_db)):
    trainer = db.get(Trainer, trainer_id)
    if trainer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Trainer dengan trainer_id {trainer_id} tidak ditemukan",
        )
    return trainer
