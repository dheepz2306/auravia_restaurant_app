import os
import warnings
from datetime import timedelta

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

basedir = os.path.abspath(os.path.dirname(__file__))


def _normalize_db_url(url: str) -> str:
    """Some hosts (Render, Railway, Heroku-style) inject DATABASE_URL with a
    bare 'mysql://' or legacy 'postgres://' scheme. SQLAlchemy needs an
    explicit driver, otherwise it raises ModuleNotFoundError for MySQLdb.
    This keeps the app working regardless of how the platform formats it.
    """
    if url.startswith("mysql://"):
        return url.replace("mysql://", "mysql+pymysql://", 1)
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg2://", 1)
    return url


class Config:
    """Base application configuration.

    Every value is read from an environment variable first. Local
    defaults below only kick in for convenience during local development
    (no MySQL env vars set) and are never required in production —
    set real values via your host's environment/secrets panel instead.
    """

    SECRET_KEY = os.environ.get("SECRET_KEY", "auravia-super-secret-key-change-me")

    # ---- Database -----------------------------------------------------
    DB_USER = os.environ.get("DB_USER", "root")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "password")
    DB_HOST = os.environ.get("DB_HOST", "localhost")
    DB_PORT = os.environ.get("DB_PORT", "3306")
    DB_NAME = os.environ.get("DB_NAME", "auravia_db")

    _default_uri = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    SQLALCHEMY_DATABASE_URI = _normalize_db_url(os.environ.get("DATABASE_URL", _default_uri))
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,   # avoids "MySQL server has gone away" on idle connections
        "pool_recycle": 280,     # recycle before typical cloud DB idle-timeout (5 min)
    }

    # ---- Session / Auth -------------------------------------------------
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    UPLOAD_FOLDER = os.path.join(basedir, "static", "images", "uploads")
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5MB uploads

    # ---- Cookie hardening (enable SESSION_COOKIE_SECURE=true on Render/HTTPS) --
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "false").lower() == "true"
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    # Restaurant business info (used across templates)
    RESTAURANT_NAME = "AURAVIA"
    RESTAURANT_TAGLINE = "Premium Multi Cuisine Restaurant"
    RESTAURANT_PHONE = "+91 98765 43210"
    RESTAURANT_EMAIL = "reservations@auravia.com"
    RESTAURANT_ADDRESS = "12, Grand Avenue, Anna Nagar, Madurai, Tamil Nadu"


if os.environ.get("SECRET_KEY") is None and os.environ.get("RENDER"):
    warnings.warn(
        "SECRET_KEY is not set — using the insecure default. "
        "Set a real SECRET_KEY in your Render environment variables."
    )

