import axios from 'axios';
import api from './api'; // ✅ تم تصحيح الاستيراد

// Define types for our respiratory device data
export interface RespiratoryDeviceData {
  device_id: string;
  device_name: string;
  data_type: string;
  data: any;
  timestamp?: string;
  metadata?: Record<string, any>;
}

export interface PFTData {
  fev1: number;
  fvc: number;
  fev1_fvc: number;
  dlco?: number;
  tlc?: number;
  age?: number;
  sex?: string;
  height?: number;
}

export interface ABGData {
  ph: number;
  paco2: number;
  po2: number;
  hco3: number;
  na?: number;
  cl?: number;
}

export interface OximetryData {
  spo2_values: number[];
  respiratory_rate: number[];
  blood_pressure: number[][];
  timestamps: string[];
}

export interface ImagingData {
  image_data: string;
  image_type: 'chest_xray' | 'ct_scan';
  clinical_notes?: string;
}

export interface RiskAssessmentData {
  pft_data?: PFTData;
  abg_data?: ABGData;
  imaging_data?: ImagingData;
  oximetry_data?: OximetryData;
  clinical_history?: Record<string, any>;
}

export interface RespiratoryDeviceResponse {
  success: boolean;
  device_id: string;
  analysis_result?: any;
  message?: string;
  error?: string;
}

// Process general respiratory device data
export const processRespiratoryDeviceData = async (
  data: RespiratoryDeviceData
): Promise<RespiratoryDeviceResponse> => {
  try {
    const response = await api.post<RespiratoryDeviceResponse>(
      '/api/respiratory/devices/data',
      data
    );
    return response.data;
  } catch (error) {
    if (axios.isAxiosError(error)) {
      throw new Error(
        error.response?.data?.message ||
          'Failed to process respiratory device data'
      );
    }
    throw error;
  }
};

// Process PFT data
export const processPFTData = async (
  data: PFTData
): Promise<RespiratoryDeviceResponse> => {
  try {
    const response = await api.post<RespiratoryDeviceResponse>(
      '/api/respiratory/devices/pft',
      data
    );
    return response.data;
  } catch (error) {
    if (axios.isAxiosError(error)) {
      throw new Error(error.response?.data?.message || 'Failed to process PFT data');
    }
    throw error;
  }
};

// Process ABG data
export const processABGData = async (
  data: ABGData
): Promise<RespiratoryDeviceResponse> => {
  try {
    const response = await api.post<RespiratoryDeviceResponse>(
      '/api/respiratory/devices/abg',
      data
    );
    return response.data;
  } catch (error) {
    if (axios.isAxiosError(error)) {
      throw new Error(error.response?.data?.message || 'Failed to process ABG data');
    }
    throw error;
  }
};

// Process oximetry data
export const processOximetryData = async (
  data: OximetryData
): Promise<RespiratoryDeviceResponse> => {
  try {
    const response = await api.post<RespiratoryDeviceResponse>(
      '/api/respiratory/devices/oximetry',
      data
    );
    return response.data;
  } catch (error) {
    if (axios.isAxiosError(error)) {
      throw new Error(
        error.response?.data?.message || 'Failed to process oximetry data'
      );
    }
    throw error;
  }
};

// Process imaging data
export const processImagingData = async (
  data: ImagingData
): Promise<RespiratoryDeviceResponse> => {
  try {
    const response = await api.post<RespiratoryDeviceResponse>(
      '/api/respiratory/devices/imaging',
      data
    );
    return response.data;
  } catch (error) {
    if (axios.isAxiosError(error)) {
      throw new Error(
        error.response?.data?.message || 'Failed to process imaging data'
      );
    }
    throw error;
  }
};

// Process risk assessment
export const processRiskAssessment = async (
  data: RiskAssessmentData
): Promise<RespiratoryDeviceResponse> => {
  try {
    const response = await api.post<RespiratoryDeviceResponse>(
      '/api/respiratory/devices/risk-assessment',
      data
    );
    return response.data;
  } catch (error) {
    if (axios.isAxiosError(error)) {
      throw new Error(
        error.response?.data?.message || 'Failed to process risk assessment'
      );
    }
    throw error;
  }
};
