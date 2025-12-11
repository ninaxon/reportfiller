"""
Configuration module for Telegram Case Submission Bot.
All configuration is loaded from environment variables for security and flexibility.
"""
import os
import json
from typing import List, Optional
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration loaded from environment variables."""

    # Telegram Configuration
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    TELEGRAM_ADMIN_IDS: List[int] = []

    # Google Sheets Configuration
    GOOGLE_SHEETS_SPREADSHEET_ID: str = os.getenv("GOOGLE_SHEETS_SPREADSHEET_ID", "")
    GOOGLE_SERVICE_ACCOUNT_JSON: str = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON", "")
    GOOGLE_SERVICE_ACCOUNT_FILE: str = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "")

    # Timezone Configuration
    LOCAL_TIMEZONE: str = os.getenv("LOCAL_TIMEZONE", "America/Chicago")

    # Sheet Names (matching your existing spreadsheet)
    SHEET_NAME_ACCESSORIAL = "ACCESSORIAL"
    SHEET_NAME_REJECTION = "REJECTION"
    SHEET_NAME_NOT_OUR_TRAILER = "NOT OUR TRAILERS"
    SHEET_NAME_DUPLICATES = "duplicates"

    # Batch Processing Limits
    MAX_CASES_PER_MESSAGE: int = int(os.getenv("MAX_CASES_PER_MESSAGE", "200"))

    # Health Check Server
    HEALTH_CHECK_ENABLED: bool = os.getenv("HEALTH_CHECK_ENABLED", "true").lower() == "true"
    HEALTH_CHECK_PORT: int = int(os.getenv("HEALTH_CHECK_PORT", "8080"))

    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    @classmethod
    def validate(cls) -> List[str]:
        """Validate that all required configuration is present."""
        errors = []

        if not cls.TELEGRAM_BOT_TOKEN:
            errors.append("TELEGRAM_BOT_TOKEN environment variable is required")

        if not cls.GOOGLE_SHEETS_SPREADSHEET_ID:
            errors.append("GOOGLE_SHEETS_SPREADSHEET_ID environment variable is required")

        if not cls.GOOGLE_SERVICE_ACCOUNT_JSON and not cls.GOOGLE_SERVICE_ACCOUNT_FILE:
            errors.append("Either GOOGLE_SERVICE_ACCOUNT_JSON or GOOGLE_SERVICE_ACCOUNT_FILE is required")

        # Parse admin IDs
        admin_ids_str = os.getenv("TELEGRAM_ADMIN_IDS", "")
        if admin_ids_str:
            try:
                cls.TELEGRAM_ADMIN_IDS = [int(id.strip()) for id in admin_ids_str.split(",") if id.strip()]
            except ValueError:
                errors.append("TELEGRAM_ADMIN_IDS must be comma-separated integers")

        return errors

    @classmethod
    def get_service_account_info(cls) -> dict:
        """Get service account credentials as a dictionary."""
        if cls.GOOGLE_SERVICE_ACCOUNT_JSON:
            try:
                return json.loads(cls.GOOGLE_SERVICE_ACCOUNT_JSON)
            except json.JSONDecodeError:
                raise ValueError("GOOGLE_SERVICE_ACCOUNT_JSON is not valid JSON")

        if cls.GOOGLE_SERVICE_ACCOUNT_FILE:
            if not os.path.exists(cls.GOOGLE_SERVICE_ACCOUNT_FILE):
                raise FileNotFoundError(f"Service account file not found: {cls.GOOGLE_SERVICE_ACCOUNT_FILE}")

            with open(cls.GOOGLE_SERVICE_ACCOUNT_FILE, 'r') as f:
                return json.load(f)

        raise ValueError("No service account credentials configured")

    @classmethod
    def is_admin(cls, user_id: int) -> bool:
        """Check if a user ID is in the admin list."""
        return user_id in cls.TELEGRAM_ADMIN_IDS
