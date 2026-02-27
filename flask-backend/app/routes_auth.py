from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from flask import Blueprint, current_app, jsonify, request
from passlib.hash import pbkdf2_sha256
import jwt
from sqlalchemy.orm import Session

from .db import get_session
from .models import Base, User

auth_bp = Blueprint("auth", __name__)


def create_all_tables() -> None:
  # Import engine at call time so that init_db() has already run
  from .db import engine  # type: ignore

  if engine is None:
    raise RuntimeError("Engine not initialized")
  Base.metadata.create_all(bind=engine)


def _create_token(user_id: int) -> str:
  secret = current_app.config["SECRET_KEY"]
  payload = {
    "sub": str(user_id),
    "exp": datetime.now(timezone.utc) + timedelta(days=7),
  }
  return jwt.encode(payload, secret, algorithm="HS256")


@auth_bp.post("/register")
def register():
  data = request.get_json() or {}
  email = (data.get("email") or "").strip().lower()
  username = (data.get("username") or "").strip()
  password = (data.get("password") or "").strip()

  if not email or not username or not password:
    return jsonify({"error": "Missing fields"}), 400

  with next(get_session()) as db:  # type: ignore[misc]
    assert isinstance(db, Session)
    existing = db.query(User).filter_by(email=email).first()
    if existing:
      return jsonify({"error": "Email already registered"}), 409

    user = User(
      email=email,
      username=username,
      password_hash=pbkdf2_sha256.hash(password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

  token = _create_token(user.id)
  return jsonify(
    {"user": {"id": user.id, "email": user.email, "username": user.username}, "token": token}
  )


@auth_bp.post("/login")
def login():
  data = request.get_json() or {}
  email = (data.get("email") or "").strip().lower()
  password = (data.get("password") or "").strip()

  if not email or not password:
    return jsonify({"error": "Missing fields"}), 400

  with next(get_session()) as db:  # type: ignore[misc]
    assert isinstance(db, Session)
    user = db.query(User).filter_by(email=email).first()
    if not user or not pbkdf2_sha256.verify(password, user.password_hash):
      return jsonify({"error": "Invalid credentials"}), 401

  token = _create_token(user.id)
  return jsonify(
    {"user": {"id": user.id, "email": user.email, "username": user.username}, "token": token}
  )

