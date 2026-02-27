from __future__ import annotations

from datetime import datetime
from sqlalchemy import (
  Column,
  Integer,
  String,
  DateTime,
  Text,
  ForeignKey,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from .db import Base


class User(Base):
  __tablename__ = "users"

  id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
  email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
  username: Mapped[str] = mapped_column(String(100), nullable=False)
  password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
  created_at: Mapped[datetime] = mapped_column(
    DateTime, default=datetime.utcnow
  )

  conversations: Mapped[list["Conversation"]] = relationship(
    "Conversation", back_populates="user", cascade="all, delete-orphan"
  )


class Conversation(Base):
  __tablename__ = "conversations"

  id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
  user_id: Mapped[int] = mapped_column(
    Integer, ForeignKey("users.id"), nullable=False, index=True
  )
  title: Mapped[str] = mapped_column(String(255), nullable=True)
  created_at: Mapped[datetime] = mapped_column(
    DateTime, default=datetime.utcnow
  )
  updated_at: Mapped[datetime] = mapped_column(
    DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
  )

  user: Mapped["User"] = relationship("User", back_populates="conversations")
  messages: Mapped[list["Message"]] = relationship(
    "Message",
    back_populates="conversation",
    cascade="all, delete-orphan",
    order_by="Message.created_at",
  )


class Message(Base):
  __tablename__ = "messages"

  id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
  conversation_id: Mapped[int] = mapped_column(
    Integer, ForeignKey("conversations.id"), nullable=False, index=True
  )
  sender: Mapped[str] = mapped_column(String(20), nullable=False)
  content: Mapped[str] = mapped_column(Text, nullable=False)
  created_at: Mapped[datetime] = mapped_column(
    DateTime, default=datetime.utcnow
  )

  conversation: Mapped["Conversation"] = relationship(
    "Conversation", back_populates="messages"
  )

