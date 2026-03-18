import { useState } from 'react';
import { Camera, RefreshCw, CheckCircle, Zap } from 'lucide-react';
import { useSimulationStore } from '../store/simulation-store';
import { ocrModel } from '../lib/ai-models';
import { motion } from 'framer-motion';

export default function VINOCRReader() {
  const { setVehicleInfo, currentVIN, vehicleVariant } = useSimulationStore();
  const [isScanning, setIsScanning] = useState(false);
  const [ocrResult, setOCRResult] = useState<any>(null);
  const [cameraActive, setCameraActive] = useState(false);

  const startScan = () => {
    setIsScanning(true);
    setCameraActive(true);

    setTimeout(() => {
      const result = ocrModel.readVIN();
      setOCRResult(result);
      setVehicleInfo(result.prediction.vin, `${result.prediction.year} ${result.prediction.vehicleModel}`);
      setIsScanning(false);
    }, 2000);
  };

  const mockVINImages = [
    { id: 1, label: 'Clean VIN Plate' },
    { id: 2, label: 'Dirty VIN Plate' },
    { id: 3, label: 'Damaged VIN Plate' },
    { id: 4, label: 'Angled View' },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-indigo-600 to-blue-600 rounded-xl p-6 text-white shadow-xl">
        <div className="flex items-center gap-3 mb-2">
          <Camera className="w-8 h-8" />
          <h1 className="text-3xl font-bold">VIN OCR Reader</h1>
        </div>
        <p className="text-indigo-100">Computer Vision for automatic vehicle identification</p>
      </div>

      {/* Camera View */}
      <div className="bg-white rounded-xl p-6 shadow-lg">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-xl font-bold text-gray-800">Live Camera Feed</h3>
          <button
            onClick={startScan}
            disabled={isScanning}
            className={`px-6 py-3 rounded-lg font-semibold flex items-center gap-2 ${
              isScanning
                ? 'bg-gray-400 cursor-not-allowed'
                : 'bg-indigo-600 hover:bg-indigo-700 text-white'
            }`}
          >
            {isScanning ? (
              <>
                <RefreshCw className="w-5 h-5 animate-spin" />
                Scanning...
              </>
            ) : (
              <>
                <Camera className="w-5 h-5" />
                Capture VIN
              </>
            )}
          </button>
        </div>

        {/* Mock Camera Feed */}
        <div className={`relative bg-gray-900 rounded-lg aspect-video flex items-center justify-center ${
          cameraActive ? 'ring-4 ring-indigo-500' : ''
        }`}>
          {cameraActive ? (
            <div className="relative w-full h-full flex items-center justify-center">
              {/* Simulated camera view with VIN plate */}
              <div className="relative">
                <div className="bg-gray-700 px-12 py-6 rounded-lg border-4 border-yellow-500 transform -rotate-2">
                  <div className="text-white font-mono text-3xl font-bold tracking-widest">
                    {isScanning ? (
                      <span className="animate-pulse">1C4R JFB G5EC 123456</span>
                    ) : ocrResult ? (
                      ocrResult.prediction.vin
                    ) : (
                      '_ _ _ _   _ _ _   _ _ _   _ _ _ _ _ _'
                    )}
                  </div>
                </div>
                {isScanning && (
                  <motion.div
                    initial={{ top: 0 }}
                    animate={{ top: '100%' }}
                    transition={{ duration: 2, repeat: Infinity }}
                    className="absolute left-0 w-full h-1 bg-indigo-500 shadow-lg shadow-indigo-500"
                  />
                )}
              </div>
            </div>
          ) : (
            <div className="text-center">
              <Camera className="w-16 h-16 text-gray-600 mx-auto mb-4" />
              <p className="text-gray-500">Click "Capture VIN" to start scanning</p>
            </div>
          )}
        </div>
      </div>

      {/* OCR Result */}
      {ocrResult && (
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          className="bg-gradient-to-r from-green-50 to-emerald-50 rounded-xl p-6 shadow-lg border-2 border-green-500"
        >
          <div className="flex items-center gap-3 mb-4">
            <CheckCircle className="w-8 h-8 text-green-600" />
            <h3 className="text-2xl font-bold text-gray-800">VIN Successfully Decoded</h3>
          </div>

          <div className="grid grid-cols-2 gap-4 mb-4">
            <div className="bg-white rounded-lg p-4">
              <div className="text-sm text-gray-600">VIN Number</div>
              <div className="text-2xl font-mono font-bold text-indigo-600">
                {ocrResult.prediction.vin}
              </div>
            </div>
            <div className="bg-white rounded-lg p-4">
              <div className="text-sm text-gray-600">Vehicle Model</div>
              <div className="text-2xl font-bold text-indigo-600">
                {ocrResult.prediction.vehicleModel}
              </div>
            </div>
            <div className="bg-white rounded-lg p-4">
              <div className="text-sm text-gray-600">Model Year</div>
              <div className="text-2xl font-bold text-indigo-600">
                {ocrResult.prediction.year}
              </div>
            </div>
            <div className="bg-white rounded-lg p-4">
              <div className="text-sm text-gray-600">OCR Confidence</div>
              <div className="text-2xl font-bold text-green-600">
                {(ocrResult.prediction.confidence * 100).toFixed(1)}%
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg p-4">
            <div className="grid grid-cols-3 gap-4 text-sm">
              <div>
                <span className="text-gray-600">Processing Time:</span>
                <span className="ml-2 font-semibold">{ocrResult.inferenceTime.toFixed(0)}ms</span>
              </div>
              <div>
                <span className="text-gray-600">Camera:</span>
                <span className="ml-2 font-semibold">USB Cam #1</span>
              </div>
              <div>
                <span className="text-gray-600">Resolution:</span>
                <span className="ml-2 font-semibold">1920x1080</span>
              </div>
            </div>
          </div>

          <div className="mt-4 p-4 bg-indigo-100 rounded-lg">
            <div className="flex items-center gap-2">
              <Zap className="w-5 h-5 text-indigo-600" />
              <span className="font-semibold text-indigo-800">
                Test configuration automatically loaded for {ocrResult.prediction.year} {ocrResult.prediction.vehicleModel}
              </span>
            </div>
          </div>
        </motion.div>
      )}

      {/* Current Vehicle Info */}
      {currentVIN && (
        <div className="bg-white rounded-xl p-6 shadow-lg">
          <h3 className="text-xl font-bold text-gray-800 mb-4">Current Test Vehicle</h3>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <div className="text-sm text-gray-600">VIN</div>
              <div className="text-lg font-mono font-semibold text-gray-800">{currentVIN}</div>
            </div>
            <div>
              <div className="text-sm text-gray-600">Variant</div>
              <div className="text-lg font-semibold text-gray-800">{vehicleVariant}</div>
            </div>
          </div>
        </div>
      )}

      {/* Mock Training Samples */}
      <div className="bg-white rounded-xl p-6 shadow-lg">
        <h3 className="text-xl font-bold text-gray-800 mb-4">OCR Training Scenarios</h3>
        <div className="grid grid-cols-4 gap-4">
          {mockVINImages.map(img => (
            <div key={img.id} className="border-2 border-gray-200 rounded-lg p-4 hover:border-indigo-500 transition-all cursor-pointer">
              <div className="aspect-video bg-gray-200 rounded mb-2 flex items-center justify-center">
                <Camera className="w-8 h-8 text-gray-400" />
              </div>
              <div className="text-sm font-medium text-gray-700 text-center">{img.label}</div>
              <div className="text-xs text-gray-500 text-center mt-1">99.8% accuracy</div>
            </div>
          ))}
        </div>
      </div>

      {/* Model Info */}
      <div className="bg-gradient-to-r from-indigo-50 to-blue-50 rounded-xl p-6 border-2 border-indigo-200">
        <h3 className="text-lg font-bold text-gray-800 mb-3">Computer Vision OCR Pipeline</h3>
        <div className="space-y-2 text-sm text-gray-700">
          <p>• <strong>Image Preprocessing:</strong> Auto-contrast, noise reduction, perspective correction</p>
          <p>• <strong>OCR Engine:</strong> Tesseract + custom-trained model for automotive VIN plates</p>
          <p>• <strong>VIN Decoder:</strong> Validates checksum and extracts manufacturer, model, year data</p>
          <p>• <strong>Performance:</strong> 99.8% accuracy in under 2 seconds, handles dirty/damaged plates</p>
        </div>
      </div>
    </div>
  );
}
