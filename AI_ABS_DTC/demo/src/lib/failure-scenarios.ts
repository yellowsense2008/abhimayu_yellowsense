import { FailureScenario, DTCCode } from '../types';

export const FAILURE_SCENARIOS: FailureScenario[] = [
  {
    id: 'sensor_fl_speed',
    name: 'Front Left Speed Sensor Fault',
    description: 'Speed sensor reading intermittent or incorrect values',
    type: 'sensor',
    severity: 0.3,
    affectedSensors: ['fl_speed'],
  },
  {
    id: 'sensor_fr_pressure',
    name: 'Front Right Pressure Sensor Drift',
    description: 'Brake pressure sensor showing calibration drift',
    type: 'sensor',
    severity: 0.2,
    affectedSensors: ['fr_pressure'],
  },
  {
    id: 'hydraulic_leak',
    name: 'Hydraulic System Leak',
    description: 'Pressure loss in hydraulic circuit',
    type: 'hydraulic',
    severity: 0.7,
    affectedSensors: ['fl_pressure', 'fr_pressure', 'rl_pressure', 'rr_pressure'],
  },
  {
    id: 'abs_module_fault',
    name: 'ABS Module Communication Error',
    description: 'ECU communication timing issues',
    type: 'electrical',
    severity: 0.5,
  },
  {
    id: 'wheel_bearing',
    name: 'Rear Left Wheel Bearing Wear',
    description: 'Mechanical wear causing speed fluctuations',
    type: 'mechanical',
    severity: 0.4,
    affectedSensors: ['rl_speed'],
  },
  {
    id: 'can_bus_error',
    name: 'CAN Bus Message Corruption',
    description: 'CAN bus electrical interference',
    type: 'electrical',
    severity: 0.6,
  },
  {
    id: 'pressure_asymmetry',
    name: 'Left-Right Pressure Asymmetry',
    description: 'Unequal brake pressure distribution',
    type: 'hydraulic',
    severity: 0.5,
    affectedSensors: ['fl_pressure', 'rl_pressure'],
  },
];

// DTC code database
export const DTC_DATABASE: Record<string, Omit<DTCCode, 'timestamp'>> = {
  'C0035': {
    code: 'C0035',
    description: 'Left Front Wheel Speed Sensor Circuit',
    severity: 'warning',
    rootCause: 'Sensor wiring issue or connector corrosion',
    recommendedAction: 'Inspect wiring harness and connector. Test sensor resistance (800-1400 ohms).',
  },
  'C0040': {
    code: 'C0040',
    description: 'Right Front Wheel Speed Sensor Circuit',
    severity: 'warning',
    rootCause: 'Sensor malfunction or air gap too large',
    recommendedAction: 'Check sensor air gap (0.5-1.5mm). Replace sensor if faulty.',
  },
  'C0045': {
    code: 'C0045',
    description: 'Left Rear Wheel Speed Sensor Circuit',
    severity: 'warning',
    rootCause: 'Tone ring damage or sensor misalignment',
    recommendedAction: 'Inspect tone ring for damage. Verify sensor alignment.',
  },
  'C0050': {
    code: 'C0050',
    description: 'Right Rear Wheel Speed Sensor Circuit',
    severity: 'warning',
    rootCause: 'Electrical short or open circuit',
    recommendedAction: 'Test circuit continuity. Check for damaged wiring.',
  },
  'C0265': {
    code: 'C0265',
    description: 'ABS System Relay Circuit',
    severity: 'critical',
    rootCause: 'Relay failure or power supply issue',
    recommendedAction: 'Test relay operation. Verify 12V supply to ABS module.',
  },
  'C0055': {
    code: 'C0055',
    description: 'Rear Wheel Speed Sensor Frequency Error',
    severity: 'warning',
    rootCause: 'Wheel bearing wear or tone ring corrosion',
    recommendedAction: 'Inspect wheel bearing for play. Clean or replace tone ring.',
  },
  'C1095': {
    code: 'C1095',
    description: 'ABS Hydraulic Pump Motor Circuit',
    severity: 'critical',
    rootCause: 'Pump motor failure or blocked hydraulic circuit',
    recommendedAction: 'Test pump motor resistance. Check hydraulic fluid level and quality.',
  },
  'C1233': {
    code: 'C1233',
    description: 'LF Wheel Speed Signal Missing',
    severity: 'critical',
    rootCause: 'Complete sensor failure or severe wiring damage',
    recommendedAction: 'Replace wheel speed sensor. Inspect entire wiring harness.',
  },
  'C1234': {
    code: 'C1234',
    description: 'RF Wheel Speed Signal Missing',
    severity: 'critical',
    rootCause: 'Sensor disconnected or ECU input circuit failure',
    recommendedAction: 'Check sensor connection. Test ECU input circuit.',
  },
  'C1288': {
    code: 'C1288',
    description: 'Brake Pressure Sensor Circuit Low',
    severity: 'warning',
    rootCause: 'Sensor circuit shorted to ground or sensor failure',
    recommendedAction: 'Test sensor output voltage. Replace sensor if out of range.',
  },
  'C0710': {
    code: 'C0710',
    description: 'Steering Angle Sensor Malfunction',
    severity: 'info',
    rootCause: 'Sensor needs calibration or steering column issue',
    recommendedAction: 'Perform steering angle sensor calibration. Center steering wheel.',
  },
};

// Generate DTC codes based on failure scenario
export function generateDTCsFromScenario(scenarioId: string): DTCCode[] {
  const timestamp = Date.now();

  const scenarioToDTC: Record<string, string[]> = {
    'sensor_fl_speed': ['C0035', 'C1233'],
    'sensor_fr_pressure': ['C1288'],
    'hydraulic_leak': ['C1095', 'C1288', 'C0265'],
    'abs_module_fault': ['C0265'],
    'wheel_bearing': ['C0045', 'C0055'],
    'can_bus_error': ['C0265', 'C0710'],
    'pressure_asymmetry': ['C1288', 'C1095'],
  };

  const dtcCodes = scenarioToDTC[scenarioId] || [];

  return dtcCodes.map(code => ({
    ...DTC_DATABASE[code],
    timestamp,
  }));
}

// Simulate ML-based root cause analysis
export function analyzeRootCause(dtcCodes: DTCCode[]): {
  primaryCause: string;
  confidence: number;
  relatedCodes: string[];
  reasoning: string;
} {
  if (dtcCodes.length === 0) {
    return {
      primaryCause: 'No issues detected',
      confidence: 1.0,
      relatedCodes: [],
      reasoning: 'All systems operating normally.',
    };
  }

  // Simple pattern matching (in real system, this would be ML model)
  const codes = dtcCodes.map(d => d.code);

  // Multiple wheel speed sensors -> bearing or tone ring
  const wheelSpeedCodes = codes.filter(c => c.startsWith('C00') && (c.includes('35') || c.includes('40') || c.includes('45') || c.includes('50')));
  if (wheelSpeedCodes.length >= 2) {
    return {
      primaryCause: 'Multiple wheel speed sensor failures - likely tone ring corrosion or ABS module issue',
      confidence: 0.87,
      relatedCodes: wheelSpeedCodes,
      reasoning: 'When multiple wheel speed sensors fail simultaneously, the root cause is typically shared infrastructure (tone ring, ABS ECU) rather than individual sensors.',
    };
  }

  // Pressure + pump codes -> hydraulic system
  if (codes.includes('C1288') && codes.includes('C1095')) {
    return {
      primaryCause: 'Hydraulic system fault - pump failure or fluid leak',
      confidence: 0.92,
      relatedCodes: ['C1288', 'C1095'],
      reasoning: 'Combination of low pressure and pump motor codes indicates hydraulic circuit issue. Check fluid level first, then pump operation.',
    };
  }

  // Single critical code
  const criticalCodes = dtcCodes.filter(d => d.severity === 'critical');
  if (criticalCodes.length > 0) {
    return {
      primaryCause: criticalCodes[0].rootCause || 'Critical system fault',
      confidence: 0.95,
      relatedCodes: [criticalCodes[0].code],
      reasoning: criticalCodes[0].recommendedAction || 'Immediate attention required.',
    };
  }

  // Default to first code
  return {
    primaryCause: dtcCodes[0].rootCause || 'Unknown fault',
    confidence: 0.75,
    relatedCodes: [dtcCodes[0].code],
    reasoning: dtcCodes[0].recommendedAction || 'Further diagnostics required.',
  };
}
