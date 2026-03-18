import React from 'react';

function SensorStatus({ sensors, status }) {
  const getSensorColor = (sensor) => {
    if (sensor.status === 1) {
      return 'bg-success-500 border-success-600';
    } else {
      return 'bg-danger-500 border-danger-600';
    }
  };

  const getSensorIcon = (sensor) => {
    return sensor.status === 1 ? '✓' : '✗';
  };

  return (
    <div className="bg-gray-800 rounded-lg shadow-xl border border-gray-700 p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-white">Sensor Status</h2>
        <div className="text-sm text-gray-400">
          <span className="text-success-400 font-semibold">{status.active_sensors}</span>
          <span className="mx-1">/</span>
          <span>{status.total_sensors}</span>
          <span className="ml-1">Active</span>
        </div>
      </div>

      {sensors.length === 0 ? (
        <div className="text-center py-12 text-gray-500">
          <div className="text-4xl mb-2">⏳</div>
          <p>Loading sensor data...</p>
        </div>
      ) : (
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
          {sensors.map((sensor) => (
            <div
              key={sensor.sensor_id}
              className={`
                ${getSensorColor(sensor)}
                border-2 rounded-lg p-4 transition-all duration-300 transform hover:scale-105
                ${sensor.status === 1 ? 'pulse-green' : 'animate-pulse-fast'}
              `}
            >
              <div className="flex items-center justify-between mb-2">
                <span className="text-white font-bold text-xl">
                  {getSensorIcon(sensor)}
                </span>
                <span className="text-xs text-white opacity-75">
                  {sensor.sensor_id}
                </span>
              </div>
              <div className="text-white font-semibold text-sm mb-1">
                {sensor.location}
              </div>
              <div className={`text-xs font-medium ${
                sensor.status === 1 ? 'text-success-100' : 'text-danger-100'
              }`}>
                {sensor.status === 1 ? 'ACTIVE' : 'BYPASSED'}
              </div>
              <div className="text-xs text-white opacity-60 mt-1">
                {new Date(sensor.timestamp).toLocaleTimeString()}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Legend */}
      <div className="mt-6 pt-4 border-t border-gray-700">
        <div className="flex items-center justify-center space-x-6 text-sm">
          <div className="flex items-center space-x-2">
            <div className="w-4 h-4 bg-success-500 rounded"></div>
            <span className="text-gray-400">Active</span>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-4 h-4 bg-danger-500 rounded"></div>
            <span className="text-gray-400">Bypassed/Off</span>
          </div>
        </div>
      </div>
    </div>
  );
}

export default SensorStatus;
