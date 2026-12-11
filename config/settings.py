
from pathlib import Path
import os
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env")

APP_TITLE = "DroneWatch | AI Security Analyst"

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite:///{ROOT_DIR / 'dronewatch.db'}"
)

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b")

FRAME_INTERVAL_SECONDS = max(
    1, int(os.getenv("FRAME_INTERVAL_SECONDS", "2"))
)

MAX_FRAME_WIDTH = max(
    640, int(os.getenv("MAX_FRAME_WIDTH", "1280"))
)

FRAME_DIR = ROOT_DIR / "data" / "processed_frames"
UPLOAD_DIR = ROOT_DIR / "data" / "uploads"

FRAME_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


SECURITY_CONFIG = {
    "restricted_zones": [
        "restricted_backyard",
        "server_room",
        "perimeter",
    ],

    "authorized_zones": [
        "driveway",
        "main_gate",
        "front_yard",
    ],

    "night_start_hour": 22,
    "night_end_hour": 6,
    "loitering_seconds": 120,

    "zone_names": [
        "main_gate",
        "driveway",
        "front_yard",
        "restricted_backyard",
        "perimeter",
        "unknown",
    ],

    # Normalized polygon coordinates: (x, y), range 0 to 1.
    # Replace these example polygons with actual property boundaries.
    "zones": {
        "main_gate": [
            (0.35, 0.65),
            (0.65, 0.65),
            (0.65, 0.95),
            (0.35, 0.95),
        ],

        "restricted_backyard": [
            (0.70, 0.20),
            (0.95, 0.20),
            (0.95, 0.60),
            (0.70, 0.60),
        ],
    },
}
