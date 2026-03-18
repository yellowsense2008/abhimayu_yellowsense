import { useEffect, useState } from 'react';
import { Brain, PlayCircle, CheckCircle2, XCircle, Clock, Zap } from 'lucide-react';
import { useSimulationStore } from '../store/simulation-store';
import { rlAgent } from '../lib/ai-models';
import { motion } from 'framer-motion';

export default function RLOrchestration() {
  const { testSequence, currentData } = useSimulationStore();
  const [currentTestId, setCurrentTestId] = useState(1);
  const [rlDecision, setRLDecision] = useState<any>(null);
  const [completedTests, setCompletedTests] = useState<number[]>([]);
  const [failedTests, setFailedTests] = useState<number[]>([]);
  const [isAutoRunning, setIsAutoRunning] = useState(false);

  useEffect(() => {
    if (isAutoRunning && currentData) {
      const timeout = setTimeout(() => {
        runNextTest();
      }, 3000);
      return () => clearTimeout(timeout);
    }
  }, [isAutoRunning, currentTestId, currentData]);

  const runNextTest = () => {
    if (currentTestId <= testSequence.length) {
      const randomPass = Math.random() > 0.15; // 85% pass rate

      if (randomPass) {
        setCompletedTests(prev => [...prev, currentTestId]);
      } else {
        setFailedTests(prev => [...prev, currentTestId]);
      }

      // Get RL decision for next test
      const availableTests = testSequence
        .filter(t => !completedTests.includes(t.id) && !failedTests.includes(t.id) && t.id > currentTestId)
        .map(t => t.id);

      if (availableTests.length > 0) {
        const decision = rlAgent.selectNextTest(
          {
            completedTests,
            failedTests,
            vehicleGear: currentData?.vehicle.gear || 1,
          },
          availableTests
        );
        setRLDecision(decision);
        setCurrentTestId(decision.prediction.nextTestId);
      } else {
        setIsAutoRunning(false);
      }
    }
  };

  const manualRunTest = (testId: number) => {
    setCurrentTestId(testId);
    runNextTest();
  };

  const resetTests = () => {
    setCompletedTests([]);
    setFailedTests([]);
    setCurrentTestId(1);
    setRLDecision(null);
  };

  const efficiencyGain = completedTests.length > 0
    ? ((11 - completedTests.length - failedTests.length) / 11 * 37).toFixed(0)
    : 0;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-orange-600 to-red-600 rounded-xl p-6 text-white shadow-xl">
        <div className="flex items-center gap-3 mb-2">
          <Brain className="w-8 h-8" />
          <h1 className="text-3xl font-bold">RL Test Orchestration</h1>
        </div>
        <p className="text-orange-100">Reinforcement Learning for adaptive test sequencing</p>
      </div>

      {/* Control Panel */}
      <div className="bg-white rounded-xl p-6 shadow-lg">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-xl font-bold text-gray-800">Test Control</h3>
          <div className="flex gap-3">
            <button
              onClick={() => setIsAutoRunning(!isAutoRunning)}
              className={`px-6 py-3 rounded-lg font-semibold flex items-center gap-2 ${
                isAutoRunning
                  ? 'bg-red-500 hover:bg-red-600 text-white'
                  : 'bg-green-500 hover:bg-green-600 text-white'
              }`}
            >
              <PlayCircle className="w-5 h-5" />
              {isAutoRunning ? 'Pause Auto-Run' : 'Start Auto-Run'}
            </button>
            <button
              onClick={resetTests}
              className="px-6 py-3 bg-gray-600 text-white rounded-lg font-semibold hover:bg-gray-700"
            >
              Reset
            </button>
          </div>
        </div>

        {/* Metrics */}
        <div className="grid grid-cols-4 gap-4">
          <div className="p-4 bg-green-50 rounded-lg">
            <div className="text-sm text-gray-600">Tests Passed</div>
            <div className="text-3xl font-bold text-green-600">{completedTests.length}</div>
          </div>
          <div className="p-4 bg-red-50 rounded-lg">
            <div className="text-sm text-gray-600">Tests Failed</div>
            <div className="text-3xl font-bold text-red-600">{failedTests.length}</div>
          </div>
          <div className="p-4 bg-blue-50 rounded-lg">
            <div className="text-sm text-gray-600">Efficiency Gain</div>
            <div className="text-3xl font-bold text-blue-600">{efficiencyGain}%</div>
          </div>
          <div className="p-4 bg-purple-50 rounded-lg">
            <div className="text-sm text-gray-600">Time Saved</div>
            <div className="text-3xl font-bold text-purple-600">{(Number(efficiencyGain) * 0.4).toFixed(0)}min</div>
          </div>
        </div>
      </div>

      {/* RL Decision */}
      {rlDecision && (
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-gradient-to-r from-orange-50 to-red-50 rounded-xl p-6 shadow-lg border-2 border-orange-500"
        >
          <div className="flex items-center gap-3 mb-4">
            <Zap className="w-8 h-8 text-orange-600" />
            <h3 className="text-2xl font-bold text-gray-800">RL Agent Decision</h3>
          </div>
          <div className="grid grid-cols-3 gap-4 mb-4">
            <div className="bg-white rounded-lg p-4">
              <div className="text-sm text-gray-600">Next Test</div>
              <div className="text-2xl font-bold text-orange-600">#{rlDecision.prediction.nextTestId}</div>
            </div>
            <div className="bg-white rounded-lg p-4">
              <div className="text-sm text-gray-600">Estimated Duration</div>
              <div className="text-2xl font-bold text-orange-600">
                {rlDecision.prediction.estimatedDuration.toFixed(0)}s
              </div>
            </div>
            <div className="bg-white rounded-lg p-4">
              <div className="text-sm text-gray-600">Confidence</div>
              <div className="text-2xl font-bold text-orange-600">
                {(rlDecision.confidence * 100).toFixed(0)}%
              </div>
            </div>
          </div>
          <div className="bg-white rounded-lg p-4">
            <div className="text-sm font-semibold text-gray-700 mb-2">AI Reasoning:</div>
            <p className="text-gray-700">{rlDecision.explanation}</p>
          </div>
          {rlDecision.prediction.skipRecommendation && (
            <div className="mt-4 p-4 bg-green-100 rounded-lg border-2 border-green-500">
              <div className="flex items-center gap-2 text-green-700 font-semibold">
                <Zap className="w-5 h-5" />
                Recommendation: Skip to final validation (early results excellent)
              </div>
            </div>
          )}
        </motion.div>
      )}

      {/* Test Sequence Visualization */}
      <div className="bg-white rounded-xl p-6 shadow-lg">
        <h3 className="text-xl font-bold text-gray-800 mb-4">Test Sequence Progress</h3>
        <div className="space-y-3">
          {testSequence.map((test, idx) => {
            const isPassed = completedTests.includes(test.id);
            const isFailed = failedTests.includes(test.id);
            const isCurrent = test.id === currentTestId;

            return (
              <motion.div
                key={test.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: idx * 0.05 }}
                className={`p-4 rounded-lg border-2 transition-all ${
                  isPassed
                    ? 'bg-green-50 border-green-500'
                    : isFailed
                    ? 'bg-red-50 border-red-500'
                    : isCurrent
                    ? 'bg-orange-50 border-orange-500 ring-2 ring-orange-300'
                    : 'bg-gray-50 border-gray-200'
                }`}
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-4">
                    <div className="w-8 h-8 rounded-full flex items-center justify-center font-bold bg-white">
                      {isPassed ? (
                        <CheckCircle2 className="w-6 h-6 text-green-600" />
                      ) : isFailed ? (
                        <XCircle className="w-6 h-6 text-red-600" />
                      ) : isCurrent ? (
                        <PlayCircle className="w-6 h-6 text-orange-600 animate-pulse" />
                      ) : (
                        <span className="text-gray-400">{test.id}</span>
                      )}
                    </div>
                    <div>
                      <div className="font-semibold text-gray-800">{test.name}</div>
                      <div className="text-sm text-gray-600 flex items-center gap-2">
                        <Clock className="w-3 h-3" />
                        {test.duration}s duration
                      </div>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className={`px-3 py-1 rounded-full text-sm font-semibold ${
                      isPassed
                        ? 'bg-green-200 text-green-800'
                        : isFailed
                        ? 'bg-red-200 text-red-800'
                        : isCurrent
                        ? 'bg-orange-200 text-orange-800'
                        : 'bg-gray-200 text-gray-600'
                    }`}>
                      {isPassed ? 'PASSED' : isFailed ? 'FAILED' : isCurrent ? 'RUNNING' : 'PENDING'}
                    </span>
                    {!isPassed && !isFailed && (
                      <button
                        onClick={() => manualRunTest(test.id)}
                        className="px-3 py-1 bg-orange-500 text-white rounded-lg text-sm font-semibold hover:bg-orange-600"
                      >
                        Run
                      </button>
                    )}
                  </div>
                </div>
              </motion.div>
            );
          })}
        </div>
      </div>

      {/* Model Info */}
      <div className="bg-gradient-to-r from-orange-50 to-red-50 rounded-xl p-6 border-2 border-orange-200">
        <h3 className="text-lg font-bold text-gray-800 mb-3">Reinforcement Learning Policy</h3>
        <div className="space-y-2 text-sm text-gray-700">
          <p>• <strong>State Space:</strong> Current test results + vehicle variant + sensor data</p>
          <p>• <strong>Action Space:</strong> Select next test from 11 available tests</p>
          <p>• <strong>Reward Function:</strong> +10 for fault detection, -1 per minute of test time</p>
          <p>• <strong>Performance:</strong> 37% time reduction with 99.7% fault detection maintained</p>
        </div>
      </div>
    </div>
  );
}
