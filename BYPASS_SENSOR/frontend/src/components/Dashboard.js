import React, { useState, useEffect } from 'react';
import { io } from 'socket.io-client';
import SensorStatus from './SensorStatus';
import AlertPanel from './AlertPanel';
import IncidentLog from './IncidentLog';
import Controls from './Controls';

const BACKEND_URL = 'http://localhost:8000';

function Dashboard() {
  const [sensors, setSensors] = useState([]);
  const [status, setStatus] = useState({
    status: 'loading',
    active_sensors: 0,
    total_sensors: 0,
    line_running: false,
    active_alerts: 0,
    last_update: null
  });
  const [alerts, setAlerts] = useState([]);
  const [incidents, setIncidents] = useState([]);
  const [connected, setConnected] = useState(false);
  const [socket, setSocket] = useState(null);

  // Initialize WebSocket connection
  useEffect(() => {
    console.log('[Dashboard] Connecting to WebSocket...');

    const newSocket = io(BACKEND_URL, {
      transports: ['websocket', 'polling'],
      reconnection: true,
      reconnectionAttempts: 5,
      reconnectionDelay: 1000,
    });

    newSocket.on('connect', () => {
      console.log('[Dashboard] WebSocket connected');
      setConnected(true);
    });

    newSocket.on('disconnect', () => {
      console.log('[Dashboard] WebSocket disconnected');
      setConnected(false);
    });

    // Listen for status updates
    newSocket.on('status', (data) => {
      console.log('[Dashboard] Status update:', data);
      setStatus(data);
    });

    // Listen for sensor updates
    newSocket.on('sensors', (data) => {
      console.log('[Dashboard] Sensor update:', data);
      setSensors(data);
    });

    // Listen for alerts
    newSocket.on('alert', (data) => {
      console.log('[Dashboard] New alert:', data);
      setAlerts(prev => [data, ...prev].slice(0, 20)); // Keep last 20
    });

    setSocket(newSocket);

    // Cleanup on unmount
    return () => {
      newSocket.close();
    };
  }, []);

  // Fetch initial data
  useEffect(() => {
    fetchSensors();
    fetchStatus();
    fetchIncidents();
    fetchAlerts();

    // Poll for updates every 2 seconds (backup to WebSocket)
    const interval = setInterval(() => {
      if (!connected) {
        fetchSensors();
        fetchStatus();
      }
    }, 2000);

    return () => clearInterval(interval);
  }, [connected]);

  const fetchSensors = async () => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/sensors`);
      const data = await response.json();
      setSensors(data);
    } catch (error) {
      console.error('[Dashboard] Error fetching sensors:', error);
    }
  };

  const fetchStatus = async () => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/status`);
      const data = await response.json();
      setStatus(data);
    } catch (error) {
      console.error('[Dashboard] Error fetching status:', error);
    }
  };

  const fetchIncidents = async () => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/incidents?limit=50`);
      const data = await response.json();
      setIncidents(data);
    } catch (error) {
      console.error('[Dashboard] Error fetching incidents:', error);
    }
  };

  const fetchAlerts = async () => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/alerts`);
      const data = await response.json();
      setAlerts(data.active || []);
    } catch (error) {
      console.error('[Dashboard] Error fetching alerts:', error);
    }
  };

  const handleTriggerBypass = async (sensorId) => {
    try {
      await fetch(`${BACKEND_URL}/api/trigger-bypass`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ sensor_id: sensorId, duration: 10 })
      });
      console.log(`[Dashboard] Triggered bypass for ${sensorId}`);
    } catch (error) {
      console.error('[Dashboard] Error triggering bypass:', error);
    }
  };

  const handleResetSystem = async () => {
    try {
      await fetch(`${BACKEND_URL}/api/reset`, { method: 'POST' });
      console.log('[Dashboard] System reset');
      // Refresh data
      fetchSensors();
      fetchStatus();
      fetchIncidents();
      setAlerts([]);
    } catch (error) {
      console.error('[Dashboard] Error resetting system:', error);
    }
  };

  const handleAcknowledgeAlert = async (alertId) => {
    try {
      await fetch(`${BACKEND_URL}/api/acknowledge/${alertId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ acknowledged_by: 'Dashboard User' })
      });
      console.log(`[Dashboard] Acknowledged alert ${alertId}`);

      // Remove from active alerts
      setAlerts(prev => prev.filter(a => a.alert_id !== alertId));

      // Refresh incidents
      fetchIncidents();
      fetchStatus();
    } catch (error) {
      console.error('[Dashboard] Error acknowledging alert:', error);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900 text-white">
      {/* Header */}
      <header className="bg-gray-800 border-b border-gray-700 shadow-lg">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-white">
                Safety Sensor Bypass Detection System
              </h1>
              <p className="text-gray-400 mt-1">
                Real-time monitoring with privacy-preserving FHE
              </p>
            </div>
            <div className="flex items-center space-x-4">
              {/* Connection Status */}
              <div className="flex items-center space-x-2">
                <div className={`w-3 h-3 rounded-full ${connected ? 'bg-green-500 pulse-green' : 'bg-red-500'}`}></div>
                <span className="text-sm text-gray-400">
                  {connected ? 'Connected' : 'Disconnected'}
                </span>
              </div>
              {/* Line Status */}
              <div className={`px-4 py-2 rounded-lg font-semibold ${
                status.line_running
                  ? 'bg-success-600 text-white'
                  : 'bg-danger-600 text-white blink'
              }`}>
                {status.line_running ? '✓ LINE RUNNING' : '⛔ LINE STOPPED'}
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Alert Panel */}
      {alerts.length > 0 && (
        <AlertPanel
          alerts={alerts}
          onAcknowledge={handleAcknowledgeAlert}
        />
      )}

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column - Sensor Status */}
          <div className="lg:col-span-2 space-y-6">
            <SensorStatus sensors={sensors} status={status} />
            <IncidentLog incidents={incidents} />
          </div>

          {/* Right Column - Controls */}
          <div className="lg:col-span-1">
            <Controls
              sensors={sensors}
              onTriggerBypass={handleTriggerBypass}
              onReset={handleResetSystem}
            />
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="mt-12 border-t border-gray-700 py-6">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <p className="text-center text-gray-500 text-sm">
            Bypass Detection System v1.0.0 | Powered by FHE & ML
          </p>
        </div>
      </footer>
    </div>
  );
}

export default Dashboard;
