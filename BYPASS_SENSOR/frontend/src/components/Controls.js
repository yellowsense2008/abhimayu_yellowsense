import React, { useState } from 'react';

function Controls({ sensors, onTriggerBypass, onReset }) {
  const [selectedSensor, setSelectedSensor] = useState('');
  const [isTriggering, setIsTriggering] = useState(false);

  const handleTriggerBypass = async () => {
    if (!selectedSensor) {
      alert('Please select a sensor');
      return;
    }

    setIsTriggering(true);
    await onTriggerBypass(selectedSensor);

    // Reset after 500ms
    setTimeout(() => {
      setIsTriggering(false);
      setSelectedSensor('');
    }, 500);
  };

  const handleReset = async () => {
    if (window.confirm('Reset the system? This will clear all alerts and restart the line.')) {
      await onReset();
    }
  };

  return (
    <div className="bg-gray-800 rounded-lg shadow-xl border border-gray-700 p-6 space-y-6">
      <h2 className="text-2xl font-bold text-white mb-4">Demo Controls</h2>

      {/* Manual Bypass Trigger */}
      <div className="bg-gray-750 rounded-lg p-4 border border-gray-600">
        <h3 className="text-lg font-semibold text-white mb-3">Trigger Bypass</h3>
        <p className="text-sm text-gray-400 mb-4">
          Manually trigger a sensor bypass for demonstration purposes.
        </p>

        <div className="space-y-3">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Select Sensor
            </label>
            <select
              value={selectedSensor}
              onChange={(e) => setSelectedSensor(e.target.value)}
              className="w-full bg-gray-700 border border-gray-600 text-white rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
              disabled={isTriggering}
            >
              <option value="">Choose a sensor...</option>
              {sensors.map((sensor) => (
                <option key={sensor.sensor_id} value={sensor.sensor_id}>
                  {sensor.sensor_id} - {sensor.location}
                </option>
              ))}
            </select>
          </div>

          <button
            onClick={handleTriggerBypass}
            disabled={!selectedSensor || isTriggering}
            className={`
              w-full py-3 px-4 rounded-lg font-semibold text-white transition-all duration-200 transform
              ${!selectedSensor || isTriggering
                ? 'bg-gray-600 cursor-not-allowed opacity-50'
                : 'bg-warning-600 hover:bg-warning-700 hover:scale-105'
              }
            `}
          >
            {isTriggering ? (
              <span className="flex items-center justify-center">
                <svg className="animate-spin h-5 w-5 mr-2" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Triggering...
              </span>
            ) : (
              '⚡ Trigger Bypass'
            )}
          </button>

          <p className="text-xs text-gray-500 italic">
            Duration: 10 seconds | This will trigger the detection system
          </p>
        </div>
      </div>

      {/* System Reset */}
      <div className="bg-gray-750 rounded-lg p-4 border border-gray-600">
        <h3 className="text-lg font-semibold text-white mb-3">System Reset</h3>
        <p className="text-sm text-gray-400 mb-4">
          Clear all alerts and restore normal operation.
        </p>

        <button
          onClick={handleReset}
          className="w-full bg-primary-600 hover:bg-primary-700 text-white font-semibold py-3 px-4 rounded-lg transition-all duration-200 transform hover:scale-105"
        >
          🔄 Reset System
        </button>
      </div>

      {/* Info Panel */}
      <div className="bg-gray-750 rounded-lg p-4 border border-gray-600">
        <h3 className="text-lg font-semibold text-white mb-3">System Info</h3>

        <div className="space-y-3 text-sm">
          <div className="flex justify-between items-center">
            <span className="text-gray-400">FHE Encryption</span>
            <span className="text-success-400 font-semibold">✓ Active</span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-gray-400">ML Detection</span>
            <span className="text-success-400 font-semibold">✓ Running</span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-gray-400">Privacy Mode</span>
            <span className="text-success-400 font-semibold">✓ Enabled</span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-gray-400">Scheme</span>
            <span className="text-primary-400 font-mono text-xs">CKKS</span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-gray-400">Model</span>
            <span className="text-primary-400 font-mono text-xs">Isolation Forest</span>
          </div>
        </div>
      </div>

      {/* Legend */}
      <div className="bg-gray-750 rounded-lg p-4 border border-gray-600">
        <h3 className="text-lg font-semibold text-white mb-3">How It Works</h3>
        <ol className="text-sm text-gray-400 space-y-2 list-decimal list-inside">
          <li>Sensor data encrypted at source (FHE)</li>
          <li>ML processes encrypted data</li>
          <li>Bypass detected without decryption</li>
          <li>Alert triggered, line stopped</li>
          <li>Incident logged to database</li>
        </ol>
      </div>
    </div>
  );
}

export default Controls;
