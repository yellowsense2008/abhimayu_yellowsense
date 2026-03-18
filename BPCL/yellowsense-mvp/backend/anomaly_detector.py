"""
Anomaly Detection Module for YellowSense CyberShield AI
Implements various anomaly detection algorithms for OT and IT security
"""

import numpy as np
from datetime import datetime, timedelta
from collections import deque


class AnomalyDetector:
    """
    Real-time anomaly detection for industrial control systems
    Uses statistical methods and basic ML techniques
    """
    
    def __init__(self, window_size=50):
        self.window_size = window_size
        self.sensor_history = {
            'temperature': deque(maxlen=window_size),
            'pressure': deque(maxlen=window_size),
            'flow_rate': deque(maxlen=window_size),
            'vibration': deque(maxlen=window_size)
        }
        
        # Define normal ranges
        self.normal_ranges = {
            'temperature': (65, 75),
            'pressure': (80, 100),
            'flow_rate': (150, 200),
            'vibration': (0.1, 0.5)
        }
        
        # Thresholds for anomaly detection
        self.z_score_threshold = 3.0  # Standard deviations
        self.rate_of_change_threshold = 0.15  # 15% change per reading
    
    def add_reading(self, sensor_name, value):
        """Add a new sensor reading to history"""
        if sensor_name in self.sensor_history:
            self.sensor_history[sensor_name].append(value)
    
    def detect_range_anomaly(self, sensor_name, value):
        """
        Detect if value is outside normal operating range
        Returns: (is_anomaly, severity, description)
        """
        if sensor_name not in self.normal_ranges:
            return False, 'low', 'Unknown sensor'
        
        min_val, max_val = self.normal_ranges[sensor_name]
        
        if value < min_val:
            deviation = ((min_val - value) / min_val) * 100
            severity = self._calculate_severity(deviation)
            return True, severity, f'{sensor_name} below normal range ({value:.2f} < {min_val})'
        
        elif value > max_val:
            deviation = ((value - max_val) / max_val) * 100
            severity = self._calculate_severity(deviation)
            return True, severity, f'{sensor_name} above normal range ({value:.2f} > {max_val})'
        
        return False, 'low', 'Normal'
    
    def detect_statistical_anomaly(self, sensor_name, value):
        """
        Detect anomalies using Z-score (standard deviations from mean)
        Returns: (is_anomaly, z_score, description)
        """
        history = list(self.sensor_history[sensor_name])
        
        if len(history) < 10:  # Need minimum history
            return False, 0, 'Insufficient data'
        
        mean = np.mean(history)
        std = np.std(history)
        
        if std == 0:  # Possible sensor freeze/bypass
            return True, 999, f'{sensor_name} sensor frozen - possible bypass'
        
        z_score = abs((value - mean) / std)
        
        if z_score > self.z_score_threshold:
            return True, z_score, f'{sensor_name} statistical anomaly (Z-score: {z_score:.2f})'
        
        return False, z_score, 'Normal'
    
    def detect_rate_of_change_anomaly(self, sensor_name, value):
        """
        Detect sudden spikes or drops in sensor readings
        Returns: (is_anomaly, rate_of_change, description)
        """
        history = list(self.sensor_history[sensor_name])
        
        if len(history) < 2:
            return False, 0, 'Insufficient data'
        
        previous_value = history[-1]
        
        if previous_value == 0:
            return False, 0, 'Cannot calculate rate of change'
        
        rate_of_change = abs((value - previous_value) / previous_value)
        
        if rate_of_change > self.rate_of_change_threshold:
            direction = 'spike' if value > previous_value else 'drop'
            return True, rate_of_change, f'{sensor_name} sudden {direction} detected ({rate_of_change*100:.1f}% change)'
        
        return False, rate_of_change, 'Normal'
    
    def detect_sensor_freeze(self, sensor_name, threshold_readings=5):
        """
        Detect if sensor is producing identical values (possible bypass/malfunction)
        Returns: (is_frozen, description)
        """
        history = list(self.sensor_history[sensor_name])
        
        if len(history) < threshold_readings:
            return False, 'Insufficient data'
        
        recent_readings = history[-threshold_readings:]
        
        # Check if all recent readings are identical
        if len(set(recent_readings)) == 1:
            return True, f'{sensor_name} sensor frozen - identical readings detected'
        
        # Check if variance is suspiciously low
        variance = np.var(recent_readings)
        if variance < 0.01:  # Very low variance threshold
            return True, f'{sensor_name} sensor showing minimal variance - possible bypass'
        
        return False, 'Normal'
    
    def comprehensive_check(self, sensor_name, value):
        """
        Run all anomaly detection methods
        Returns: dict with all results
        """
        self.add_reading(sensor_name, value)
        
        results = {
            'sensor': sensor_name,
            'value': value,
            'timestamp': datetime.now().isoformat(),
            'anomalies': []
        }
        
        # Range check
        is_anomaly, severity, desc = self.detect_range_anomaly(sensor_name, value)
        if is_anomaly:
            results['anomalies'].append({
                'type': 'range',
                'severity': severity,
                'description': desc
            })
        
        # Statistical check
        is_anomaly, z_score, desc = self.detect_statistical_anomaly(sensor_name, value)
        if is_anomaly:
            results['anomalies'].append({
                'type': 'statistical',
                'severity': 'high' if z_score > 5 else 'medium',
                'description': desc
            })
        
        # Rate of change check
        is_anomaly, rate, desc = self.detect_rate_of_change_anomaly(sensor_name, value)
        if is_anomaly:
            results['anomalies'].append({
                'type': 'rate_of_change',
                'severity': 'critical' if rate > 0.3 else 'high',
                'description': desc
            })
        
        # Sensor freeze check
        is_frozen, desc = self.detect_sensor_freeze(sensor_name)
        if is_frozen:
            results['anomalies'].append({
                'type': 'sensor_bypass',
                'severity': 'critical',
                'description': desc
            })
        
        results['is_anomalous'] = len(results['anomalies']) > 0
        results['anomaly_count'] = len(results['anomalies'])
        
        return results
    
    def _calculate_severity(self, deviation_percent):
        """Calculate severity based on deviation percentage"""
        if deviation_percent > 50:
            return 'critical'
        elif deviation_percent > 30:
            return 'high'
        elif deviation_percent > 15:
            return 'medium'
        else:
            return 'low'


class LoginAnomalyDetector:
    """
    Detect anomalous login and authentication patterns
    """
    
    def __init__(self):
        self.login_history = deque(maxlen=100)
        self.failed_attempts = {}  # Track failed attempts by user
        
        # Normal working hours (9 AM to 6 PM)
        self.normal_hours = range(9, 18)
        
        # Known safe locations
        self.known_locations = ['Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Hyderabad']
    
    def add_login_event(self, user, location, success, timestamp=None):
        """Add a login event to history"""
        if timestamp is None:
            timestamp = datetime.now()
        
        event = {
            'user': user,
            'location': location,
            'success': success,
            'timestamp': timestamp
        }
        
        self.login_history.append(event)
        
        # Track failed attempts
        if not success:
            if user not in self.failed_attempts:
                self.failed_attempts[user] = []
            self.failed_attempts[user].append(timestamp)
    
    def detect_brute_force(self, user, threshold=5, window_minutes=10):
        """
        Detect brute force attacks (multiple failed login attempts)
        Returns: (is_attack, count, description)
        """
        if user not in self.failed_attempts:
            return False, 0, 'No failed attempts'
        
        recent_time = datetime.now() - timedelta(minutes=window_minutes)
        recent_failures = [
            t for t in self.failed_attempts[user] 
            if t > recent_time
        ]
        
        count = len(recent_failures)
        
        if count >= threshold:
            return True, count, f'Brute force attack detected: {count} failed attempts in {window_minutes} minutes'
        
        return False, count, 'Normal'
    
    def detect_off_hours_login(self, timestamp):
        """
        Detect logins outside normal business hours
        Returns: (is_anomalous, description)
        """
        hour = timestamp.hour
        
        if hour not in self.normal_hours:
            return True, f'Off-hours login detected at {hour}:00'
        
        return False, 'Normal business hours'
    
    def detect_suspicious_location(self, location):
        """
        Detect logins from unknown or suspicious locations
        Returns: (is_suspicious, description)
        """
        if location not in self.known_locations:
            return True, f'Login from unknown location: {location}'
        
        return False, 'Known location'
    
    def detect_impossible_travel(self, user, location, timestamp):
        """
        Detect if user appears to login from two distant locations too quickly
        Returns: (is_impossible, description)
        """
        # Get user's recent login history
        user_logins = [
            event for event in self.login_history 
            if event['user'] == user and event['success']
        ]
        
        if len(user_logins) < 2:
            return False, 'Insufficient history'
        
        last_login = user_logins[-2]
        time_diff = (timestamp - last_login['timestamp']).total_seconds() / 3600  # hours
        
        # If different locations within 2 hours (simplified check)
        if last_login['location'] != location and time_diff < 2:
            return True, f"Impossible travel: Login from {last_login['location']} to {location} in {time_diff:.1f} hours"
        
        return False, 'Travel time reasonable'
    
    def comprehensive_check(self, user, location, success, timestamp=None):
        """
        Run all login anomaly detection methods
        Returns: dict with all results
        """
        if timestamp is None:
            timestamp = datetime.now()
        
        self.add_login_event(user, location, success, timestamp)
        
        results = {
            'user': user,
            'location': location,
            'success': success,
            'timestamp': timestamp.isoformat(),
            'anomalies': []
        }
        
        # Brute force check
        is_attack, count, desc = self.detect_brute_force(user)
        if is_attack:
            results['anomalies'].append({
                'type': 'brute_force',
                'severity': 'critical',
                'description': desc
            })
        
        # Off-hours check
        is_anomalous, desc = self.detect_off_hours_login(timestamp)
        if is_anomalous:
            results['anomalies'].append({
                'type': 'off_hours',
                'severity': 'medium',
                'description': desc
            })
        
        # Location check
        is_suspicious, desc = self.detect_suspicious_location(location)
        if is_suspicious:
            results['anomalies'].append({
                'type': 'suspicious_location',
                'severity': 'high',
                'description': desc
            })
        
        # Impossible travel check
        is_impossible, desc = self.detect_impossible_travel(user, location, timestamp)
        if is_impossible:
            results['anomalies'].append({
                'type': 'impossible_travel',
                'severity': 'critical',
                'description': desc
            })
        
        results['is_anomalous'] = len(results['anomalies']) > 0
        results['risk_score'] = self._calculate_risk_score(results['anomalies'])
        
        return results
    
    def _calculate_risk_score(self, anomalies):
        """Calculate overall risk score (0-100)"""
        if not anomalies:
            return 0
        
        severity_scores = {
            'low': 20,
            'medium': 40,
            'high': 70,
            'critical': 95
        }
        
        max_score = max([severity_scores.get(a['severity'], 0) for a in anomalies])
        return max_score