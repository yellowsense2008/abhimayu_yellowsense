import React from 'react';
import { motion } from 'framer-motion';

function HelpModal({ onClose }) {
  return (
    <motion.div
      className="modal-overlay"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      onClick={onClose}
    >
      <motion.div
        className="modal-content help-modal"
        initial={{ scale: 0.8, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        exit={{ scale: 0.8, opacity: 0 }}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="modal-header">
          <h2>🎯 Demo Guide - ABS DTC Checker System</h2>
          <button className="modal-close" onClick={onClose}>×</button>
        </div>

        <div className="modal-body">
          <section className="help-section">
            <h3>🚀 Getting Started</h3>
            <p>This is an interactive demo of the Dynamic ABS DTC Checker System for Stellantis factory operations.</p>
            <ul>
              <li><strong>Duration:</strong> 3-5 minutes for complete walkthrough</li>
              <li><strong>Roles:</strong> Switch between Operator, Engineer, and Manager views anytime</li>
              <li><strong>Interactive:</strong> Click through stages, pause test execution, examine charts</li>
            </ul>
          </section>

          <section className="help-section">
            <h3>🔑 VIN-Based Scenarios</h3>
            <p>Enter a VIN starting with these digits to see different test outcomes:</p>
            <div className="vin-scenarios">
              <div className="scenario-card pass">
                <strong>1XXXXXXXXX</strong>
                <p>Jeep Compass - PASS</p>
              </div>
              <div className="scenario-card fail">
                <strong>2XXXXXXXXX</strong>
                <p>Dodge RAM - FAIL (Brake Pressure Drop)</p>
              </div>
              <div className="scenario-card fail">
                <strong>3XXXXXXXXX</strong>
                <p>Fiat 500 - FAIL (Sensor Mismatch)</p>
              </div>
              <div className="scenario-card warning">
                <strong>4XXXXXXXXX</strong>
                <p>Peugeot 3008 - PASS with Warnings</p>
              </div>
            </div>
          </section>

          <section className="help-section">
            <h3>🎬 Demo Flow</h3>
            <ol>
              <li><strong>Login:</strong> Select your role (Operator/Engineer/Manager)</li>
              <li><strong>VIN Input:</strong> Enter a VIN to identify vehicle variant</li>
              <li><strong>Pre-Test Checks:</strong> Automated safety validation (~20-30s)</li>
              <li><strong>Test Execution:</strong> Real-time sensor monitoring (~60-90s)
                <ul>
                  <li>You can <strong>PAUSE</strong> to examine charts in detail</li>
                </ul>
              </li>
              <li><strong>AI Analysis:</strong> Golden Signature comparison (~30-40s)</li>
              <li><strong>Results & Explainability:</strong> SHAP values and root cause (~30-40s)</li>
              <li><strong>Integration:</strong> MES/SAP/Jira updates (~15-20s)</li>
              <li><strong>Dashboard:</strong> Management KPIs and trends</li>
            </ol>
          </section>

          <section className="help-section">
            <h3>💡 Key Features</h3>
            <ul>
              <li><strong>Golden Signature Comparison:</strong> AI compares test data against reference profiles</li>
              <li><strong>Real-time Anomaly Detection:</strong> Apache Flink processes sensor streams</li>
              <li><strong>Explainability (SHAP):</strong> Understand WHY AI detected failures</li>
              <li><strong>Predictive Analytics:</strong> Trend detection across production batches</li>
              <li><strong>Factory Integration:</strong> Seamless MES, SAP, and Jira connectivity</li>
            </ul>
          </section>

          <section className="help-section">
            <h3>🛠️ Technology Stack</h3>
            <div className="tech-badges">
              <span className="tech-badge">Apache Kafka</span>
              <span className="tech-badge">Apache Flink</span>
              <span className="tech-badge">PyTorch</span>
              <span className="tech-badge">React</span>
              <span className="tech-badge">TimescaleDB</span>
              <span className="tech-badge">CAN/UDS</span>
            </div>
          </section>

          <section className="help-section">
            <h3>🎮 Controls</h3>
            <ul>
              <li><strong>Role Switcher:</strong> Top bar - switch views anytime</li>
              <li><strong>Stage Navigation:</strong> Click on stage progress indicators</li>
              <li><strong>Pause/Resume:</strong> Available during test execution</li>
              <li><strong>Reset:</strong> Top-right button to restart demo</li>
            </ul>
          </section>
        </div>

        <div className="modal-footer">
          <button className="btn-primary" onClick={onClose}>
            Got it! Let's Start
          </button>
        </div>
      </motion.div>
    </motion.div>
  );
}

export default HelpModal;
