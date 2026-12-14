"""
Central configuration for VoltRide AI Sales Agent.
Loads secrets from environment variables (.env locally) and falls back to
Streamlit st.secrets when deployed on Streamlit Cloud.
"""

from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env file if present (local development)
load_dotenv(BASE_DIR / ".env")

DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
DOCS_DIR = BASE_DIR / "docs"
EVALS_DIR = BASE_DIR / "evals"


def get_secret(key: str, default: str = "") -> str:
    """Read a config value from os.environ first, then st.secrets if available."""
    val = os.getenv(key)
    if val is not None and val != "":
        return val

    try:
        import streamlit as st  # Local import so CLI/tests work without Streamlit runtime

        if key in st.secrets:
            return str(st.secrets[key])
    except Exception:
        pass

    return default


# Storage paths
_db_rel = get_secret("VOLTRIDE_DB_PATH", "data/voltride.db")
DB_PATH = Path(_db_rel) if Path(_db_rel).is_absolute() else BASE_DIR / _db_rel

_chroma_rel = get_secret("VOLTRIDE_CHROMA_DIR", "chroma_db")
CHROMA_DIR = Path(_chroma_rel) if Path(_chroma_rel).is_absolute() else BASE_DIR / _chroma_rel

# LLM settings
GOOGLE_API_KEY = get_secret("GOOGLE_API_KEY", "")
GROQ_API_KEY = get_secret("GROQ_API_KEY", "")
LLM_PRIMARY_MODEL = get_secret("LLM_PRIMARY_MODEL", "gemini-2.5-flash")
LLM_FALLBACK_MODEL = get_secret("LLM_FALLBACK_MODEL", "llama-3.3-70b-versatile")

# Business & compliance constants
BRAND_NAME = "VoltRide"
DISCOUNT_AUTHORITY_PERCENT = 0
CONTACT_HOURS_START = 9   # 9:00 AM
CONTACT_HOURS_END = 20    # 8:00 PM
MAX_FOLLOWUP_ATTEMPTS = 3


def is_primary_failure_simulated() -> bool:
    """Check if the Admin toggle for simulating primary LLM failure is enabled."""
    if os.getenv("SIMULATE_PRIMARY_FAILURE", "").lower() in {"1", "true", "yes"}:
        return True
    try:
        import streamlit as st

        return bool(st.session_state.get("simulate_primary_failure", False))
    except Exception:
        return False
