"""Configuration: everything secret or machine-specific comes from the
environment (or a local .env file), never from source code."""
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def load_dotenv(path: Path | None = None) -> None:
    """Minimal .env loader: KEY=VALUE lines, '#' comments allowed.
    Real environment variables always win over the file."""
    path = path or PROJECT_ROOT / ".env"
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip())


class Config:
    def __init__(self) -> None:
        load_dotenv()
        self.mail_provider = os.environ.get("MAIL_PROVIDER", "mock")
        self.azure_client_id = os.environ.get("AZURE_CLIENT_ID", "")
        self.llm_provider = os.environ.get("LLM_PROVIDER", "mock")
        self.llm_model = os.environ.get("LLM_MODEL", "claude-opus-5")

    def require_client_id(self) -> str:
        if not self.azure_client_id or self.azure_client_id.startswith("0000"):
            raise SystemExit(
                "AZURE_CLIENT_ID is not set. Copy .env.example to .env and "
                "paste the Application (client) ID of your app registration."
            )
        return self.azure_client_id
