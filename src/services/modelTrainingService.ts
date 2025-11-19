import api from './api';

export interface TrainingRequest {
  model_name: string;
  modality: string;
  department: string;
  site: string;
  hyperparameters?: Record<string, any>;
  preprocessing_recipe?: string;
  force_retrain?: boolean;
}

export interface PredictionRequest {
  model_name: string;
  input_data: Record<string, any>;
}

export interface PromotionRequest {
  model_name: string;
  version: string;
}

export interface ModelVersion {
  model_name: string;
  version: string;
  metrics: {
    precision: number;
    recall: number;
    f1_score: number;
    roc_auc: number;
    specificity: number;
  };
  status: string;
  created_at: string;
  dataset_size: number;
  training_duration: number;
}

export interface TrainingResponse {
  status: string;
  job_id?: string;
  message?: string;
  snapshot_id?: string;
}

export interface PredictionResponse {
  prediction: any;
  model_version: string;
  status: string;
  processing_time: number;
  error?: string;
}

export interface CacheStats {
  cache_size: number;
  access_stats: Record<string, number>;
  last_access: Record<string, number>;
}

class ModelTrainingService {
  /**
   * Trigger automated model training based on new data detection
   */
  async triggerTraining(request: TrainingRequest): Promise<TrainingResponse> {
    const response = await api.post<TrainingResponse>('/api/model-training/trigger-training', request);
    return response.data;
  }

  /**
   * Serve a prediction using the active model
   */
  async servePrediction(request: PredictionRequest): Promise<PredictionResponse> {
    const response = await api.post<PredictionResponse>('/api/model-training/predict', request);
    return response.data;
  }

  /**
   * Promote a candidate model to active status
   */
  async promoteModel(request: PromotionRequest): Promise<{ status: string; message: string }> {
    const response = await api.post('/api/model-training/promote-model', request);
    return response.data;
  }

  /**
   * Rollback to the previous active model version
   */
  async rollbackModel(modelName: string): Promise<{ status: string; message: string }> {
    const response = await api.post(`/api/model-training/rollback-model/${modelName}`);
    return response.data;
  }

  /**
   * Get information about the currently active model
   */
  async getActiveModel(modelName: string): Promise<ModelVersion> {
    const response = await api.get<ModelVersion>(`/api/model-training/active-model/${modelName}`);
    return response.data;
  }

  /**
   * Get the training history for a model
   */
  async getModelHistory(modelName: string): Promise<ModelVersion[]> {
    const response = await api.get<ModelVersion[]>(`/api/model-training/model-history/${modelName}`);
    return response.data;
  }

  /**
   * Get model cache statistics
   */
  async getCacheStats(): Promise<CacheStats> {
    const response = await api.get<CacheStats>('/api/model-training/cache-stats');
    return response.data;
  }

  /**
   * Pre-load active models into cache
   */
  async warmUpCache(): Promise<{ status: string; message: string }> {
    const response = await api.post('/api/model-training/warm-up-cache');
    return response.data;
  }
}

export const modelTrainingService = new ModelTrainingService();