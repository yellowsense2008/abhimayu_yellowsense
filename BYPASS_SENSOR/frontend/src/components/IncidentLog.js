import React, { useState } from 'react';

function IncidentLog({ incidents }) {
  const [showAll, setShowAll] = useState(false);

  const displayedIncidents = showAll ? incidents : incidents.slice(0, 10);

  const getAlertTypeBadge = (alertType) => {
    const styles = {
      critical: 'bg-danger-500 text-white',
      warning: 'bg-warning-500 text-white',
      info: 'bg-primary-500 text-white',
    };

    return (
      <span className={`${styles[alertType] || 'bg-gray-500 text-white'} px-3 py-1 rounded-full text-xs font-semibold uppercase`}>
        {alertType}
      </span>
    );
  };

  const getStatusBadge = (acknowledged) => {
    return acknowledged ? (
      <span className="bg-success-500 text-white px-3 py-1 rounded-full text-xs font-semibold">
        ✓ Resolved
      </span>
    ) : (
      <span className="bg-gray-500 text-white px-3 py-1 rounded-full text-xs font-semibold animate-pulse">
        ⏳ Pending
      </span>
    );
  };

  return (
    <div className="bg-gray-800 rounded-lg shadow-xl border border-gray-700 p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-white">Incident Log</h2>
        <span className="text-sm text-gray-400">
          {incidents.length} total incidents
        </span>
      </div>

      {incidents.length === 0 ? (
        <div className="text-center py-12 text-gray-500">
          <div className="text-4xl mb-2">✓</div>
          <p>No incidents recorded</p>
          <p className="text-sm mt-1">All systems operating normally</p>
        </div>
      ) : (
        <>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-700">
              <thead>
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                    ID
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                    Timestamp
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                    Type
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                    Sensors
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                    Confidence
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                    Line Stop
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-700">
                {displayedIncidents.map((incident) => (
                  <tr key={incident.id} className="hover:bg-gray-700 transition-colors duration-150">
                    <td className="px-4 py-4 whitespace-nowrap text-sm font-medium text-white">
                      #{incident.id}
                    </td>
                    <td className="px-4 py-4 whitespace-nowrap text-sm text-gray-300">
                      {new Date(incident.timestamp).toLocaleString()}
                    </td>
                    <td className="px-4 py-4 whitespace-nowrap">
                      {getAlertTypeBadge(incident.alert_type)}
                    </td>
                    <td className="px-4 py-4 text-sm text-gray-300">
                      <div className="max-w-xs truncate">
                        {incident.sensor_ids.join(', ')}
                      </div>
                    </td>
                    <td className="px-4 py-4 whitespace-nowrap text-sm text-gray-300">
                      <div className="flex items-center space-x-2">
                        <div className="w-16 bg-gray-700 rounded-full h-2">
                          <div
                            className={`h-2 rounded-full ${
                              incident.confidence_score >= 0.85 ? 'bg-danger-500' :
                              incident.confidence_score >= 0.7 ? 'bg-warning-500' :
                              'bg-primary-500'
                            }`}
                            style={{ width: `${incident.confidence_score * 100}%` }}
                          ></div>
                        </div>
                        <span>{(incident.confidence_score * 100).toFixed(0)}%</span>
                      </div>
                    </td>
                    <td className="px-4 py-4 whitespace-nowrap">
                      {getStatusBadge(incident.acknowledged)}
                    </td>
                    <td className="px-4 py-4 whitespace-nowrap text-sm text-center">
                      {incident.line_stopped ? (
                        <span className="text-danger-400 font-semibold">✓</span>
                      ) : (
                        <span className="text-gray-600">-</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {incidents.length > 10 && (
            <div className="mt-4 text-center">
              <button
                onClick={() => setShowAll(!showAll)}
                className="bg-gray-700 hover:bg-gray-600 text-white font-semibold px-6 py-2 rounded-lg transition-all duration-200"
              >
                {showAll ? 'Show Less' : `Show All (${incidents.length})`}
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}

export default IncidentLog;
