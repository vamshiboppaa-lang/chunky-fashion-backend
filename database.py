"""
Database setup for Chunky Fashion backend.
Uses SQLite (a single file, chunky_fashion.db) so it works out-of-the-box
on your laptop with zero extra setup. You can later swap the URL below
for PostgreSQL/MySQL when you deploy to the cloud.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

SQLALCHEMY_DATABASE_URL = "sqlite:///./chunky_fashion.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},  # needed only for SQLite
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency that yields a DB session and closes it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
