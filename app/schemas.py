"""
Schema Pydantic untuk validasi request dan format response JSON.
"""

from datetime import date
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


# ---------------------------------------------------------------------------
# Validasi bersama
# ---------------------------------------------------------------------------

def _validate_email(value: str) -> str:
    """Validasi email sederhana tanpa paket tambahan."""
    value = value.strip()
    if "@" not in value or value.count("@") != 1:
        raise ValueError("email harus berformat name@domain")
    local, domain = value.split("@")
    if not local or "." not in domain or domain.startswith(".") or domain.endswith("."):
        raise ValueError("email harus berformat name@domain.com")
    return value


# ---------------------------------------------------------------------------
# Trainer
# ---------------------------------------------------------------------------

class TrainerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    trainer_id: int
    full_name: str
    specialty: Optional[str] = None
    phone: Optional[str] = None
    hire_date: Optional[date] = None


# ---------------------------------------------------------------------------
# Member (CRUD)
# ---------------------------------------------------------------------------

class MemberBase(BaseModel):
    full_name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=100)
    phone: Optional[str] = Field(default=None, max_length=20)
    join_date: Optional[date] = None
    trainer_id: Optional[int] = Field(default=None, gt=0)

    @field_validator("full_name", "phone", mode="before")
    @classmethod
    def strip_text(cls, value):
        if isinstance(value, str):
            value = value.strip()
            return value if value else None
        return value

    @field_validator("email")
    @classmethod
    def check_email(cls, value: str) -> str:
        return _validate_email(value)


class MemberCreate(MemberBase):
    pass


class MemberUpdate(BaseModel):
    """Semua field opsional: hanya field yang dikirim yang akan diperbarui."""

    full_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    email: Optional[str] = Field(default=None, min_length=3, max_length=100)
    phone: Optional[str] = Field(default=None, max_length=20)
    join_date: Optional[date] = None
    trainer_id: Optional[int] = Field(default=None, gt=0)

    @field_validator("full_name", "phone", mode="before")
    @classmethod
    def strip_text(cls, value):
        if isinstance(value, str):
            value = value.strip()
            return value if value else None
        return value

    @field_validator("email")
    @classmethod
    def check_email(cls, value: str) -> str:
        return _validate_email(value)


class MemberResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    member_id: int
    full_name: str
    email: str
    phone: Optional[str] = None
    join_date: Optional[date] = None
    trainer_id: Optional[int] = None


class DeleteResponse(BaseModel):
    message: str
    member_id: int


# ---------------------------------------------------------------------------
# Membership Plan & Subscription (untuk endpoint JOIN)
# ---------------------------------------------------------------------------

class MembershipPlanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    plan_id: int
    plan_name: str
    duration_months: int
    price: float
    description: Optional[str] = None


class SubscriptionResponse(BaseModel):
    subscription_id: int
    member_id: int
    plan_id: int
    start_date: date
    end_date: date
    status: Optional[str] = None
    plan: MembershipPlanResponse


class MemberWithSubscriptionsResponse(BaseModel):
    member_id: int
    full_name: str
    email: str
    phone: Optional[str] = None
    join_date: Optional[date] = None
    trainer: Optional[TrainerResponse] = None
    subscriptions: List[SubscriptionResponse] = Field(default_factory=list)
