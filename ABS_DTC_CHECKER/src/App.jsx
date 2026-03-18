import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import './App.css';

// Import components (will be created)
import RoleSwitcher from './components/RoleSwitcher';
import HelpModal from './components/HelpModal';
import TechStackIndicator from './components/TechStackIndicator';
import Login from './components/Login';
import VINInput from './components/VINInput';
import PreTestChecks from './components/PreTestChecks';
import TestExecution from './components/TestExecution';
import AIAnalysis from './components/AIAnalysis';
import ResultsExplainability from './components/ResultsExplainability';
import IntegrationActions from './components/IntegrationActions';
import ManagementDashboard from './components/ManagementDashboard';

// Import data
import { decodeVIN } from './data/vehicleVariants';
import { getScenarioDTCs } from './data/dtcCodes';

// Stage definitions
const STAGES = {
  LOGIN: 'login',
  VIN_INPUT: 'vin_input',
  PRE_TEST: 'pre_test',
  TEST_EXECUTION: 'test_execution',
  AI_ANALYSIS: 'ai_analysis',
  RESULTS: 'results',
  INTEGRATION: 'integration',
  DASHBOARD: 'dashboard'
};

// Narration text for each stage
const NARRATION = {
  [STAGES.LOGIN]: 'Welcome to the Dynamic ABS DTC Checker System. Select your role to begin.',
  [STAGES.VIN_INPUT]: 'Enter the Vehicle Identification Number (VIN) to automatically identify the vehicle variant and load the appropriate test configuration and golden signature profile.',
  [STAGES.PRE_TEST]: 'Running automated pre-test safety checks. Validating sensor connectivity, CAN bus communication, hydraulic system pressure, and roller dynamometer calibration.',
  [STAGES.TEST_EXECUTION]: 'Test execution in progress. Real-time sensor data streaming via Apache Kafka. Monitoring wheel speeds, brake pressures, and ABS activation patterns across multi-gear sequences.',
  [STAGES.AI_ANALYSIS]: 'AI-powered analysis in progress. Comparing test data against golden signature using PyTorch neural networks. Apache Flink processing time-series anomaly detection in real-time.',
  [STAGES.RESULTS]: 'Explainability module generating SHAP values to identify root cause. Advanced feature importance analysis reveals exact deviations from expected behavior patterns.',
  [STAGES.INTEGRATION]: 'Integrating test results with factory systems. Updating MES production status, creating SAP quality notifications, and generating Jira tickets for failed tests.',
  [STAGES.DASHBOARD]: 'Management dashboard displaying real-time KPIs, production metrics, and trend analysis. Complete audit trail maintained for regulatory compliance.'
};

function App() {
  // Core state
  const [currentStage, setCurrentStage] = useState(STAGES.LOGIN);
  const [currentRole, setCurrentRole] = useState(null);
  const [showHelp, setShowHelp] = useState(false);

  // Vehicle and test data
  const [vinNumber, setVinNumber] = useState('');
  const [vehicleVariant, setVehicleVariant] = useState(null);
  const [testData, setTestData] = useState(null);
  const [testResults, setTestResults] = useState(null);
  const [dtcCodes, setDtcCodes] = useState([]);

  // UI state
  const [isProcessing, setIsProcessing] = useState(false);
  const [processingStatus, setProcessingStatus] = useState('');

  // Handle role selection
  const handleRoleSelect = (role) => {
    setCurrentRole(role);
    setCurrentStage(STAGES.VIN_INPUT);
  };

  // Handle VIN submission
  const handleVINSubmit = (vin) => {
    setVinNumber(vin);
    const variant = decodeVIN(vin);
    setVehicleVariant(variant);

    // Get DTC codes for this scenario
    const codes = getScenarioDTCs(variant.failureType || 'PASS');
    setDtcCodes(codes);

    // Move to pre-test checks
    setTimeout(() => {
      setCurrentStage(STAGES.PRE_TEST);
    }, 500);
  };

  // Handle stage progression
  const handleStageComplete = (stageData) => {
    const stageOrder = Object.values(STAGES);
    const currentIndex = stageOrder.indexOf(currentStage);

    // Store stage-specific data
    if (currentStage === STAGES.TEST_EXECUTION) {
      setTestData(stageData);
    } else if (currentStage === STAGES.AI_ANALYSIS) {
      setTestResults(stageData);
    }

    // Move to next stage
    if (currentIndex < stageOrder.length - 1) {
      setTimeout(() => {
        setCurrentStage(stageOrder[currentIndex + 1]);
      }, 300);
    }
  };

  // Manual stage navigation (for demo purposes)
  const navigateToStage = (stage) => {
    setCurrentStage(stage);
  };

  // Reset demo
  const resetDemo = () => {
    setCurrentStage(STAGES.LOGIN);
    setCurrentRole(null);
    setVinNumber('');
    setVehicleVariant(null);
    setTestData(null);
    setTestResults(null);
    setDtcCodes([]);
  };

  // Render current stage component
  const renderStage = () => {
    const stageProps = {
      onComplete: handleStageComplete,
      vehicleVariant,
      testData,
      testResults,
      dtcCodes,
      currentRole
    };

    switch (currentStage) {
      case STAGES.LOGIN:
        return <Login onRoleSelect={handleRoleSelect} />;

      case STAGES.VIN_INPUT:
        return <VINInput onSubmit={handleVINSubmit} />;

      case STAGES.PRE_TEST:
        return <PreTestChecks {...stageProps} />;

      case STAGES.TEST_EXECUTION:
        return <TestExecution {...stageProps} />;

      case STAGES.AI_ANALYSIS:
        return <AIAnalysis {...stageProps} />;

      case STAGES.RESULTS:
        return <ResultsExplainability {...stageProps} />;

      case STAGES.INTEGRATION:
        return <IntegrationActions {...stageProps} />;

      case STAGES.DASHBOARD:
        return <ManagementDashboard {...stageProps} />;

      default:
        return <Login onRoleSelect={handleRoleSelect} />;
    }
  };

  return (
    <div className="app">
      {/* Header */}
      <header className="app-header">
        <div className="header-left">
          <div className="logo">
            <div className="logo-icon">⚡</div>
            <div className="logo-text">
              <h1>ABS DTC CHECKER</h1>
              <p>Dynamic Testing System</p>
            </div>
          </div>
        </div>

        <div className="header-center">
          {vehicleVariant && (
            <div className="vehicle-info">
              <span className="vehicle-badge">
                {vehicleVariant.make} {vehicleVariant.model} {vehicleVariant.year}
              </span>
              <span className="vin-display">VIN: {vinNumber}</span>
            </div>
          )}
        </div>

        <div className="header-right">
          <button className="help-button" onClick={() => setShowHelp(true)}>
            ?
          </button>
          {currentRole && (
            <button className="reset-button" onClick={resetDemo}>
              ↻ Reset
            </button>
          )}
        </div>
      </header>

      {/* Role Switcher - only show after login */}
      {currentRole && (
        <RoleSwitcher
          currentRole={currentRole}
          onRoleChange={setCurrentRole}
        />
      )}

      {/* Stage Progress Indicator */}
      {currentRole && (
        <div className="stage-progress">
          {Object.entries(STAGES).map(([key, stage], index) => (
            <div
              key={stage}
              className={`stage-indicator ${currentStage === stage ? 'active' : ''} ${
                Object.values(STAGES).indexOf(currentStage) > index ? 'completed' : ''
              }`}
              onClick={() => currentRole && navigateToStage(stage)}
            >
              <div className="stage-dot">{index + 1}</div>
              <div className="stage-label">{stage.replace('_', ' ')}</div>
            </div>
          ))}
        </div>
      )}

      {/* Narration Bar */}
      {currentRole && (
        <div className="narration-bar">
          <div className="narration-icon">💬</div>
          <div className="narration-text">
            {NARRATION[currentStage]}
          </div>
        </div>
      )}

      {/* Main Content Area */}
      <main className="app-main">
        <AnimatePresence mode="wait">
          <motion.div
            key={currentStage}
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.3 }}
            className="stage-container"
          >
            {renderStage()}
          </motion.div>
        </AnimatePresence>
      </main>

      {/* Tech Stack Indicator - shows processing status */}
      {currentStage !== STAGES.LOGIN && (
        <TechStackIndicator
          currentStage={currentStage}
          isProcessing={isProcessing}
          status={processingStatus}
        />
      )}

      {/* Help Modal */}
      {showHelp && <HelpModal onClose={() => setShowHelp(false)} />}

      {/* Footer */}
      <footer className="app-footer">
        <div className="footer-content">
          <span>© 2024 Stellantis - Dynamic ABS DTC Checker System</span>
          <span className="footer-status">
            {currentRole ? `Logged in as: ${currentRole}` : 'Not logged in'}
          </span>
        </div>
      </footer>
    </div>
  );
}

export default App;
