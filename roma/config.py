
import os

from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

FAST_MODEL = os.getenv(
    "GEMINI_FAST_MODEL",
    "gemini-3.1-flash-lite"
)

ADVANCED_MODEL = os.getenv(
    "GEMINI_ADVANCED_MODEL",
    "gemini-3.6-flash"
)

MAX_REVISIONS = 1

if not GOOGLE_API_KEY:
    raise ValueError(
        "GOOGLE_API_KEY não encontrada. "
        "Configure o arquivo .env."
    )
