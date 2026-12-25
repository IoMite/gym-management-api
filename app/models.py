"""
Model ORM SQLAlchemy untuk tabel yang SUDAH ADA di database gym_db.

Catatan:
- File ini hanya memetakan (mapping) tabel existing.
- Tidak ada create_all(), DROP, TRUNCATE, atau perubahan skema database.
"""

from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Trainer(Base):
    __tablename__ = "trainers"

    trainer_id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(100), nullable=False)
    specialty = Column(String(100), nullable=True)
    phone = Column(String(20), nullable=True, unique=True)
    hire_date = Column(Date, nullable=True)

    members = relationship("Member", back_populates="trainer")


class Member(Base):
    __tablename__ = "members"

    member_id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False, unique=True)
    phone = Column(String(20), nullable=True)
    join_date = Column(Date, nullable=True)
    trainer_id = Column(Integer, ForeignKey("trainers.trainer_id"), nullable=True)

    trainer = relationship("Trainer", back_populates="members")
    subscriptions = relationship("Subscription", back_populates="member")
    attendances = relationship("Attendance", back_populates="member")


class MembershipPlan(Base):
    __tablename__ = "membership_plans"

    plan_id = Column(Integer, primary_key=True, index=True)
    plan_name = Column(String(50), nullable=False)
    duration_months = Column(Integer, nullable=False)
    price = Column(Numeric, nullable=False)
    description = Column(Text, nullable=True)

    subscriptions = relationship("Subscription", back_populates="plan")


class Subscription(Base):
    __tablename__ = "subscriptions"

    subscription_id = Column(Integer, primary_key=True, index=True)
    member_id = Column(Integer, ForeignKey("members.member_id"), nullable=False)
    plan_id = Column(Integer, ForeignKey("membership_plans.plan_id"), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    status = Column(String(20), nullable=True, default="Active")

    member = relationship("Member", back_populates="subscriptions")
    plan = relationship("MembershipPlan", back_populates="subscriptions")


class Attendance(Base):
    __tablename__ = "attendance"

    attendance_id = Column(Integer, primary_key=True, index=True)
    member_id = Column(Integer, ForeignKey("members.member_id"), nullable=False)
    check_in = Column(DateTime, nullable=True)
    check_out = Column(DateTime, nullable=True)

    member = relationship("Member", back_populates="attendances")
