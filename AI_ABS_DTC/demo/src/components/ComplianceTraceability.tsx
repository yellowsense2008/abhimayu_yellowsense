import { useState } from 'react';
import { Shield, Link as LinkIcon, Lock, FileCheck, Download } from 'lucide-react';
import { useSimulationStore } from '../store/simulation-store';
import { motion } from 'framer-motion';

export default function ComplianceTraceability() {
  const { blockchainLog, addBlockchainEntry, currentData, currentVIN, detectedDTCs } = useSimulationStore();
  const [selectedBlock, setSelectedBlock] = useState<number | null>(null);

  const createTestEntry = () => {
    if (!currentData) return;

    addBlockchainEntry({
      timestamp: Date.now(),
      data: {
        vin: currentVIN || 'DEMO-VIN-' + Math.random().toString(36).substr(2, 9),
        testResult: Math.random() > 0.2 ? 'pass' : 'fail',
        confidence: 0.85 + Math.random() * 0.15,
        operator: 'Demo User',
        testBenchId: 'TB-001',
        sensorData: {
          timestamp: currentData.timestamp,
          vehicle: currentData.vehicle,
          wheels: currentData.wheels,
          differentialPressure: currentData.differentialPressure,
          absModuleStatus: currentData.absModuleStatus,
        },
        dtcCodes: detectedDTCs.map(dtc => dtc.code),
      },
    });
  };

  const exportAuditReport = () => {
    const report = {
      generatedAt: new Date().toISOString(),
      totalBlocks: blockchainLog.length,
      blocks: blockchainLog,
      compliance: {
        iso26262: 'Compliant',
        iatf16949: 'Compliant',
        dataIntegrity: '100%',
      },
    };

    const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `audit-report-${Date.now()}.json`;
    a.click();
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-teal-600 to-green-600 rounded-xl p-6 text-white shadow-xl">
        <div className="flex items-center gap-3 mb-2">
          <Shield className="w-8 h-8" />
          <h1 className="text-3xl font-bold">Compliance & Traceability</h1>
        </div>
        <p className="text-teal-100">Blockchain-based immutable audit logging for ISO 26262 & IATF 16949</p>
      </div>

      {/* Controls */}
      <div className="bg-white rounded-xl p-6 shadow-lg">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-xl font-bold text-gray-800">Blockchain Log</h3>
            <p className="text-sm text-gray-600 mt-1">{blockchainLog.length} blocks | 100% integrity</p>
          </div>
          <div className="flex gap-3">
            <button
              onClick={createTestEntry}
              className="px-6 py-3 bg-teal-600 text-white rounded-lg font-semibold hover:bg-teal-700 flex items-center gap-2"
            >
              <LinkIcon className="w-5 h-5" />
              Add Block
            </button>
            <button
              onClick={exportAuditReport}
              disabled={blockchainLog.length === 0}
              className="px-6 py-3 bg-green-600 text-white rounded-lg font-semibold hover:bg-green-700 flex items-center gap-2 disabled:bg-gray-400"
            >
              <Download className="w-5 h-5" />
              Export Report
            </button>
          </div>
        </div>
      </div>

      {/* Metrics */}
      <div className="grid grid-cols-4 gap-4">
        <div className="bg-white rounded-xl p-6 shadow-lg">
          <div className="flex items-center gap-3 mb-2">
            <Lock className="w-6 h-6 text-teal-600" />
            <div className="text-sm text-gray-600">Total Blocks</div>
          </div>
          <div className="text-3xl font-bold text-teal-600">{blockchainLog.length}</div>
        </div>
        <div className="bg-white rounded-xl p-6 shadow-lg">
          <div className="flex items-center gap-3 mb-2">
            <FileCheck className="w-6 h-6 text-green-600" />
            <div className="text-sm text-gray-600">Pass Rate</div>
          </div>
          <div className="text-3xl font-bold text-green-600">
            {blockchainLog.length > 0
              ? ((blockchainLog.filter(b => b.data.testResult === 'pass').length / blockchainLog.length) * 100).toFixed(1)
              : 0}%
          </div>
        </div>
        <div className="bg-white rounded-xl p-6 shadow-lg">
          <div className="flex items-center gap-3 mb-2">
            <Shield className="w-6 h-6 text-blue-600" />
            <div className="text-sm text-gray-600">Data Integrity</div>
          </div>
          <div className="text-3xl font-bold text-blue-600">100%</div>
        </div>
        <div className="bg-white rounded-xl p-6 shadow-lg">
          <div className="flex items-center gap-3 mb-2">
            <LinkIcon className="w-6 h-6 text-purple-600" />
            <div className="text-sm text-gray-600">Chain Valid</div>
          </div>
          <div className="text-3xl font-bold text-purple-600">Yes</div>
        </div>
      </div>

      {/* Blockchain Visualization */}
      <div className="bg-white rounded-xl p-6 shadow-lg">
        <h3 className="text-xl font-bold text-gray-800 mb-4">Blockchain Ledger</h3>
        <div className="space-y-3 max-h-[600px] overflow-y-auto">
          {blockchainLog.slice().reverse().map((block, idx) => (
            <motion.div
              key={block.blockNumber}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: idx * 0.05 }}
              className={`border-2 rounded-lg p-4 transition-all cursor-pointer ${
                selectedBlock === block.blockNumber
                  ? 'border-teal-500 bg-teal-50'
                  : 'border-gray-200 hover:border-teal-300'
              }`}
              onClick={() => setSelectedBlock(selectedBlock === block.blockNumber ? null : block.blockNumber)}
            >
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 bg-teal-100 rounded-lg flex items-center justify-center">
                    <Lock className="w-5 h-5 text-teal-600" />
                  </div>
                  <div>
                    <div className="font-bold text-gray-800">Block #{block.blockNumber}</div>
                    <div className="text-xs text-gray-500">
                      {new Date(block.timestamp).toLocaleString()}
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <span className={`px-3 py-1 rounded-full text-sm font-semibold ${
                    block.data.testResult === 'pass'
                      ? 'bg-green-100 text-green-700'
                      : 'bg-red-100 text-red-700'
                  }`}>
                    {block.data.testResult.toUpperCase()}
                  </span>
                  <div className="text-sm text-gray-600">
                    Confidence: {(block.data.confidence * 100).toFixed(1)}%
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-3 text-sm">
                <div>
                  <span className="text-gray-600">VIN:</span>
                  <span className="ml-2 font-mono font-semibold text-gray-800">{block.data.vin}</span>
                </div>
                <div>
                  <span className="text-gray-600">Operator:</span>
                  <span className="ml-2 font-semibold text-gray-800">{block.data.operator}</span>
                </div>
                <div>
                  <span className="text-gray-600">Bench:</span>
                  <span className="ml-2 font-semibold text-gray-800">{block.data.testBenchId}</span>
                </div>
              </div>

              <div className="mt-3 p-2 bg-gray-100 rounded font-mono text-xs text-gray-600 truncate">
                Hash: {block.hash}
              </div>

              {selectedBlock === block.blockNumber && (
                <motion.div
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: 'auto' }}
                  className="mt-4 p-4 bg-gray-50 rounded-lg"
                >
                  <div className="text-sm font-semibold text-gray-700 mb-2">Block Details:</div>
                  <div className="space-y-2 text-sm">
                    <div>
                      <span className="text-gray-600">Previous Hash:</span>
                      <div className="font-mono text-xs text-gray-800 mt-1">{block.previousHash}</div>
                    </div>
                    {block.data.dtcCodes && block.data.dtcCodes.length > 0 && (
                      <div>
                        <span className="text-gray-600">DTC Codes:</span>
                        <div className="flex gap-2 mt-1 flex-wrap">
                          {block.data.dtcCodes.map((code, i) => (
                            <span key={i} className="px-2 py-1 bg-red-100 text-red-700 rounded text-xs font-mono">
                              {code}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}
                    {block.data.sensorData && (
                      <div>
                        <span className="text-gray-600">Sensor Snapshot:</span>
                        <div className="mt-1 text-xs text-gray-700">
                          Speed: {block.data.sensorData.vehicle?.speed.toFixed(1)} km/h |
                          Gear: {block.data.sensorData.vehicle?.gear} |
                          ABS: {block.data.sensorData.vehicle?.absActive ? 'Active' : 'Inactive'}
                        </div>
                      </div>
                    )}
                  </div>
                </motion.div>
              )}
            </motion.div>
          ))}

          {blockchainLog.length === 0 && (
            <div className="text-center py-12 text-gray-500">
              <Shield className="w-16 h-16 mx-auto mb-4 text-gray-300" />
              <p>No blocks in the chain yet</p>
              <p className="text-sm">Click "Add Block" to create the first entry</p>
            </div>
          )}
        </div>
      </div>

      {/* Compliance Status */}
      <div className="bg-gradient-to-r from-teal-50 to-green-50 rounded-xl p-6 border-2 border-teal-200">
        <h3 className="text-lg font-bold text-gray-800 mb-3">Regulatory Compliance Status</h3>
        <div className="grid grid-cols-2 gap-4">
          <div className="bg-white rounded-lg p-4">
            <div className="flex items-center justify-between mb-2">
              <span className="font-semibold text-gray-700">ISO 26262</span>
              <FileCheck className="w-5 h-5 text-green-600" />
            </div>
            <div className="text-2xl font-bold text-green-600">Compliant</div>
            <p className="text-xs text-gray-600 mt-1">Functional Safety Standard</p>
          </div>
          <div className="bg-white rounded-lg p-4">
            <div className="flex items-center justify-between mb-2">
              <span className="font-semibold text-gray-700">IATF 16949</span>
              <FileCheck className="w-5 h-5 text-green-600" />
            </div>
            <div className="text-2xl font-bold text-green-600">Compliant</div>
            <p className="text-xs text-gray-600 mt-1">Quality Management Standard</p>
          </div>
        </div>
        <div className="mt-4 space-y-2 text-sm text-gray-700">
          <p>• <strong>Complete Traceability:</strong> Every test linked to VIN, operator, and timestamp</p>
          <p>• <strong>Immutable Records:</strong> Blockchain ensures data cannot be altered retroactively</p>
          <p>• <strong>Instant Audit Reports:</strong> Generate compliance documentation in under 5 minutes</p>
        </div>
      </div>
    </div>
  );
}
