export type HandwritingStyle = 'neat' | 'casual' | 'cursive' | 'rounded' | 'slanted';
export type GenerationEngine = 'font' | 'ai';
export type InkColor = 'blue' | 'black' | 'red';
export type PaperStyle = 'ruled' | 'plain' | 'grid';
export type CompressionMode = 'high_quality' | 'balanced' | 'small';
export type JobStatus = 'pending' | 'processing' | 'completed' | 'failed';

export interface ConversionSettings {
  engine: GenerationEngine;
  style: HandwritingStyle;
  inkColor: InkColor;
  paper: PaperStyle;
  fontSize: number;
  lineSpacing: number;
  letterSpacing: number;
  marginTop: number;
  marginLeft: number;
  writingSlant: number;
  writingDensity: number;
}

export interface Document {
  id: string;
  filename: string;
  fileSize: number;
  pageCount: number;
  uploadedAt: string;
  storageUrl: string;
}

export interface ConversionJob {
  id: string;
  documentId: string;
  status: JobStatus;
  progress: number;
  engine: GenerationEngine;
  settings: ConversionSettings;
  createdAt: string;
  outputUrl?: string;
}

export interface HandwritingStyleInfo {
  id: string;
  name: string;
  type: 'font' | 'ai';
  previewUrl: string;
  description: string;
}
