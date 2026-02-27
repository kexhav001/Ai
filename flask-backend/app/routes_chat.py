from __future__ import annotations

from typing import Generator

from flask import Blueprint, Response, current_app, jsonify, request
from google import genai
from sqlalchemy.orm import Session

from .db import get_session
from .models import Conversation, Message

chat_bp = Blueprint("chat", __name__)


def _get_client() -> genai.Client:
  api_key = current_app.config["GEMINI_API_KEY"]
  if not api_key:
    raise RuntimeError("GEMINI_API_KEY not set")
  return genai.Client(api_key=api_key)


@chat_bp.post("/send")
def send_message():
  data = request.get_json() or {}
  user_id = int(data.get("user_id") or 0)
  content = (data.get("content") or "").strip()
  conversation_id = data.get("conversation_id")

  if not user_id or not content:
    return jsonify({"error": "Missing fields"}), 400

  with next(get_session()) as db:  # type: ignore[misc]
    assert isinstance(db, Session)

    if conversation_id:
      conv = db.query(Conversation).filter_by(
        id=conversation_id, user_id=user_id
      ).first()
    else:
      conv = None

    if not conv:
      conv = Conversation(user_id=user_id, title=content[:80])
      db.add(conv)
      db.flush()
      conv_id = conv.id
    else:
      conv_id = conv.id

    user_msg = Message(conversation_id=conv_id, sender="user", content=content)
    db.add(user_msg)
    db.flush()
    message_id = user_msg.id
    db.commit()

  return jsonify({"conversation_id": conv_id, "message_id": message_id})


@chat_bp.get("/stream")
def stream() -> Response:
  conversation_id = request.args.get("conversation_id", type=int)
  user_id = request.args.get("user_id", type=int)
  if not conversation_id or not user_id:
    return jsonify({"error": "conversation_id and user_id required"}), 400

  # Prepare history and Gemini client within app context
  from sqlalchemy.orm import Session as OrmSession

  with next(get_session()) as db:  # type: ignore[misc]
    assert isinstance(db, OrmSession)
    conv = (
      db.query(Conversation)
      .filter_by(id=conversation_id, user_id=user_id)
      .first()
    )
    if not conv:
      def empty() -> Generator[bytes, None, None]:
        yield b"data: [DONE]\n\n"
      return Response(empty(), mimetype="text/event-stream")

    history = [
      {"role": m.sender, "parts": [{"text": m.content}]}
      for m in conv.messages
    ]

  client = _get_client()
  model_name = current_app.config["GEMINI_MODEL"]

  def generate() -> Generator[bytes, None, None]:
    try:
      stream = client.models.generate_content_stream(
        model=model_name,
        contents=history,
      )
      for chunk in stream:
        text = getattr(chunk, "text", "") or ""
        if text:
          yield f"data: {text}\n\n".encode("utf-8")
      yield b"data: [DONE]\n\n"
    except Exception as exc:  # noqa: BLE001
      msg = f"Error: {exc}"
      yield f"data: {msg}\n\n".encode("utf-8")
      yield b"data: [DONE]\n\n"

  return Response(generate(), mimetype="text/event-stream")

