# backend/app.py

from fastapi import FastAPI
from database.db import engine
from database.models import Base

from api.routes_auth import router as auth_router

app = FastAPI(title="CardioGuard AI Backend")

Base.metadata.create_all(bind=engine)

app.include_router(auth_router)


@app.get("/")
def root():
    return {"message": "CardioGuard AI Backend Running"}