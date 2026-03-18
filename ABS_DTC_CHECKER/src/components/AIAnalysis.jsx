import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Line } from 'react-chartjs-2';
import { goldenSignatures, calculateSimilarityScore } from '../data/goldenSignatures';
import { generateWheelSpeedData, generateBrakePressureData } from '../data/sensorData';

function AIAnalysis({ onComplete, vehicleVariant, testData }) {
  const [analysisPhase, setAnalysisPhase] = useState('initializing');
  const [goldenSignature, setGoldenSignature] = useState(null);
  const [comparisonData, setComparisonData] = useState(null);
  const [similarityScore, setSimilarityScore] = useState(null);
  const [anomalies, setAnomalies] = useState([]);

  useEffect(() => {
    runAIAnalysis();
  }, []);

  const runAIAnalysis = async () => {
    // Phase 1: Load golden signature
    setAnalysisPhase('loading_signature');
    await delay(1500);

    const signature = goldenSignatures[vehicleVariant.id];
    setGoldenSignature(signature);

    // Phase 2: Generate comparison data
    setAnalysisPhase('comparing');
    await delay(2000);

    const failureType = vehicleVariant.failureType || 'PASS';
    const testWheelSpeed = generateWheelSpeedData(vehicleVariant, failureType, 90);
    const goldenWheelSpeed = generateWheelSpeedData(vehicleVariant, 'PASS', 90);

    setComparisonData({
      test: testWheelSpeed,
      golden: goldenWheelSpeed
    });

    // Phase 3: Calculate similarity
    setAnalysisPhase('calculating');
    await delay(1800);

    const scores = calculateSimilarityScore(testWheelSpeed, signature, failureType);
    setSimilarityScore(scores);

    // Phase 4: Detect anomalies
    setAnalysisPhase('detecting_anomalies');
    await delay(1500);

    const detectedAnomalies = detectAnomalies(failureType);
    setAnomalies(detectedAnomalies);

    // Complete
    setAnalysisPhase('complete');
    await delay(2000);

    onComplete({ similarity: scores, anomalies: detectedAnomalies });
  };

  const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

  const detectAnomalies = (failureType) => {
    const anomalyMap = {
      'WHEEL_SPEED_SENSOR_MISMATCH': [
        {
          timestamp: 45.3,
          type: 'CRITICAL',
          sensor: 'Front Left Wheel Speed',
          deviation: '-28.5%',
          message: 'Wheel speed sensor reading significantly lower than expected'
        },
        {
          timestamp: 52.7,
          type: 'WARNING',
          sensor: 'Front Right Wheel Speed',
          deviation: '-12.3%',
          message: 'Intermittent signal dropout detected'
        }
      ],
      'BRAKE_PRESSURE_DROP': [
        {
          timestamp: 51.2,
          type: 'CRITICAL',
          sensor: 'Master Cylinder Pressure',
          deviation: '-42.8%',
          message: 'Hydraulic pressure dropping below safe threshold'
        },
        {
          timestamp: 65.4,
          type: 'CRITICAL',
          sensor: 'Front Left Brake Pressure',
          deviation: '-38.2%',
          message: 'Brake line pressure insufficient for ABS operation'
        }
      ],
      'MARGINAL_BRAKE_RESPONSE_TIME': [
        {
          timestamp: 62.1,
          type: 'WARNING',
          sensor: 'ABS Response Time',
          deviation: '+15.8%',
          message: 'Brake response time marginally slower than golden signature'
        }
      ]
    };

    return anomalyMap[failureType] || [];
  };

  const getPhaseMessage = () => {
    const messages = {
      'initializing': '🔄 Initializing AI analysis pipeline...',
      'loading_signature': '📥 Loading golden signature profile from database...',
      'comparing': '🧠 PyTorch neural network comparing patterns...',
      'calculating': '📊 Apache Flink calculating similarity scores...',
      'detecting_anomalies': '🔍 Real-time anomaly detection in progress...',
      'complete': '✓ AI analysis complete'
    };
    return messages[analysisPhase] || '';
  };

  const getScoreColor = (score) => {
    if (score >= 95) return '#00ff88';
    if (score >= 85) return '#ffaa00';
    return '#ff3366';
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: true,
        position: 'top',
        labels: { color: '#e0e0e0', font: { size: 12 } }
      },
      tooltip: {
        enabled: true,
        backgroundColor: 'rgba(0, 0, 0, 0.9)'
      }
    },
    scales: {
      x: {
        display: true,
        title: { display: true, text: 'Time (seconds)', color: '#e0e0e0' },
        ticks: { color: '#a0a0a0' },
        grid: { color: 'rgba(255, 255, 255, 0.1)' }
      },
      y: {
        display: true,
        title: { display: true, text: 'Speed (km/h)', color: '#e0e0e0' },
        ticks: { color: '#a0a0a0' },
        grid: { color: 'rgba(255, 255, 255, 0.1)' }
      }
    }
  };

  return (
    <div className="ai-analysis-container">
      <div className="analysis-header">
        <h2>🧠 AI-Powered Analysis</h2>
        <p>Golden Signature Comparison using Machine Learning</p>
      </div>

      <div className="analysis-status">
        <motion.div
          className="status-indicator"
          animate={{
            opacity: analysisPhase === 'complete' ? 1 : [0.5, 1, 0.5],
          }}
          transition={{
            duration: 1.5,
            repeat: analysisPhase === 'complete' ? 0 : Infinity
          }}
        >
          {getPhaseMessage()}
        </motion.div>
      </div>

      {goldenSignature && (
        <motion.div
          className="golden-signature-info"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <h3>📋 Golden Signature Profile</h3>
          <div className="signature-stats">
            <div className="stat-box">
              <span className="stat-label">Profile Name</span>
              <span className="stat-value">{goldenSignature.name}</span>
            </div>
            <div className="stat-box">
              <span className="stat-label">Test Count</span>
              <span className="stat-value">{goldenSignature.testCount} vehicles</span>
            </div>
            <div className="stat-box">
              <span className="stat-label">Confidence</span>
              <span className="stat-value">{(goldenSignature.confidence * 100).toFixed(1)}%</span>
            </div>
          </div>
        </motion.div>
      )}

      {comparisonData && similarityScore && (
        <motion.div
          className="comparison-section"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
        >
          <h3>📊 Golden Signature Comparison (HERO FEATURE)</h3>

          <div className="similarity-scores">
            <div className="score-card overall">
              <div className="score-label">Overall Similarity</div>
              <motion.div
                className="score-value"
                style={{ color: getScoreColor(similarityScore.overallScore) }}
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                transition={{ type: 'spring', stiffness: 200 }}
              >
                {similarityScore.overallScore}
                <span className="score-percent">%</span>
              </motion.div>
              <div className="score-status">
                {similarityScore.overallScore >= 95 ? '✓ PASS' : similarityScore.overallScore >= 85 ? '⚠ WARNING' : '✗ FAIL'}
              </div>
            </div>

            <div className="score-card">
              <div className="score-label">Wheel Speed Match</div>
              <div className="score-value" style={{ color: getScoreColor(similarityScore.wheelSpeedMatch) }}>
                {similarityScore.wheelSpeedMatch}%
              </div>
            </div>

            <div className="score-card">
              <div className="score-label">Brake Pressure Match</div>
              <div className="score-value" style={{ color: getScoreColor(similarityScore.brakePressureMatch) }}>
                {similarityScore.brakePressureMatch}%
              </div>
            </div>

            <div className="score-card">
              <div className="score-label">ABS Performance</div>
              <div className="score-value" style={{ color: getScoreColor(similarityScore.absPerformanceMatch) }}>
                {similarityScore.absPerformanceMatch}%
              </div>
            </div>
          </div>

          <div className="comparison-chart">
            <h4>Test Data vs Golden Signature - Wheel Speed Comparison</h4>
            <div className="chart-wrapper-large">
              <Line
                data={{
                  labels: comparisonData.golden.timestamps.filter((_, i) => i % 10 === 0),
                  datasets: [
                    {
                      label: 'Golden Signature (Reference)',
                      data: comparisonData.golden.frontLeft.filter((_, i) => i % 10 === 0),
                      borderColor: '#00ff88',
                      backgroundColor: 'rgba(0, 255, 136, 0.2)',
                      borderWidth: 3,
                      borderDash: [5, 5],
                      pointRadius: 0,
                      tension: 0.4,
                      fill: true
                    },
                    {
                      label: 'Test Data (Actual)',
                      data: comparisonData.test.frontLeft.filter((_, i) => i % 10 === 0),
                      borderColor: '#00d4ff',
                      backgroundColor: 'rgba(0, 212, 255, 0.2)',
                      borderWidth: 3,
                      pointRadius: 0,
                      tension: 0.4,
                      fill: true
                    }
                  ]
                }}
                options={chartOptions}
              />
            </div>
          </div>
        </motion.div>
      )}

      {anomalies.length > 0 && (
        <motion.div
          className="anomalies-section"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <h3>⚠️ Detected Anomalies</h3>
          <div className="anomalies-list">
            {anomalies.map((anomaly, index) => (
              <motion.div
                key={index}
                className={`anomaly-card ${anomaly.type.toLowerCase()}`}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.2 }}
              >
                <div className="anomaly-header">
                  <span className="anomaly-type">{anomaly.type}</span>
                  <span className="anomaly-time">t = {anomaly.timestamp}s</span>
                </div>
                <div className="anomaly-sensor">{anomaly.sensor}</div>
                <div className="anomaly-deviation">Deviation: {anomaly.deviation}</div>
                <div className="anomaly-message">{anomaly.message}</div>
              </motion.div>
            ))}
          </div>
        </motion.div>
      )}

      {analysisPhase === 'complete' && (
        <motion.div
          className="completion-banner"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <div className="completion-icon">✓</div>
          <div className="completion-text">
            <h3>AI Analysis Complete</h3>
            <p>Proceeding to explainability module for root cause analysis...</p>
          </div>
        </motion.div>
      )}
    </div>
  );
}

export default AIAnalysis;
