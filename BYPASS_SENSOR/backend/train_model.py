"""Generate training data and train the bypass detection model."""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib

from config import (
    NUM_SENSORS,
    MODEL_PATH,
    SCALER_PATH,
    ANOMALY_CONTAMINATION,
    PRODUCTION_START_HOUR,
    PRODUCTION_END_HOUR
)


def generate_normal_sensor_patterns(num_samples=1000, num_sensors=NUM_SENSORS):
    """
    Generate realistic normal operation sensor patterns for training.

    Normal patterns include:
    - All sensors active during production hours
    - Sensors off during non-production hours
    - Occasional single sensor maintenance (normal downtime)
    - High correlation between sensors (they should be active together)
    """
    print(f"[TRAINING] Generating {num_samples} normal operation samples...")

    data = []
    start_time = datetime.now() - timedelta(days=30)  # 30 days of historical data

    for i in range(num_samples):
        # Random timestamp
        timestamp = start_time + timedelta(seconds=i * 60)  # 1-minute intervals
        hour = timestamp.hour

        # Check if production hours
        in_production = PRODUCTION_START_HOUR <= hour < PRODUCTION_END_HOUR

        # Generate sensor statuses
        sensor_statuses = []

        if in_production:
            # During production: 99% of sensors active (normal operation)
            for _ in range(num_sensors):
                # 99% uptime during production
                status = 1 if random.random() < 0.99 else 0
                sensor_statuses.append(status)

            # Occasional maintenance (single sensor down, not bypass)
            if random.random() < 0.05:  # 5% chance
                # Only 1 sensor down for maintenance (normal)
                down_sensor = random.randint(0, num_sensors - 1)
                sensor_statuses[down_sensor] = 0

        else:
            # During non-production: sensors mostly off (normal)
            for _ in range(num_sensors):
                # 80% off during non-production
                status = 0 if random.random() < 0.8 else 1
                sensor_statuses.append(status)

        # Extract features
        features = extract_features(sensor_statuses, in_production, hour)
        data.append(features)

    return np.array(data)


def generate_bypass_patterns(num_samples=100, num_sensors=NUM_SENSORS):
    """
    Generate bypass/anomaly patterns for validation (not used in training).

    Bypass patterns include:
    - Multiple sensors off during production (suspicious)
    - All sensors off during production hours (critical)
    - Unusual patterns (sequential shutdown, etc.)
    """
    print(f"[TRAINING] Generating {num_samples} bypass/anomaly samples for testing...")

    data = []
    start_time = datetime.now()

    for i in range(num_samples):
        timestamp = start_time + timedelta(seconds=i * 60)
        hour = random.randint(PRODUCTION_START_HOUR, PRODUCTION_END_HOUR - 1)  # Always production hours

        sensor_statuses = [1] * num_sensors
        in_production = True

        # Create bypass scenarios
        scenario = random.choice(['multi_sensor', 'all_off', 'sequential'])

        if scenario == 'multi_sensor':
            # 2-4 sensors bypassed simultaneously (suspicious!)
            num_bypassed = random.randint(2, 4)
            bypassed_sensors = random.sample(range(num_sensors), num_bypassed)
            for idx in bypassed_sensors:
                sensor_statuses[idx] = 0

        elif scenario == 'all_off':
            # All sensors off during production (critical bypass)
            sensor_statuses = [0] * num_sensors

        elif scenario == 'sequential':
            # Sequential shutdown pattern (very suspicious)
            num_off = random.randint(3, 5)
            for idx in range(num_off):
                sensor_statuses[idx] = 0

        features = extract_features(sensor_statuses, in_production, hour)
        data.append(features)

    return np.array(data)


def extract_features(sensor_statuses, in_production, hour):
    """
    Extract features from sensor data for ML model.

    Features:
    1. Average sensor status (0-1)
    2. Number of active sensors
    3. Number of off sensors
    4. Variance in sensor statuses
    5. Production hours flag (binary)
    6. Hour of day (normalized)
    7. Percentage of sensors active
    8. Deviation from expected (during production, expect all active)
    """
    sensor_array = np.array(sensor_statuses)

    features = {
        'avg_status': np.mean(sensor_array),
        'num_active': np.sum(sensor_array),
        'num_off': len(sensor_array) - np.sum(sensor_array),
        'status_variance': np.var(sensor_array),
        'production_hours': 1 if in_production else 0,
        'hour_normalized': hour / 24.0,
        'percent_active': np.mean(sensor_array) * 100,
    }

    # Deviation from expected behavior
    if in_production:
        # During production, expect all sensors active (1.0)
        expected = 1.0
    else:
        # During non-production, expect most sensors off (0.2)
        expected = 0.2

    features['deviation_from_expected'] = abs(features['avg_status'] - expected)

    return list(features.values())


def train_isolation_forest(X_train, contamination=ANOMALY_CONTAMINATION):
    """
    Train Isolation Forest model for anomaly detection.

    Isolation Forest is perfect for bypass detection because:
    - Unsupervised: learns from normal patterns only
    - Good for high-dimensional data
    - Fast prediction (important for real-time)
    - Naturally detects outliers (bypass events)
    """
    print(f"[TRAINING] Training Isolation Forest model...")
    print(f"  - Training samples: {len(X_train)}")
    print(f"  - Features: {X_train.shape[1]}")
    print(f"  - Contamination: {contamination}")

    model = IsolationForest(
        n_estimators=100,  # Number of trees
        contamination=contamination,  # Expected proportion of outliers
        max_samples='auto',
        random_state=42,
        n_jobs=-1  # Use all CPU cores
    )

    model.fit(X_train)

    print(f"[TRAINING] [OK] Model trained successfully")

    return model


def main():
    """Main training pipeline."""
    print("\n" + "="*60)
    print("  BYPASS DETECTION MODEL TRAINING")
    print("="*60 + "\n")

    # Generate training data (normal operation only)
    X_train = generate_normal_sensor_patterns(num_samples=1500, num_sensors=NUM_SENSORS)

    print(f"\n[TRAINING] Training data shape: {X_train.shape}")
    print(f"[TRAINING] Feature statistics:")
    print(f"  - Mean: {np.mean(X_train, axis=0)}")
    print(f"  - Std:  {np.std(X_train, axis=0)}")

    # Standardize features
    print(f"\n[TRAINING] Standardizing features...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)

    # Train model
    model = train_isolation_forest(X_train_scaled)

    # Generate test data for validation
    print(f"\n[VALIDATION] Testing model on bypass scenarios...")
    X_test_bypass = generate_bypass_patterns(num_samples=100)
    X_test_bypass_scaled = scaler.transform(X_test_bypass)

    # Predict anomalies
    predictions = model.predict(X_test_bypass_scaled)
    scores = model.decision_function(X_test_bypass_scaled)

    # Anomalies are labeled as -1
    num_detected = np.sum(predictions == -1)
    detection_rate = (num_detected / len(predictions)) * 100

    print(f"[VALIDATION] Bypass detection rate: {detection_rate:.1f}%")
    print(f"[VALIDATION] Detected {num_detected}/{len(predictions)} bypass scenarios")

    # Test on normal data (should mostly be inliers)
    X_test_normal = generate_normal_sensor_patterns(num_samples=100)
    X_test_normal_scaled = scaler.transform(X_test_normal)
    predictions_normal = model.predict(X_test_normal_scaled)
    false_positives = np.sum(predictions_normal == -1)
    false_positive_rate = (false_positives / len(predictions_normal)) * 100

    print(f"[VALIDATION] False positive rate: {false_positive_rate:.1f}%")
    print(f"[VALIDATION] {false_positives}/{len(predictions_normal)} normal patterns flagged as bypass")

    # Save model and scaler
    print(f"\n[TRAINING] Saving model and scaler...")
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, MODEL_PATH)
    print(f"  - Model saved to: {MODEL_PATH}")

    joblib.dump(scaler, SCALER_PATH)
    print(f"  - Scaler saved to: {SCALER_PATH}")

    # Summary
    print("\n" + "="*60)
    print("  TRAINING COMPLETE")
    print("="*60)
    print(f"\n[OK] Model trained on {len(X_train)} normal operation samples")
    print(f"[OK] Bypass detection rate: {detection_rate:.1f}%")
    print(f"[OK] False positive rate: {false_positive_rate:.1f}%")
    print(f"[OK] Model ready for deployment\n")


if __name__ == "__main__":
    main()
