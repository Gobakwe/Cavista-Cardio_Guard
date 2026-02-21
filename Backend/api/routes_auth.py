# backend/api/routes_auth.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.db import get_db
from database.crud import get_user
from auth.hash import verify_password
from auth.jwt_handler import create_access_token

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login")
def login(username: str, password: str, db: Session = Depends(get_db)):

    user = get_user(db, username)

    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token(
        data={
            "sub": user.username,
            "role": user.role,
            "patient_id": user.patient_id
        }
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user.role,
        "patient_id": user.patient_id
    }