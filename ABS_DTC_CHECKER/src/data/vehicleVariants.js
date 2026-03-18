// Vehicle variants database based on VIN first digit
export const vehicleVariants = {
  '1': {
    id: 'JEEP_COMPASS_2024',
    make: 'Jeep',
    model: 'Compass',
    year: 2024,
    variant: 'Limited Plus 2.0L Diesel 4x4',
    absSystem: 'Bosch 9.3',
    weight: 1650,
    wheelSize: '225/55R18',
    expectedResult: 'PASS',
    color: '#00ff88'
  },
  '2': {
    id: 'DODGE_RAM_2024',
    make: 'Dodge',
    model: 'RAM 1500',
    year: 2024,
    variant: 'Laramie 5.7L HEMI V8 4x4',
    absSystem: 'Continental MK C1',
    weight: 2450,
    wheelSize: '275/60R20',
    expectedResult: 'FAIL',
    failureType: 'BRAKE_PRESSURE_DROP',
    color: '#ff3366'
  },
  '3': {
    id: 'FIAT_500_2024',
    make: 'Fiat',
    model: '500',
    year: 2024,
    variant: 'Pop 1.2L Petrol',
    absSystem: 'Bosch 9.0',
    weight: 1050,
    wheelSize: '185/55R15',
    expectedResult: 'FAIL',
    failureType: 'WHEEL_SPEED_SENSOR_MISMATCH',
    color: '#ff3366'
  },
  '4': {
    id: 'PEUGEOT_3008_2024',
    make: 'Peugeot',
    model: '3008',
    year: 2024,
    variant: 'GT Pack 1.6L PureTech Turbo',
    absSystem: 'Bosch 9.3',
    weight: 1520,
    wheelSize: '225/50R18',
    expectedResult: 'PASS_WITH_WARNINGS',
    warningType: 'MARGINAL_BRAKE_RESPONSE_TIME',
    color: '#ffaa00'
  }
};

// Decode VIN and return vehicle variant
export const decodeVIN = (vin) => {
  if (!vin || vin.length < 1) return null;
  const firstDigit = vin.charAt(0);
  return vehicleVariants[firstDigit] || null;
};
