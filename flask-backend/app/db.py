from __future__ import annotations

import os
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase


class Base(DeclarativeBase):
  pass


engine = None
SessionLocal: sessionmaker | None = None


def init_db() -> None:
  global engine, SessionLocal
  database_url = os.environ.get("DATABASE_URL", "sqlite:///./app.db")
  engine = create_engine(database_url, echo=False)
  SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_session() -> Generator:
  if SessionLocal is None:
    raise RuntimeError("Database not initialized")
  db = SessionLocal()
  try:
    yield db
  finally:
    db.close()

