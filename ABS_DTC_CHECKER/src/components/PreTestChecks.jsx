import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

const PRE_TEST_CHECKS = [
  {
    id: 'can_bus',
    name: 'CAN Bus Communication',
    description: 'Establishing connection to vehicle ECU via CAN interface',
    duration: 2000,
    status: 'pending'
  },
  {
    id: 'uds_protocol',
    name: 'UDS Protocol Handshake',
    description: 'Initializing ISO 14229 diagnostic services',
    duration: 1500,
    status: 'pending'
  },
  {
    id: 'dtc_clear',
    name: 'DTC Code Clearing',
    description: 'Clearing existing diagnostic trouble codes',
    duration: 1000,
    status: 'pending'
  },
  {
    id: 'sensors',
    name: 'Sensor Validation',
    description: 'Verifying wheel speed sensors and brake pressure transducers',
    duration: 2500,
    status: 'pending'
  },
  {
    id: 'hydraulics',
    name: 'Hydraulic System Check',
    description: 'Confirming brake fluid pressure and actuator response',
    duration: 2000,
    status: 'pending'
  },
  {
    id: 'dynamometer',
    name: 'Roller Dynamometer Calibration',
    description: 'Calibrating servo motors and load cells',
    duration: 1800,
    status: 'pending'
  },
  {
    id: 'safety',
    name: 'Safety Interlocks',
    description: 'Verifying vehicle restraints and emergency stop systems',
    duration: 1200,
    status: 'pending'
  },
  {
    id: 'data_stream',
    name: 'Data Stream Setup',
    description: 'Initializing Kafka producers and Flink consumers',
    duration: 1500,
    status: 'pending'
  }
];

function PreTestChecks({ onComplete, vehicleVariant }) {
  const [checks, setChecks] = useState(PRE_TEST_CHECKS);
  const [currentCheckIndex, setCurrentCheckIndex] = useState(-1);
  const [logs, setLogs] = useState([]);
  const [allComplete, setAllComplete] = useState(false);

  useEffect(() => {
    // Start running checks automatically
    runChecks();
  }, []);

  const addLog = (message, type = 'info') => {
    const timestamp = new Date().toLocaleTimeString();
    setLogs((prev) => [
      { id: Date.now(), timestamp, message, type },
      ...prev
    ].slice(0, 15)); // Keep last 15 logs
  };

  const runChecks = async () => {
    addLog('Pre-test validation sequence initiated', 'info');
    addLog(`Vehicle: ${vehicleVariant.make} ${vehicleVariant.model} ${vehicleVariant.year}`, 'info');

    for (let i = 0; i < checks.length; i++) {
      setCurrentCheckIndex(i);
      const check = checks[i];

      // Mark as running
      setChecks((prev) =>
        prev.map((c, idx) => (idx === i ? { ...c, status: 'running' } : c))
      );

      addLog(`Starting: ${check.name}`, 'info');

      // Simulate check duration
      await new Promise((resolve) => setTimeout(resolve, check.duration));

      // Mark as complete
      setChecks((prev) =>
        prev.map((c, idx) => (idx === i ? { ...c, status: 'complete' } : c))
      );

      addLog(`✓ ${check.name} - PASSED`, 'success');
    }

    addLog('All pre-test checks completed successfully', 'success');
    addLog('System ready for test execution', 'success');
    setAllComplete(true);

    // Auto-proceed after brief delay
    setTimeout(() => {
      onComplete({ checksCompleted: true });
    }, 2000);
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'complete':
        return '✓';
      case 'running':
        return '⟳';
      case 'pending':
        return '○';
      default:
        return '○';
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'complete':
        return '#00ff88';
      case 'running':
        return '#00d4ff';
      case 'pending':
        return '#4a5568';
      default:
        return '#4a5568';
    }
  };

  const completedCount = checks.filter((c) => c.status === 'complete').length;
  const progress = (completedCount / checks.length) * 100;

  return (
    <div className="pre-test-checks-container">
      <motion.div
        className="checks-header"
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <h2>🔧 Pre-Test Validation</h2>
        <p>Running automated safety and connectivity checks before test execution</p>

        <div className="progress-section">
          <div className="progress-stats">
            <span className="progress-text">
              {completedCount} / {checks.length} Checks Complete
            </span>
            <span className="progress-percent">{Math.round(progress)}%</span>
          </div>
          <div className="progress-bar">
            <motion.div
              className="progress-fill"
              initial={{ width: 0 }}
              animate={{ width: `${progress}%` }}
              transition={{ duration: 0.3 }}
            />
          </div>
        </div>
      </motion.div>

      <div className="checks-content">
        <div className="checks-list">
          <AnimatePresence>
            {checks.map((check, index) => (
              <motion.div
                key={check.id}
                className={`check-item ${check.status}`}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.1 }}
              >
                <div
                  className="check-icon"
                  style={{ color: getStatusColor(check.status) }}
                >
                  {check.status === 'running' ? (
                    <motion.span
                      animate={{ rotate: 360 }}
                      transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
                    >
                      {getStatusIcon(check.status)}
                    </motion.span>
                  ) : (
                    getStatusIcon(check.status)
                  )}
                </div>
                <div className="check-content">
                  <div className="check-name">{check.name}</div>
                  <div className="check-description">{check.description}</div>
                </div>
                {check.status === 'complete' && (
                  <motion.div
                    className="check-badge"
                    initial={{ scale: 0 }}
                    animate={{ scale: 1 }}
                  >
                    PASSED
                  </motion.div>
                )}
                {check.status === 'running' && (
                  <div className="check-badge running">CHECKING...</div>
                )}
              </motion.div>
            ))}
          </AnimatePresence>
        </div>

        <div className="logs-panel">
          <div className="logs-header">
            <h3>📋 System Logs</h3>
            <span className="logs-count">{logs.length} entries</span>
          </div>
          <div className="logs-content">
            <AnimatePresence>
              {logs.map((log) => (
                <motion.div
                  key={log.id}
                  className={`log-entry ${log.type}`}
                  initial={{ opacity: 0, x: 20 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: -20 }}
                >
                  <span className="log-timestamp">{log.timestamp}</span>
                  <span className="log-message">{log.message}</span>
                </motion.div>
              ))}
            </AnimatePresence>
          </div>
        </div>
      </div>

      {allComplete && (
        <motion.div
          className="completion-banner"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <div className="completion-icon">✓</div>
          <div className="completion-text">
            <h3>Pre-Test Validation Complete</h3>
            <p>System ready for test execution. Proceeding to test bench...</p>
          </div>
        </motion.div>
      )}
    </div>
  );
}

export default PreTestChecks;
