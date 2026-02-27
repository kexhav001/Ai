import os
from flask import Flask
from dotenv import load_dotenv


def load_config(app: Flask) -> None:
  base_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
  env_path = os.path.join(base_dir, ".env")
  if os.path.exists(env_path):
    load_dotenv(env_path)

  app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev_secret")
  app.config["DATABASE_URL"] = os.environ.get(
    "DATABASE_URL", "sqlite:///./app.db"
  )
  app.config["FRONTEND_ORIGIN"] = os.environ.get(
    "FRONTEND_ORIGIN", "http://localhost:5173"
  )
  app.config["GEMINI_API_KEY"] = os.environ.get("GEMINI_API_KEY", "")
  app.config["GEMINI_MODEL"] = os.environ.get(
    "GEMINI_MODEL", "gemini-3.0-flash"
  )

