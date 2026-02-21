# backend/database/models.py
from __future__ import annotations

from datetime import datetime, date
from enum import Enum
from typing import Optional, List

from sqlalchemy import (
    String,
    Integer,
    Float,
    DateTime,
    Date,
    ForeignKey,
    Text,
    Boolean,
    UniqueConstraint,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Enum as SAEnum

from .db import Base


# ─────────────────────────────────────────────
# Enums
# ─────────────────────────────────────────────

class UserRole(str, Enum):
    clinician = "clinician"
    patient = "patient"

class Diagnosis(str, Enum):
    CHD = "CHD"
    Stroke = "Stroke"
    Hypertension = "Hypertension"


# ─────────────────────────────────────────────
# Tables
# ─────────────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    # For demo: clinician username is "clinician"
    # Patients: username == patient_id (e.g., CVD-001)
    username: Mapped[str] = mapped_column(String(64), primary_key=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    role: Mapped[UserRole] = mapped_column(SAEnum(UserRole), nullable=False)

    # Only set for patient users; clinician can be NULL
    patient_id: Mapped[Optional[str]] = mapped_column(
        String(32), ForeignKey("patients.patient_id"), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    patient: Mapped[Optional["Patient"]] = relationship(back_populates="user", lazy="selectin")


class Patient(Base):
    __tablename__ = "patients"

    patient_id: Mapped[str] = mapped_column(String(32), primary_key=True)  # "CVD-001"
    diagnosis: Mapped[Diagnosis] = mapped_column(SAEnum(Diagnosis), nullable=False)

    discharge_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    baseline_weight_kg: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    target_fluid_liters_per_day: Mapped[float] = mapped_column(Float, default=2.0, nullable=False)

    # diagnosis-based baseline risk, editable per patient
    baseline_risk_30d: Mapped[float] = mapped_column(Float, default=18.0, nullable=False)

    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    user: Mapped[Optional["User"]] = relationship(back_populates="patient", uselist=False)

    medications: Mapped[List["Medication"]] = relationship(
        back_populates="patient",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    vitals: Mapped[List["Vitals"]] = relationship(
        back_populates="patient",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    interventions: Mapped[List["Intervention"]] = relationship(
        back_populates="patient",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class Medication(Base):
    __tablename__ = "medications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[str] = mapped_column(String(32), ForeignKey("patients.patient_id"), nullable=False)

    med_name: Mapped[str] = mapped_column(String(128), nullable=False)
    dose: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    frequency: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    timing_notes: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)

    patient: Mapped["Patient"] = relationship(back_populates="medications")


class Vitals(Base):
    __tablename__ = "vitals"
    __table_args__ = (
        Index("ix_vitals_patient_datetime", "patient_id", "datetime"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[str] = mapped_column(String(32), ForeignKey("patients.patient_id"), nullable=False)

    # Using DateTime for DB; frontend can send ISO string
    datetime: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

    heart_rate: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    sbp: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    spo2: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    temperature: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    weight_kg: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    steps: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    sleep_hours: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    med_adherence: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    patient: Mapped["Patient"] = relationship(back_populates="vitals")


class Intervention(Base):
    __tablename__ = "interventions"
    __table_args__ = (
        Index("ix_interventions_patient_time", "patient_id", "timestamp"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[str] = mapped_column(String(32), ForeignKey("patients.patient_id"), nullable=False)

    clinician_username: Mapped[str] = mapped_column(String(64), ForeignKey("users.username"), nullable=False)

    # Simple MVP choices:
    # "Tele-consult" | "Medication Adjustment" | "Clinic Visit"
    action_type: Mapped[str] = mapped_column(String(64), nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    patient: Mapped["Patient"] = relationship(back_populates="interventions")


class AuditLog(Base):
    __tablename__ = "audit_log"
    __table_args__ = (
        Index("ix_audit_username_time", "username", "timestamp"),
        Index("ix_audit_patient_time", "patient_id", "timestamp"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    username: Mapped[str] = mapped_column(String(64), nullable=False)
    action: Mapped[str] = mapped_column(String(128), nullable=False)

    patient_id: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    # Optional free-form metadata for demo debugging (keep it minimal)
    meta: Mapped[Optional[str]] = mapped_column(Text, nullable=True)