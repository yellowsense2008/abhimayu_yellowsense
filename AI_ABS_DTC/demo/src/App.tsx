import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { useEffect } from 'react';
import Layout from './components/Layout';
import Dashboard from './components/Dashboard';
import LSTMGearSequence from './components/LSTMGearSequence';
import TransformerSensor from './components/TransformerSensor';
import NLPDTCAnalysis from './components/NLPDTCAnalysis';
import RLOrchestration from './components/RLOrchestration';
import VINOCRReader from './components/VINOCRReader';
import ComplianceTraceability from './components/ComplianceTraceability';
import CANDiagnostics from './components/CANDiagnostics';
import { useSimulationStore } from './store/simulation-store';

function App() {
  const { isRunning, updateSimulation } = useSimulationStore();

  // Main simulation loop
  useEffect(() => {
    if (!isRunning) return;

    const interval = setInterval(() => {
      // Simulate driving scenario - this would be controlled by test sequence in real app
      const time = Date.now() / 1000;
      const throttle = Math.sin(time * 0.3) * 0.5 + 0.5;
      const brake = Math.max(0, Math.sin(time * 0.2) * 0.7);
      const gear = Math.min(6, Math.floor(time / 10) % 6 + 1);

      updateSimulation(throttle, brake, gear);
    }, 50); // 20Hz update rate

    return () => clearInterval(interval);
  }, [isRunning, updateSimulation]);

  return (
    <Router>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Dashboard />} />
          <Route path="lstm" element={<LSTMGearSequence />} />
          <Route path="transformer" element={<TransformerSensor />} />
          <Route path="nlp" element={<NLPDTCAnalysis />} />
          <Route path="rl" element={<RLOrchestration />} />
          <Route path="ocr" element={<VINOCRReader />} />
          <Route path="compliance" element={<ComplianceTraceability />} />
          <Route path="can" element={<CANDiagnostics />} />
        </Route>
      </Routes>
    </Router>
  );
}

export default App;
