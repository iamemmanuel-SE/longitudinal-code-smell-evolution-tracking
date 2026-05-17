from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "smell_tracker.db"

SONAR_URL = os.getenv("SONAR_URL", "http://localhost:9000")
SONAR_TOKEN = os.getenv("SONAR_TOKEN", "")
SONAR_PROJECT_KEY = os.getenv("SONAR_PROJECT_KEY", "smell-tracker-project")

DEFAULT_REPO_PATH = os.getenv("REPO_PATH", "/Users/emma/Desktop/node-red-admin")
