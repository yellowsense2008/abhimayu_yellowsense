import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

const TECH_STACK = {
  pre_test: [
    { name: 'CAN Bus Interface', status: 'active', icon: '🔌' },
    { name: 'UDS Protocol Stack', status: 'active', icon: '📡' }
  ],
  test_execution: [
    { name: 'Apache Kafka', status: 'streaming', icon: '📊' },
    { name: 'Sensor Array (1000 Hz)', status: 'active', icon: '🎯' },
    { name: 'Real-time Buffers', status: 'active', icon: '💾' }
  ],
  ai_analysis: [
    { name: 'Apache Flink', status: 'processing', icon: '⚡' },
    { name: 'PyTorch Neural Network', status: 'computing', icon: '🧠' },
    { name: 'TimescaleDB', status: 'active', icon: '🗄️' }
  ],
  results: [
    { name: 'SHAP Explainability', status: 'computing', icon: '🔍' },
    { name: 'Feature Analysis Engine', status: 'active', icon: '📈' }
  ],
  integration: [
    { name: 'MES REST API', status: 'syncing', icon: '🔄' },
    { name: 'SAP QM Module', status: 'updating', icon: '📦' },
    { name: 'Jira API', status: 'creating', icon: '🎫' }
  ],
  dashboard: [
    { name: 'WebSocket Server', status: 'streaming', icon: '🌐' },
    { name: 'Analytics Engine', status: 'active', icon: '📊' }
  ]
};

function TechStackIndicator({ currentStage, isProcessing, status }) {
  const [activeTech, setActiveTech] = useState([]);
  const [logs, setLogs] = useState([]);

  useEffect(() => {
    const techForStage = TECH_STACK[currentStage] || [];
    setActiveTech(techForStage);

    // Generate realistic logs
    if (techForStage.length > 0) {
      const newLogs = techForStage.map((tech, index) => ({
        id: Date.now() + index,
        timestamp: new Date().toLocaleTimeString(),
        message: `${tech.name} ${tech.status}`,
        type: 'info'
      }));
      setLogs((prev) => [...newLogs, ...prev].slice(0, 5));
    }
  }, [currentStage]);

  return (
    <div className="tech-stack-indicator">
      <div className="tech-stack-header">
        <h4>🛠️ Active Systems</h4>
      </div>

      <div className="tech-items">
        <AnimatePresence>
          {activeTech.map((tech, index) => (
            <motion.div
              key={tech.name}
              className={`tech-item ${tech.status}`}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: 20 }}
              transition={{ delay: index * 0.1 }}
            >
              <span className="tech-icon">{tech.icon}</span>
              <div className="tech-info">
                <div className="tech-name">{tech.name}</div>
                <div className="tech-status">{tech.status}</div>
              </div>
              <div className="tech-pulse"></div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      <div className="tech-logs">
        <div className="logs-header">System Logs</div>
        <div className="logs-content">
          {logs.map((log) => (
            <motion.div
              key={log.id}
              className="log-entry"
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
            >
              <span className="log-time">{log.timestamp}</span>
              <span className="log-message">{log.message}</span>
            </motion.div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default TechStackIndicator;
