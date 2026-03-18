"""Configuration settings for the bypass detection system."""

import os
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = DATA_DIR / "models"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)

# Database
DATABASE_URL = f"sqlite+aiosqlite:///{DATA_DIR}/bypass_detection.db"

# Sensor configuration
NUM_SENSORS = 10
SENSOR_LOCATIONS = [
    "Station-A1", "Station-A2", "Station-B1", "Station-B2",
    "Station-C1", "Station-C2", "Station-D1", "Station-D2",
    "Station-E1", "Station-E2"
]

# Simulation settings
SIMULATION_INTERVAL = 1.0  # seconds between sensor readings
BYPASS_PROBABILITY = 0.05  # 5% chance of bypass in simulation
PRODUCTION_START_HOUR = 6  # 6 AM
PRODUCTION_END_HOUR = 22   # 10 PM

# FHE settings
FHE_POLY_MODULUS_DEGREE = 8192  # Security parameter for TenSEAL
FHE_COEFF_MOD_BIT_SIZES = [60, 40, 40, 60]  # Coefficient modulus chain
FHE_SCALE = 2**40  # Precision for CKKS scheme

# ML model settings
DETECTION_THRESHOLD = 0.7  # Confidence threshold for bypass detection
ANOMALY_CONTAMINATION = 0.1  # Expected proportion of outliers in training
MODEL_PATH = MODELS_DIR / "bypass_detector.pkl"
SCALER_PATH = MODELS_DIR / "feature_scaler.pkl"

# Alert settings
ALERT_CRITICAL_THRESHOLD = 0.85
ALERT_WARNING_THRESHOLD = 0.7
MAX_RECENT_ALERTS = 50

# API settings
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173"
]
