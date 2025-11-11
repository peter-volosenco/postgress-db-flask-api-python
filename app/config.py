import os

from dotenv import load_dotenv
load_dotenv()  # reads .env file and loads variables into os.environ

class Settings:
    # Option A: full URL (takes precedence if present)
    DATABASE_URL: str | None = os.getenv("DATABASE_URL")

    # Option B: discrete settings (used when DATABASE_URL is missing)
    DB_HOST: str = os.getenv("DB_HOST", "localhost")
    DB_PORT: int = int(os.getenv("DB_PORT", "5432"))
    DB_NAME: str = os.getenv("DB_NAME", "mydb")
    DB_USER: str = os.getenv("DB_USER", "postgres")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "postgres")
    DB_SSLMODE: str = os.getenv("DB_SSLMODE", "prefer")   # disable|allow|prefer|require|verify-ca|verify-full

    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "change-me")
    JWT_ACCESS_TOKEN_EXPIRES_MIN: int = int(os.getenv("JWT_MINUTES", "60"))

settings = Settings()
