"""Alert management and production line control system."""

from datetime import datetime
from typing import List, Dict, Optional
from collections import deque
import asyncio

from config import MAX_RECENT_ALERTS


class Alert:
    """Represents a single alert/incident."""

    def __init__(
        self,
        alert_id: int,
        alert_type: str,
        message: str,
        confidence_score: float,
        affected_sensors: List[str],
        timestamp: datetime = None
    ):
        self.alert_id = alert_id
        self.alert_type = alert_type  # critical, warning, info
        self.message = message
        self.confidence_score = confidence_score
        self.affected_sensors = affected_sensors
        self.timestamp = timestamp or datetime.now()
        self.acknowledged = False
        self.acknowledged_by = None
        self.line_stopped = False

    def to_dict(self) -> Dict:
        """Convert alert to dictionary for API/WebSocket."""
        return {
            'alert_id': self.alert_id,
            'alert_type': self.alert_type,
            'message': self.message,
            'confidence_score': self.confidence_score,
            'affected_sensors': self.affected_sensors,
            'timestamp': self.timestamp.isoformat(),
            'acknowledged': self.acknowledged,
            'acknowledged_by': self.acknowledged_by,
            'line_stopped': self.line_stopped
        }


class AlertSystem:
    """
    Manages alerts and production line control.

    Responsibilities:
    - Create and track alerts
    - Manage active alerts
    - Simulate production line stop/start
    - Broadcast alerts to connected clients
    """

    def __init__(self):
        self.active_alerts: List[Alert] = []
        self.recent_alerts = deque(maxlen=MAX_RECENT_ALERTS)
        self.alert_counter = 0
        self.line_running = True
        self.subscribers = []  # WebSocket connections

    def create_alert(
        self,
        alert_type: str,
        message: str,
        confidence_score: float,
        affected_sensors: List[str]
    ) -> Alert:
        """Create a new alert."""
        self.alert_counter += 1

        alert = Alert(
            alert_id=self.alert_counter,
            alert_type=alert_type,
            message=message,
            confidence_score=confidence_score,
            affected_sensors=affected_sensors
        )

        self.active_alerts.append(alert)
        self.recent_alerts.append(alert)

        # Auto-stop line for critical alerts
        if alert_type == "critical":
            alert.line_stopped = True
            self.stop_production_line()

        print(f"[ALERT] ** {alert_type.upper()} Alert #{alert.alert_id}: {message}")

        return alert

    def stop_production_line(self):
        """Stop the production line (simulated)."""
        if self.line_running:
            self.line_running = False
            print("[ALERT] [STOP] PRODUCTION LINE STOPPED")
            print("[ALERT] Safety protocols activated")

    def start_production_line(self):
        """Start the production line (simulated)."""
        if not self.line_running:
            self.line_running = True
            print("[ALERT] [OK] Production line restarted")

    def acknowledge_alert(self, alert_id: int, acknowledged_by: str) -> Optional[Alert]:
        """Acknowledge an active alert."""
        for alert in self.active_alerts:
            if alert.alert_id == alert_id:
                alert.acknowledged = True
                alert.acknowledged_by = acknowledged_by
                print(f"[ALERT] Alert #{alert_id} acknowledged by {acknowledged_by}")

                # Remove from active alerts
                self.active_alerts.remove(alert)

                # Restart line if no more critical alerts
                if not self.has_critical_alerts():
                    self.start_production_line()

                return alert

        return None

    def has_critical_alerts(self) -> bool:
        """Check if there are any unacknowledged critical alerts."""
        return any(alert.alert_type == "critical" for alert in self.active_alerts)

    def get_active_alerts(self) -> List[Dict]:
        """Get all active (unacknowledged) alerts."""
        return [alert.to_dict() for alert in self.active_alerts]

    def get_recent_alerts(self, limit: int = None) -> List[Dict]:
        """Get recent alerts (acknowledged and unacknowledged)."""
        if limit:
            alerts = list(self.recent_alerts)[-limit:]
        else:
            alerts = list(self.recent_alerts)
        return [alert.to_dict() for alert in alerts]

    def clear_all_alerts(self):
        """Clear all active alerts and restart line."""
        self.active_alerts.clear()
        self.start_production_line()
        print("[ALERT] All alerts cleared")

    def get_system_status(self) -> Dict:
        """Get overall alert system status."""
        return {
            'line_running': self.line_running,
            'active_alerts': len(self.active_alerts),
            'has_critical': self.has_critical_alerts(),
            'total_alerts': self.alert_counter
        }

    # WebSocket broadcasting

    def subscribe(self, websocket):
        """Subscribe a WebSocket connection to alerts."""
        self.subscribers.append(websocket)
        print(f"[ALERT] WebSocket client subscribed (total: {len(self.subscribers)})")

    def unsubscribe(self, websocket):
        """Unsubscribe a WebSocket connection."""
        if websocket in self.subscribers:
            self.subscribers.remove(websocket)
            print(f"[ALERT] WebSocket client unsubscribed (remaining: {len(self.subscribers)})")

    async def broadcast_alert(self, alert: Alert):
        """Broadcast alert to all connected WebSocket clients."""
        if not self.subscribers:
            return

        message = {
            'type': 'alert',
            'data': alert.to_dict()
        }

        # Send to all subscribers
        disconnected = []
        for ws in self.subscribers:
            try:
                await ws.send_json(message)
            except Exception as e:
                print(f"[ALERT] Error broadcasting to client: {e}")
                disconnected.append(ws)

        # Remove disconnected clients
        for ws in disconnected:
            self.unsubscribe(ws)

    async def broadcast_status(self, status: Dict):
        """Broadcast system status update to all clients."""
        if not self.subscribers:
            return

        message = {
            'type': 'status',
            'data': status
        }

        disconnected = []
        for ws in self.subscribers:
            try:
                await ws.send_json(message)
            except Exception as e:
                disconnected.append(ws)

        for ws in disconnected:
            self.unsubscribe(ws)


# Global alert system instance
alert_system = AlertSystem()


if __name__ == "__main__":
    # Test the alert system
    print("\n=== Testing Alert System ===\n")

    # Test 1: Create critical alert
    print("Test 1: Critical Alert")
    alert1 = alert_system.create_alert(
        alert_type="critical",
        message="Multiple sensors bypassed",
        confidence_score=0.95,
        affected_sensors=["SENSOR_01", "SENSOR_03", "SENSOR_05"]
    )
    print(f"  Line running: {alert_system.line_running}")
    print(f"  Active alerts: {len(alert_system.active_alerts)}")

    # Test 2: Create warning alert
    print("\nTest 2: Warning Alert")
    alert2 = alert_system.create_alert(
        alert_type="warning",
        message="Single sensor anomaly detected",
        confidence_score=0.75,
        affected_sensors=["SENSOR_07"]
    )
    print(f"  Active alerts: {len(alert_system.active_alerts)}")

    # Test 3: Acknowledge alert
    print("\nTest 3: Acknowledge Alerts")
    alert_system.acknowledge_alert(alert2.alert_id, "Shop Leader 1")
    print(f"  Active alerts: {len(alert_system.active_alerts)}")
    print(f"  Line running: {alert_system.line_running}")  # Still stopped (critical alert active)

    alert_system.acknowledge_alert(alert1.alert_id, "Shop Leader 1")
    print(f"  Active alerts: {len(alert_system.active_alerts)}")
    print(f"  Line running: {alert_system.line_running}")  # Should restart

    # Test 4: System status
    print("\nTest 4: System Status")
    status = alert_system.get_system_status()
    print(f"  Status: {status}")

    # Test 5: Recent alerts
    print("\nTest 5: Recent Alerts")
    recent = alert_system.get_recent_alerts(limit=5)
    print(f"  Recent alerts: {len(recent)}")
    for alert_dict in recent:
        print(f"    - #{alert_dict['alert_id']}: {alert_dict['alert_type']} - {alert_dict['message']}")

    print("\n[OK] Alert system tests completed")
