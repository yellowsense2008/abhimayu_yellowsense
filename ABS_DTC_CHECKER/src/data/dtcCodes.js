// ABS Diagnostic Trouble Codes (DTC) database
export const dtcCodes = {
  'C0035': {
    code: 'C0035',
    description: 'Left Front Wheel Speed Circuit Malfunction',
    severity: 'CRITICAL',
    category: 'WHEEL_SPEED_SENSOR',
    possibleCauses: [
      'Faulty wheel speed sensor',
      'Damaged sensor wiring',
      'Tone ring damage',
      'Poor electrical connection'
    ]
  },
  'C0040': {
    code: 'C0040',
    description: 'Right Front Wheel Speed Circuit Malfunction',
    severity: 'CRITICAL',
    category: 'WHEEL_SPEED_SENSOR',
    possibleCauses: [
      'Faulty wheel speed sensor',
      'Sensor air gap incorrect',
      'Corroded connector'
    ]
  },
  'C0045': {
    code: 'C0045',
    description: 'Left Rear Wheel Speed Circuit Malfunction',
    severity: 'CRITICAL',
    category: 'WHEEL_SPEED_SENSOR',
    possibleCauses: [
      'Sensor signal intermittent',
      'Wiring harness damage',
      'ECU communication error'
    ]
  },
  'C0050': {
    code: 'C0050',
    description: 'Right Rear Wheel Speed Circuit Malfunction',
    severity: 'CRITICAL',
    category: 'WHEEL_SPEED_SENSOR',
    possibleCauses: [
      'Sensor voltage out of range',
      'Ground circuit open',
      'Reluctor ring damaged'
    ]
  },
  'C0060': {
    code: 'C0060',
    description: 'ABS Hydraulic Pump Motor Circuit Malfunction',
    severity: 'CRITICAL',
    category: 'HYDRAULIC_SYSTEM',
    possibleCauses: [
      'Pump motor failure',
      'Relay malfunction',
      'Low system voltage',
      'Pump motor seized'
    ]
  },
  'C0070': {
    code: 'C0070',
    description: 'ABS Solenoid Valve Circuit Malfunction',
    severity: 'CRITICAL',
    category: 'HYDRAULIC_SYSTEM',
    possibleCauses: [
      'Solenoid valve stuck',
      'Electrical short circuit',
      'Contaminated brake fluid'
    ]
  },
  'C0110': {
    code: 'C0110',
    description: 'Pump Motor Circuit Failure',
    severity: 'CRITICAL',
    category: 'HYDRAULIC_SYSTEM',
    possibleCauses: [
      'Pump motor resistance too high',
      'Power supply interrupted',
      'ECU internal fault'
    ]
  },
  'C0265': {
    code: 'C0265',
    description: 'ABS Hydraulic Pressure Too Low',
    severity: 'CRITICAL',
    category: 'BRAKE_PRESSURE',
    possibleCauses: [
      'Brake fluid leak',
      'Master cylinder failure',
      'Accumulator pressure loss',
      'Hydraulic line restriction'
    ]
  },
  'C0267': {
    code: 'C0267',
    description: 'ABS Hydraulic Pressure Too High',
    severity: 'WARNING',
    category: 'BRAKE_PRESSURE',
    possibleCauses: [
      'Pressure relief valve stuck',
      'Accumulator overcharged',
      'Pressure sensor calibration'
    ]
  },
  'C1095': {
    code: 'C1095',
    description: 'ABS Hydraulic Pump Motor Stalled',
    severity: 'CRITICAL',
    category: 'HYDRAULIC_SYSTEM',
    possibleCauses: [
      'Motor mechanical failure',
      'Excessive current draw',
      'Contaminated hydraulic fluid'
    ]
  },
  'C1233': {
    code: 'C1233',
    description: 'LF Wheel Speed Sensor Input Signal Missing',
    severity: 'CRITICAL',
    category: 'WHEEL_SPEED_SENSOR',
    possibleCauses: [
      'Sensor disconnected',
      'Wiring open circuit',
      'Sensor power supply failure'
    ]
  },
  'U0073': {
    code: 'U0073',
    description: 'Control Module Communication Bus Off',
    severity: 'CRITICAL',
    category: 'COMMUNICATION',
    possibleCauses: [
      'CAN bus wiring fault',
      'ECU power loss',
      'Bus termination issue',
      'Multiple ECU faults'
    ]
  },
  'U0121': {
    code: 'U0121',
    description: 'Lost Communication with ABS Control Module',
    severity: 'CRITICAL',
    category: 'COMMUNICATION',
    possibleCauses: [
      'ABS ECU failure',
      'CAN network malfunction',
      'Power supply interrupted'
    ]
  },
  'B1342': {
    code: 'B1342',
    description: 'ECU Internal Fault',
    severity: 'CRITICAL',
    category: 'ECU',
    possibleCauses: [
      'Processor malfunction',
      'Memory corruption',
      'Software error',
      'Hardware component failure'
    ]
  }
};

// Get DTC codes for specific failure scenarios
export const getScenarioDTCs = (failureType) => {
  const scenarios = {
    'BRAKE_PRESSURE_DROP': ['C0265', 'C0060', 'C0110'],
    'WHEEL_SPEED_SENSOR_MISMATCH': ['C0035', 'C1233', 'C0040'],
    'MARGINAL_BRAKE_RESPONSE_TIME': ['C0267'],
    'PASS': []
  };

  return scenarios[failureType] || [];
};
