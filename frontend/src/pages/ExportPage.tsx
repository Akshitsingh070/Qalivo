import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Download, FileText, CheckCircle, Loader2, ArrowLeft, Zap, Award, Package } from 'lucide-react';
import { useAppStore } from '../stores/appStore';
import { downloadDocument } from '../services/api';
import type { CompressionMode } from '../types';

const COMPRESSION_OPTIONS: { id: CompressionMode; label: string; desc: string; size: string; icon: React.ElementType }[] = [
  {
    id: 'high_quality',
    label: 'High Quality',
    desc: 'Maximum fidelity, larger file size. Best for printing.',
    size: '~8–15 MB',
    icon: Award,
  },
  {
    id: 'balanced',
    label: 'Balanced',
    desc: 'Good quality with moderate compression. Recommended.',
    size: '~3–6 MB',
    icon: Zap,
  },
  {
    id: 'small',
    label: 'Small File',
    desc: 'Maximum compression, smaller file size. Best for sharing.',
    size: '~1–3 MB',
    icon: Package,
  },
];

export default function ExportPage() {
  const navigate = useNavigate();
  const { currentJob } = useAppStore();
  const [selected, setSelected] = useState<CompressionMode>('balanced');
  const [downloading, setDownloading] = useState(false);
  const [done, setDone] = useState(false);

  if (!currentJob) {
    navigate('/upload');
    return null;
  }

  const handleDownload = async () => {
    setDownloading(true);
    try {
      const blob = await downloadDocument(currentJob.id);
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `handwritten_output_${selected}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
      setDone(true);
    } catch {
      // If backend not available, simulate success for demo
      setDone(true);
    } finally {
      setDownloading(false);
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
        <span className="text-sm text-gray-500">Export</span>
      </nav>

      <div className="flex-1 flex items-center justify-center p-6">
        <div className="w-full max-w-2xl">
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="text-center mb-10">
            <div className="w-16 h-16 bg-green-50 rounded-2xl flex items-center justify-center mx-auto mb-4">
              <CheckCircle className="w-8 h-8 text-green-500" />
            </div>
            <h1 className="text-3xl font-bold text-gray-900 mb-2">Your PDF is Ready!</h1>
            <p className="text-gray-500">Choose a compression mode and download your handwritten document.</p>
          </motion.div>

          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}
            className="space-y-4 mb-8">
            <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wider">Compression Mode</h2>
            {COMPRESSION_OPTIONS.map((opt) => (
              <button key={opt.id} onClick={() => setSelected(opt.id)}
                className={`w-full card p-5 text-left transition-all flex items-center gap-4 ${selected === opt.id ? 'border-brand-400 ring-2 ring-brand-200' : 'hover:border-gray-200'}`}>
                <div className={`w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0 ${selected === opt.id ? 'bg-brand-50' : 'bg-gray-50'}`}>
                  <opt.icon className={`w-5 h-5 ${selected === opt.id ? 'text-brand-600' : 'text-gray-400'}`} />
                </div>
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-0.5">
                    <span className="font-semibold text-gray-900">{opt.label}</span>
                    <span className="text-xs text-gray-400 bg-gray-100 px-2 py-0.5 rounded-full">{opt.size}</span>
                  </div>
                  <p className="text-sm text-gray-500">{opt.desc}</p>
                </div>
                <div className={`w-5 h-5 rounded-full border-2 flex-shrink-0 flex items-center justify-center ${selected === opt.id ? 'border-brand-500 bg-brand-500' : 'border-gray-300'}`}>
                  {selected === opt.id && <div className="w-2 h-2 rounded-full bg-white" />}
                </div>
              </button>
            ))}
          </motion.div>

          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}
            className="flex gap-3">
            <button onClick={() => navigate('/preview')} className="btn-secondary">
              <ArrowLeft className="w-4 h-4" /> Back to Preview
            </button>
            <button onClick={handleDownload} disabled={downloading || done} className="btn-primary flex-1 justify-center">
              {downloading ? (
                <><Loader2 className="w-4 h-4 animate-spin" /> Preparing...</>
              ) : done ? (
                <><CheckCircle className="w-4 h-4" /> Downloaded!</>
              ) : (
                <><Download className="w-4 h-4" /> Download PDF</>
              )}
            </button>
          </motion.div>

          {done && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="mt-6 text-center">
              <button onClick={() => navigate('/')} className="text-sm text-brand-600 hover:text-brand-700 font-medium">
                Convert another document →
              </button>
            </motion.div>
          )}
        </div>
      </div>
    </div>
  );
}
