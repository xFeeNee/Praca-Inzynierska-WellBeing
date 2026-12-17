from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env file from backend directory
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(env_path)


@dataclass(frozen=True)
class Settings:
    environment: str = os.getenv("APP_ENV", "development").lower()
    requests_per_minute: int = max(1, int(os.getenv("RATE_LIMIT_PER_MINUTE", "8")))
    max_concurrent_analyses: int = max(1, int(os.getenv("MAX_CONCURRENT_ANALYSES", "2")))
    max_request_bytes: int = max(1024, int(os.getenv("MAX_REQUEST_BYTES", str(64 * 1024))))
    trusted_proxy_ips: tuple[str, ...] = tuple(
        address.strip()
        for address in os.getenv("TRUSTED_PROXY_IPS", "").split(",")
        if address.strip()
    )
    cors_origins: tuple[str, ...] = tuple(
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
        if origin.strip()
    )


settings = Settings()
