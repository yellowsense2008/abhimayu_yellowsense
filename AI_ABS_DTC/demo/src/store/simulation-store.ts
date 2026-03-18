import { create } from 'zustand';
import { SensorData, DTCCode, TestStep, BlockchainEntry, CANMessage, CalibrationStatus, FailureScenario } from '../types';
import { PhysicsEngine } from '../lib/physics-engine';

interface SimulationState {
  // Physics engine
  engine: PhysicsEngine;
  isRunning: boolean;
  currentData: SensorData | null;
  historicalData: SensorData[];
  maxHistoryLength: number;

  // Test state
  currentTest: TestStep | null;
  testSequence: TestStep[];
  testProgress: number;

  // Failures and diagnostics
  activeFailures: FailureScenario[];
  detectedDTCs: DTCCode[];

  // Blockchain logging
  blockchainLog: BlockchainEntry[];

  // CAN bus
  canMessages: CANMessage[];

  // Calibration
  calibrationStatus: CalibrationStatus[];

  // Vehicle info
  currentVIN: string;
  vehicleVariant: string;

  // Actions
  startSimulation: () => void;
  stopSimulation: () => void;
  resetSimulation: () => void;
  updateSimulation: (throttle: number, brake: number, gear: number) => void;
  injectFailure: (scenario: FailureScenario) => void;
  clearFailure: (scenarioId: string) => void;
  clearAllFailures: () => void;
  addDTC: (dtc: DTCCode) => void;
  clearDTCs: () => void;
  addBlockchainEntry: (entry: Omit<BlockchainEntry, 'blockNumber' | 'hash' | 'previousHash'>) => void;
  updateTestProgress: (step: number) => void;
  setVehicleInfo: (vin: string, variant: string) => void;
}

// Create test sequence
const createDefaultTestSequence = (): TestStep[] => [
  { id: 1, name: 'Initial System Check', duration: 5, status: 'pending' },
  { id: 2, name: 'Wheel Speed Sensor Test', duration: 8, status: 'pending' },
  { id: 3, name: 'Brake Pressure Test', duration: 10, status: 'pending' },
  { id: 4, name: 'ABS Activation Test - Gear 1', duration: 12, status: 'pending' },
  { id: 5, name: 'ABS Activation Test - Gear 2', duration: 12, status: 'pending' },
  { id: 6, name: 'ABS Activation Test - Gear 3', duration: 12, status: 'pending' },
  { id: 7, name: 'Gear Transition Analysis', duration: 15, status: 'pending' },
  { id: 8, name: 'Multi-Sensor Correlation', duration: 10, status: 'pending' },
  { id: 9, name: 'CAN Bus Communication', duration: 6, status: 'pending' },
  { id: 10, name: 'Hydraulic System Integrity', duration: 8, status: 'pending' },
  { id: 11, name: 'Final Validation', duration: 5, status: 'pending' },
];

// Initialize calibration status
const createCalibrationStatus = (): CalibrationStatus[] => {
  const now = Date.now();
  const sensors = [
    'Front Left Wheel Speed',
    'Front Right Wheel Speed',
    'Rear Left Wheel Speed',
    'Rear Right Wheel Speed',
    'Front Brake Pressure',
    'Rear Brake Pressure',
  ];

  return sensors.map(name => ({
    sensorName: name,
    lastCalibration: now - Math.random() * 30 * 24 * 60 * 60 * 1000, // Random within last 30 days
    drift: Math.random() * 0.01, // 0-1% drift
    status: 'good' as const,
    nextCalibrationDue: now + (90 - Math.random() * 30) * 24 * 60 * 60 * 1000, // 60-90 days
  }));
};

export const useSimulationStore = create<SimulationState>((set, get) => ({
  // Initial state
  engine: new PhysicsEngine(),
  isRunning: false,
  currentData: null,
  historicalData: [],
  maxHistoryLength: 500,

  currentTest: null,
  testSequence: createDefaultTestSequence(),
  testProgress: 0,

  activeFailures: [],
  detectedDTCs: [],

  blockchainLog: [],
  canMessages: [],
  calibrationStatus: createCalibrationStatus(),

  currentVIN: '',
  vehicleVariant: '',

  // Actions
  startSimulation: () => set({ isRunning: true }),

  stopSimulation: () => set({ isRunning: false }),

  resetSimulation: () => {
    const engine = new PhysicsEngine();
    set({
      engine,
      isRunning: false,
      currentData: null,
      historicalData: [],
      testProgress: 0,
      testSequence: createDefaultTestSequence(),
      activeFailures: [],
      detectedDTCs: [],
    });
  },

  updateSimulation: (throttle: number, brake: number, gear: number) => {
    const state = get();
    if (!state.isRunning) return;

    const deltaTime = 0.05; // 50ms update
    const newData = state.engine.update(deltaTime, throttle, brake, gear);

    // Update historical data
    const newHistory = [...state.historicalData, newData];
    if (newHistory.length > state.maxHistoryLength) {
      newHistory.shift();
    }

    // Generate CAN messages
    const canMsg: CANMessage = {
      id: '0x' + Math.floor(Math.random() * 0xFFF).toString(16).toUpperCase().padStart(3, '0'),
      timestamp: Date.now(),
      data: Array.from({ length: 8 }, () => Math.floor(Math.random() * 256)),
      frequency: 100,
      valid: true,
      errorCount: 0,
    };

    const newCANMessages = [...state.canMessages, canMsg].slice(-100); // Keep last 100 messages

    set({
      currentData: newData,
      historicalData: newHistory,
      canMessages: newCANMessages,
    });
  },

  injectFailure: (scenario: FailureScenario) => {
    const state = get();

    // Add to active failures if not already present
    if (!state.activeFailures.find(f => f.id === scenario.id)) {
      // Inject into physics engine
      if (scenario.affectedSensors) {
        scenario.affectedSensors.forEach(sensor => {
          state.engine.injectFailure(sensor, scenario.severity);
        });
      }

      set({
        activeFailures: [...state.activeFailures, scenario],
      });
    }
  },

  clearFailure: (scenarioId: string) => {
    const state = get();
    const scenario = state.activeFailures.find(f => f.id === scenarioId);

    if (scenario?.affectedSensors) {
      scenario.affectedSensors.forEach(sensor => {
        state.engine.clearFailure(sensor);
      });
    }

    set({
      activeFailures: state.activeFailures.filter(f => f.id !== scenarioId),
    });
  },

  clearAllFailures: () => {
    const state = get();
    state.engine.clearAllFailures();
    set({
      activeFailures: [],
      detectedDTCs: [],
    });
  },

  addDTC: (dtc: DTCCode) => {
    const state = get();
    set({
      detectedDTCs: [...state.detectedDTCs, dtc],
    });
  },

  clearDTCs: () => set({ detectedDTCs: [] }),

  addBlockchainEntry: (entry) => {
    const state = get();
    const blockNumber = state.blockchainLog.length;
    const previousHash = blockNumber > 0
      ? state.blockchainLog[blockNumber - 1].hash
      : '0000000000000000000000000000000000000000000000000000000000000000';

    // Simple hash (in production, use proper cryptographic hash)
    const dataString = JSON.stringify(entry);
    const hash = Array.from(dataString)
      .reduce((acc, char) => ((acc << 5) - acc) + char.charCodeAt(0), 0)
      .toString(16)
      .padStart(64, '0');

    const newEntry: BlockchainEntry = {
      blockNumber,
      hash,
      previousHash,
      ...entry,
    };

    set({
      blockchainLog: [...state.blockchainLog, newEntry],
    });
  },

  updateTestProgress: (step: number) => {
    set({ testProgress: step });
  },

  setVehicleInfo: (vin: string, variant: string) => {
    set({ currentVIN: vin, vehicleVariant: variant });
  },
}));
