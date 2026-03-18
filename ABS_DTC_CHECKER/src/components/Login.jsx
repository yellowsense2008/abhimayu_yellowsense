import React from 'react';
import { motion } from 'framer-motion';

const ROLES = [
  {
    id: 'operator',
    name: 'Operator',
    icon: '👷',
    description: 'Execute and monitor ABS tests on the production line',
    responsibilities: [
      'Load vehicles onto test bench',
      'Monitor real-time sensor data',
      'Handle test execution controls',
      'Report immediate issues'
    ],
    color: '#00d4ff'
  },
  {
    id: 'engineer',
    name: 'Quality Engineer',
    icon: '🔧',
    description: 'Analyze failures and validate AI decisions',
    responsibilities: [
      'Review failed test results',
      'Analyze root cause using SHAP values',
      'Override AI decisions when needed',
      'Calibrate golden signatures'
    ],
    color: '#00ff88'
  },
  {
    id: 'manager',
    name: 'Production Manager',
    icon: '📊',
    description: 'Monitor KPIs and production metrics',
    responsibilities: [
      'Track production throughput',
      'Monitor pass/fail rates',
      'Identify systemic issues',
      'Generate compliance reports'
    ],
    color: '#ffaa00'
  }
];

function Login({ onRoleSelect }) {
  return (
    <div className="login-container">
      <motion.div
        className="login-hero"
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
      >
        <div className="hero-icon">⚡</div>
        <h1>Dynamic ABS DTC Checker System</h1>
        <p className="hero-subtitle">
          AI-Powered Automotive Testing Platform for Stellantis Factory
        </p>
        <div className="hero-stats">
          <div className="stat-item">
            <div className="stat-value">3x</div>
            <div className="stat-label">Faster Testing</div>
          </div>
          <div className="stat-item">
            <div className="stat-value">99%+</div>
            <div className="stat-label">Detection Accuracy</div>
          </div>
          <div className="stat-item">
            <div className="stat-value">24/7</div>
            <div className="stat-label">Operation</div>
          </div>
        </div>
      </motion.div>

      <motion.div
        className="role-selection"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.3, duration: 0.6 }}
      >
        <h2>Select Your Role to Continue</h2>
        <div className="role-cards">
          {ROLES.map((role, index) => (
            <motion.div
              key={role.id}
              className="role-card"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.4 + index * 0.15 }}
              whileHover={{ scale: 1.03, y: -5 }}
              whileTap={{ scale: 0.98 }}
              onClick={() => onRoleSelect(role.id)}
              style={{ borderTopColor: role.color }}
            >
              <div className="role-card-icon" style={{ color: role.color }}>
                {role.icon}
              </div>
              <h3>{role.name}</h3>
              <p className="role-card-desc">{role.description}</p>
              <div className="role-card-responsibilities">
                <h4>Key Responsibilities:</h4>
                <ul>
                  {role.responsibilities.map((resp, i) => (
                    <li key={i}>{resp}</li>
                  ))}
                </ul>
              </div>
              <button className="role-card-button" style={{ backgroundColor: role.color }}>
                Login as {role.name}
              </button>
            </motion.div>
          ))}
        </div>
      </motion.div>

      <motion.div
        className="login-footer"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.8 }}
      >
        <p>
          <strong>Note:</strong> This is an interactive demo. You can switch roles anytime during the session.
        </p>
      </motion.div>
    </div>
  );
}

export default Login;
