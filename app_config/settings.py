import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT_DIR / ".env"

load_dotenv(ENV_FILE)

class Settings:
    def __init__(self):
        self.BREEZE_API_KEY = os.getenv("BREEZE_API_KEY", "").strip()
        self.BREEZE_SECRET_KEY = os.getenv("BREEZE_SECRET_KEY", "").strip()
        self.BREEZE_SESSION_TOKEN = os.getenv("BREEZE_SESSION_TOKEN", "").strip()
        self.NEWS_DATA_API_KEY = os.getenv("NEWS_DATA_API_KEY", "").strip()
        self.OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").strip()
        self.PORTFOLIO_TICKERS = os.getenv("PORTFOLIO_TICKERS", "").strip()
        self.ENVIRONMENT = os.getenv("ENVIRONMENT", "dev").strip()

        self.TICKERS = [
            ticker.strip()
            for ticker in self.PORTFOLIO_TICKERS.split(",")
            if ticker.strip()
        ]

        self.DATA_DIR = ROOT_DIR / "data"
        self.STATE_DB = self.DATA_DIR / "state.db"

    def validate(self):
        missing = []

        if not self.BREEZE_API_KEY:
            missing.append("BREEZE_API_KEY")
        if not self.BREEZE_SECRET_KEY:
            missing.append("BREEZE_SECRET_KEY")
        if not self.BREEZE_SESSION_TOKEN:
            missing.append("BREEZE_SESSION_TOKEN")
        if not self.NEWS_DATA_API_KEY:
            missing.append("NEWS_DATA_API_KEY")

        if missing:
            raise ValueError(f"Missing required environment variables: {missing}")

        return True

settings = Settings()
