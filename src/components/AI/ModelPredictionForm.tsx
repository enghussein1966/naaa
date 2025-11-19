import React, { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  Play, 
  Upload, 
  FileText, 
  Image as ImageIcon,
  Activity,
  Zap,
  CheckCircle,
  AlertCircle
} from 'lucide-react';
import { modelTrainingService, PredictionRequest, PredictionResponse } from '@/services/modelTrainingService';

interface PredictionResult {
  prediction: any;
  model_version: string;
  processing_time: number;
  status: string;
}

const ModelPredictionForm = () => {
  const [modelName, setModelName] = useState('');
  const [inputType, setInputType] = useState('text');
  const [textInput, setTextInput] = useState('');
  const [fileInput, setFileInput] = useState<File | null>(null);
  const [predictionResult, setPredictionResult] = useState<PredictionResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFileInput(e.target.files[0]);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setPredictionResult(null);

    try {
      let inputData: Record<string, any> = {};

      // Prepare input data based on type
      if (inputType === 'text') {
        inputData = {
          text: textInput,
          type: 'text_analysis'
        };
      } else if (inputType === 'file' && fileInput) {
        // In a real implementation, you would upload the file and get a reference
        // For now, we'll simulate with file metadata
        inputData = {
          file_name: fileInput.name,
          file_size: fileInput.size,
          file_type: fileInput.type,
          type: 'file_analysis'
        };
      } else if (inputType === 'structured') {
        // Parse structured data from text input
        try {
          inputData = JSON.parse(textInput);
        } catch (parseError) {
          throw new Error('Invalid JSON format for structured data');
        }
      }

      const request: PredictionRequest = {
        model_name: modelName,
        input_data: inputData
      };

      // In a real implementation:
      // const response = await modelTrainingService.servePrediction(request);
      
      // Simulate API response for demonstration
      const mockResponse: PredictionResponse = {
        prediction: {
          condition: "Normal",
          confidence: 0.92,
          probabilities: {
            "Normal": 0.92,
            "Pneumonia": 0.05,
            "Fracture": 0.02,
            "Tumor": 0.01
          },
          explanation: "The X-ray shows no abnormalities. Lung fields are clear with normal vascular markings."
        },
        model_version: "xray_classifier_20251103_143022",
        status: "success",
        processing_time: 0.42
      };

      setPredictionResult({
        prediction: mockResponse.prediction,
        model_version: mockResponse.model_version,
        processing_time: mockResponse.processing_time,
        status: mockResponse.status
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred during prediction');
      console.error('Prediction error:', err);
    } finally {
      setLoading(false);
    }
  };

  const modelOptions = [
    { value: 'xray_classifier', label: 'X-Ray Classifier' },
    { value: 'blood_analyzer', label: 'Blood Test Analyzer' },
    { value: 'mri_segmentation', label: 'MRI Segmentation' },
    { value: 'ecg_analyzer', label: 'ECG Analyzer' },
    { value: 'pathology_detector', label: 'Pathology Detector' }
  ];

  const inputTypes = [
    { value: 'text', label: 'Text Input' },
    { value: 'file', label: 'File Upload' },
    { value: 'structured', label: 'Structured Data (JSON)' }
  ];

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center">
          <Zap className="h-5 w-5 mr-2" />
          AI Model Prediction
        </CardTitle>
        <CardDescription>
          Use trained models to analyze medical data and get instant predictions
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Model Selection */}
          <div className="space-y-2">
            <Label htmlFor="model-name">Select Model</Label>
            <Select value={modelName} onValueChange={setModelName}>
              <SelectTrigger>
                <SelectValue placeholder="Choose a model" />
              </SelectTrigger>
              <SelectContent>
                {modelOptions.map((option) => (
                  <SelectItem key={option.value} value={option.value}>
                    {option.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          {/* Input Type Selection */}
          <div className="space-y-2">
            <Label htmlFor="input-type">Input Type</Label>
            <Select value={inputType} onValueChange={setInputType}>
              <SelectTrigger>
                <SelectValue placeholder="Select input type" />
              </SelectTrigger>
              <SelectContent>
                {inputTypes.map((type) => (
                  <SelectItem key={type.value} value={type.value}>
                    {type.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          {/* Input Fields based on type */}
          {inputType === 'text' && (
            <div className="space-y-2">
              <Label htmlFor="text-input">Text Input</Label>
              <Textarea
                id="text-input"
                placeholder="Enter text to analyze..."
                value={textInput}
                onChange={(e) => setTextInput(e.target.value)}
                rows={4}
              />
            </div>
          )}

          {inputType === 'file' && (
            <div className="space-y-2">
              <Label htmlFor="file-input">Upload File</Label>
              <div className="flex items-center space-x-2">
                <Input
                  id="file-input"
                  type="file"
                  onChange={handleFileChange}
                  className="flex-1"
                />
                <Button type="button" variant="outline" size="icon">
                  <Upload className="h-4 w-4" />
                </Button>
              </div>
              {fileInput && (
                <div className="flex items-center text-sm text-gray-500 mt-2">
                  <FileText className="h-4 w-4 mr-2" />
                  {fileInput.name} ({(fileInput.size / 1024).toFixed(1)} KB)
                </div>
              )}
            </div>
          )}

          {inputType === 'structured' && (
            <div className="space-y-2">
              <Label htmlFor="structured-input">Structured Data (JSON)</Label>
              <Textarea
                id="structured-input"
                placeholder='Enter JSON data, e.g.: {"glucose": 95, "cholesterol": 180, "hemoglobin": 14.2}'
                value={textInput}
                onChange={(e) => setTextInput(e.target.value)}
                rows={6}
                className="font-mono text-sm"
              />
              <p className="text-xs text-gray-500">
                Enter structured data in JSON format for complex analysis
              </p>
            </div>
          )}

          {/* Submit Button */}
          <Button 
            type="submit" 
            disabled={loading || !modelName || (inputType === 'text' && !textInput) || (inputType === 'file' && !fileInput)}
            className="w-full"
          >
            {loading ? (
              <>
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                Analyzing...
              </>
            ) : (
              <>
                <Play className="h-4 w-4 mr-2" />
                Run Prediction
              </>
            )}
          </Button>
        </form>

        {/* Error Message */}
        {error && (
          <Alert variant="destructive" className="mt-6">
            <AlertCircle className="h-4 w-4" />
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}

        {/* Prediction Result */}
        {predictionResult && (
          <Card className="mt-6 border-green-200 bg-green-50">
            <CardHeader>
              <CardTitle className="flex items-center text-green-800">
                <CheckCircle className="h-5 w-5 mr-2" />
                Prediction Result
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {/* Main Prediction */}
                <div className="p-4 bg-white rounded-lg border">
                  <h3 className="font-medium text-lg mb-2">Diagnosis</h3>
                  <div className="flex items-center justify-between">
                    <span className="text-xl font-bold text-green-700">
                      {predictionResult.prediction.condition}
                    </span>
                    <Badge variant="default" className="text-lg">
                      {Math.round(predictionResult.prediction.confidence * 100)}% confidence
                    </Badge>
                  </div>
                </div>

                {/* Probabilities */}
                {predictionResult.prediction.probabilities && (
                  <div className="p-4 bg-white rounded-lg border">
                    <h3 className="font-medium mb-3">Probability Distribution</h3>
                    <div className="space-y-2">
                      {Object.entries(predictionResult.prediction.probabilities).map(([condition, probability]) => (
                        <div key={condition} className="flex items-center">
                          <span className="w-32 text-sm">{condition}</span>
                          <div className="flex-1 ml-2">
                            <div className="w-full bg-gray-200 rounded-full h-2">
                              <div 
                                className="bg-blue-600 h-2 rounded-full" 
                                style={{ width: `${(probability as number) * 100}%` }}
                              ></div>
                            </div>
                          </div>
                          <span className="w-12 text-right text-sm ml-2">
                            {Math.round((probability as number) * 100)}%
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Explanation */}
                {predictionResult.prediction.explanation && (
                  <div className="p-4 bg-white rounded-lg border">
                    <h3 className="font-medium mb-2">Explanation</h3>
                    <p className="text-gray-700">{predictionResult.prediction.explanation}</p>
                  </div>
                )}

                {/* Metadata */}
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div className="p-3 bg-white rounded-lg border">
                    <div className="text-gray-500">Model Version</div>
                    <div className="font-medium">{predictionResult.model_version}</div>
                  </div>
                  <div className="p-3 bg-white rounded-lg border">
                    <div className="text-gray-500">Processing Time</div>
                    <div className="font-medium">{predictionResult.processing_time.toFixed(2)} seconds</div>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        )}
      </CardContent>
    </Card>
  );
};

export default ModelPredictionForm;