import { useState, useCallback } from 'react';
import { useDropzone, type FileRejection } from 'react-dropzone';
import { motion, AnimatePresence } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { Upload, FileText, AlertCircle, CheckCircle, X, ArrowRight, Loader2 } from 'lucide-react';
import { useAppStore } from '../stores/appStore';
import { uploadDocument } from '../services/api';

function formatSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export default function UploadPage() {
  const navigate = useNavigate();
  const { setCurrentDocument, setUploadProgress, uploadProgress } = useAppStore();
  const [file, setFile] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);
  const [uploaded, setUploaded] = useState(false);

  const onDrop = useCallback((accepted: File[], rejected: FileRejection[]) => {
    setError(null);
    if (rejected.length > 0) {
      setError('Only PDF files are accepted.');
      return;
    }
    const f = accepted[0];
    if (f.size > 50 * 1024 * 1024) {
      setError('File must be smaller than 50 MB.');
      return;
    }
    setFile(f);
    setUploaded(false);
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'] },
    multiple: false,
  });

  const handleUpload = async () => {
    if (!file) return;
    setUploading(true);
    setError(null);
    try {
      const doc = await uploadDocument(file, (p) => setUploadProgress(p));
      setCurrentDocument(doc);
      setUploaded(true);
      setTimeout(() => navigate('/editor'), 800);
    } catch (err: unknown) {
      const e = err as { response?: { data?: { detail?: string } } };
      setError(e?.response?.data?.detail || 'Upload failed. Please try again.');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      <nav className="bg-white border-b border-gray-100 px-6 h-16 flex items-center gap-4">
        <div className="flex items-center gap-2 cursor-pointer" onClick={() => navigate('/')}>
          <div className="w-7 h-7 bg-gradient-to-br from-brand-500 to-accent-500 rounded-lg flex items-center justify-center">
            <FileText className="w-3.5 h-3.5 text-white" />
          </div>
          <span className="font-bold text-lg">Qalivo</span>
        </div>
        <span className="text-gray-300">›</span>
        <span className="text-sm text-gray-500">Upload PDF</span>
      </nav>

      <div className="flex-1 flex items-center justify-center p-6">
        <div className="w-full max-w-2xl">
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="text-center mb-8">
            <h1 className="text-3xl font-bold text-gray-900 mb-2">Upload Your PDF</h1>
            <p className="text-gray-500">We support text-based, scanned, and mixed PDFs up to 50 MB.</p>
          </motion.div>

          <AnimatePresence>
            {error && (
              <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
                className="mb-4 p-4 bg-red-50 border border-red-200 rounded-xl flex items-center gap-3 text-red-700">
                <AlertCircle className="w-5 h-5 flex-shrink-0" />
                <span className="text-sm">{error}</span>
                <button onClick={() => setError(null)} className="ml-auto"><X className="w-4 h-4" /></button>
              </motion.div>
            )}
          </AnimatePresence>

          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}>
            {!file ? (
              <div {...getRootProps()}
                className={`card p-16 text-center cursor-pointer border-2 border-dashed transition-all ${isDragActive ? 'border-brand-400 bg-brand-50' : 'border-gray-200 hover:border-brand-300 hover:bg-gray-50'}`}>
                <input {...getInputProps()} />
                <div className="w-16 h-16 bg-brand-50 rounded-2xl flex items-center justify-center mx-auto mb-4">
                  <Upload className={`w-7 h-7 ${isDragActive ? 'text-brand-600' : 'text-brand-400'}`} />
                </div>
                <h3 className="font-semibold text-gray-900 mb-2">
                  {isDragActive ? 'Drop your PDF here' : 'Drag & drop your PDF'}
                </h3>
                <p className="text-sm text-gray-400 mb-4">or click to browse files</p>
                <div className="inline-flex items-center gap-2 px-4 py-2 bg-brand-50 rounded-lg text-xs text-brand-600 font-medium">
                  PDF only · Max 50 MB · Text + scanned supported
                </div>
              </div>
            ) : (
              <div className="card p-6">
                <div className="flex items-start gap-4 mb-6">
                  <div className="w-12 h-12 bg-red-50 rounded-xl flex items-center justify-center flex-shrink-0">
                    <FileText className="w-6 h-6 text-red-500" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="font-semibold text-gray-900 truncate">{file.name}</p>
                    <p className="text-sm text-gray-400 mt-0.5">{formatSize(file.size)}</p>
                  </div>
                  <button onClick={() => { setFile(null); setUploaded(false); }} className="p-1.5 hover:bg-gray-100 rounded-lg transition-colors">
                    <X className="w-4 h-4 text-gray-400" />
                  </button>
                </div>

                {uploading && (
                  <div className="mb-6">
                    <div className="flex justify-between text-sm mb-2">
                      <span className="text-gray-500">Uploading...</span>
                      <span className="font-medium text-brand-600">{uploadProgress}%</span>
                    </div>
                    <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
                      <motion.div className="h-full bg-gradient-to-r from-brand-500 to-accent-500 rounded-full"
                        initial={{ width: 0 }} animate={{ width: `${uploadProgress}%` }} transition={{ duration: 0.3 }} />
                    </div>
                  </div>
                )}

                {uploaded ? (
                  <div className="flex items-center gap-2 text-green-600 font-medium">
                    <CheckCircle className="w-5 h-5" /> Upload complete! Redirecting...
                  </div>
                ) : (
                  <div className="flex gap-3">
                    <button onClick={() => setFile(null)} className="btn-secondary flex-1">Choose Different File</button>
                    <button onClick={handleUpload} disabled={uploading} className="btn-primary flex-1 justify-center">
                      {uploading ? <><Loader2 className="w-4 h-4 animate-spin" /> Uploading...</> : <>Continue <ArrowRight className="w-4 h-4" /></>}
                    </button>
                  </div>
                )}
              </div>
            )}
          </motion.div>
        </div>
      </div>
    </div>
  );
}
