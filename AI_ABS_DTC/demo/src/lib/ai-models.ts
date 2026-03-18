import { SensorData, ModelPrediction, DTCCode } from '../types';
import { analyzeRootCause } from './failure-scenarios';

// LSTM model for gear sequence pattern recognition
export class LSTMGearModel {
  private sequenceBuffer: SensorData[] = [];
  private readonly sequenceLength = 20;

  predict(currentData: SensorData): ModelPrediction {
    const startTime = performance.now();

    // Add to sequence buffer
    this.sequenceBuffer.push(currentData);
    if (this.sequenceBuffer.length > this.sequenceLength) {
      this.sequenceBuffer.shift();
    }

    // Analyze gear transitions
    let anomalyScore = 0;
    let anomalyDetails: string[] = [];

    if (this.sequenceBuffer.length >= 5) {
      // Check for abnormal speed patterns during gear transitions
      const recentData = this.sequenceBuffer.slice(-5);
      const gearChanges = recentData.filter((d, i) =>
        i > 0 && d.vehicle.gear !== recentData[i - 1].vehicle.gear
      );

      if (gearChanges.length > 0) {
        // Check if wheel speeds are synchronized during gear change
        gearChanges.forEach(data => {
          const wheelSpeeds = [
            data.wheels.frontLeft.speed,
            data.wheels.frontRight.speed,
            data.wheels.rearLeft.speed,
            data.wheels.rearRight.speed,
          ];

          const avgSpeed = wheelSpeeds.reduce((a, b) => a + b) / wheelSpeeds.length;
          const variance = wheelSpeeds.reduce((sum, speed) =>
            sum + Math.pow(speed - avgSpeed, 2), 0
          ) / wheelSpeeds.length;

          if (variance > 25) { // High variance indicates issue
            anomalyScore += 0.3;
            anomalyDetails.push(`High wheel speed variance during gear ${data.vehicle.gear} transition`);
          }
        });
      }

      // Check for RPM anomalies
      const avgRPM = recentData.reduce((sum, d) => sum + d.vehicle.rpm, 0) / recentData.length;
      if (avgRPM < 500 || avgRPM > 7000) {
        anomalyScore += 0.2;
        anomalyDetails.push(`Abnormal RPM range: ${avgRPM.toFixed(0)}`);
      }
    }

    anomalyScore = Math.min(1, anomalyScore);
    const isPassing = anomalyScore < 0.3;

    const inferenceTime = performance.now() - startTime;

    return {
      model: 'LSTM',
      prediction: {
        status: isPassing ? 'pass' : 'fail',
        anomalyScore,
        details: anomalyDetails,
      },
      confidence: 1 - anomalyScore * 0.5,
      inferenceTime,
      explanation: anomalyDetails.length > 0
        ? anomalyDetails.join('; ')
        : 'Normal gear transition patterns detected',
    };
  }

  reset() {
    this.sequenceBuffer = [];
  }
}

// Transformer model for multi-sensor correlation
export class TransformerSensorModel {
  predict(currentData: SensorData): ModelPrediction {
    const startTime = performance.now();

    let anomalyScore = 0;
    const anomalies: string[] = [];

    // Check wheel speed correlation
    const wheelSpeeds = [
      currentData.wheels.frontLeft.speed,
      currentData.wheels.frontRight.speed,
      currentData.wheels.rearLeft.speed,
      currentData.wheels.rearRight.speed,
    ];
    const avgWheelSpeed = wheelSpeeds.reduce((a, b) => a + b) / 4;

    wheelSpeeds.forEach((speed, idx) => {
      const deviation = Math.abs(speed - avgWheelSpeed) / Math.max(avgWheelSpeed, 1);
      if (deviation > 0.15) {
        anomalyScore += 0.2;
        const wheelNames = ['FL', 'FR', 'RL', 'RR'];
        anomalies.push(`${wheelNames[idx]} wheel speed deviation: ${(deviation * 100).toFixed(1)}%`);
      }
    });

    // Check brake pressure correlation
    const pressures = [
      currentData.wheels.frontLeft.brakePressure,
      currentData.wheels.frontRight.brakePressure,
      currentData.wheels.rearLeft.brakePressure,
      currentData.wheels.rearRight.brakePressure,
    ];
    const avgPressure = pressures.reduce((a, b) => a + b) / 4;

    if (avgPressure > 10) { // Only check when braking
      pressures.forEach((pressure, idx) => {
        const deviation = Math.abs(pressure - avgPressure) / Math.max(avgPressure, 1);
        if (deviation > 0.20) {
          anomalyScore += 0.25;
          const wheelNames = ['FL', 'FR', 'RL', 'RR'];
          anomalies.push(`${wheelNames[idx]} brake pressure asymmetry: ${(deviation * 100).toFixed(1)}%`);
        }
      });
    }

    // Check slip correlation with brake pressure
    if (currentData.vehicle.absActive) {
      const slips = [
        currentData.wheels.frontLeft.slip,
        currentData.wheels.frontRight.slip,
        currentData.wheels.rearLeft.slip,
        currentData.wheels.rearRight.slip,
      ];

      slips.forEach((slip, idx) => {
        if (slip > 0.25) {
          anomalyScore += 0.15;
          const wheelNames = ['FL', 'FR', 'RL', 'RR'];
          anomalies.push(`${wheelNames[idx]} excessive slip: ${(slip * 100).toFixed(1)}%`);
        }
      });
    }

    anomalyScore = Math.min(1, anomalyScore);
    const inferenceTime = performance.now() - startTime;

    return {
      model: 'Transformer',
      prediction: {
        status: anomalyScore < 0.4 ? 'normal' : 'anomaly',
        anomalyScore,
        affectedSensors: anomalies,
      },
      confidence: 1 - anomalyScore * 0.4,
      inferenceTime,
      explanation: anomalies.length > 0
        ? `Detected ${anomalies.length} sensor anomalies`
        : 'All sensors within normal correlation ranges',
    };
  }
}

// NLP model for DTC analysis
export class NLPDTCModel {
  analyzeDTCs(dtcCodes: DTCCode[]): ModelPrediction {
    const startTime = performance.now();

    const analysis = analyzeRootCause(dtcCodes);

    const inferenceTime = performance.now() - startTime;

    return {
      model: 'NLP',
      prediction: analysis,
      confidence: analysis.confidence,
      inferenceTime,
      explanation: analysis.reasoning,
    };
  }

  searchSimilarCases(dtcCode: string): string[] {
    // Simulate searching historical database
    const similarCases = [
      `Case #8472: ${dtcCode} resolved by cleaning wheel speed sensor connector`,
      `Case #9103: ${dtcCode} - replaced tone ring after finding cracks`,
      `Case #7856: ${dtcCode} fixed with ECU software update v2.8.3`,
    ];

    return similarCases;
  }
}

// RL Agent for test orchestration
export class RLTestAgent {

  selectNextTest(
    currentState: { completedTests: number[]; failedTests: number[]; vehicleGear: number },
    availableTests: number[]
  ): ModelPrediction {
    const startTime = performance.now();

    // Simple policy: prioritize high-value tests based on current state
    let nextTestId: number;
    let reasoning: string;

    if (currentState.failedTests.length > 0) {
      // If tests failed, run diagnostic tests
      const diagnosticTests = [8, 9, 10]; // Multi-sensor, CAN, Hydraulic
      const unrunDiagnostics = diagnosticTests.filter(t =>
        !currentState.completedTests.includes(t) && availableTests.includes(t)
      );

      if (unrunDiagnostics.length > 0) {
        nextTestId = unrunDiagnostics[0];
        reasoning = 'Running diagnostic test to identify root cause of previous failures';
      } else {
        nextTestId = availableTests[0];
        reasoning = 'Continuing standard test sequence';
      }
    } else if (currentState.vehicleGear <= 3) {
      // For low gears, prioritize gear-specific ABS tests
      const gearTests = [4, 5, 6]; // ABS tests for gears 1-3
      const nextGearTest = gearTests.find(t => availableTests.includes(t));

      if (nextGearTest) {
        nextTestId = nextGearTest;
        reasoning = 'Prioritizing gear-specific ABS activation test';
      } else {
        nextTestId = availableTests[0];
        reasoning = 'Proceeding with next available test';
      }
    } else {
      // For higher gears, can skip some tests if early results are good
      if (currentState.completedTests.length >= 6 && currentState.failedTests.length === 0) {
        // Skip to final validation
        const finalTest = availableTests.find(t => t === 11);
        if (finalTest) {
          nextTestId = finalTest;
          reasoning = 'Early results excellent - skipping to final validation (37% time reduction)';
        } else {
          nextTestId = availableTests[0];
          reasoning = 'Standard test sequence';
        }
      } else {
        nextTestId = availableTests[0];
        reasoning = 'Standard test sequence';
      }
    }

    const inferenceTime = performance.now() - startTime;

    return {
      model: 'RL',
      prediction: {
        nextTestId,
        estimatedDuration: 8 + Math.random() * 7,
        skipRecommendation: currentState.completedTests.length >= 6 && currentState.failedTests.length === 0,
      },
      confidence: 0.89,
      inferenceTime,
      explanation: reasoning,
    };
  }
}

// OCR model for VIN reading
export class OCRVINModel {
  readVIN(): ModelPrediction {
    const startTime = performance.now();

    // Simulate VIN reading
    const vins = [
      '1C4RJFBG5EC123456', // Jeep Grand Cherokee
      '2C3CDXHG8LH789012', // Dodge Charger
      '1D4GP24R55B345678', // RAM 1500
      '3C4PDCAB7JT901234', // Jeep Cherokee
    ];

    const vin = vins[Math.floor(Math.random() * vins.length)];

    // Decode VIN
    const year = 2010 + Math.floor(Math.random() * 15);
    const models = ['Jeep Grand Cherokee', 'Dodge Charger', 'RAM 1500', 'Jeep Cherokee'];
    const model = models[Math.floor(Math.random() * models.length)];

    const inferenceTime = performance.now() - startTime + Math.random() * 1500; // Simulate camera + OCR time

    return {
      model: 'OCR',
      prediction: {
        vin,
        vehicleModel: model,
        year,
        confidence: 0.998,
      },
      confidence: 0.998,
      inferenceTime,
      explanation: `VIN decoded successfully: ${year} ${model}`,
    };
  }
}

// Singleton instances
export const lstmModel = new LSTMGearModel();
export const transformerModel = new TransformerSensorModel();
export const nlpModel = new NLPDTCModel();
export const rlAgent = new RLTestAgent();
export const ocrModel = new OCRVINModel();
