import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    TRAVELPAYOUTS_TOKEN = os.environ.get("TRAVELPAYOUTS_TOKEN", "")

    GMAIL_ADDRESS = os.environ.get("GMAIL_ADDRESS", "")
    GMAIL_APP_PASSWORD = os.environ.get("GMAIL_APP_PASSWORD", "")

    CHECK_INTERVAL_HOURS = float(os.environ.get("CHECK_INTERVAL_HOURS", "6"))

    SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "dev")

    DATABASE_PATH = os.environ.get("DATABASE_PATH", "tickets.db")


config = Config()
