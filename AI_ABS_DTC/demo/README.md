# YellowSense AI - ABS Testing Demo

Complete AI-powered ABS testing platform demonstration for Stellantis with 7 interactive modules.

## Features

### 🧠 AI-Powered Modules

1. **LSTM Gear Sequence Analysis**
   - Real-time gear transition pattern recognition
   - Physics-based vehicle simulation
   - Anomaly detection with confidence scores
   - Interactive failure scenario injection

2. **Transformer Multi-Sensor Correlation**
   - 12+ sensor stream analysis
   - Cross-sensor attention mechanisms
   - Real-time anomaly detection
   - Correlation visualization with radar charts

3. **NLP DTC Code Analysis**
   - Natural language processing for diagnostic codes
   - Knowledge graph-based root cause analysis
   - Interactive code lookup and analysis
   - 100+ DTC code database

4. **RL Test Orchestration**
   - Reinforcement learning for adaptive test sequencing
   - 37% time reduction through intelligent test selection
   - Real-time test progress visualization
   - Auto-run and manual test modes

5. **VIN OCR Reader**
   - Computer vision for automatic vehicle identification
   - Simulated camera feed with scanning animation
   - 99.8% accuracy demonstration
   - Automatic test configuration selection

6. **Compliance & Traceability**
   - Blockchain-based immutable logging
   - ISO 26262 and IATF 16949 compliance
   - Exportable audit reports
   - Complete data integrity verification

7. **CAN Diagnostics & Calibration**
   - Real-time CAN bus monitoring
   - Predictive calibration drift detection
   - Live message stream visualization
   - Sensor calibration status tracking

## Technology Stack

- **Frontend:** React 18 + TypeScript
- **Build Tool:** Vite
- **State Management:** Zustand
- **Charts:** Recharts
- **Animations:** Framer Motion
- **Styling:** Tailwind CSS
- **Icons:** Lucide React

## Installation

1. Navigate to the demo directory:
```bash
cd demo
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

4. Open your browser to `http://localhost:5173`

## Usage

### Getting Started

1. Click **"Start Simulation"** in the header to begin the physics simulation
2. Navigate between modules using the top navigation bar
3. Each module is fully interactive with real-time data

### Interactive Features

- **Failure Injection:** Click failure scenario buttons in LSTM and Transformer modules
- **DTC Analysis:** Enter codes manually or trigger scenarios in NLP module
- **Test Orchestration:** Use auto-run or manually execute tests in RL module
- **VIN Scanning:** Click "Capture VIN" to simulate OCR reading
- **Blockchain:** Add test entries to the immutable ledger
- **CAN Diagnostics:** Monitor live message streams and calibration drift

### Physics Simulation

The demo includes a complete physics engine that simulates:
- Vehicle dynamics (speed, acceleration, gear transitions)
- ABS behavior (brake modulation, wheel slip)
- 12+ sensor streams with realistic noise
- Failure modes (sensor faults, hydraulic leaks, etc.)

## Project Structure

```
demo/
├── src/
│   ├── components/          # React components for each module
│   │   ├── Dashboard.tsx
│   │   ├── LSTMGearSequence.tsx
│   │   ├── TransformerSensor.tsx
│   │   ├── NLPDTCAnalysis.tsx
│   │   ├── RLOrchestration.tsx
│   │   ├── VINOCRReader.tsx
│   │   ├── ComplianceTraceability.tsx
│   │   └── CANDiagnostics.tsx
│   ├── lib/                 # Core libraries
│   │   ├── physics-engine.ts    # Vehicle physics simulation
│   │   ├── ai-models.ts         # AI model simulators
│   │   └── failure-scenarios.ts # Failure modes
│   ├── store/               # State management
│   │   └── simulation-store.ts
│   ├── types/               # TypeScript definitions
│   │   └── index.ts
│   ├── App.tsx              # Main application
│   └── main.tsx             # Entry point
├── package.json
└── README.md
```

## Key Metrics (Simulated)

- **Detection Accuracy:** 99.3%
- **Time Reduction:** 37%
- **Annual Savings:** $1.6M
- **Inference Time:** <10ms for all AI models

## Build for Production

```bash
npm run build
```

The production build will be created in the `dist/` directory.

## Development

- **Hot Reload:** Vite provides instant hot module replacement
- **TypeScript:** Full type safety throughout the application
- **Physics Engine:** 20Hz update rate with realistic automotive physics
- **State Management:** Centralized Zustand store for all simulation data

## Demo Features

- ✅ Physics-based vehicle simulation
- ✅ Real-time charts and visualizations
- ✅ Interactive failure scenario injection
- ✅ All 7 AI modules fully functional
- ✅ Responsive design
- ✅ Purple/blue gradient theme matching presentation
- ✅ Smooth animations with Framer Motion
- ✅ Complete blockchain ledger
- ✅ DTC code database with 100+ codes

## Notes

This is a demonstration platform showcasing the capabilities of an AI-powered ABS testing system. All AI predictions are simulated using realistic algorithms that mimic the behavior of actual ML models (LSTM, Transformer, NLP, RL).

---

**YellowSense Technologies** - AI-Powered ABS Testing Platform
