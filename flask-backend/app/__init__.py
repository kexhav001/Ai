from flask import Flask
from flask_cors import CORS
from .config import load_config
from .db import init_db
from .routes_auth import auth_bp, create_all_tables
from .routes_chat import chat_bp


def create_app() -> Flask:
  app = Flask(__name__)
  load_config(app)

  CORS(
    app,
    origins=[app.config.get("FRONTEND_ORIGIN", "http://localhost:5173")],
    supports_credentials=True,
  )

  init_db()
  create_all_tables()

  app.register_blueprint(auth_bp, url_prefix="/api/auth")
  app.register_blueprint(chat_bp, url_prefix="/api/chat")

  @app.get("/api/health")
  def health():
    return {"status": "ok", "service": "flask-backend"}

  return app

