"""
Router Members (CRUD) + endpoint Member beserta Subscription & Membership Plan.

Semua endpoint menggunakan prefix /api/members.
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Member, MembershipPlan, Subscription, Trainer
from app.schemas import (
    DeleteResponse,
    MemberCreate,
    MemberResponse,
    MemberUpdate,
    MemberWithSubscriptionsResponse,
    MembershipPlanResponse,
    SubscriptionResponse,
    TrainerResponse,
)

router = APIRouter(prefix="/api/members", tags=["Members"])


def _check_trainer(db: Session, trainer_id: int | None) -> None:
    """Pastikan trainer_id (jika diisi) benar-benar ada di tabel trainers."""
    if trainer_id is not None and db.get(Trainer, trainer_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Trainer dengan trainer_id {trainer_id} tidak ditemukan",
        )


def _get_member_or_404(db: Session, member_id: int) -> Member:
    member = db.get(Member, member_id)
    if member is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Member dengan member_id {member_id} tidak ditemukan",
        )
    return member


def _query_member_subscriptions(db: Session, member_id: int | None = None):
    """
    LEFT JOIN yang menghubungkan:
      members -> trainers
      members -> subscriptions -> membership_plans

    LEFT JOIN dipakai agar member tanpa subscription tetap tampil
    (dengan daftar subscriptions kosong).
    """
    stmt = (
        select(Member, Subscription, MembershipPlan, Trainer)
        .outerjoin(Trainer, Member.trainer_id == Trainer.trainer_id)
        .outerjoin(Subscription, Member.member_id == Subscription.member_id)
        .outerjoin(MembershipPlan, Subscription.plan_id == MembershipPlan.plan_id)
        .order_by(Member.member_id, Subscription.subscription_id)
    )
    if member_id is not None:
        stmt = stmt.where(Member.member_id == member_id)
    return db.execute(stmt).all()


def _format_joined_rows(rows) -> List[MemberWithSubscriptionsResponse]:
    """Mengelompokkan hasil JOIN menjadi satu objek per member."""
    grouped: dict[int, dict] = {}

    for member, subscription, plan, trainer in rows:
        if member.member_id not in grouped:
            grouped[member.member_id] = {
                "member_id": member.member_id,
                "full_name": member.full_name,
                "email": member.email,
                "phone": member.phone,
                "join_date": member.join_date,
                "trainer": TrainerResponse.model_validate(trainer) if trainer else None,
                "subscriptions": [],
            }

        if subscription is not None and plan is not None:
            grouped[member.member_id]["subscriptions"].append(
                SubscriptionResponse(
                    subscription_id=subscription.subscription_id,
                    member_id=subscription.member_id,
                    plan_id=subscription.plan_id,
                    start_date=subscription.start_date,
                    end_date=subscription.end_date,
                    status=subscription.status,
                    plan=MembershipPlanResponse.model_validate(plan),
                )
            )

    return [MemberWithSubscriptionsResponse.model_validate(item) for item in grouped.values()]


# ---------------------------------------------------------------------------
# C. Endpoint JOIN (didefinisikan SEBELUM /{member_id} agar tidak bentrok)
# ---------------------------------------------------------------------------

@router.get(
    "/with-subscriptions",
    response_model=List[MemberWithSubscriptionsResponse],
    summary="Get semua member beserta subscription dan membership plan",
)
def get_all_members_with_subscriptions(db: Session = Depends(get_db)):
    rows = _query_member_subscriptions(db)
    return _format_joined_rows(rows)


@router.get(
    "/{member_id}/subscriptions",
    response_model=MemberWithSubscriptionsResponse,
    summary="Get member beserta subscription berdasarkan member_id",
)
def get_member_with_subscriptions(member_id: int, db: Session = Depends(get_db)):
    _get_member_or_404(db, member_id)
    rows = _query_member_subscriptions(db, member_id)
    return _format_joined_rows(rows)[0]


# ---------------------------------------------------------------------------
# A. CRUD Members
# ---------------------------------------------------------------------------

@router.get("", response_model=List[MemberResponse], summary="Get semua members")
def get_all_members(db: Session = Depends(get_db)):
    stmt = select(Member).order_by(Member.member_id)
    return db.execute(stmt).scalars().all()


@router.get("/{member_id}", response_model=MemberResponse, summary="Get member berdasarkan member_id")
def get_member(member_id: int, db: Session = Depends(get_db)):
    return _get_member_or_404(db, member_id)


@router.post(
    "",
    response_model=MemberResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Tambahkan member baru",
)
def create_member(payload: MemberCreate, db: Session = Depends(get_db)):
    _check_trainer(db, payload.trainer_id)

    member = Member(**payload.model_dump())
    db.add(member)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Gagal menambahkan member: email sudah terdaftar atau data tidak valid",
        )
    db.refresh(member)
    return member


@router.put("/{member_id}", response_model=MemberResponse, summary="Perbarui member berdasarkan member_id")
def update_member(member_id: int, payload: MemberUpdate, db: Session = Depends(get_db)):
    member = _get_member_or_404(db, member_id)
    _check_trainer(db, payload.trainer_id)

    # Hanya field yang dikirim di request yang diperbarui
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(member, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Gagal memperbarui member: email sudah terdaftar atau data tidak valid",
        )
    db.refresh(member)
    return member


@router.delete(
    "/{member_id}",
    response_model=DeleteResponse,
    summary="Hapus member berdasarkan member_id",
)
def delete_member(member_id: int, db: Session = Depends(get_db)):
    member = _get_member_or_404(db, member_id)

    db.delete(member)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Gagal menghapus member: member masih memiliki subscription atau attendance",
        )
    return DeleteResponse(message="Member berhasil dihapus", member_id=member_id)
