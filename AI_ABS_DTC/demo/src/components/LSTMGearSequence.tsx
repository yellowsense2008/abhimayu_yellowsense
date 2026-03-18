import { useEffect, useState } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Activity, AlertCircle, CheckCircle, Zap } from 'lucide-react';
import { useSimulationStore } from '../store/simulation-store';
import { lstmModel } from '../lib/ai-models';
import { FAILURE_SCENARIOS } from '../lib/failure-scenarios';
import { motion } from 'framer-motion';

export default function LSTMGearSequence() {
  const { currentData, isRunning, injectFailure, clearFailure, activeFailures } = useSimulationStore();
  const [prediction, setPrediction] = useState<any>(null);
  const [chartData, setChartData] = useState<any[]>([]);

  useEffect(() => {
    if (currentData && isRunning) {
      const pred = lstmModel.predict(currentData);
      setPrediction(pred);

      // Update chart data
      const newPoint = {
        time: new Date(currentData.timestamp).toLocaleTimeString(),
        gear: currentData.vehicle.gear,
        speed: currentData.vehicle.speed,
        rpm: currentData.vehicle.rpm / 10, // Scale down for chart
        anomalyScore: pred.prediction.anomalyScore * 100,
      };

      setChartData(prev => {
        const updated = [...prev, newPoint];
        return updated.slice(-50); // Keep last 50 points
      });
    }
  }, [currentData, isRunning]);

  const gearScenarios = FAILURE_SCENARIOS.filter(s =>
    s.id.includes('speed') || s.id.includes('bearing')
  );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-cyan-600 rounded-xl p-6 text-white shadow-xl">
        <div className="flex items-center gap-3 mb-2">
          <Activity className="w-8 h-8" />
          <h1 className="text-3xl font-bold">LSTM Gear Sequence Analysis</h1>
        </div>
        <p className="text-blue-100">Real-time pattern recognition for gear transitions using Long Short-Term Memory networks</p>
      </div>

      {/* AI Prediction Status */}
      {prediction && (
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className={`rounded-xl p-6 shadow-lg ${
            prediction.prediction.status === 'pass'
              ? 'bg-green-50 border-2 border-green-500'
              : 'bg-red-50 border-2 border-red-500'
          }`}
        >
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              {prediction.prediction.status === 'pass' ? (
                <CheckCircle className="w-12 h-12 text-green-600" />
              ) : (
                <AlertCircle className="w-12 h-12 text-red-600" />
              )}
              <div>
                <h3 className="text-2xl font-bold text-gray-800">
                  {prediction.prediction.status === 'pass' ? 'Pattern Normal' : 'Anomaly Detected'}
                </h3>
                <p className="text-gray-600">{prediction.explanation}</p>
              </div>
            </div>
            <div className="text-right">
              <div className="text-sm text-gray-500">Confidence</div>
              <div className="text-3xl font-bold text-primary-600">
                {(prediction.confidence * 100).toFixed(1)}%
              </div>
              <div className="text-xs text-gray-500 mt-1">
                <Zap className="w-3 h-3 inline mr-1" />
                {prediction.inferenceTime.toFixed(1)}ms
              </div>
            </div>
          </div>
          {prediction.prediction.details && prediction.prediction.details.length > 0 && (
            <div className="mt-4 p-4 bg-white rounded-lg">
              <div className="font-semibold text-gray-700 mb-2">Detected Issues:</div>
              <ul className="list-disc list-inside space-y-1">
                {prediction.prediction.details.map((detail: string, idx: number) => (
                  <li key={idx} className="text-gray-600">{detail}</li>
                ))}
              </ul>
            </div>
          )}
        </motion.div>
      )}

      {/* Real-time Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Gear & Speed Chart */}
        <div className="bg-white rounded-xl p-6 shadow-lg">
          <h3 className="text-xl font-bold text-gray-800 mb-4">Gear Transitions & Speed</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="time" tick={{ fontSize: 12 }} />
              <YAxis yAxisId="left" />
              <YAxis yAxisId="right" orientation="right" />
              <Tooltip />
              <Legend />
              <Line yAxisId="left" type="monotone" dataKey="speed" stroke="#3b82f6" strokeWidth={2} name="Speed (km/h)" dot={false} />
              <Line yAxisId="right" type="stepAfter" dataKey="gear" stroke="#8b5cf6" strokeWidth={2} name="Gear" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* RPM & Anomaly Score */}
        <div className="bg-white rounded-xl p-6 shadow-lg">
          <h3 className="text-xl font-bold text-gray-800 mb-4">RPM & Anomaly Detection</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="time" tick={{ fontSize: 12 }} />
              <YAxis yAxisId="left" />
              <YAxis yAxisId="right" orientation="right" domain={[0, 100]} />
              <Tooltip />
              <Legend />
              <Line yAxisId="left" type="monotone" dataKey="rpm" stroke="#10b981" strokeWidth={2} name="RPM (x10)" dot={false} />
              <Line yAxisId="right" type="monotone" dataKey="anomalyScore" stroke="#ef4444" strokeWidth={2} name="Anomaly %" dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Current State */}
      {currentData && (
        <div className="bg-white rounded-xl p-6 shadow-lg">
          <h3 className="text-xl font-bold text-gray-800 mb-4">Current Vehicle State</h3>
          <div className="grid grid-cols-5 gap-4">
            <div className="p-4 bg-blue-50 rounded-lg">
              <div className="text-sm text-gray-600">Gear</div>
              <div className="text-3xl font-bold text-blue-600">{currentData.vehicle.gear}</div>
            </div>
            <div className="p-4 bg-purple-50 rounded-lg">
              <div className="text-sm text-gray-600">Speed</div>
              <div className="text-3xl font-bold text-purple-600">{currentData.vehicle.speed.toFixed(0)}</div>
              <div className="text-xs text-gray-500">km/h</div>
            </div>
            <div className="p-4 bg-green-50 rounded-lg">
              <div className="text-sm text-gray-600">RPM</div>
              <div className="text-3xl font-bold text-green-600">{currentData.vehicle.rpm.toFixed(0)}</div>
            </div>
            <div className="p-4 bg-orange-50 rounded-lg">
              <div className="text-sm text-gray-600">Throttle</div>
              <div className="text-3xl font-bold text-orange-600">{(currentData.vehicle.throttle * 100).toFixed(0)}%</div>
            </div>
            <div className="p-4 bg-red-50 rounded-lg">
              <div className="text-sm text-gray-600">Brake</div>
              <div className="text-3xl font-bold text-red-600">{(currentData.vehicle.brake * 100).toFixed(0)}%</div>
            </div>
          </div>
        </div>
      )}

      {/* Failure Scenarios */}
      <div className="bg-white rounded-xl p-6 shadow-lg">
        <h3 className="text-xl font-bold text-gray-800 mb-4">Inject Failure Scenarios</h3>
        <div className="grid grid-cols-2 gap-3">
          {gearScenarios.map(scenario => {
            const isActive = activeFailures.some(f => f.id === scenario.id);
            return (
              <button
                key={scenario.id}
                onClick={() => isActive ? clearFailure(scenario.id) : injectFailure(scenario)}
                className={`p-4 rounded-lg border-2 transition-all text-left ${
                  isActive
                    ? 'border-red-500 bg-red-50'
                    : 'border-gray-200 hover:border-primary-500 bg-gray-50'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="font-semibold text-gray-800">{scenario.name}</span>
                  {isActive && <span className="text-xs bg-red-500 text-white px-2 py-1 rounded-full">ACTIVE</span>}
                </div>
                <p className="text-sm text-gray-600">{scenario.description}</p>
                <div className="mt-2 text-xs text-gray-500">Severity: {(scenario.severity * 100).toFixed(0)}%</div>
              </button>
            );
          })}
        </div>
      </div>

      {/* Model Info */}
      <div className="bg-gradient-to-r from-blue-50 to-purple-50 rounded-xl p-6 border-2 border-blue-200">
        <h3 className="text-lg font-bold text-gray-800 mb-3">How LSTM Works</h3>
        <div className="space-y-2 text-sm text-gray-700">
          <p>• <strong>Temporal Memory:</strong> LSTM networks remember patterns across 20 timesteps of gear transitions</p>
          <p>• <strong>Pattern Recognition:</strong> Learns normal behavior for each gear (1-6) and vehicle speed range</p>
          <p>• <strong>Anomaly Detection:</strong> Flags deviations in wheel speed synchronization, RPM, and transition timing</p>
          <p>• <strong>Real-time Inference:</strong> ~8.2ms latency for pattern analysis at 20Hz update rate</p>
        </div>
      </div>
    </div>
  );
}
