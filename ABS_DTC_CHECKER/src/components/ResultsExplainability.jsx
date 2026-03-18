import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Bar } from 'react-chartjs-2';
import { BarElement } from 'chart.js';
import { Chart as ChartJS } from 'chart.js';
import { generateSHAPValues } from '../data/goldenSignatures';
import { dtcCodes, getScenarioDTCs } from '../data/dtcCodes';

ChartJS.register(BarElement);

function ResultsExplainability({ onComplete, vehicleVariant, testResults, dtcCodes: activeDTCs }) {
  const [shapValues, setShapValues] = useState([]);
  const [rootCause, setRootCause] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [finalVerdict, setFinalVerdict] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(true);

  useEffect(() => {
    runExplainability();
  }, []);

  const runExplainability = async () => {
    await delay(1500);

    // Generate SHAP values
    const failureType = vehicleVariant.failureType || 'PASS';
    const shap = generateSHAPValues(null, null, failureType);
    setShapValues(shap);

    await delay(1500);

    // Determine root cause
    const cause = determineRootCause(failureType, activeDTCs);
    setRootCause(cause);

    await delay(1000);

    // Generate recommendations
    const recs = generateRecommendations(failureType);
    setRecommendations(recs);

    await delay(1000);

    // Final verdict
    const verdict = {
      result: vehicleVariant.expectedResult,
      confidence: testResults?.similarity?.overallScore || 100,
      decision: vehicleVariant.expectedResult === 'PASS' ? 'APPROVED' : vehicleVariant.expectedResult === 'PASS_WITH_WARNINGS' ? 'CONDITIONAL_APPROVAL' : 'REJECTED'
    };
    setFinalVerdict(verdict);

    setIsAnalyzing(false);

    await delay(2000);
    onComplete({ verdict, rootCause, recommendations });
  };

  const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

  const determineRootCause = (failureType, dtcList) => {
    const causes = {
      'WHEEL_SPEED_SENSOR_MISMATCH': {
        title: 'Wheel Speed Sensor Malfunction',
        description: 'Front Left wheel speed sensor providing inconsistent readings',
        technicalDetails: [
          'Sensor output voltage 28.5% below expected range',
          'Signal intermittency detected during high-speed phase',
          'Tone ring air gap may be excessive (>1.5mm)',
          'Possible wiring harness damage or connector corrosion'
        ],
        affectedDTCs: dtcList.map(code => dtcCodes[code]).filter(Boolean),
        severity: 'CRITICAL',
        category: 'Sensor Hardware'
      },
      'BRAKE_PRESSURE_DROP': {
        title: 'Hydraulic Pressure Loss',
        description: 'Master cylinder pressure dropping below safe operating threshold',
        technicalDetails: [
          'Pressure decay rate: 2.8 bar/second (normal: <0.5 bar/s)',
          'Master cylinder output 42.8% below golden signature',
          'Likely brake fluid leak in hydraulic circuit',
          'ABS pump unable to maintain adequate pressure for modulation'
        ],
        affectedDTCs: dtcList.map(code => dtcCodes[code]).filter(Boolean),
        severity: 'CRITICAL',
        category: 'Hydraulic System'
      },
      'MARGINAL_BRAKE_RESPONSE_TIME': {
        title: 'Marginal Brake Response Time',
        description: 'ABS response time slightly elevated but within acceptable limits',
        technicalDetails: [
          'Response time: 0.23s (golden signature: 0.19s, limit: 0.25s)',
          'Pressure rise rate: 425 bar/s (golden: 460 bar/s)',
          'All critical metrics within tolerance bands',
          'Performance acceptable but monitoring recommended'
        ],
        affectedDTCs: dtcList.map(code => dtcCodes[code]).filter(Boolean),
        severity: 'WARNING',
        category: 'Performance'
      }
    };

    return causes[failureType] || {
      title: 'No Issues Detected',
      description: 'All systems operating within normal parameters',
      technicalDetails: [
        'All sensor readings within golden signature tolerance',
        'ABS performance metrics meet or exceed specifications',
        'No diagnostic trouble codes detected',
        'Vehicle approved for delivery'
      ],
      affectedDTCs: [],
      severity: 'PASS',
      category: 'System Health'
    };
  };

  const generateRecommendations = (failureType) => {
    const recommendationsMap = {
      'WHEEL_SPEED_SENSOR_MISMATCH': [
        { priority: 'HIGH', action: 'Replace Front Left wheel speed sensor', estimatedTime: '15 min' },
        { priority: 'HIGH', action: 'Inspect wiring harness for damage/corrosion', estimatedTime: '20 min' },
        { priority: 'MEDIUM', action: 'Verify tone ring condition and air gap', estimatedTime: '10 min' },
        { priority: 'HIGH', action: 'Re-test after repairs to validate fix', estimatedTime: '10 min' }
      ],
      'BRAKE_PRESSURE_DROP': [
        { priority: 'CRITICAL', action: 'Inspect brake system for fluid leaks', estimatedTime: '30 min' },
        { priority: 'CRITICAL', action: 'Check master cylinder condition', estimatedTime: '25 min' },
        { priority: 'HIGH', action: 'Verify brake line integrity and connections', estimatedTime: '20 min' },
        { priority: 'MEDIUM', action: 'Test hydraulic accumulator pressure', estimatedTime: '15 min' },
        { priority: 'CRITICAL', action: 'Re-test after repairs - DO NOT DELIVER', estimatedTime: '10 min' }
      ],
      'MARGINAL_BRAKE_RESPONSE_TIME': [
        { priority: 'MEDIUM', action: 'Monitor performance in next production batch', estimatedTime: 'N/A' },
        { priority: 'LOW', action: 'Check brake fluid condition and level', estimatedTime: '5 min' },
        { priority: 'LOW', action: 'Verify hydraulic system for air bubbles', estimatedTime: '15 min' },
        { priority: 'MEDIUM', action: 'Re-test in 30 days to track trend', estimatedTime: '10 min' }
      ]
    };

    return recommendationsMap[failureType] || [
      { priority: 'LOW', action: 'Proceed to final quality checkpoint', estimatedTime: '5 min' },
      { priority: 'LOW', action: 'Document test results in production log', estimatedTime: '2 min' }
    ];
  };

  const shapChartData = {
    labels: shapValues.map(v => v.name),
    datasets: [
      {
        label: 'Feature Impact on Decision',
        data: shapValues.map(v => v.impact),
        backgroundColor: shapValues.map(v => v.color),
        borderColor: shapValues.map(v => v.color),
        borderWidth: 2
      }
    ]
  };

  const shapChartOptions = {
    indexAxis: 'y',
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false },
      tooltip: {
        enabled: true,
        callbacks: {
          label: (context) => {
            const value = context.parsed.x;
            return `Impact: ${value > 0 ? '+' : ''}${(value * 100).toFixed(1)}%`;
          }
        }
      }
    },
    scales: {
      x: {
        title: { display: true, text: 'SHAP Value (Impact on Prediction)', color: '#e0e0e0' },
        ticks: { color: '#a0a0a0' },
        grid: { color: 'rgba(255, 255, 255, 0.1)' }
      },
      y: {
        ticks: { color: '#e0e0e0', font: { size: 11 } },
        grid: { display: false }
      }
    }
  };

  const getSeverityColor = (severity) => {
    const colors = {
      'CRITICAL': '#ff3366',
      'WARNING': '#ffaa00',
      'PASS': '#00ff88'
    };
    return colors[severity] || '#a0a0a0';
  };

  const getVerdictColor = (result) => {
    if (result === 'PASS') return '#00ff88';
    if (result === 'PASS_WITH_WARNINGS') return '#ffaa00';
    return '#ff3366';
  };

  return (
    <div className="results-explainability-container">
      <div className="explainability-header">
        <h2>🔍 Explainability & Root Cause Analysis</h2>
        <p>Understanding AI decisions using SHAP values and feature importance</p>
      </div>

      {isAnalyzing && (
        <motion.div
          className="analyzing-indicator"
          animate={{ opacity: [0.5, 1, 0.5] }}
          transition={{ duration: 1.5, repeat: Infinity }}
        >
          Generating explainability report...
        </motion.div>
      )}

      {shapValues.length > 0 && (
        <motion.div
          className="shap-section"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <h3>📊 SHAP Feature Importance Analysis</h3>
          <p className="section-description">
            SHAP (SHapley Additive exPlanations) values show how each feature contributed to the AI's decision.
            Negative values indicate factors that contributed to failure detection.
          </p>
          <div className="shap-chart-wrapper">
            <Bar data={shapChartData} options={shapChartOptions} />
          </div>
        </motion.div>
      )}

      {rootCause && (
        <motion.div
          className="root-cause-section"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
        >
          <h3>🎯 Root Cause Analysis</h3>
          <div className="root-cause-card" style={{ borderLeftColor: getSeverityColor(rootCause.severity) }}>
            <div className="root-cause-header">
              <h4>{rootCause.title}</h4>
              <span className={`severity-badge ${rootCause.severity.toLowerCase()}`}>
                {rootCause.severity}
              </span>
            </div>
            <p className="root-cause-description">{rootCause.description}</p>

            <div className="technical-details">
              <h5>Technical Details:</h5>
              <ul>
                {rootCause.technicalDetails.map((detail, index) => (
                  <li key={index}>{detail}</li>
                ))}
              </ul>
            </div>

            {rootCause.affectedDTCs.length > 0 && (
              <div className="affected-dtcs">
                <h5>Related Diagnostic Trouble Codes:</h5>
                <div className="dtc-grid">
                  {rootCause.affectedDTCs.map((dtc, index) => (
                    <div key={index} className="dtc-card">
                      <div className="dtc-code">{dtc.code}</div>
                      <div className="dtc-description">{dtc.description}</div>
                      <div className="dtc-category">{dtc.category}</div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </motion.div>
      )}

      {recommendations.length > 0 && (
        <motion.div
          className="recommendations-section"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
        >
          <h3>🔧 Recommended Actions</h3>
          <div className="recommendations-list">
            {recommendations.map((rec, index) => (
              <motion.div
                key={index}
                className={`recommendation-card priority-${rec.priority.toLowerCase()}`}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.7 + index * 0.1 }}
              >
                <div className="rec-priority">{rec.priority}</div>
                <div className="rec-action">{rec.action}</div>
                <div className="rec-time">Est. Time: {rec.estimatedTime}</div>
              </motion.div>
            ))}
          </div>
        </motion.div>
      )}

      {finalVerdict && !isAnalyzing && (
        <motion.div
          className="final-verdict"
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.9, type: 'spring' }}
          style={{ borderColor: getVerdictColor(finalVerdict.result) }}
        >
          <div className="verdict-header">
            <h3>⚖️ Final Verdict</h3>
          </div>
          <div className="verdict-content">
            <div className="verdict-result" style={{ color: getVerdictColor(finalVerdict.result) }}>
              {finalVerdict.result.replace('_', ' ')}
            </div>
            <div className="verdict-confidence">
              AI Confidence: {finalVerdict.confidence.toFixed(1)}%
            </div>
            <div className={`verdict-decision ${finalVerdict.decision.toLowerCase()}`}>
              {finalVerdict.decision.replace('_', ' ')}
            </div>
          </div>
        </motion.div>
      )}

      {!isAnalyzing && (
        <motion.div
          className="completion-banner"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <div className="completion-icon">✓</div>
          <div className="completion-text">
            <h3>Explainability Analysis Complete</h3>
            <p>Proceeding to factory system integration...</p>
          </div>
        </motion.div>
      )}
    </div>
  );
}

export default ResultsExplainability;
