import React, { useState, useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js';
import { SensorDataStream } from '../data/sensorData';

// Register ChartJS components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

function TestExecution({ onComplete, vehicleVariant }) {
  const [isPaused, setIsPaused] = useState(false);
  const [progress, setProgress] = useState(0);
  const [currentPhase, setCurrentPhase] = useState('Acceleration');
  const [wheelSpeedData, setWheelSpeedData] = useState({
    labels: [],
    datasets: []
  });
  const [brakePressureData, setBrakePressureData] = useState({
    labels: [],
    datasets: []
  });
  const [currentValues, setCurrentValues] = useState(null);
  const [isComplete, setIsComplete] = useState(false);

  const streamRef = useRef(null);
  const wheelDataBuffer = useRef({ timestamps: [], fl: [], fr: [], rl: [], rr: [] });
  const brakeDataBuffer = useRef({ timestamps: [], mc: [], fl: [], fr: [], rl: [], rr: [] });

  useEffect(() => {
    // Initialize sensor data stream
    const failureType = vehicleVariant.failureType || 'PASS';
    streamRef.current = new SensorDataStream(vehicleVariant, failureType);

    // Start streaming
    streamRef.current.start((dataPoint, progressValue) => {
      if (dataPoint) {
        updateCharts(dataPoint);
        setProgress(progressValue);
        setCurrentValues(dataPoint);

        // Update phase based on time
        const time = parseFloat(dataPoint.timestamp);
        if (time < 30) setCurrentPhase('Acceleration');
        else if (time < 60) setCurrentPhase('Steady Speed');
        else setCurrentPhase('ABS Emergency Braking');
      } else {
        // Test complete
        setIsComplete(true);
        setTimeout(() => {
          onComplete({ testData: wheelDataBuffer.current });
        }, 2000);
      }
    }, 100); // Update every 100ms

    return () => {
      if (streamRef.current) {
        streamRef.current.stop();
      }
    };
  }, [vehicleVariant, onComplete]);

  const updateCharts = (dataPoint) => {
    const maxPoints = 100; // Show last 100 data points on chart

    // Update wheel speed buffer
    wheelDataBuffer.current.timestamps.push(dataPoint.timestamp);
    wheelDataBuffer.current.fl.push(dataPoint.wheelSpeed.frontLeft);
    wheelDataBuffer.current.fr.push(dataPoint.wheelSpeed.frontRight);
    wheelDataBuffer.current.rl.push(dataPoint.wheelSpeed.rearLeft);
    wheelDataBuffer.current.rr.push(dataPoint.wheelSpeed.rearRight);

    // Keep only last maxPoints
    if (wheelDataBuffer.current.timestamps.length > maxPoints) {
      wheelDataBuffer.current.timestamps.shift();
      wheelDataBuffer.current.fl.shift();
      wheelDataBuffer.current.fr.shift();
      wheelDataBuffer.current.rl.shift();
      wheelDataBuffer.current.rr.shift();
    }

    // Update brake pressure buffer
    brakeDataBuffer.current.timestamps.push(dataPoint.timestamp);
    brakeDataBuffer.current.mc.push(dataPoint.brakePressure.masterCylinder);
    brakeDataBuffer.current.fl.push(dataPoint.brakePressure.frontLeft);
    brakeDataBuffer.current.fr.push(dataPoint.brakePressure.frontRight);
    brakeDataBuffer.current.rl.push(dataPoint.brakePressure.rearLeft);
    brakeDataBuffer.current.rr.push(dataPoint.brakePressure.rearRight);

    if (brakeDataBuffer.current.timestamps.length > maxPoints) {
      brakeDataBuffer.current.timestamps.shift();
      brakeDataBuffer.current.mc.shift();
      brakeDataBuffer.current.fl.shift();
      brakeDataBuffer.current.fr.shift();
      brakeDataBuffer.current.rl.shift();
      brakeDataBuffer.current.rr.shift();
    }

    // Update chart data
    setWheelSpeedData({
      labels: wheelDataBuffer.current.timestamps,
      datasets: [
        {
          label: 'Front Left',
          data: wheelDataBuffer.current.fl,
          borderColor: '#00d4ff',
          backgroundColor: 'rgba(0, 212, 255, 0.1)',
          borderWidth: 2,
          pointRadius: 0,
          tension: 0.4
        },
        {
          label: 'Front Right',
          data: wheelDataBuffer.current.fr,
          borderColor: '#00ff88',
          backgroundColor: 'rgba(0, 255, 136, 0.1)',
          borderWidth: 2,
          pointRadius: 0,
          tension: 0.4
        },
        {
          label: 'Rear Left',
          data: wheelDataBuffer.current.rl,
          borderColor: '#ffaa00',
          backgroundColor: 'rgba(255, 170, 0, 0.1)',
          borderWidth: 2,
          pointRadius: 0,
          tension: 0.4
        },
        {
          label: 'Rear Right',
          data: wheelDataBuffer.current.rr,
          borderColor: '#ff3366',
          backgroundColor: 'rgba(255, 51, 102, 0.1)',
          borderWidth: 2,
          pointRadius: 0,
          tension: 0.4
        }
      ]
    });

    setBrakePressureData({
      labels: brakeDataBuffer.current.timestamps,
      datasets: [
        {
          label: 'Master Cylinder',
          data: brakeDataBuffer.current.mc,
          borderColor: '#ffffff',
          backgroundColor: 'rgba(255, 255, 255, 0.1)',
          borderWidth: 3,
          pointRadius: 0,
          tension: 0.4
        },
        {
          label: 'Front Left',
          data: brakeDataBuffer.current.fl,
          borderColor: '#00d4ff',
          backgroundColor: 'rgba(0, 212, 255, 0.1)',
          borderWidth: 2,
          pointRadius: 0,
          tension: 0.4
        },
        {
          label: 'Front Right',
          data: brakeDataBuffer.current.fr,
          borderColor: '#00ff88',
          backgroundColor: 'rgba(0, 255, 136, 0.1)',
          borderWidth: 2,
          pointRadius: 0,
          tension: 0.4
        }
      ]
    });
  };

  const handlePauseResume = () => {
    if (streamRef.current) {
      if (isPaused) {
        streamRef.current.resume();
      } else {
        streamRef.current.pause();
      }
      setIsPaused(!isPaused);
    }
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    animation: false,
    interaction: {
      mode: 'index',
      intersect: false
    },
    plugins: {
      legend: {
        display: true,
        position: 'top',
        labels: {
          color: '#e0e0e0',
          font: { size: 11 }
        }
      },
      tooltip: {
        enabled: true,
        backgroundColor: 'rgba(0, 0, 0, 0.8)',
        titleColor: '#fff',
        bodyColor: '#fff'
      }
    },
    scales: {
      x: {
        display: true,
        title: {
          display: true,
          text: 'Time (seconds)',
          color: '#e0e0e0'
        },
        ticks: { color: '#a0a0a0' },
        grid: { color: 'rgba(255, 255, 255, 0.1)' }
      },
      y: {
        display: true,
        ticks: { color: '#a0a0a0' },
        grid: { color: 'rgba(255, 255, 255, 0.1)' }
      }
    }
  };

  return (
    <div className="test-execution-container">
      <div className="test-header">
        <div className="test-title">
          <h2>🚗 Test Execution in Progress</h2>
          <p>Real-time sensor data streaming via Apache Kafka</p>
        </div>

        <div className="test-controls">
          <button
            className={`control-button ${isPaused ? 'resume' : 'pause'}`}
            onClick={handlePauseResume}
            disabled={isComplete}
          >
            {isPaused ? '▶ Resume' : '⏸ Pause'}
          </button>
        </div>
      </div>

      <div className="test-progress-section">
        <div className="progress-header">
          <span className="progress-label">Test Progress</span>
          <span className="progress-value">{Math.round(progress * 100)}%</span>
        </div>
        <div className="progress-bar">
          <motion.div
            className="progress-fill"
            animate={{ width: `${progress * 100}%` }}
            transition={{ duration: 0.1 }}
          />
        </div>
        <div className="progress-phases">
          <span className={currentPhase === 'Acceleration' ? 'active' : ''}>Acceleration</span>
          <span className={currentPhase === 'Steady Speed' ? 'active' : ''}>Steady Speed</span>
          <span className={currentPhase === 'ABS Emergency Braking' ? 'active' : ''}>
            ABS Emergency Braking
          </span>
        </div>
      </div>

      {currentValues && (
        <div className="live-values-grid">
          <div className="value-card">
            <div className="value-label">Front Left</div>
            <div className="value-number">
              {currentValues.wheelSpeed.frontLeft.toFixed(1)}
              <span className="value-unit">km/h</span>
            </div>
          </div>
          <div className="value-card">
            <div className="value-label">Front Right</div>
            <div className="value-number">
              {currentValues.wheelSpeed.frontRight.toFixed(1)}
              <span className="value-unit">km/h</span>
            </div>
          </div>
          <div className="value-card">
            <div className="value-label">Rear Left</div>
            <div className="value-number">
              {currentValues.wheelSpeed.rearLeft.toFixed(1)}
              <span className="value-unit">km/h</span>
            </div>
          </div>
          <div className="value-card">
            <div className="value-label">Rear Right</div>
            <div className="value-number">
              {currentValues.wheelSpeed.rearRight.toFixed(1)}
              <span className="value-unit">km/h</span>
            </div>
          </div>
          <div className="value-card pressure">
            <div className="value-label">Master Cylinder</div>
            <div className="value-number">
              {currentValues.brakePressure.masterCylinder.toFixed(1)}
              <span className="value-unit">bar</span>
            </div>
          </div>
        </div>
      )}

      <div className="charts-grid">
        <div className="chart-container">
          <h3>📊 Wheel Speed Monitoring (km/h)</h3>
          <div className="chart-wrapper">
            <Line data={wheelSpeedData} options={{ ...chartOptions, scales: { ...chartOptions.scales, y: { ...chartOptions.scales.y, title: { display: true, text: 'Speed (km/h)', color: '#e0e0e0' } } } }} />
          </div>
        </div>

        <div className="chart-container">
          <h3>📊 Brake Pressure Monitoring (bar)</h3>
          <div className="chart-wrapper">
            <Line data={brakePressureData} options={{ ...chartOptions, scales: { ...chartOptions.scales, y: { ...chartOptions.scales.y, title: { display: true, text: 'Pressure (bar)', color: '#e0e0e0' } } } }} />
          </div>
        </div>
      </div>

      {isComplete && (
        <motion.div
          className="completion-banner"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <div className="completion-icon">✓</div>
          <div className="completion-text">
            <h3>Test Execution Complete</h3>
            <p>Proceeding to AI analysis and golden signature comparison...</p>
          </div>
        </motion.div>
      )}

      {isPaused && (
        <div className="paused-overlay">
          <div className="paused-badge">⏸ PAUSED</div>
          <p>Examine charts in detail. Click Resume to continue.</p>
        </div>
      )}
    </div>
  );
}

export default TestExecution;
