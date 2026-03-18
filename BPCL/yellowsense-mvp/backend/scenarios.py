"""
Demo Scenarios for YellowSense CyberShield AI
Predefined attack scenarios for demonstration purposes
"""

from datetime import datetime
import time


class DemoScenarios:
    """
    Manages predefined attack scenarios for demo purposes
    """
    
    def __init__(self, data_generator):
        self.data_gen = data_generator
        self.active_scenario = None
        self.scenario_start_time = None
    
    def trigger_plc_manipulation(self):
        """
        Scenario 1: PLC Manipulation Attack
        Simulates an attacker tampering with PLC values
        """
        scenario = {
            'id': 'scenario_1',
            'name': 'PLC Manipulation Attack',
            'description': 'Attacker manipulating PLC sensor readings',
            'duration': 30,  # seconds
            'threat_level': 'critical',
            'attack_vector': 'OT Network',
            'affected_systems': ['Refinery Unit 3 - PLC Controller', 'SCADA Master'],
            'indicators': [
                'Abnormal temperature spike detected',
                'Pressure readings below operational threshold',
                'Flow rate exceeding maximum safe limits',
                'Correlated anomalies across multiple sensors'
            ],
            'recommended_actions': [
                'Isolate affected PLC from network',
                'Switch to manual control',
                'Verify sensor readings with physical instrumentation',
                'Check for unauthorized network access',
                'Review recent configuration changes'
            ],
            'timeline': [
                {'time': 0, 'event': 'Initial compromise detected'},
                {'time': 5, 'event': 'Temperature sensor manipulation begins'},
                {'time': 10, 'event': 'Pressure sensor values altered'},
                {'time': 15, 'event': 'Flow rate manipulation detected'},
                {'time': 20, 'event': 'SCADA master detects anomaly'},
                {'time': 25, 'event': 'Alert escalated to SOC'},
                {'time': 30, 'event': 'Automatic isolation initiated'}
            ]
        }
        
        # Activate attack mode in data generator
        self.data_gen.attack_mode = True
        self.active_scenario = scenario
        self.scenario_start_time = time.time()
        
        return scenario
    
    def trigger_login_anomaly(self):
        """
        Scenario 2: Suspicious Authentication Pattern
        Simulates credential theft and unauthorized access attempts
        """
        scenario = {
            'id': 'scenario_2',
            'name': 'Login Anomaly Detection',
            'description': 'Suspicious authentication patterns detected',
            'duration': 25,  # seconds
            'threat_level': 'high',
            'attack_vector': 'IT Network / Credential Theft',
            'affected_systems': ['SCADA Access Control', 'Corporate VPN'],
            'indicators': [
                'Multiple failed login attempts',
                'Access attempt from unknown location',
                'Login outside business hours',
                'Behavioral anomaly in user activity',
                'Unusual access patterns'
            ],
            'recommended_actions': [
                'Immediately disable compromised account',
                'Force password reset',
                'Enable multi-factor authentication',
                'Review access logs for unauthorized activities',
                'Check for lateral movement attempts',
                'Notify user of potential compromise'
            ],
            'timeline': [
                {'time': 0, 'event': 'First failed login attempt'},
                {'time': 3, 'event': 'Multiple failed attempts from same IP'},
                {'time': 8, 'event': 'Brute force attack detected'},
                {'time': 12, 'event': 'Successful login from unknown location'},
                {'time': 15, 'event': 'Unusual access patterns observed'},
                {'time': 20, 'event': 'Behavioral analytics trigger alert'},
                {'time': 25, 'event': 'Account temporarily locked'}
            ]
        }
        
        # Activate attack mode in data generator
        self.data_gen.attack_mode = True
        self.active_scenario = scenario
        self.scenario_start_time = time.time()
        
        return scenario
    
    def trigger_sensor_bypass(self):
        """
        Scenario 3: Sensor Bypass/Integrity Attack
        Simulates attacker freezing or spoofing sensor values
        """
        scenario = {
            'id': 'scenario_3',
            'name': 'Sensor Bypass Detection',
            'description': 'Sensor integrity compromised - possible bypass detected',
            'duration': 20,  # seconds
            'threat_level': 'critical',
            'attack_vector': 'Physical/Network Sensor Tampering',
            'affected_systems': ['Pipeline Sensor Array B', 'Safety Instrumented System'],
            'indicators': [
                'Sensor readings frozen at static values',
                'Zero variance in sensor measurements',
                'Sensor values not correlating with expected patterns',
                'Identical readings across sampling periods',
                'No response to known process changes'
            ],
            'recommended_actions': [
                'Immediate physical inspection of sensors',
                'Switch to redundant sensor arrays',
                'Verify sensor power and communication',
                'Check for physical tampering or damage',
                'Review sensor calibration logs',
                'Activate backup monitoring systems'
            ],
            'timeline': [
                {'time': 0, 'event': 'Sensor readings become suspiciously stable'},
                {'time': 5, 'event': 'Zero variance detected in measurements'},
                {'time': 10, 'event': 'Correlation check fails with other sensors'},
                {'time': 15, 'event': 'Sensor bypass confirmed'},
                {'time': 20, 'event': 'Redundant sensors activated'}
            ]
        }
        
        self.active_scenario = scenario
        self.scenario_start_time = time.time()
        
        return scenario
    
    def trigger_coordinated_attack(self):
        """
        Scenario 4: Coordinated Multi-Vector Attack
        Simulates sophisticated APT-style attack across OT and IT
        """
        scenario = {
            'id': 'scenario_4',
            'name': 'Coordinated Threat Detection',
            'description': 'Coordinated attack across OT and IT systems detected',
            'duration': 40,  # seconds
            'threat_level': 'critical',
            'attack_vector': 'Multi-Vector (OT + IT)',
            'affected_systems': [
                'Multiple PLC Controllers',
                'SCADA Network',
                'Corporate IT Network',
                'Authentication Systems'
            ],
            'indicators': [
                'Simultaneous OT and IT anomalies',
                'Credential theft followed by OT access',
                'Multiple failed authentication attempts',
                'PLC manipulation after successful login',
                'Lateral movement across networks',
                'Data exfiltration attempts'
            ],
            'recommended_actions': [
                'Initiate incident response protocol',
                'Isolate affected network segments',
                'Disable compromised accounts immediately',
                'Switch critical systems to manual control',
                'Preserve logs for forensic analysis',
                'Notify CERT and management',
                'Activate disaster recovery procedures'
            ],
            'timeline': [
                {'time': 0, 'event': 'Initial reconnaissance detected'},
                {'time': 5, 'event': 'Credential harvesting begins'},
                {'time': 10, 'event': 'First successful IT breach'},
                {'time': 15, 'event': 'Lateral movement to OT network'},
                {'time': 20, 'event': 'OT system access gained'},
                {'time': 25, 'event': 'PLC manipulation initiated'},
                {'time': 30, 'event': 'Correlation engine detects pattern'},
                {'time': 35, 'event': 'Critical alert triggered'},
                {'time': 40, 'event': 'Automatic countermeasures deployed'}
            ]
        }
        
        # Activate attack mode
        self.data_gen.attack_mode = True
        self.active_scenario = scenario
        self.scenario_start_time = time.time()
        
        return scenario
    
    def get_scenario_progress(self):
        """
        Get current progress of active scenario
        Returns: dict with progress information
        """
        if not self.active_scenario or not self.scenario_start_time:
            return None
        
        elapsed = time.time() - self.scenario_start_time
        duration = self.active_scenario['duration']
        progress_percent = min(100, (elapsed / duration) * 100)
        
        # Get current timeline event
        current_event = None
        for event in self.active_scenario['timeline']:
            if elapsed >= event['time']:
                current_event = event
            else:
                break
        
        return {
            'scenario_id': self.active_scenario['id'],
            'scenario_name': self.active_scenario['name'],
            'elapsed_seconds': elapsed,
            'total_duration': duration,
            'progress_percent': progress_percent,
            'current_event': current_event,
            'is_complete': elapsed >= duration
        }
    
    def stop_scenario(self):
        """Stop the active scenario and return to normal"""
        if self.active_scenario:
            scenario_name = self.active_scenario['name']
            self.active_scenario = None
            self.scenario_start_time = None
            self.data_gen.attack_mode = False
            
            return {
                'status': 'stopped',
                'message': f'Scenario "{scenario_name}" stopped',
                'timestamp': datetime.now().isoformat()
            }
        
        return {
            'status': 'no_active_scenario',
            'message': 'No active scenario to stop'
        }
    
    def get_all_scenarios(self):
        """
        Get list of all available scenarios
        Returns: list of scenario metadata
        """
        return [
            {
                'id': 'scenario_1',
                'name': 'PLC Manipulation Attack',
                'threat_level': 'critical',
                'duration': 30,
                'description': 'Simulates PLC sensor manipulation'
            },
            {
                'id': 'scenario_2',
                'name': 'Login Anomaly Detection',
                'threat_level': 'high',
                'duration': 25,
                'description': 'Simulates credential theft and unauthorized access'
            },
            {
                'id': 'scenario_3',
                'name': 'Sensor Bypass Detection',
                'threat_level': 'critical',
                'duration': 20,
                'description': 'Simulates sensor tampering and bypass'
            },
            {
                'id': 'scenario_4',
                'name': 'Coordinated Attack',
                'threat_level': 'critical',
                'duration': 40,
                'description': 'Simulates APT-style multi-vector attack'
            }
        ]
    
    def get_scenario_details(self, scenario_id):
        """Get detailed information about a specific scenario"""
        scenarios = {
            'scenario_1': self.trigger_plc_manipulation,
            'scenario_2': self.trigger_login_anomaly,
            'scenario_3': self.trigger_sensor_bypass,
            'scenario_4': self.trigger_coordinated_attack
        }
        
        if scenario_id in scenarios:
            # Temporarily trigger to get details
            details = scenarios[scenario_id]()
            self.stop_scenario()  # Stop immediately
            return details
        
        return None