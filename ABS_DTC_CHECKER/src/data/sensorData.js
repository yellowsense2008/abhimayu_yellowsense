// Generate realistic sensor data patterns for ABS testing

// Generate wheel speed data (km/h) over time
export const generateWheelSpeedData = (variant, failureType, duration = 90) => {
  const data = {
    timestamps: [],
    frontLeft: [],
    frontRight: [],
    rearLeft: [],
    rearRight: []
  };

  const timeStep = 0.1; // 100ms intervals
  const points = Math.floor(duration / timeStep);

  for (let i = 0; i < points; i++) {
    const time = i * timeStep;
    data.timestamps.push(time.toFixed(1));

    // Base speed pattern: acceleration, steady, braking
    let baseSpeed;
    if (time < 30) {
      // Acceleration phase
      baseSpeed = (time / 30) * 80;
    } else if (time < 60) {
      // Steady speed
      baseSpeed = 80 + Math.sin(time * 0.5) * 3;
    } else {
      // ABS braking phase
      const brakingTime = time - 60;
      baseSpeed = 80 - (brakingTime / 30) * 80;
      // Add ABS modulation during braking
      baseSpeed += Math.sin(brakingTime * 10) * 5;
    }

    // Add realistic noise
    const noise = () => (Math.random() - 0.5) * 1.5;

    // Apply failure scenarios
    if (failureType === 'WHEEL_SPEED_SENSOR_MISMATCH' && time > 40) {
      // Front left sensor reads incorrectly
      data.frontLeft.push(Math.max(0, baseSpeed * 0.7 + noise()));
      data.frontRight.push(Math.max(0, baseSpeed + noise()));
      data.rearLeft.push(Math.max(0, baseSpeed + noise()));
      data.rearRight.push(Math.max(0, baseSpeed + noise()));
    } else {
      // Normal operation - all wheels synchronized
      data.frontLeft.push(Math.max(0, baseSpeed + noise()));
      data.frontRight.push(Math.max(0, baseSpeed + noise()));
      data.rearLeft.push(Math.max(0, baseSpeed * 0.98 + noise())); // Slight rear difference
      data.rearRight.push(Math.max(0, baseSpeed * 0.98 + noise()));
    }
  }

  return data;
};

// Generate brake pressure data (bar) over time
export const generateBrakePressureData = (variant, failureType, duration = 90) => {
  const data = {
    timestamps: [],
    masterCylinder: [],
    frontLeft: [],
    frontRight: [],
    rearLeft: [],
    rearRight: []
  };

  const timeStep = 0.1;
  const points = Math.floor(duration / timeStep);

  for (let i = 0; i < points; i++) {
    const time = i * timeStep;
    data.timestamps.push(time.toFixed(1));

    let basePressure;
    if (time < 30) {
      // Light braking during acceleration
      basePressure = 10 + Math.random() * 5;
    } else if (time < 60) {
      // Moderate braking
      basePressure = 30 + Math.sin(time * 0.3) * 10;
    } else {
      // Emergency braking with ABS modulation
      const brakingTime = time - 60;
      basePressure = 120 + Math.sin(brakingTime * 8) * 40;
    }

    const noise = () => (Math.random() - 0.5) * 2;

    // Apply failure scenarios
    if (failureType === 'BRAKE_PRESSURE_DROP' && time > 50) {
      // Pressure gradually drops due to leak
      const dropFactor = 1 - ((time - 50) / 40) * 0.4;
      data.masterCylinder.push(Math.max(0, basePressure * dropFactor + noise()));
      data.frontLeft.push(Math.max(0, basePressure * dropFactor * 0.9 + noise()));
      data.frontRight.push(Math.max(0, basePressure * dropFactor * 0.9 + noise()));
      data.rearLeft.push(Math.max(0, basePressure * dropFactor * 0.7 + noise()));
      data.rearRight.push(Math.max(0, basePressure * dropFactor * 0.7 + noise()));
    } else if (failureType === 'MARGINAL_BRAKE_RESPONSE_TIME' && time > 60) {
      // Slightly delayed pressure buildup
      const delay = 0.5;
      const delayedIndex = Math.max(0, i - Math.floor(delay / timeStep));
      const delayedPressure = i > delay / timeStep ? basePressure * 0.95 : basePressure;

      data.masterCylinder.push(Math.max(0, delayedPressure + noise()));
      data.frontLeft.push(Math.max(0, delayedPressure * 0.9 + noise()));
      data.frontRight.push(Math.max(0, delayedPressure * 0.9 + noise()));
      data.rearLeft.push(Math.max(0, delayedPressure * 0.7 + noise()));
      data.rearRight.push(Math.max(0, delayedPressure * 0.7 + noise()));
    } else {
      // Normal operation
      data.masterCylinder.push(Math.max(0, basePressure + noise()));
      data.frontLeft.push(Math.max(0, basePressure * 0.9 + noise()));
      data.frontRight.push(Math.max(0, basePressure * 0.9 + noise()));
      data.rearLeft.push(Math.max(0, basePressure * 0.7 + noise()));
      data.rearRight.push(Math.max(0, basePressure * 0.7 + noise()));
    }
  }

  return data;
};

// Generate ABS activation events
export const generateABSActivations = (failureType, duration = 90) => {
  const activations = [];

  // ABS typically activates during emergency braking (after 60 seconds)
  if (failureType !== 'BRAKE_PRESSURE_DROP') {
    for (let time = 62; time < duration; time += 0.8) {
      activations.push({
        timestamp: time.toFixed(1),
        wheel: ['FL', 'FR', 'RL', 'RR'][Math.floor(Math.random() * 4)],
        duration: (0.1 + Math.random() * 0.2).toFixed(2),
        pressureReduction: (20 + Math.random() * 30).toFixed(1)
      });
    }
  }

  return activations;
};

// Real-time sensor streaming simulation
export class SensorDataStream {
  constructor(variant, failureType) {
    this.variant = variant;
    this.failureType = failureType;
    this.wheelSpeedData = generateWheelSpeedData(variant, failureType);
    this.brakePressureData = generateBrakePressureData(variant, failureType);
    this.currentIndex = 0;
    this.isRunning = false;
    this.isPaused = false;
  }

  start(callback, interval = 100) {
    this.isRunning = true;
    this.isPaused = false;

    this.intervalId = setInterval(() => {
      if (this.isPaused) return;

      if (this.currentIndex < this.wheelSpeedData.timestamps.length) {
        const dataPoint = {
          timestamp: this.wheelSpeedData.timestamps[this.currentIndex],
          wheelSpeed: {
            frontLeft: this.wheelSpeedData.frontLeft[this.currentIndex],
            frontRight: this.wheelSpeedData.frontRight[this.currentIndex],
            rearLeft: this.wheelSpeedData.rearLeft[this.currentIndex],
            rearRight: this.wheelSpeedData.rearRight[this.currentIndex]
          },
          brakePressure: {
            masterCylinder: this.brakePressureData.masterCylinder[this.currentIndex],
            frontLeft: this.brakePressureData.frontLeft[this.currentIndex],
            frontRight: this.brakePressureData.frontRight[this.currentIndex],
            rearLeft: this.brakePressureData.rearLeft[this.currentIndex],
            rearRight: this.brakePressureData.rearRight[this.currentIndex]
          }
        };

        callback(dataPoint, this.currentIndex / this.wheelSpeedData.timestamps.length);
        this.currentIndex++;
      } else {
        this.stop();
        callback(null, 1); // Signal completion
      }
    }, interval);
  }

  pause() {
    this.isPaused = true;
  }

  resume() {
    this.isPaused = false;
  }

  stop() {
    this.isRunning = false;
    if (this.intervalId) {
      clearInterval(this.intervalId);
    }
  }

  reset() {
    this.currentIndex = 0;
    this.stop();
  }
}
