import { VehicleState, WheelData, SensorData } from '../types';

// Gear ratios for typical vehicle
const GEAR_RATIOS = [3.5, 2.1, 1.4, 1.0, 0.8, 0.7];
const FINAL_DRIVE = 3.7;
const WHEEL_RADIUS = 0.33; // meters
const ENGINE_IDLE_RPM = 800;
const ENGINE_MAX_RPM = 6500;

// Physics constants
const GRAVITY = 9.81; // m/s^2
const VEHICLE_MASS = 1500; // kg
const AIR_DENSITY = 1.225; // kg/m^3
const DRAG_COEFFICIENT = 0.32;
const FRONTAL_AREA = 2.5; // m^2
const ROLLING_RESISTANCE = 0.015;

// ABS parameters
const ABS_THRESHOLD_SLIP = 0.15; // 15% slip triggers ABS
const ABS_MODULATION_FREQ = 15; // Hz
const MAX_BRAKE_PRESSURE = 120; // bar

export class PhysicsEngine {
  private time: number = 0;
  private vehicleState: VehicleState;
  private wheelStates: {
    frontLeft: WheelData;
    frontRight: WheelData;
    rearLeft: WheelData;
    rearRight: WheelData;
  };
  private absModulationPhase: number = 0;
  private failureScenarios: Map<string, number> = new Map();

  constructor() {
    this.vehicleState = {
      speed: 0,
      gear: 1,
      rpm: ENGINE_IDLE_RPM,
      throttle: 0,
      brake: 0,
      absActive: false,
    };

    this.wheelStates = {
      frontLeft: this.createWheelData(),
      frontRight: this.createWheelData(),
      rearLeft: this.createWheelData(),
      rearRight: this.createWheelData(),
    };
  }

  private createWheelData(): WheelData {
    return {
      speed: 0,
      slip: 0,
      brakePressure: 0,
      temperature: 25,
    };
  }

  // Update physics simulation
  update(deltaTime: number, throttleInput: number, brakeInput: number, gearInput: number): SensorData {
    this.time += deltaTime;

    // Update vehicle inputs
    this.vehicleState.throttle = throttleInput;
    this.vehicleState.brake = brakeInput;
    this.vehicleState.gear = Math.max(1, Math.min(6, gearInput));

    // Calculate engine RPM based on speed and gear
    this.updateEngineRPM();

    // Calculate forces
    const tractionForce = this.calculateTractionForce();
    const dragForce = this.calculateDragForce();
    const rollingResistance = this.calculateRollingResistance();
    const brakeForce = this.calculateBrakeForce();

    // Net force and acceleration
    const netForce = tractionForce - dragForce - rollingResistance - brakeForce;
    const acceleration = netForce / VEHICLE_MASS;

    // Update speed (convert to km/h)
    const speedMS = Math.max(0, this.vehicleState.speed / 3.6 + acceleration * deltaTime);
    this.vehicleState.speed = speedMS * 3.6;

    // Update wheel states
    this.updateWheelStates(deltaTime);

    // Check ABS activation
    this.updateABSSystem();

    // Apply sensor noise and failures
    return this.generateSensorData();
  }

  private updateEngineRPM() {
    const gearRatio = GEAR_RATIOS[this.vehicleState.gear - 1] * FINAL_DRIVE;
    const wheelRPM = (this.vehicleState.speed * 1000 / 60) / (2 * Math.PI * WHEEL_RADIUS);
    const calculatedRPM = wheelRPM * gearRatio;

    // Blend between calculated RPM and throttle-based RPM
    const targetRPM = Math.max(
      ENGINE_IDLE_RPM,
      Math.min(
        ENGINE_MAX_RPM,
        calculatedRPM + this.vehicleState.throttle * (ENGINE_MAX_RPM - calculatedRPM) * 0.3
      )
    );

    // Smooth RPM changes
    this.vehicleState.rpm += (targetRPM - this.vehicleState.rpm) * 0.1;
  }

  private calculateTractionForce(): number {
    // Simplified engine torque curve
    const rpmNormalized = (this.vehicleState.rpm - ENGINE_IDLE_RPM) / (ENGINE_MAX_RPM - ENGINE_IDLE_RPM);
    const torqueCurve = Math.sin(rpmNormalized * Math.PI) * 300; // Peak at mid-range RPM

    const gearRatio = GEAR_RATIOS[this.vehicleState.gear - 1] * FINAL_DRIVE;
    const wheelTorque = torqueCurve * gearRatio * this.vehicleState.throttle;

    return wheelTorque / WHEEL_RADIUS;
  }

  private calculateDragForce(): number {
    const speedMS = this.vehicleState.speed / 3.6;
    return 0.5 * AIR_DENSITY * DRAG_COEFFICIENT * FRONTAL_AREA * speedMS * speedMS;
  }

  private calculateRollingResistance(): number {
    return ROLLING_RESISTANCE * VEHICLE_MASS * GRAVITY;
  }

  private calculateBrakeForce(): number {
    const maxBrakeForce = 8000; // N
    return maxBrakeForce * this.vehicleState.brake;
  }

  private updateWheelStates(deltaTime: number) {
    const vehicleSpeedMS = this.vehicleState.speed / 3.6;

    // Calculate individual wheel speeds with brake application
    Object.values(this.wheelStates).forEach((wheel) => {
      // Base brake pressure
      let brakePressure = this.vehicleState.brake * MAX_BRAKE_PRESSURE;

      // Calculate wheel deceleration due to braking
      const brakeDecel = (brakePressure / MAX_BRAKE_PRESSURE) * 10; // m/s^2

      // Wheel speed lags behind vehicle speed when braking
      const wheelSpeedMS = Math.max(0, vehicleSpeedMS - brakeDecel * 0.1);
      wheel.speed = wheelSpeedMS * 3.6;

      // Calculate slip
      if (vehicleSpeedMS > 0.1) {
        wheel.slip = Math.abs((vehicleSpeedMS - wheelSpeedMS) / vehicleSpeedMS);
      } else {
        wheel.slip = 0;
      }

      // ABS modulation
      if (this.vehicleState.absActive) {
        const modulation = Math.sin(this.absModulationPhase * ABS_MODULATION_FREQ * 2 * Math.PI);
        brakePressure *= (0.7 + 0.3 * modulation); // Modulate between 70-100%
      }

      wheel.brakePressure = brakePressure;

      // Heat generation from braking
      wheel.temperature = 25 + brakePressure * 0.5 + Math.random() * 2;
    });

    this.absModulationPhase += deltaTime;
  }

  private updateABSSystem() {
    // Check if any wheel exceeds slip threshold
    const anyWheelSlipping = Object.values(this.wheelStates).some(
      wheel => wheel.slip > ABS_THRESHOLD_SLIP && this.vehicleState.brake > 0.3
    );

    this.vehicleState.absActive = anyWheelSlipping;
  }

  private generateSensorData(): SensorData {
    // Add sensor noise (Gaussian noise)
    const addNoise = (value: number, noiseFactor: number = 0.02): number => {
      const noise = (Math.random() - 0.5) * 2 * noiseFactor * value;
      return value + noise;
    };

    // Apply failure scenarios
    const applyFailure = (sensorName: string, value: number): number => {
      const failure = this.failureScenarios.get(sensorName);
      if (failure) {
        // Simulate sensor degradation or offset
        return value * (1 + failure) + Math.random() * 10 * failure;
      }
      return value;
    };

    const data: SensorData = {
      timestamp: Date.now(),
      wheels: {
        frontLeft: {
          speed: applyFailure('fl_speed', addNoise(this.wheelStates.frontLeft.speed)),
          slip: addNoise(this.wheelStates.frontLeft.slip, 0.05),
          brakePressure: applyFailure('fl_pressure', addNoise(this.wheelStates.frontLeft.brakePressure)),
          temperature: addNoise(this.wheelStates.frontLeft.temperature, 0.1),
        },
        frontRight: {
          speed: applyFailure('fr_speed', addNoise(this.wheelStates.frontRight.speed)),
          slip: addNoise(this.wheelStates.frontRight.slip, 0.05),
          brakePressure: applyFailure('fr_pressure', addNoise(this.wheelStates.frontRight.brakePressure)),
          temperature: addNoise(this.wheelStates.frontRight.temperature, 0.1),
        },
        rearLeft: {
          speed: applyFailure('rl_speed', addNoise(this.wheelStates.rearLeft.speed)),
          slip: addNoise(this.wheelStates.rearLeft.slip, 0.05),
          brakePressure: applyFailure('rl_pressure', addNoise(this.wheelStates.rearLeft.brakePressure)),
          temperature: addNoise(this.wheelStates.rearLeft.temperature, 0.1),
        },
        rearRight: {
          speed: applyFailure('rr_speed', addNoise(this.wheelStates.rearRight.speed)),
          slip: addNoise(this.wheelStates.rearRight.slip, 0.05),
          brakePressure: applyFailure('rr_pressure', addNoise(this.wheelStates.rearRight.brakePressure)),
          temperature: addNoise(this.wheelStates.rearRight.temperature, 0.1),
        },
      },
      vehicle: {
        ...this.vehicleState,
        speed: addNoise(this.vehicleState.speed),
        rpm: addNoise(this.vehicleState.rpm, 0.01),
      },
      differentialPressure: {
        front: addNoise((this.wheelStates.frontLeft.brakePressure + this.wheelStates.frontRight.brakePressure) / 2),
        rear: addNoise((this.wheelStates.rearLeft.brakePressure + this.wheelStates.rearRight.brakePressure) / 2),
      },
      absModuleStatus: this.vehicleState.absActive ? 255 : 0,
    };

    return data;
  }

  // Inject failure scenario
  injectFailure(sensorName: string, severity: number) {
    this.failureScenarios.set(sensorName, severity);
  }

  // Clear failure
  clearFailure(sensorName: string) {
    this.failureScenarios.delete(sensorName);
  }

  // Clear all failures
  clearAllFailures() {
    this.failureScenarios.clear();
  }

  // Get current state
  getState(): VehicleState {
    return { ...this.vehicleState };
  }

  // Reset simulation
  reset() {
    this.time = 0;
    this.vehicleState = {
      speed: 0,
      gear: 1,
      rpm: ENGINE_IDLE_RPM,
      throttle: 0,
      brake: 0,
      absActive: false,
    };
    this.wheelStates = {
      frontLeft: this.createWheelData(),
      frontRight: this.createWheelData(),
      rearLeft: this.createWheelData(),
      rearRight: this.createWheelData(),
    };
    this.clearAllFailures();
  }
}
