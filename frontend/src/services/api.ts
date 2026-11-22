import axios, { type InternalAxiosRequestConfig, type AxiosProgressEvent } from 'axios';

const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: `${BASE_URL}/api/v1`,
  timeout: 60000,
});

api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = localStorage.getItem('auth_token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const uploadDocument = async (file: File, onProgress?: (p: number) => void) => {
  const form = new FormData();
  form.append('file', file);
  const { data } = await api.post('/upload', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: (e: AxiosProgressEvent) => {
      if (onProgress && e.total) {
        onProgress(Math.round((e.loaded * 100) / e.total));
      }
    },
  });
  return data;
};

export const startConversion = async (documentId: string, settings: object) => {
  const { data } = await api.post('/convert', { document_id: documentId, settings });
  return data;
};

export const getJobStatus = async (jobId: string) => {
  const { data } = await api.get(`/jobs/${jobId}`);
  return data;
};

export const getStyles = async () => {
  const { data } = await api.get('/styles');
  return data;
};

export const compressDocument = async (jobId: string, mode: string) => {
  const { data } = await api.post('/compress', { job_id: jobId, mode });
  return data;
};

export const downloadDocument = async (jobId: string) => {
  const { data } = await api.get(`/download/${jobId}`, { responseType: 'blob' });
  return data;
};

export const getHistory = async () => {
  const { data } = await api.get('/history');
  return data;
};
