"""Bypass detection system integrating FHE and ML model."""

import numpy as np
from typing import List, Dict, Tuple
from datetime import datetime
import joblib
from pathlib import Path

from config import (
    MODEL_PATH,
    SCALER_PATH,
    DETECTION_THRESHOLD,
    ALERT_CRITICAL_THRESHOLD,
    ALERT_WARNING_THRESHOLD,
    PRODUCTION_START_HOUR,
    PRODUCTION_END_HOUR
)
from fhe_engine import fhe_engine


class BypassDetector:
    """
    ML-based bypass detection system with privacy-preserving FHE.

    Pipeline:
    1. Encrypt sensor data (FHE)
    2. Extract features on encrypted data
    3. ML model detects anomalies
    4. Return detection results
    """

    def __init__(self):
        self.model = None
        self.scaler = None
        self.load_model()

    def load_model(self):
        """Load trained Isolation Forest model and scaler."""
        try:
            if MODEL_PATH.exists() and SCALER_PATH.exists():
                self.model = joblib.load(MODEL_PATH)
                self.scaler = joblib.load(SCALER_PATH)
                print("[DETECTOR] [OK] Model and scaler loaded successfully")
            else:
                print("[DETECTOR] [WARN] Model not found. Please run train_model.py first.")
                print(f"[DETECTOR] Expected: {MODEL_PATH}")
        except Exception as e:
            print(f"[DETECTOR] [ERROR] Error loading model: {e}")
            self.model = None
            self.scaler = None

    def extract_features_from_readings(
        self,
        sensor_readings: List[Dict],
        use_fhe: bool = True
    ) -> np.ndarray:
        """
        Extract features from sensor readings.

        Args:
            sensor_readings: List of sensor reading dicts
            use_fhe: If True, use FHE for privacy-preserving feature extraction

        Returns:
            Feature vector as numpy array
        """
        # Extract sensor statuses
        sensor_statuses = [reading['status'] for reading in sensor_readings]
        sensor_array = np.array(sensor_statuses)

        # Check if in production hours
        current_time = datetime.now()
        hour = current_time.hour
        in_production = PRODUCTION_START_HOUR <= hour < PRODUCTION_END_HOUR

        if use_fhe:
            # Privacy-preserving feature extraction using FHE
            encrypted_batch = fhe_engine.encrypt_sensor_batch(sensor_readings)
            fhe_features = fhe_engine.extract_features_encrypted(encrypted_batch)

            # Build feature vector (same order as training)
            features = [
                fhe_features['avg_status'],
                fhe_features['avg_status'] * len(sensor_readings),  # num_active
                fhe_features['num_off_sensors'],
                np.var(sensor_array),  # Some features computed on plaintext for demo
                1 if in_production else 0,
                hour / 24.0,
                fhe_features['avg_status'] * 100,  # percent_active
                fhe_features['deviation_from_expected']
            ]
        else:
            # Direct feature extraction (no privacy)
            features = [
                np.mean(sensor_array),  # avg_status
                np.sum(sensor_array),   # num_active
                len(sensor_array) - np.sum(sensor_array),  # num_off
                np.var(sensor_array),   # status_variance
                1 if in_production else 0,  # production_hours
                hour / 24.0,  # hour_normalized
                np.mean(sensor_array) * 100,  # percent_active
            ]

            # Deviation from expected
            expected = 1.0 if in_production else 0.2
            deviation = abs(features[0] - expected)
            features.append(deviation)

        return np.array(features).reshape(1, -1)

    def detect_bypass(
        self,
        sensor_readings: List[Dict],
        use_fhe: bool = True
    ) -> Dict:
        """
        Detect bypass events from sensor readings.

        Args:
            sensor_readings: List of sensor reading dicts
            use_fhe: If True, use FHE for privacy preservation

        Returns:
            Dict with detection results
        """
        if self.model is None:
            return {
                'bypass_detected': False,
                'confidence_score': 0.0,
                'affected_sensors': [],
                'detection_timestamp': datetime.now(),
                'alert_type': 'info',
                'message': 'Model not loaded',
                'features_used': 'fhe' if use_fhe else 'plaintext'
            }

        # Extract features
        features = self.extract_features_from_readings(sensor_readings, use_fhe=use_fhe)

        # Standardize features
        features_scaled = self.scaler.transform(features)

        # Predict anomaly
        prediction = self.model.predict(features_scaled)[0]
        anomaly_score = self.model.decision_function(features_scaled)[0]

        # Convert anomaly score to confidence (0-1 range)
        # Isolation Forest scores: negative = anomaly, positive = normal
        # We invert and normalize to 0-1 confidence scale
        confidence = self._score_to_confidence(anomaly_score)

        # Determine if bypass detected
        bypass_detected = prediction == -1 or confidence > DETECTION_THRESHOLD

        # Identify affected sensors
        affected_sensors = []
        for reading in sensor_readings:
            if reading['status'] == 0 and reading.get('production_active', False):
                affected_sensors.append(reading['sensor_id'])

        # Determine alert type
        alert_type = self._determine_alert_type(confidence, len(affected_sensors))

        result = {
            'bypass_detected': bypass_detected,
            'confidence_score': confidence,
            'affected_sensors': affected_sensors,
            'detection_timestamp': datetime.now(),
            'alert_type': alert_type,
            'message': self._generate_message(bypass_detected, confidence, affected_sensors),
            'features_used': 'fhe' if use_fhe else 'plaintext',
            'anomaly_score': float(anomaly_score),
            'ml_prediction': int(prediction)
        }

        if bypass_detected:
            print(f"[DETECTOR] [WARN] BYPASS DETECTED!")
            print(f"[DETECTOR]   - Confidence: {confidence:.2%}")
            print(f"[DETECTOR]   - Alert Type: {alert_type}")
            print(f"[DETECTOR]   - Affected Sensors: {affected_sensors}")

        return result

    def _score_to_confidence(self, anomaly_score: float) -> float:
        """
        Convert Isolation Forest anomaly score to confidence (0-1).

        Isolation Forest scores:
        - Negative values = anomalies
        - Positive values = normal
        - Typical range: -0.5 to 0.5

        We map this to confidence where:
        - High negative score → high confidence of bypass
        - Positive score → low confidence of bypass
        """
        # Use sigmoid-like transformation
        # More negative = higher confidence
        confidence = 1 / (1 + np.exp(anomaly_score * 5))  # Scale factor of 5

        return float(np.clip(confidence, 0, 1))

    def _determine_alert_type(self, confidence: float, num_affected: int) -> str:
        """Determine alert severity based on confidence and number of affected sensors."""
        if confidence >= ALERT_CRITICAL_THRESHOLD or num_affected >= 3:
            return "critical"
        elif confidence >= ALERT_WARNING_THRESHOLD or num_affected >= 1:
            return "warning"
        else:
            return "info"

    def _generate_message(
        self,
        bypass_detected: bool,
        confidence: float,
        affected_sensors: List[str]
    ) -> str:
        """Generate human-readable alert message."""
        if not bypass_detected:
            return "All sensors operating normally"

        num_affected = len(affected_sensors)

        if num_affected == 0:
            return f"Anomaly detected with {confidence:.1%} confidence"
        elif num_affected == 1:
            return f"Bypass detected: {affected_sensors[0]} ({confidence:.1%} confidence)"
        else:
            sensors_str = ", ".join(affected_sensors[:3])
            if num_affected > 3:
                sensors_str += f" and {num_affected - 3} more"
            return f"Multiple sensors bypassed: {sensors_str} ({confidence:.1%} confidence)"


# Global detector instance
detector = BypassDetector()


if __name__ == "__main__":
    # Test the bypass detector
    print("\n=== Testing Bypass Detector ===\n")

    # Simulate normal operation
    print("Test 1: Normal operation (all sensors active)")
    normal_readings = [
        {'sensor_id': f'SENSOR_{i:02d}', 'status': 1, 'timestamp': datetime.now(),
         'location': f'Station-{i}', 'production_active': True}
        for i in range(1, 11)
    ]

    result = detector.detect_bypass(normal_readings, use_fhe=True)
    print(f"  Result: {result['message']}")
    print(f"  Bypass detected: {result['bypass_detected']}")
    print(f"  Confidence: {result['confidence_score']:.2%}")

    # Simulate bypass scenario
    print("\nTest 2: Bypass scenario (3 sensors off during production)")
    bypass_readings = normal_readings.copy()
    bypass_readings[2]['status'] = 0  # SENSOR_03 off
    bypass_readings[5]['status'] = 0  # SENSOR_06 off
    bypass_readings[8]['status'] = 0  # SENSOR_09 off

    result = detector.detect_bypass(bypass_readings, use_fhe=True)
    print(f"  Result: {result['message']}")
    print(f"  Bypass detected: {result['bypass_detected']}")
    print(f"  Confidence: {result['confidence_score']:.2%}")
    print(f"  Alert type: {result['alert_type']}")
    print(f"  Affected sensors: {result['affected_sensors']}")

    # Test with and without FHE
    print("\nTest 3: Comparing FHE vs Plaintext processing")
    result_fhe = detector.detect_bypass(bypass_readings, use_fhe=True)
    result_plain = detector.detect_bypass(bypass_readings, use_fhe=False)

    print(f"  FHE confidence: {result_fhe['confidence_score']:.2%}")
    print(f"  Plaintext confidence: {result_plain['confidence_score']:.2%}")
    print(f"  Difference: {abs(result_fhe['confidence_score'] - result_plain['confidence_score']):.2%}")

    print("\n[OK] Bypass detector tests completed")
