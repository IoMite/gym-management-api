
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.routers import members, trainers

app = FastAPI(
    title="Gym Management API",
    description="API sederhana untuk manajemen membership gym",
    version="1.0.0",
)

# Mendaftarkan router agar semua endpoint muncul di Swagger (/docs)
app.include_router(members.router)
app.include_router(trainers.router)


@app.get("/")
def home():
    return {
        "message": "Gym Management API is running",
        "status": "success"
    }


@app.get("/api/health/database")
def check_database(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))

        return {
            "message": "Database connection successful",
            "database": "gym_db",
            "status": "connected"
        }

    except Exception:
        # Tidak menampilkan detail error mentah agar kredensial/koneksi tidak bocor
        raise HTTPException(
            status_code=500,
            detail="Database connection failed"
        )
