import { Outlet, NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  Activity,
  Waves,
  MessageSquare,
  Brain,
  Camera,
  Shield,
  Radio,
  Play,
  Square
} from 'lucide-react';
import { useSimulationStore } from '../store/simulation-store';

export default function Layout() {
  const { isRunning, startSimulation, stopSimulation } = useSimulationStore();

  const navItems = [
    { path: '/', icon: LayoutDashboard, label: 'Dashboard' },
    { path: '/lstm', icon: Activity, label: 'LSTM Gear' },
    { path: '/transformer', icon: Waves, label: 'Multi-Sensor' },
    { path: '/nlp', icon: MessageSquare, label: 'DTC Analysis' },
    { path: '/rl', icon: Brain, label: 'RL Orchestration' },
    { path: '/ocr', icon: Camera, label: 'VIN OCR' },
    { path: '/compliance', icon: Shield, label: 'Compliance' },
    { path: '/can', icon: Radio, label: 'CAN Diagnostics' },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-900 via-purple-900 to-indigo-900">
      {/* Header */}
      <header className="bg-white/10 backdrop-blur-md border-b border-white/20">
        <div className="max-w-full mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-white">YellowSense AI</h1>
              <p className="text-sm text-blue-200">ABS Testing Demo - Stellantis</p>
            </div>
            <div className="flex items-center gap-4">
              <button
                onClick={isRunning ? stopSimulation : startSimulation}
                className={`flex items-center gap-2 px-6 py-3 rounded-lg font-semibold transition-all ${
                  isRunning
                    ? 'bg-red-500 hover:bg-red-600 text-white'
                    : 'bg-green-500 hover:bg-green-600 text-white'
                }`}
              >
                {isRunning ? (
                  <>
                    <Square className="w-4 h-4" />
                    Stop Simulation
                  </>
                ) : (
                  <>
                    <Play className="w-4 h-4" />
                    Start Simulation
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation */}
      <nav className="bg-white/5 backdrop-blur-sm border-b border-white/10">
        <div className="max-w-full mx-auto px-6">
          <div className="flex gap-1 overflow-x-auto py-2">
            {navItems.map(({ path, icon: Icon, label }) => (
              <NavLink
                key={path}
                to={path}
                end={path === '/'}
                className={({ isActive }) =>
                  `flex items-center gap-2 px-4 py-2 rounded-lg font-medium transition-all whitespace-nowrap ${
                    isActive
                      ? 'bg-primary-500 text-white shadow-lg'
                      : 'text-blue-100 hover:bg-white/10'
                  }`
                }
              >
                <Icon className="w-4 h-4" />
                {label}
              </NavLink>
            ))}
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-full mx-auto p-6">
        <Outlet />
      </main>

      {/* Footer */}
      <footer className="mt-auto py-4 text-center text-blue-200 text-sm">
        <p>YellowSense Technologies - AI-Powered ABS Testing Platform</p>
      </footer>
    </div>
  );
}
