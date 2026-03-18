// Core vehicle state
export interface VehicleState {
  speed: number; // km/h
  gear: number; // 1-6
  rpm: number;
  throttle: number; // 0-1
  brake: number; // 0-1
  absActive: boolean;
}

// Wheel sensor data
export interface WheelData {
  speed: number; // km/h
  slip: number; // percentage
  brakePressure: number; // bar
  temperature: number; // celsius
}

// Multi-sensor data stream
export interface SensorData {
  timestamp: number;
  wheels: {
    frontLeft: WheelData;
    frontRight: WheelData;
    rearLeft: WheelData;
    rearRight: WheelData;
  };
  vehicle: VehicleState;
  differentialPressure: {
    front: number;
    rear: number;
  };
  absModuleStatus: number; // 0-255
}

// DTC (Diagnostic Trouble Code)
export interface DTCCode {
  code: string;
  description: string;
  severity: 'critical' | 'warning' | 'info';
  timestamp: number;
  rootCause?: string;
  recommendedAction?: string;
}

// Test sequence step
export interface TestStep {
  id: number;
  name: string;
  duration: number; // seconds
  status: 'pending' | 'running' | 'passed' | 'failed' | 'skipped';
  result?: {
    passed: boolean;
    confidence: number;
    details: string;
  };
}

// Failure scenario
export interface FailureScenario {
  id: string;
  name: string;
  description: string;
  type: 'sensor' | 'hydraulic' | 'electrical' | 'mechanical';
  severity: number; // 0-1
  affectedSensors?: string[];
}

// Blockchain log entry
export interface BlockchainEntry {
  blockNumber: number;
  timestamp: number;
  hash: string;
  previousHash: string;
  data: {
    vin: string;
    testResult: 'pass' | 'fail';
    confidence: number;
    operator: string;
    testBenchId: string;
    sensorData: Partial<SensorData>;
    dtcCodes?: string[];
  };
}

// CAN message
export interface CANMessage {
  id: string;
  timestamp: number;
  data: number[];
  frequency: number; // Hz
  valid: boolean;
  errorCount: number;
}

// Calibration status
export interface CalibrationStatus {
  sensorName: string;
  lastCalibration: number; // timestamp
  drift: number; // percentage
  status: 'good' | 'warning' | 'critical';
  nextCalibrationDue: number; // timestamp
}

// AI Model prediction
export interface ModelPrediction {
  model: 'LSTM' | 'Transformer' | 'NLP' | 'RL' | 'OCR' | 'Compliance' | 'CAN';
  prediction: any;
  confidence: number;
  inferenceTime: number; // ms
  explanation?: string;
}
