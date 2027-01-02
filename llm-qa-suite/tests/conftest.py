import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from chatbot import ChatBot  # noqa: E402


def _load_dotenv(path: Path) -> None:
    """Minimal .env loader (no extra dependency). Real environment variables win."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        value = value.strip().strip('"').strip("'")
        if value:
            os.environ.setdefault(key.strip(), value)


_load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def _live_available() -> bool:
    # Local Ollama needs no key, so allow a custom base URL as well.
    if os.getenv("LLM_BACKEND", "").lower() == "kiro-cli":
        return True
    if os.getenv("LLM_API_KEY"):
        return True
    # Local servers such as Ollama need no key.
    base = os.getenv("LLM_BASE_URL", "")
    return "localhost" in base or "127.0.0.1" in base


@pytest.fixture(scope="session")
def bot():
    if not _live_available():
        pytest.skip(
            "No LLM credentials found. Copy .env.example to .env and set LLM_API_KEY "
            "(or LLM_BACKEND=kiro-cli) to run the live tests"
        )
    return ChatBot(temperature=0.0)
