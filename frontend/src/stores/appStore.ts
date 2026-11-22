import { create } from 'zustand';
import type { ConversionJob, Document, ConversionSettings } from '../types';

interface AppState {
  currentDocument: Document | null;
  currentJob: ConversionJob | null;
  uploadProgress: number;
  settings: ConversionSettings;
  setCurrentDocument: (doc: Document | null) => void;
  setCurrentJob: (job: ConversionJob | null) => void;
  setUploadProgress: (p: number) => void;
  updateSettings: (s: Partial<ConversionSettings>) => void;
  resetAll: () => void;
}

const defaultSettings: ConversionSettings = {
  engine: 'font',
  style: 'neat',
  inkColor: 'blue',
  paper: 'ruled',
  fontSize: 18,
  lineSpacing: 1.8,
  letterSpacing: 0.5,
  marginTop: 60,
  marginLeft: 80,
  writingSlant: -5,
  writingDensity: 0.85,
};

export const useAppStore = create<AppState>((set) => ({
  currentDocument: null,
  currentJob: null,
  uploadProgress: 0,
  settings: defaultSettings,
  setCurrentDocument: (doc: Document | null) => set({ currentDocument: doc }),
  setCurrentJob: (job: ConversionJob | null) => set({ currentJob: job }),
  setUploadProgress: (p: number) => set({ uploadProgress: p }),
  updateSettings: (s: Partial<ConversionSettings>) =>
    set((state: AppState) => ({ settings: { ...state.settings, ...s } })),
  resetAll: () =>
    set({
      currentDocument: null,
      currentJob: null,
      uploadProgress: 0,
      settings: defaultSettings,
    }),
}));
