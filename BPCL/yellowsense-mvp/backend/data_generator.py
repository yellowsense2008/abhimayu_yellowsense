import random
import time
from datetime import datetime

class MockDataGenerator:
    def __init__(self):
        self.normal_temp_range = (65, 75)
        self.normal_pressure_range = (80, 100)
        self.normal_flow_range = (150, 200)
        self.attack_mode = False
    
    def generate_ot_data(self):
        """Generate PLC/SCADA sensor data"""
        timestamp = datetime.now().isoformat()
        
        if self.attack_mode:
            # Anomalous data
            temp = random.uniform(95, 110)  # Abnormally high
            pressure = random.uniform(40, 60)  # Abnormally low
            flow = random.uniform(250, 300)  # Abnormally high
        else:
            # Normal data
            temp = random.uniform(*self.normal_temp_range)
            pressure = random.uniform(*self.normal_pressure_range)
            flow = random.uniform(*self.normal_flow_range)
        
        return {
            'timestamp': timestamp,
            'sensors': {
                'temperature': round(temp, 2),
                'pressure': round(pressure, 2),
                'flow_rate': round(flow, 2),
                'vibration': round(random.uniform(0.1, 0.5), 2)
            },
            'status': 'normal' if not self.attack_mode else 'anomaly'
        }
    
    def generate_login_event(self):
        """Generate authentication events"""
        timestamp = datetime.now().isoformat()
        
        users = ['admin', 'operator1', 'engineer2', 'supervisor']
        locations = ['Mumbai', 'Delhi', 'Bangalore', 'Suspicious-IP']
        
        if self.attack_mode:
            # Suspicious login
            return {
                'timestamp': timestamp,
                'user': random.choice(users),
                'location': 'Unknown-Location',
                'success': False,
                'attempts': random.randint(5, 10),
                'risk_score': random.randint(80, 95)
            }
        else:
            # Normal login
            return {
                'timestamp': timestamp,
                'user': random.choice(users),
                'location': random.choice(locations[:-1]),
                'success': True,
                'attempts': 1,
                'risk_score': random.randint(10, 30)
            }
    
    def generate_alert(self, alert_type, severity):
        """Generate alert object"""
        return {
            'id': int(time.time() * 1000),
            'timestamp': datetime.now().isoformat(),
            'type': alert_type,
            'severity': severity,
            'description': self.get_alert_description(alert_type),
            'affected_system': self.get_affected_system(alert_type),
            'status': 'active'
        }
    
    def get_alert_description(self, alert_type):
        descriptions = {
            'plc_manipulation': 'Abnormal PLC sensor readings detected',
            'sensor_bypass': 'Sensor integrity compromised - potential bypass',
            'login_anomaly': 'Suspicious authentication pattern detected',
            'coordinated_attack': 'Correlated OT and IT threats detected'
        }
        return descriptions.get(alert_type, 'Unknown threat detected')
    
    def get_affected_system(self, alert_type):
        systems = {
            'plc_manipulation': 'Refinery Unit 3 - PLC Controller',
            'sensor_bypass': 'Pipeline Sensor Array B',
            'login_anomaly': 'SCADA Access Control',
            'coordinated_attack': 'Multiple Systems'
        }
        return systems.get(alert_type, 'Unknown System')
    
    def trigger_attack(self):
        """Trigger specific attack scenario"""
        self.attack_mode = True