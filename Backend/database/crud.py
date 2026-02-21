# backend/database/crud.py

from datetime import datetime, timedelta
from typing import Optional, List

from sqlalchemy.orm import Session
from sqlalchemy import select

from .models import User, Patient, Vitals, Medication, Intervention, AuditLog
from .models import Diagnosis


# ─────────────────────────────────────────────
# USER CRUD
# ─────────────────────────────────────────────

def get_user(db: Session, username: str) -> Optional[User]:
    return db.get(User, username)


def create_user(db: Session, username: str, password_hash: str, role: str, patient_id: Optional[str] = None) -> User:
    user = User(
        username=username,
        password_hash=password_hash,
        role=role,
        patient_id=patient_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


# ─────────────────────────────────────────────
# PATIENT CRUD
# ─────────────────────────────────────────────

def create_patient(
    db: Session,
    patient_id: str,
    diagnosis: Diagnosis,
    discharge_date,
    baseline_weight_kg: float,
    baseline_risk_30d: float,
    notes: Optional[str] = None,
) -> Patient:
    patient = Patient(
        patient_id=patient_id,
        diagnosis=diagnosis,
        discharge_date=discharge_date,
        baseline_weight_kg=baseline_weight_kg,
        baseline_risk_30d=baseline_risk_30d,
        notes=notes,
    )
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


def get_patient(db: Session, patient_id: str) -> Optional[Patient]:
    return db.get(Patient, patient_id)


def get_all_patients(db: Session) -> List[Patient]:
    return db.execute(select(Patient)).scalars().all()


# ─────────────────────────────────────────────
# VITALS CRUD
# ─────────────────────────────────────────────

def add_vitals(
    db: Session,
    patient_id: str,
    heart_rate: float,
    sbp: float,
    spo2: float,
    temperature: float,
    weight_kg: float,
    steps: int,
    sleep_hours: float,
    med_adherence: bool,
    dt: Optional[datetime] = None,
) -> Vitals:

    vitals = Vitals(
        patient_id=patient_id,
        datetime=dt or datetime.utcnow(),
        heart_rate=heart_rate,
        sbp=sbp,
        spo2=spo2,
        temperature=temperature,
        weight_kg=weight_kg,
        steps=steps,
        sleep_hours=sleep_hours,
        med_adherence=med_adherence,
    )

    db.add(vitals)
    db.commit()
    db.refresh(vitals)
    return vitals


def update_vitals(
    db: Session,
    vitals_id: int,
    **kwargs
) -> Optional[Vitals]:

    vitals = db.get(Vitals, vitals_id)
    if not vitals:
        return None

    for key, value in kwargs.items():
        if hasattr(vitals, key):
            setattr(vitals, key, value)

    db.commit()
    db.refresh(vitals)
    return vitals


def get_last_n_days_vitals(db: Session, patient_id: str, days: int = 7) -> List[Vitals]:
    cutoff = datetime.utcnow() - timedelta(days=days)
    return (
        db.query(Vitals)
        .filter(Vitals.patient_id == patient_id)
        .filter(Vitals.datetime >= cutoff)
        .order_by(Vitals.datetime.asc())
        .all()
    )


# ─────────────────────────────────────────────
# INTERVENTIONS CRUD
# ─────────────────────────────────────────────

def add_intervention(
    db: Session,
    patient_id: str,
    clinician_username: str,
    action_type: str,
    notes: Optional[str] = None,
) -> Intervention:

    intervention = Intervention(
        patient_id=patient_id,
        clinician_username=clinician_username,
        action_type=action_type,
        notes=notes,
    )

    db.add(intervention)
    db.commit()
    db.refresh(intervention)
    return intervention


def get_patient_interventions(db: Session, patient_id: str) -> List[Intervention]:
    return (
        db.query(Intervention)
        .filter(Intervention.patient_id == patient_id)
        .order_by(Intervention.timestamp.desc())
        .all()
    )


# ─────────────────────────────────────────────
# AUDIT LOG
# ─────────────────────────────────────────────

def log_action(
    db: Session,
    username: str,
    action: str,
    patient_id: Optional[str] = None,
    meta: Optional[str] = None,
) -> AuditLog:

    entry = AuditLog(
        username=username,
        action=action,
        patient_id=patient_id,
        meta=meta,
    )

    db.add(entry)
    db.commit()
    return entry