import React from 'react';

function AlertPanel({ alerts, onAcknowledge }) {
  const getAlertColor = (alertType) => {
    switch (alertType) {
      case 'critical':
        return 'bg-danger-600 border-danger-700';
      case 'warning':
        return 'bg-warning-600 border-warning-700';
      case 'info':
        return 'bg-primary-600 border-primary-700';
      default:
        return 'bg-gray-600 border-gray-700';
    }
  };

  const getAlertIcon = (alertType) => {
    switch (alertType) {
      case 'critical':
        return '🚨';
      case 'warning':
        return '⚠️';
      case 'info':
        return 'ℹ️';
      default:
        return '📢';
    }
  };

  if (alerts.length === 0) {
    return null;
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
      <div className="space-y-3">
        {alerts.map((alert) => (
          <div
            key={alert.alert_id}
            className={`
              ${getAlertColor(alert.alert_type)}
              ${alert.alert_type === 'critical' ? 'blink' : ''}
              border-2 rounded-lg p-4 shadow-lg
            `}
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4 flex-1">
                <span className="text-3xl">{getAlertIcon(alert.alert_type)}</span>
                <div className="flex-1">
                  <div className="flex items-center space-x-3">
                    <span className="text-white font-bold text-lg uppercase">
                      {alert.alert_type} Alert
                    </span>
                    <span className="text-white opacity-75 text-sm">
                      #{alert.alert_id}
                    </span>
                  </div>
                  <p className="text-white text-lg mt-1">
                    {alert.message}
                  </p>
                  {alert.line_stopped && (
                    <div className="mt-2 inline-block bg-black bg-opacity-30 px-3 py-1 rounded-full">
                      <span className="text-white font-semibold text-sm">
                        ⛔ PRODUCTION LINE STOPPED
                      </span>
                    </div>
                  )}
                  <div className="flex items-center space-x-4 mt-2 text-sm text-white opacity-75">
                    <span>Confidence: {(alert.confidence_score * 100).toFixed(1)}%</span>
                    <span>•</span>
                    <span>{new Date(alert.timestamp).toLocaleString()}</span>
                    {alert.affected_sensors && alert.affected_sensors.length > 0 && (
                      <>
                        <span>•</span>
                        <span>Sensors: {alert.affected_sensors.join(', ')}</span>
                      </>
                    )}
                  </div>
                </div>
              </div>
              <button
                onClick={() => onAcknowledge(alert.alert_id)}
                className="ml-4 bg-white bg-opacity-20 hover:bg-opacity-30 text-white font-semibold px-6 py-2 rounded-lg transition-all duration-200 transform hover:scale-105"
              >
                Acknowledge
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default AlertPanel;
