# database/db.py
from pathlib import Path
import sqlite3
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# ----------------------------
# Paths & Database URLs
# ----------------------------
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "recruitment.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

# ----------------------------
# SQLAlchemy Setup
# ----------------------------
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # required for SQLite + threading
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ----------------------------
# Helper for raw SQLite connection
# ----------------------------
def get_db_connection(db_path: Path = None):
    """
    Returns a raw SQLite connection to the recruitment database.
    Useful for direct SQL queries outside of ORM.
    """
    path = db_path if db_path else DB_PATH
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row  # access columns by name
    return conn
