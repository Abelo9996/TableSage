import axios from 'axios';
import { API_BASE_URL } from '@/config';
import type {
  UploadResponse,
  ProfileResponse,
  CleaningResponse,
  SchemaResponse,
  ModelResponse,
  ChatResponse,
  Dataset,
} from '@/types/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const apiService = {
  // Upload CSV file
  uploadCSV: async (file: File): Promise<UploadResponse> => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post<UploadResponse>('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // Get profiling results
  getProfile: async (datasetId: string): Promise<ProfileResponse> => {
    const response = await api.get<ProfileResponse>(`/profile/${datasetId}`);
    return response.data;
  },

  // Get cleaning suggestions
  getCleaningSuggestions: async (datasetId: string): Promise<CleaningResponse> => {
    const response = await api.get<CleaningResponse>(`/cleaning_suggestions/${datasetId}`);
    return response.data;
  },

  // Get LLM schema inference
  getSchema: async (datasetId: string): Promise<SchemaResponse> => {
    const response = await api.get<SchemaResponse>(`/schema_llm/${datasetId}`);
    return response.data;
  },

  // Train model
  trainModel: async (
    datasetId: string,
    targetColumn: string,
    modelType?: string
  ): Promise<ModelResponse> => {
    const response = await api.post<ModelResponse>('/train_model', {
      dataset_id: datasetId,
      target_column: targetColumn,
      model_type: modelType || 'auto',
    });
    return response.data;
  },

  // Chat interface
  chat: async (datasetId: string, question: string): Promise<ChatResponse> => {
    const response = await api.post<ChatResponse>('/chat', {
      dataset_id: datasetId,
      question,
    });
    return response.data;
  },

  // List datasets
  listDatasets: async (): Promise<{ datasets: Dataset[]; count: number }> => {
    const response = await api.get('/datasets');
    return response.data;
  },

  // Delete dataset
  deleteDataset: async (datasetId: string): Promise<void> => {
    await api.delete(`/datasets/${datasetId}`);
  },
};
