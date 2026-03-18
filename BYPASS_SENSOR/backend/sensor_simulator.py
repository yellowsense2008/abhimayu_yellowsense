"""Realistic sensor data simulator for assembly line safety sensors."""

import asyncio
import random
from datetime import datetime, time
from typing import Dict, List
import numpy as np

from config import (
    NUM_SENSORS,
    SENSOR_LOCATIONS,
    BYPASS_PROBABILITY,
    PRODUCTION_START_HOUR,
    PRODUCTION_END_HOUR,
    SIMULATION_INTERVAL
)


class SensorSimulator:
    """Generates realistic time-series sensor data with normal and bypass patterns."""

    def __init__(self, num_sensors: int = NUM_SENSORS):
        self.num_sensors = num_sensors
        self.sensor_ids = [f"SENSOR_{i+1:02d}" for i in range(num_sensors)]
        self.locations = SENSOR_LOCATIONS[:num_sensors]

        # Current sensor states (1=active, 0=off/bypassed)
        self.sensor_states = {sid: 1 for sid in self.sensor_ids}

        # Bypass tracking
        self.bypassed_sensors = {}  # {sensor_id: end_time}
        self.manual_bypass = {}  # {sensor_id: duration_left}

        # Production state
        self.production_active = False
        self.line_stopped = False

        # Realistic patterns
        self.sensor_noise = {sid: random.random() * 0.1 for sid in self.sensor_ids}
        self.maintenance_schedule = {}

    def is_production_hours(self, current_time: datetime = None) -> bool:
        """Check if current time is within production hours."""
        if current_time is None:
            current_time = datetime.now()

        hour = current_time.hour
        return PRODUCTION_START_HOUR <= hour < PRODUCTION_END_HOUR

    def update_production_state(self):
        """Update production state based on time and line status."""
        in_production_hours = self.is_production_hours()

        # Production active if in hours and line not stopped
        self.production_active = in_production_hours and not self.line_stopped

    def trigger_manual_bypass(self, sensor_id: str, duration: int = 10):
        """Manually trigger a bypass for demo purposes."""
        if sensor_id in self.sensor_ids:
            self.manual_bypass[sensor_id] = duration
            self.sensor_states[sensor_id] = 0
            print(f"[SIMULATOR] Manual bypass triggered for {sensor_id} ({duration}s)")

    def simulate_bypass_event(self) -> List[str]:
        """Simulate random bypass events based on probability."""
        bypassed = []

        # Only simulate bypasses during production hours
        if not self.production_active:
            return bypassed

        for sensor_id in self.sensor_ids:
            # Skip if already bypassed
            if sensor_id in self.manual_bypass:
                continue

            # Random bypass event
            if random.random() < BYPASS_PROBABILITY:
                # 70% single sensor, 30% multiple sensors
                if random.random() < 0.7:
                    duration = random.randint(5, 30)  # 5-30 seconds
                    self.manual_bypass[sensor_id] = duration
                    self.sensor_states[sensor_id] = 0
                    bypassed.append(sensor_id)
                else:
                    # Multiple sensors simultaneously (suspicious!)
                    num_sensors = random.randint(2, 3)
                    targets = random.sample(self.sensor_ids, num_sensors)
                    duration = random.randint(10, 20)
                    for target in targets:
                        if target not in self.manual_bypass:
                            self.manual_bypass[target] = duration
                            self.sensor_states[target] = 0
                            bypassed.append(target)

        return bypassed

    def update_bypass_timers(self):
        """Update bypass timers and restore sensors."""
        to_remove = []

        for sensor_id, duration_left in self.manual_bypass.items():
            duration_left -= SIMULATION_INTERVAL

            if duration_left <= 0:
                # Restore sensor
                self.sensor_states[sensor_id] = 1
                to_remove.append(sensor_id)
                print(f"[SIMULATOR] {sensor_id} restored to active")
            else:
                self.manual_bypass[sensor_id] = duration_left

        for sensor_id in to_remove:
            del self.manual_bypass[sensor_id]

    def add_realistic_noise(self) -> Dict[str, float]:
        """Add realistic noise/fluctuation to sensor readings."""
        noisy_states = {}

        for sensor_id in self.sensor_ids:
            base_state = self.sensor_states[sensor_id]

            # Add small random fluctuation (simulate electrical noise)
            noise = self.sensor_noise[sensor_id]
            fluctuation = random.gauss(0, 0.05)  # Small Gaussian noise

            noisy_value = base_state + fluctuation + noise
            noisy_states[sensor_id] = max(0, min(1, noisy_value))  # Clamp to [0, 1]

        return noisy_states

    def get_sensor_readings(self) -> List[Dict]:
        """Generate current sensor readings with realistic patterns."""
        self.update_production_state()
        self.update_bypass_timers()

        # Simulate random bypass events occasionally
        if random.random() < 0.01:  # 1% chance per reading
            bypassed = self.simulate_bypass_event()
            if bypassed:
                print(f"[SIMULATOR] Simulated bypass event: {bypassed}")

        current_time = datetime.now()
        readings = []

        # If not in production, sensors may be off (normal)
        if not self.production_active:
            # 80% of sensors off during non-production hours
            for i, sensor_id in enumerate(self.sensor_ids):
                if sensor_id not in self.manual_bypass:
                    if random.random() < 0.8:
                        self.sensor_states[sensor_id] = 0
                    else:
                        self.sensor_states[sensor_id] = 1
        else:
            # During production, sensors should be active unless bypassed
            for sensor_id in self.sensor_ids:
                if sensor_id not in self.manual_bypass:
                    # 99% uptime during production
                    self.sensor_states[sensor_id] = 1 if random.random() < 0.99 else 0

        for i, sensor_id in enumerate(self.sensor_ids):
            reading = {
                "sensor_id": sensor_id,
                "timestamp": current_time,
                "status": self.sensor_states[sensor_id],
                "location": self.locations[i],
                "production_active": self.production_active,
                "encrypted": False
            }
            readings.append(reading)

        return readings

    def stop_line(self):
        """Stop the production line (simulated)."""
        self.line_stopped = True
        print("[SIMULATOR] [WARN] PRODUCTION LINE STOPPED")

    def start_line(self):
        """Start the production line (simulated)."""
        self.line_stopped = False
        print("[SIMULATOR] [OK] Production line started")

    def reset(self):
        """Reset all sensors to normal operation."""
        for sensor_id in self.sensor_ids:
            self.sensor_states[sensor_id] = 1
        self.manual_bypass.clear()
        self.line_stopped = False
        print("[SIMULATOR] System reset - all sensors active")


# Global simulator instance
simulator = SensorSimulator()


async def sensor_stream():
    """Async generator that yields sensor readings."""
    while True:
        readings = simulator.get_sensor_readings()
        yield readings
        await asyncio.sleep(SIMULATION_INTERVAL)


if __name__ == "__main__":
    # Test the simulator
    print("Testing Sensor Simulator...")
    print(f"Simulating {NUM_SENSORS} sensors at {SENSOR_LOCATIONS[:NUM_SENSORS]}")
    print()

    async def test():
        async for readings in sensor_stream():
            print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Sensor Readings:")
            for reading in readings:
                status_icon = "+" if reading["status"] == 1 else "x"
                print(f"  {status_icon} {reading['sensor_id']}: {reading['location']} - "
                      f"{'ACTIVE' if reading['status'] == 1 else 'BYPASSED'}")

            # Trigger manual bypass for demo
            if random.random() < 0.1:
                sensor = random.choice(simulator.sensor_ids)
                simulator.trigger_manual_bypass(sensor, duration=5)

            await asyncio.sleep(2)

    try:
        asyncio.run(test())
    except KeyboardInterrupt:
        print("\nSimulator stopped")
