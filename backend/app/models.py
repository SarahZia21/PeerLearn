from datetime import datetime
from sqlalchemy import ForeignKey as FK, CheckConstraint as Check, DateTime, String, Index, text, Table, Column
from sqlalchemy.orm import Mapped, mapped_column as col, relationship
from .core import Base

tutor_subjects = Table("tutor_subjects", Base.metadata,
    Column("tutor_id", FK("tutor_profiles.id", ondelete="CASCADE"), primary_key=True),
    Column("subject_id", FK("subjects.id", ondelete="RESTRICT"), primary_key=True))

class User(Base):
    __tablename__ = "users"
    __table_args__ = (Check("role in ('student','tutor','admin')"),)
    id: Mapped[int] = col(primary_key=True)
    name: Mapped[str]
    email: Mapped[str] = col(unique=True, index=True)
    password_hash: Mapped[str]
    role: Mapped[str]
    active: Mapped[bool] = col(default=True)

class Tutor(Base):
    __tablename__ = "tutor_profiles"
    id: Mapped[int] = col(primary_key=True)
    user_id: Mapped[int] = col(FK("users.id", ondelete="CASCADE"), unique=True)
    bio: Mapped[str] = col(default="")
    semester: Mapped[int] = col(default=1)
    approved: Mapped[bool] = col(default=False)
    rating: Mapped[float] = col(default=0)
    user: Mapped[User] = relationship()
    subjects: Mapped[list["Subject"]] = relationship(secondary=tutor_subjects)

class Subject(Base):
    __tablename__ = "subjects"
    id: Mapped[int] = col(primary_key=True)
    code: Mapped[str] = col(String(20), unique=True, index=True)
    name: Mapped[str]

class Slot(Base):
    __tablename__ = "availability_slots"
    __table_args__ = (Check("end_time > start_time"),)
    id: Mapped[int] = col(primary_key=True)
    tutor_id: Mapped[int] = col(FK("tutor_profiles.id", ondelete="CASCADE"), index=True)
    start_time: Mapped[datetime] = col(DateTime(timezone=True))
    end_time: Mapped[datetime] = col(DateTime(timezone=True))
    deleted: Mapped[bool] = col(default=False, server_default=text("false"))

class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = (Check("status in ('pending','confirmed','completed','cancelled')"),
        Index("uq_active_slot", "slot_id", unique=True, postgresql_where=text("status <> 'cancelled'")))
    id: Mapped[int] = col(primary_key=True)
    student_id: Mapped[int] = col(FK("users.id", ondelete="RESTRICT"))
    slot_id: Mapped[int] = col(FK("availability_slots.id", ondelete="RESTRICT"))
    subject_id: Mapped[int] = col(FK("subjects.id", ondelete="RESTRICT"))
    status: Mapped[str] = col(default="pending", index=True)
    slot: Mapped[Slot] = relationship()

class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (Check("rating between 1 and 5"),)
    id: Mapped[int] = col(primary_key=True)
    booking_id: Mapped[int] = col(FK("bookings.id", ondelete="CASCADE"), unique=True)
    rating: Mapped[int]
    comment: Mapped[str] = col(default="")
