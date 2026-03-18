import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

const INTEGRATION_SYSTEMS = [
  {
    id: 'mes',
    name: 'MES (Manufacturing Execution System)',
    icon: '🏭',
    actions: [
      'Update vehicle production status',
      'Record test completion timestamp',
      'Update station occupancy and throughput',
      'Trigger next production step'
    ]
  },
  {
    id: 'sap',
    name: 'SAP ERP - QM Module',
    icon: '📦',
    actions: [
      'Create quality notification',
      'Update material tracking',
      'Log test results in production order',
      'Trigger procurement if parts needed'
    ]
  },
  {
    id: 'jira',
    name: 'Jira Issue Tracking',
    icon: '🎫',
    actions: [
      'Create ticket for failed test',
      'Attach test data and reports',
      'Assign to quality engineer',
      'Set priority based on severity'
    ]
  },
  {
    id: 'database',
    name: 'TimescaleDB / Data Lake',
    icon: '🗄️',
    actions: [
      'Store time-series sensor data',
      'Archive test results',
      'Update statistical models',
      'Sync with compliance database'
    ]
  }
];

function IntegrationActions({ onComplete, vehicleVariant, testResults }) {
  const [integrationStatus, setIntegrationStatus] = useState({});
  const [currentIntegration, setCurrentIntegration] = useState(-1);
  const [allComplete, setAllComplete] = useState(false);
  const [logs, setLogs] = useState([]);

  useEffect(() => {
    runIntegrations();
  }, []);

  const addLog = (system, message, status = 'info') => {
    const timestamp = new Date().toLocaleTimeString();
    setLogs((prev) => [
      { id: Date.now() + Math.random(), timestamp, system, message, status },
      ...prev
    ].slice(0, 20));
  };

  const runIntegrations = async () => {
    addLog('SYSTEM', 'Starting factory system integration sequence', 'info');

    for (let i = 0; i < INTEGRATION_SYSTEMS.length; i++) {
      setCurrentIntegration(i);
      const system = INTEGRATION_SYSTEMS[i];

      // Mark as running
      setIntegrationStatus((prev) => ({ ...prev, [system.id]: 'running' }));
      addLog(system.name, `Connecting to ${system.name}...`, 'info');

      await delay(800);
      addLog(system.name, 'Connection established', 'success');

      // Execute each action
      for (const action of system.actions) {
        await delay(600);
        addLog(system.name, action, 'info');
      }

      await delay(400);

      // Mark as complete
      setIntegrationStatus((prev) => ({ ...prev, [system.id]: 'complete' }));
      addLog(system.name, `✓ ${system.name} integration complete`, 'success');
    }

    addLog('SYSTEM', 'All integrations completed successfully', 'success');
    setAllComplete(true);

    await delay(1500);
    onComplete({ integrationsComplete: true });
  };

  const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

  const getStatusIcon = (status) => {
    if (status === 'complete') return '✓';
    if (status === 'running') return '⟳';
    return '○';
  };

  const getStatusColor = (status) => {
    if (status === 'complete') return '#00ff88';
    if (status === 'running') return '#00d4ff';
    return '#4a5568';
  };

  const completedCount = Object.values(integrationStatus).filter((s) => s === 'complete').length;
  const progress = (completedCount / INTEGRATION_SYSTEMS.length) * 100;

  return (
    <div className="integration-actions-container">
      <div className="integration-header">
        <h2>🔄 Factory System Integration</h2>
        <p>Synchronizing test results with MES, SAP, Jira, and data lake</p>
      </div>

      <div className="integration-progress">
        <div className="progress-stats">
          <span>{completedCount} / {INTEGRATION_SYSTEMS.length} Systems Integrated</span>
          <span>{Math.round(progress)}%</span>
        </div>
        <div className="progress-bar">
          <motion.div
            className="progress-fill"
            animate={{ width: `${progress}%` }}
            transition={{ duration: 0.3 }}
          />
        </div>
      </div>

      <div className="integration-grid">
        {INTEGRATION_SYSTEMS.map((system, index) => (
          <motion.div
            key={system.id}
            className={`integration-card ${integrationStatus[system.id] || 'pending'}`}
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: index * 0.1 }}
          >
            <div className="card-header">
              <div className="card-icon">{system.icon}</div>
              <div
                className="card-status-icon"
                style={{ color: getStatusColor(integrationStatus[system.id]) }}
              >
                {integrationStatus[system.id] === 'running' ? (
                  <motion.span
                    animate={{ rotate: 360 }}
                    transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
                  >
                    {getStatusIcon(integrationStatus[system.id])}
                  </motion.span>
                ) : (
                  getStatusIcon(integrationStatus[system.id])
                )}
              </div>
            </div>

            <h3>{system.name}</h3>

            <div className="actions-list">
              {system.actions.map((action, actionIndex) => (
                <motion.div
                  key={actionIndex}
                  className={`action-item ${
                    integrationStatus[system.id] === 'complete' ? 'completed' :
                    integrationStatus[system.id] === 'running' ? 'active' : 'pending'
                  }`}
                  initial={{ opacity: 0.5 }}
                  animate={{
                    opacity: integrationStatus[system.id] === 'complete' ? 1 :
                            integrationStatus[system.id] === 'running' ? [0.5, 1, 0.5] : 0.5
                  }}
                  transition={{
                    duration: 1,
                    repeat: integrationStatus[system.id] === 'running' ? Infinity : 0
                  }}
                >
                  <span className="action-bullet">•</span>
                  <span className="action-text">{action}</span>
                </motion.div>
              ))}
            </div>

            {integrationStatus[system.id] === 'complete' && (
              <motion.div
                className="completion-badge"
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
              >
                ✓ SYNCED
              </motion.div>
            )}
          </motion.div>
        ))}
      </div>

      <div className="integration-logs">
        <h3>📋 Integration Logs</h3>
        <div className="logs-content">
          <AnimatePresence>
            {logs.map((log) => (
              <motion.div
                key={log.id}
                className={`log-entry ${log.status}`}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
              >
                <span className="log-time">{log.timestamp}</span>
                <span className="log-system">[{log.system}]</span>
                <span className="log-message">{log.message}</span>
              </motion.div>
            ))}
          </AnimatePresence>
        </div>
      </div>

      {vehicleVariant && allComplete && (
        <motion.div
          className="integration-summary"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <h3>📊 Integration Summary</h3>
          <div className="summary-grid">
            <div className="summary-item">
              <span className="summary-label">Vehicle:</span>
              <span className="summary-value">
                {vehicleVariant.make} {vehicleVariant.model} {vehicleVariant.year}
              </span>
            </div>
            <div className="summary-item">
              <span className="summary-label">Test Result:</span>
              <span className={`summary-value result-${vehicleVariant.expectedResult.toLowerCase().replace('_', '-')}`}>
                {vehicleVariant.expectedResult.replace('_', ' ')}
              </span>
            </div>
            <div className="summary-item">
              <span className="summary-label">MES Status:</span>
              <span className="summary-value">Updated</span>
            </div>
            <div className="summary-item">
              <span className="summary-label">SAP QM:</span>
              <span className="summary-value">Notification Created</span>
            </div>
            <div className="summary-item">
              <span className="summary-label">Jira Ticket:</span>
              <span className="summary-value">
                {vehicleVariant.expectedResult !== 'PASS' ? 'Created' : 'Not Required'}
              </span>
            </div>
            <div className="summary-item">
              <span className="summary-label">Data Archived:</span>
              <span className="summary-value">Yes</span>
            </div>
          </div>
        </motion.div>
      )}

      {allComplete && (
        <motion.div
          className="completion-banner"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <div className="completion-icon">✓</div>
          <div className="completion-text">
            <h3>Integration Complete</h3>
            <p>Proceeding to management dashboard...</p>
          </div>
        </motion.div>
      )}
    </div>
  );
}

export default IntegrationActions;
