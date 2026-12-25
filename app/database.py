
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, URL
from sqlalchemy.orm import sessionmaker

# Membaca konfigurasi dari file .env
load_dotenv()

# Mengambil konfigurasi database
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME"),
)

# Membuat koneksi database
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)

# Membuat session database
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


# Dependency untuk endpoint yang membutuhkan database
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
