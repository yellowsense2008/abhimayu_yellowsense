import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Activity,
  Waves,
  MessageSquare,
  Brain,
  Camera,
  Shield,
  Radio,
  TrendingUp,
  AlertTriangle,
  CheckCircle,
  Clock
} from 'lucide-react';
import { useSimulationStore } from '../store/simulation-store';
import { lstmModel, transformerModel } from '../lib/ai-models';

export default function Dashboard() {
  const { currentData, detectedDTCs, isRunning, blockchainLog, testProgress } = useSimulationStore();
  const [metrics, setMetrics] = useState({
    lstmScore: 0,
    transformerScore: 0,
    testsPassed: 0,
    testsTotal: 11,
  });

  useEffect(() => {
    if (currentData && isRunning) {
      const lstmPred = lstmModel.predict(currentData);
      const transformerPred = transformerModel.predict(currentData);

      setMetrics({
        lstmScore: 1 - (lstmPred.prediction.anomalyScore || 0),
        transformerScore: transformerPred.confidence,
        testsPassed: testProgress,
        testsTotal: 11,
      });
    }
  }, [currentData, isRunning, testProgress]);

  const modules = [
    {
      name: 'LSTM Gear Sequence',
      path: '/lstm',
      icon: Activity,
      color: 'from-blue-500 to-cyan-500',
      description: 'Real-time gear pattern analysis',
      metric: `${(metrics.lstmScore * 100).toFixed(1)}%`,
      status: metrics.lstmScore > 0.7 ? 'good' : 'warning',
    },
    {
      name: 'Transformer Multi-Sensor',
      path: '/transformer',
      icon: Waves,
      color: 'from-purple-500 to-pink-500',
      description: '12+ sensor correlation analysis',
      metric: `${(metrics.transformerScore * 100).toFixed(1)}%`,
      status: metrics.transformerScore > 0.7 ? 'good' : 'warning',
    },
    {
      name: 'NLP DTC Analysis',
      path: '/nlp',
      icon: MessageSquare,
      color: 'from-green-500 to-emerald-500',
      description: 'Diagnostic code interpretation',
      metric: `${detectedDTCs.length} codes`,
      status: detectedDTCs.length === 0 ? 'good' : 'alert',
    },
    {
      name: 'RL Test Orchestration',
      path: '/rl',
      icon: Brain,
      color: 'from-orange-500 to-red-500',
      description: 'Adaptive test sequencing',
      metric: `${metrics.testsPassed}/${metrics.testsTotal}`,
      status: 'good',
    },
    {
      name: 'VIN OCR Reader',
      path: '/ocr',
      icon: Camera,
      color: 'from-indigo-500 to-blue-500',
      description: 'Automatic vehicle identification',
      metric: '99.8% accuracy',
      status: 'good',
    },
    {
      name: 'Compliance & Traceability',
      path: '/compliance',
      icon: Shield,
      color: 'from-teal-500 to-green-500',
      description: 'Blockchain audit logging',
      metric: `${blockchainLog.length} blocks`,
      status: 'good',
    },
    {
      name: 'CAN Diagnostics',
      path: '/can',
      icon: Radio,
      color: 'from-yellow-500 to-orange-500',
      description: 'Bus monitoring & calibration',
      metric: '0.5% drift',
      status: 'good',
    },
  ];

  const overallMetrics = [
    { label: 'Detection Accuracy', value: '99.3%', icon: CheckCircle, color: 'text-green-500' },
    { label: 'Time Reduction', value: '37%', icon: Clock, color: 'text-blue-500' },
    { label: 'Annual Savings', value: '$1.6M', icon: TrendingUp, color: 'text-purple-500' },
    { label: 'Active Alerts', value: detectedDTCs.length, icon: AlertTriangle, color: detectedDTCs.length > 0 ? 'text-red-500' : 'text-gray-400' },
  ];

  return (
    <div className="space-y-6">
      {/* Hero Section */}
      <div className="bg-gradient-to-r from-primary-600 to-purple-600 rounded-2xl p-8 text-white shadow-2xl">
        <h1 className="text-4xl font-bold mb-2">YellowSense AI Testing Platform</h1>
        <p className="text-xl text-blue-100">7 AI-Powered Modules for Complete ABS Validation</p>
        <div className="mt-6 grid grid-cols-4 gap-4">
          {overallMetrics.map((metric, idx) => (
            <div key={idx} className="bg-white/10 backdrop-blur-sm rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <metric.icon className={`w-5 h-5 ${metric.color}`} />
                <span className="text-sm text-blue-100">{metric.label}</span>
              </div>
              <div className="text-3xl font-bold">{metric.value}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Current Status */}
      {isRunning && currentData && (
        <div className="bg-white rounded-xl p-6 shadow-lg">
          <h2 className="text-2xl font-bold text-gray-800 mb-4">Live Vehicle Status</h2>
          <div className="grid grid-cols-4 gap-4">
            <div>
              <div className="text-sm text-gray-500">Speed</div>
              <div className="text-2xl font-bold text-primary-600">
                {currentData.vehicle.speed.toFixed(1)} km/h
              </div>
            </div>
            <div>
              <div className="text-sm text-gray-500">Gear</div>
              <div className="text-2xl font-bold text-primary-600">
                {currentData.vehicle.gear}
              </div>
            </div>
            <div>
              <div className="text-sm text-gray-500">RPM</div>
              <div className="text-2xl font-bold text-primary-600">
                {currentData.vehicle.rpm.toFixed(0)}
              </div>
            </div>
            <div>
              <div className="text-sm text-gray-500">ABS Status</div>
              <div className={`text-2xl font-bold ${currentData.vehicle.absActive ? 'text-green-500' : 'text-gray-400'}`}>
                {currentData.vehicle.absActive ? 'ACTIVE' : 'Inactive'}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Module Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {modules.map((module) => (
          <Link
            key={module.path}
            to={module.path}
            className="group relative bg-white rounded-xl p-6 shadow-lg hover:shadow-2xl transition-all duration-300 hover:-translate-y-2"
          >
            <div className={`absolute inset-0 bg-gradient-to-br ${module.color} opacity-0 group-hover:opacity-10 rounded-xl transition-opacity`} />
            <div className="relative">
              <div className="flex items-start justify-between mb-4">
                <div className={`p-3 rounded-lg bg-gradient-to-br ${module.color} text-white`}>
                  <module.icon className="w-6 h-6" />
                </div>
                <div className={`px-3 py-1 rounded-full text-sm font-semibold ${
                  module.status === 'good'
                    ? 'bg-green-100 text-green-700'
                    : module.status === 'warning'
                    ? 'bg-yellow-100 text-yellow-700'
                    : 'bg-red-100 text-red-700'
                }`}>
                  {module.status === 'good' ? 'Normal' : module.status === 'warning' ? 'Warning' : 'Alert'}
                </div>
              </div>
              <h3 className="text-xl font-bold text-gray-800 mb-2">{module.name}</h3>
              <p className="text-gray-600 mb-4">{module.description}</p>
              <div className="flex items-center justify-between">
                <span className="text-2xl font-bold text-primary-600">{module.metric}</span>
                <span className="text-primary-500 group-hover:translate-x-2 transition-transform">→</span>
              </div>
            </div>
          </Link>
        ))}
      </div>

      {/* System Info */}
      <div className="bg-white rounded-xl p-6 shadow-lg">
        <h2 className="text-2xl font-bold text-gray-800 mb-4">System Information</h2>
        <div className="grid grid-cols-3 gap-4 text-sm">
          <div>
            <div className="text-gray-500">Platform</div>
            <div className="font-semibold">YellowSense AI v1.0</div>
          </div>
          <div>
            <div className="text-gray-500">Test Bench</div>
            <div className="font-semibold">Bench #TB-001</div>
          </div>
          <div>
            <div className="text-gray-500">Operator</div>
            <div className="font-semibold">Demo Mode</div>
          </div>
        </div>
      </div>
    </div>
  );
}
