import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { decodeVIN } from '../data/vehicleVariants';

function VINInput({ onSubmit }) {
  const [vin, setVin] = useState('');
  const [preview, setPreview] = useState(null);
  const [error, setError] = useState('');

  const handleVINChange = (e) => {
    const value = e.target.value.toUpperCase();
    setVin(value);
    setError('');

    // Preview vehicle variant as user types
    if (value.length >= 1) {
      const variant = decodeVIN(value);
      if (variant) {
        setPreview(variant);
      } else {
        setPreview(null);
        if (value.length >= 3) {
          setError('VIN not recognized. Try VINs starting with 1, 2, 3, or 4 for demo.');
        }
      }
    } else {
      setPreview(null);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();

    if (vin.length < 1) {
      setError('Please enter a VIN number');
      return;
    }

    const variant = decodeVIN(vin);
    if (!variant) {
      setError('Invalid VIN. For this demo, use VINs starting with 1, 2, 3, or 4.');
      return;
    }

    onSubmit(vin);
  };

  const quickVINs = [
    { vin: '1JEEPCOMPASS2024', label: 'Jeep Compass (PASS)' },
    { vin: '2DODGERAM15002024', label: 'Dodge RAM (FAIL)' },
    { vin: '3FIAT500POP2024', label: 'Fiat 500 (FAIL)' },
    { vin: '4PEUGEOT30082024', label: 'Peugeot 3008 (WARNING)' }
  ];

  return (
    <div className="vin-input-container">
      <motion.div
        className="vin-input-card"
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
      >
        <div className="card-header">
          <h2>🔍 Vehicle Identification</h2>
          <p>Enter the Vehicle Identification Number to begin automated testing</p>
        </div>

        <form onSubmit={handleSubmit} className="vin-form">
          <div className="vin-input-group">
            <label htmlFor="vin">VIN Number</label>
            <input
              type="text"
              id="vin"
              value={vin}
              onChange={handleVINChange}
              placeholder="Enter VIN (e.g., 1JEEPCOMPASS2024)"
              className={`vin-input ${error ? 'error' : ''} ${preview ? 'valid' : ''}`}
              autoFocus
            />
            {error && <div className="error-message">{error}</div>}
          </div>

          {preview && (
            <motion.div
              className="vin-preview"
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
            >
              <div className="preview-header">
                <span className="preview-icon">✓</span>
                <span>Vehicle Recognized</span>
              </div>
              <div className="preview-content">
                <div className="preview-row">
                  <span className="preview-label">Make & Model:</span>
                  <span className="preview-value">
                    {preview.make} {preview.model} {preview.year}
                  </span>
                </div>
                <div className="preview-row">
                  <span className="preview-label">Variant:</span>
                  <span className="preview-value">{preview.variant}</span>
                </div>
                <div className="preview-row">
                  <span className="preview-label">ABS System:</span>
                  <span className="preview-value">{preview.absSystem}</span>
                </div>
                <div className="preview-row">
                  <span className="preview-label">Weight:</span>
                  <span className="preview-value">{preview.weight} kg</span>
                </div>
                <div className="preview-row">
                  <span className="preview-label">Wheel Size:</span>
                  <span className="preview-value">{preview.wheelSize}</span>
                </div>
                <div className="preview-row">
                  <span className="preview-label">Expected Result:</span>
                  <span className={`preview-badge ${preview.expectedResult.toLowerCase().replace('_', '-')}`}>
                    {preview.expectedResult.replace('_', ' ')}
                  </span>
                </div>
              </div>
            </motion.div>
          )}

          <button type="submit" className="btn-primary" disabled={!preview}>
            {preview ? 'Start Automated Test Sequence' : 'Enter VIN to Continue'}
          </button>
        </form>

        <div className="quick-vin-section">
          <h3>Quick Test VINs (Demo)</h3>
          <p>Click any VIN below for instant vehicle recognition:</p>
          <div className="quick-vin-grid">
            {quickVINs.map((item) => (
              <motion.button
                key={item.vin}
                className="quick-vin-button"
                onClick={() => {
                  setVin(item.vin);
                  handleVINChange({ target: { value: item.vin } });
                }}
                whileHover={{ scale: 1.03 }}
                whileTap={{ scale: 0.97 }}
              >
                <div className="quick-vin-number">{item.vin}</div>
                <div className="quick-vin-label">{item.label}</div>
              </motion.button>
            ))}
          </div>
        </div>
      </motion.div>

      <motion.div
        className="vin-info-panel"
        initial={{ opacity: 0, x: 20 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ delay: 0.3 }}
      >
        <h3>🎯 What Happens Next?</h3>
        <div className="info-steps">
          <div className="info-step">
            <div className="step-number">1</div>
            <div className="step-content">
              <h4>VIN Decoding</h4>
              <p>System automatically identifies vehicle variant and specifications</p>
            </div>
          </div>
          <div className="info-step">
            <div className="step-number">2</div>
            <div className="step-content">
              <h4>Golden Signature Loading</h4>
              <p>Reference profile for this variant retrieved from database</p>
            </div>
          </div>
          <div className="info-step">
            <div className="step-number">3</div>
            <div className="step-content">
              <h4>Test Configuration</h4>
              <p>Variant-specific test parameters and thresholds applied</p>
            </div>
          </div>
          <div className="info-step">
            <div className="step-number">4</div>
            <div className="step-content">
              <h4>Pre-Test Checks</h4>
              <p>Automated safety validation before test execution begins</p>
            </div>
          </div>
        </div>
      </motion.div>
    </div>
  );
}

export default VINInput;
