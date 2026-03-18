from flask import Flask, jsonify
from flask_cors import CORS
from data_generator import MockDataGenerator
from scenarios import DemoScenarios
import os

app = Flask(__name__)
CORS(app)

# Initialize data generator and scenarios
data_gen = MockDataGenerator()
demo_scenarios = DemoScenarios(data_gen)

# Store alerts in memory (for demo)
alerts = []
ot_data_history = []

@app.route('/api/ot-data', methods=['GET'])
def get_ot_data():
    """Get current OT sensor data"""
    data = data_gen.generate_ot_data()
    ot_data_history.append(data)
    
    # Keep only last 100 readings
    if len(ot_data_history) > 100:
        ot_data_history.pop(0)
    
    return jsonify(data)

@app.route('/api/ot-history', methods=['GET'])
def get_ot_history():
    """Get historical OT data"""
    return jsonify(ot_data_history[-50:])  # Last 50 readings

@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    """Get all alerts"""
    return jsonify(alerts)

@app.route('/api/login-events', methods=['GET'])
def get_login_events():
    """Get authentication events"""
    event = data_gen.generate_login_event()
    return jsonify(event)

@app.route('/api/metrics', methods=['GET'])
def get_metrics():
    """Get dashboard metrics"""
    return jsonify({
        'total_alerts': len(alerts),
        'critical_threats': len([a for a in alerts if a['severity'] == 'critical']),
        'systems_monitored': 24,
        'detection_rate': 98.5,
        'uptime': 99.7
    })

@app.route('/api/trigger-scenario/<scenario>', methods=['POST'])
def trigger_scenario(scenario):
    """Trigger demo scenarios"""
    scenario_map = {
        '1': ('plc_manipulation', 'critical', 'scenario_1', demo_scenarios.trigger_plc_manipulation),
        '2': ('login_anomaly', 'high', 'scenario_2', demo_scenarios.trigger_login_anomaly),
        '3': ('sensor_bypass', 'critical', 'scenario_3', demo_scenarios.trigger_sensor_bypass),
        '4': ('coordinated_attack', 'critical', 'scenario_4', demo_scenarios.trigger_coordinated_attack)
    }

    if scenario in scenario_map:
        alert_type, severity, scenario_id, trigger_func = scenario_map[scenario]

        # Trigger the scenario
        scenario_details = trigger_func()

        # Generate alert with scenario reference
        alert = data_gen.generate_alert(alert_type, severity)
        alert['scenario_id'] = scenario_id
        alert['scenario_name'] = scenario_details['name']

        alerts.append(alert)
        return jsonify({
            'status': 'success',
            'alert': alert,
            'scenario': scenario_details
        })

    return jsonify({'status': 'error', 'message': 'Invalid scenario'})

@app.route('/api/scenario-details/<scenario_id>', methods=['GET'])
def get_scenario_details(scenario_id):
    """Get detailed information about a specific scenario"""
    details = demo_scenarios.get_scenario_details(scenario_id)
    if details:
        return jsonify(details)
    return jsonify({'status': 'error', 'message': 'Scenario not found'}), 404

@app.route('/api/scenario-progress', methods=['GET'])
def get_scenario_progress():
    """Get current progress of active scenario"""
    progress = demo_scenarios.get_scenario_progress()
    if progress:
        return jsonify(progress)
    return jsonify({'status': 'no_active_scenario'})

@app.route('/api/scenarios', methods=['GET'])
def get_all_scenarios():
    """Get list of all available scenarios"""
    return jsonify(demo_scenarios.get_all_scenarios())

@app.route('/api/reset', methods=['POST'])
def reset_demo():
    """Reset to normal state"""
    data_gen.attack_mode = False
    demo_scenarios.stop_scenario()
    alerts.clear()
    ot_data_history.clear()
    return jsonify({'status': 'success'})

@app.route('/api/fraud-data', methods=['GET'])
def get_fraud_data():
    """Get fraud detection metrics"""
    return jsonify({
        'fuel_pump_alerts': 3,
        'payment_anomalies': 5,
        'loyalty_fraud': 2,
        'total_transactions': 12450,
        'fraud_rate': 0.08
    })

@app.route('/api/compliance-data', methods=['GET'])
def get_compliance_data():
    """Get compliance metrics"""
    return jsonify({
        'scores': [
            {'standard': 'IEC 62443', 'score': 92, 'status': 'compliant', 'description': 'Industrial Cybersecurity'},
            {'standard': 'ISO 27001', 'score': 88, 'status': 'compliant', 'description': 'Information Security Management'},
            {'standard': 'NERC CIP', 'score': 85, 'status': 'compliant', 'description': 'Critical Infrastructure Protection'},
            {'standard': 'CERT-In Guidelines', 'score': 78, 'status': 'partial', 'description': 'Indian Cyber Security Standards'},
            {'standard': 'NIST CSF', 'score': 90, 'status': 'compliant', 'description': 'Cybersecurity Framework'}
        ],
        'risks': [
            {'area': 'Access Control', 'risk': 'Low', 'score': 95, 'color': '#4caf50'},
            {'area': 'Network Security', 'risk': 'Medium', 'score': 75, 'color': '#ff9800'},
            {'area': 'Incident Response', 'risk': 'Low', 'score': 90, 'color': '#4caf50'},
            {'area': 'Data Protection', 'risk': 'Medium', 'score': 70, 'color': '#ff9800'},
            {'area': 'Physical Security', 'risk': 'Low', 'score': 88, 'color': '#4caf50'},
            {'area': 'Patch Management', 'risk': 'High', 'score': 60, 'color': '#f44336'}
        ]
    })

@app.route('/api/data-protection', methods=['GET'])
def get_data_protection():
    """Get data protection metrics"""
    return jsonify({
        'encryption': {
            'databases_encrypted': 18,
            'total_databases': 20,
            'encryption_rate': 90,
            'certificates_expiring': 2
        },
        'certificates': [
            {'id': 1, 'name': 'api.bpcl.com', 'type': 'SSL/TLS', 'expires': '2024-12-15', 'status': 'valid', 'daysLeft': 180},
            {'id': 2, 'name': 'scada.bpcl.com', 'type': 'SSL/TLS', 'expires': '2024-08-20', 'status': 'expiring', 'daysLeft': 45},
            {'id': 3, 'name': 'portal.bpcl.com', 'type': 'SSL/TLS', 'expires': '2024-07-10', 'status': 'expiring', 'daysLeft': 15},
            {'id': 4, 'name': 'mobile.bpcl.com', 'type': 'SSL/TLS', 'expires': '2025-03-22', 'status': 'valid', 'daysLeft': 280}
        ]
    })

if __name__ == '__main__':
    # Use PORT environment variable for Cloud Run, default to 5000 for local development
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)