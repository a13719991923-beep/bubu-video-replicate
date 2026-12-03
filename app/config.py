import os
from pathlib import Path

DATA_DIR = Path(os.getenv("DATA_DIR", "/data"))
UPLOAD_DIR = DATA_DIR / "uploads"
OUTPUT_DIR = DATA_DIR / "outputs"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

FAL_KEY = os.getenv("FAL_KEY", "")
FAL_ENDPOINT = os.getenv(
    "FAL_IMAGE_TO_VIDEO_ENDPOINT",
    "fal-ai/ltx-video/image-to-video"
)
PUBLIC_BASE_URL = os.getenv("PUBLIC_BASE_URL", "").rstrip("/")
