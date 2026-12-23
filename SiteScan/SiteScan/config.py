"""Configuration settings for the SiteScan Flask application."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

class Config:
    SECRET_KEY = os.environ.get("SITESCAN_SECRET_KEY", "sitescan-dev-secret-change-in-production")

    # Directories
    UPLOAD_FOLDER = str(BASE_DIR / "uploads")
    SAMPLE_IMAGES_FOLDER = str(BASE_DIR / "static" / "images")
    MODELS_FOLDER = str(BASE_DIR / "models")
    DATABASE_DIR = str(BASE_DIR / "database")
    DATABASE_PATH = os.environ.get(
        "SITESCAN_DB_PATH",
        str(BASE_DIR / "database" / "sitescan.db"),
    )

    # Optional trained model weights path (set via env var or place file in models/)
    # Supported extensions: .h5 / .keras (TensorFlow), .pt / .pth (PyTorch), .onnx (ONNX)
    MODEL_WEIGHTS_PATH = os.environ.get("SITESCAN_MODEL_PATH", "")

    # Upload security settings
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024  # 8 MB max file size
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
    ALLOWED_IMAGE_FORMATS = {"PNG", "JPEG", "WEBP"}
    MAX_IMAGE_DIMENSION = 4096  # pixels, guards against decompression bombs

    # Damage & priority constants
    DAMAGE_CATEGORIES = [
        "No Visible Damage",
        "Moderate Visible Damage",
        "Severe Visible Damage",
    ]
    DISASTER_TYPES = [
        "Earthquake",
        "Flood",
        "Cyclone",
        "Landslide",
        "Structural Fire",
        "Other",
    ]
    PRIORITY_ORDER = {"High": 1, "Medium": 2, "Low": 3}

    # Fictional demo center (used for map visualization only)
    DEFAULT_MAP_CENTER = [13.0604, 80.2496]  # Fictional coastal metro demo area
    DEFAULT_MAP_ZOOM = 13
