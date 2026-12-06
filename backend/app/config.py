"""Application settings, loaded from environment variables and the .env file.

Owner: Mariam Tarek (integration).

Usage anywhere in the backend:

    from app.config import get_settings
    settings = get_settings()
    settings.secret_key_bytes   # bytes, e.g. for HMAC-signed tokens

Values are read in this order (first wins):
1. Real environment variables (e.g. set by the demo machine)
2. The .env file at the repository root (copy .env.example -> .env)
3. The defaults below

Never commit .env: it holds real secrets. It is listed in .gitignore.
"""

import secrets
import warnings
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/app/config.py -> parents[2] is the repository root, where .env lives.
# An absolute path means it works no matter which folder you start the server from.
REPO_ROOT = Path(__file__).resolve().parents[2]

PLACEHOLDER_SECRETS = {"", "change-me", "changeme", "secret"}
MIN_SECRET_KEY_LENGTH = 32


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=REPO_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",          # unknown variables in .env are ignored, not errors
    )

    # --- General ---
    app_name: str = "Secure Communication Suite"
    app_env: Literal["development", "test", "production"] = "development"

    # --- Secrets ---
    # Server key for HMAC-signed login tokens (contract section 6).
    # Generate one with:  python -c "import secrets; print(secrets.token_hex(32))"
    secret_key: str = Field(default="", repr=False)  # repr=False: never shown when printing settings

    # --- Authentication ---
    access_token_expire_minutes: int = Field(default=60, gt=0)

    # --- Message security ---
    replay_window_seconds: int = Field(default=300, gt=0)  # ReplayGuard window (contract 4.4)

    # --- Database ---
    database_url: str = f"sqlite:///{(REPO_ROOT / 'backend' / 'scs.db').as_posix()}"

    # --- HTTPS (contract section 9: served over HTTPS only) ---
    ssl_certfile: Path = REPO_ROOT / "certs" / "cert.pem"
    ssl_keyfile: Path = REPO_ROOT / "certs" / "key.pem"
    host: str = "127.0.0.1"
    port: int = 8000

    # --- Frontend ---
    # Origins allowed to call the API from a browser (React dev server).
    cors_origins: list[str] = ["https://localhost:5173", "http://localhost:5173"]

    @model_validator(mode="after")
    def _check_secret_key(self) -> "Settings":
        """Refuse to run in production with a missing or weak secret key.

        In development / test, generate a random temporary key instead so the
        app still starts. Tokens then stop working after a restart, which is
        fine locally.
        """
        weak = (
            self.secret_key.strip().lower() in PLACEHOLDER_SECRETS
            or len(self.secret_key) < MIN_SECRET_KEY_LENGTH
        )
        if not weak:
            return self
        if self.app_env == "production":
            raise ValueError(
                f"SECRET_KEY must be set to a random value of at least "
                f"{MIN_SECRET_KEY_LENGTH} characters in production"
            )
        if self.app_env == "development":
            warnings.warn(
                "SECRET_KEY is missing or weak: using a random temporary key. "
                "Set SECRET_KEY in .env to keep logins valid across restarts.",
                stacklevel=2,
            )
        self.secret_key = secrets.token_hex(32)
        return self

    @property
    def secret_key_bytes(self) -> bytes:
        """The secret key as bytes, ready for hmac_sha256()."""
        return self.secret_key.encode("utf-8")

    @property
    def https_enabled(self) -> bool:
        """True if both certificate files exist."""
        return self.ssl_certfile.is_file() and self.ssl_keyfile.is_file()


@lru_cache
def get_settings() -> Settings:
    """Return the settings, loaded once and then reused (cached).

    Tests can call get_settings.cache_clear() after changing environment variables.
    """
    return Settings()
