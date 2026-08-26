import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings:
    MONGO_URL: str = os.getenv("MONGO_URL", "mongodb://localhost:27017")
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./uploads")
    SIGNIFICANCE_THRESHOLD: float = float(os.getenv("SIGNIFICANCE_THRESHOLD", 0.25))

settings = Settings()