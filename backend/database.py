# ==============================================================================
# ASTRO HEALTH - BACKEND DATABASE MODULE
# SQLAlchemy Database Engine & Session Configuration
# Supports SQLite (default, zero setup) and PostgreSQL / MySQL via DATABASE_URL
# ==============================================================================

import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Default to local SQLite database in the backend directory
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./astro_health.db")

# SQLite requires connect_args check_same_thread=False
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    """FastAPI dependency for yielding database sessions."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
