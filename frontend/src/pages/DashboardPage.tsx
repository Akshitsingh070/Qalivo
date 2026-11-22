import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { FileText, Plus, Clock, CheckCircle, XCircle, Loader2 } from 'lucide-react';
import { getHistory } from '../services/api';
import { useAppStore } from '../stores/appStore';

interface HistoryItem {
  id: string;
  filename: string;
  status: string;
  createdAt: string;
  engine: string;
}

export default function DashboardPage() {
  const navigate = useNavigate();
  const { resetAll } = useAppStore();
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getHistory()
      .then((data) => setHistory(data))
      .catch(() => setHistory([]))
      .finally(() => setLoading(false));
  }, []);

  const statusIcon = (status: string) => {
    if (status === 'completed') return <CheckCircle className="w-4 h-4 text-green-500" />;
    if (status === 'failed') return <XCircle className="w-4 h-4 text-red-500" />;
    return <Loader2 className="w-4 h-4 text-brand-500 animate-spin" />;
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white border-b border-gray-100 px-6 h-16 flex items-center justify-between">
        <div className="flex items-center gap-2 cursor-pointer" onClick={() => navigate('/')}>
          <div className="w-7 h-7 bg-gradient-to-br from-brand-500 to-accent-500 rounded-lg flex items-center justify-center">
            <FileText className="w-3.5 h-3.5 text-white" />
          </div>
          <span className="font-bold text-lg">Qalivo</span>
        </div>
        <button onClick={() => { resetAll(); navigate('/upload'); }} className="btn-primary text-sm py-2 px-4">
          <Plus className="w-4 h-4" /> New Conversion
        </button>
      </nav>

      <div className="max-w-4xl mx-auto px-6 py-10">
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
          <h1 className="text-2xl font-bold text-gray-900 mb-2">My Conversions</h1>
          <p className="text-gray-500 mb-8">Your recent handwriting conversion history.</p>

          {loading ? (
            <div className="flex items-center justify-center py-20">
              <Loader2 className="w-6 h-6 text-brand-500 animate-spin" />
            </div>
          ) : history.length === 0 ? (
            <div className="card p-16 text-center">
              <div className="w-16 h-16 bg-gray-100 rounded-2xl flex items-center justify-center mx-auto mb-4">
                <FileText className="w-7 h-7 text-gray-400" />
              </div>
              <h3 className="font-semibold text-gray-900 mb-2">No conversions yet</h3>
              <p className="text-gray-400 text-sm mb-6">Upload a PDF to get started.</p>
              <button onClick={() => navigate('/upload')} className="btn-primary">
                <Plus className="w-4 h-4" /> Upload a PDF
              </button>
            </div>
          ) : (
            <div className="space-y-3">
              {history.map((item) => (
                <div key={item.id} className="card p-4 flex items-center gap-4">
                  <div className="w-10 h-10 bg-red-50 rounded-xl flex items-center justify-center flex-shrink-0">
                    <FileText className="w-5 h-5 text-red-400" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="font-medium text-gray-900 truncate">{item.filename}</p>
                    <div className="flex items-center gap-3 text-xs text-gray-400 mt-0.5">
                      <span className="flex items-center gap-1"><Clock className="w-3 h-3" />{new Date(item.createdAt).toLocaleDateString()}</span>
                      <span className="bg-gray-100 px-2 py-0.5 rounded-full">{item.engine}</span>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    {statusIcon(item.status)}
                    <span className="text-xs text-gray-500 capitalize">{item.status}</span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </motion.div>
      </div>
    </div>
  );
}
