import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ChevronLeft, ChevronRight, ZoomIn, ZoomOut, Download, RefreshCw, FileText } from 'lucide-react';
import { useAppStore } from '../stores/appStore';

export default function PreviewPage() {
  const navigate = useNavigate();
  const { currentJob, currentDocument, settings } = useAppStore();
  const [page, setPage] = useState(1);
  const [zoom, setZoom] = useState(100);
  const totalPages = currentDocument?.pageCount || 1;

  const previewBgOptions: Record<string, string> = {
    ruled: 'repeating-linear-gradient(transparent, transparent 35px, #bfdbfe 35px, #bfdbfe 36px), #fffef0',
    plain: '#fffff8',
    grid: 'repeating-linear-gradient(#dbeafe 0, #dbeafe 1px, transparent 0, transparent), repeating-linear-gradient(90deg, #dbeafe 0, #dbeafe 1px, transparent 0, transparent), #fffff8',
  };
  const inkColorMap: Record<string, string> = { blue: '#1e40af', black: '#111827', red: '#991b1b' };
  const fontMap: Record<string, string> = {
    neat: "'Kalam', cursive",
    casual: "'Caveat', cursive",
    cursive: "'Dancing Script', cursive",
    rounded: "'Patrick Hand', cursive",
    slanted: "'Kalam', cursive",
  };

  const previewBg = previewBgOptions[settings.paper] || previewBgOptions.ruled;
  const previewColor = inkColorMap[settings.inkColor] || '#1e40af';
  const previewFont = fontMap[settings.style] || "'Kalam', cursive";

  if (!currentJob || !currentDocument) {
    navigate('/upload');
    return null;
  }

  return (
    <div className="min-h-screen bg-gray-100 flex flex-col">
      <nav className="bg-white border-b border-gray-100 px-6 h-14 flex items-center justify-between">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2 cursor-pointer" onClick={() => navigate('/')}>
            <div className="w-6 h-6 bg-gradient-to-br from-brand-500 to-accent-500 rounded-md flex items-center justify-center">
              <FileText className="w-3 h-3 text-white" />
            </div>
            <span className="font-bold">Qalivo</span>
          </div>
          <span className="text-gray-300">›</span>
          <span className="text-sm text-gray-500">Preview</span>
        </div>
        <div className="flex items-center gap-2">
          <button onClick={() => navigate('/editor')} className="btn-secondary text-sm py-2 px-4 gap-1.5">
            <RefreshCw className="w-3.5 h-3.5" /> Change Style
          </button>
          <button onClick={() => navigate('/export')} className="btn-primary text-sm py-2 px-4">
            <Download className="w-3.5 h-3.5" /> Download
          </button>
        </div>
      </nav>

      {/* Toolbar */}
      <div className="bg-white border-b border-gray-100 px-6 py-2 flex items-center gap-4">
        <div className="flex items-center gap-1">
          <button onClick={() => setPage(Math.max(1, page - 1))} disabled={page === 1}
            className="p-1.5 hover:bg-gray-100 rounded-lg disabled:opacity-30 transition-colors">
            <ChevronLeft className="w-4 h-4" />
          </button>
          <span className="text-sm px-3">Page {page} of {totalPages}</span>
          <button onClick={() => setPage(Math.min(totalPages, page + 1))} disabled={page === totalPages}
            className="p-1.5 hover:bg-gray-100 rounded-lg disabled:opacity-30 transition-colors">
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
        <div className="w-px h-5 bg-gray-200" />
        <div className="flex items-center gap-1">
          <button onClick={() => setZoom(Math.max(50, zoom - 25))} className="p-1.5 hover:bg-gray-100 rounded-lg transition-colors">
            <ZoomOut className="w-4 h-4" />
          </button>
          <span className="text-sm px-2 w-16 text-center">{zoom}%</span>
          <button onClick={() => setZoom(Math.min(200, zoom + 25))} className="p-1.5 hover:bg-gray-100 rounded-lg transition-colors">
            <ZoomIn className="w-4 h-4" />
          </button>
        </div>
      </div>

      <div className="flex-1 flex items-start justify-center p-8 overflow-auto">
        <motion.div key={page} initial={{ opacity: 0, scale: 0.98 }} animate={{ opacity: 1, scale: 1 }}
          style={{ width: `${zoom * 2.1}px`, maxWidth: '100%' }}
          className="bg-white rounded-xl shadow-2xl overflow-hidden">
          {/* Page content simulation */}
          <div className="relative p-12 min-h-[800px]"
            style={{ background: previewBg, backgroundSize: previewBg.includes('grid') ? '28px 28px' : 'auto' }}>
            {settings.paper === 'ruled' && (
              <div className="absolute left-16 top-0 bottom-0 w-px bg-red-300 opacity-60" />
            )}
            <div className="pl-8 space-y-0" style={{ fontFamily: previewFont, fontSize: `${settings.fontSize}px`, color: previewColor, lineHeight: settings.lineSpacing, letterSpacing: `${settings.letterSpacing}px`, transform: `skewX(${settings.writingSlant}deg)` }}>
              <p className="font-bold">Page {page} — {currentDocument.filename}</p>
              <p>The quick brown fox jumps over the lazy dog.</p>
              <p>Machine learning is a subset of artificial intelligence that provides systems the ability to automatically learn.</p>
              <p>The process begins with observations of data, such as examples, direct experience, or instruction.</p>
              <p>In general, learning tasks can be understood as finding a good hypothesis from a hypothesis class.</p>
              <p>It seeks to find rules that map inputs to outputs given a set of example input-output pairs.</p>
              <p>Supervised learning algorithms build a mathematical model of a set of data.</p>
              <p>The data contains both the inputs and the desired outputs. The data is known as training data.</p>
              <p>Each training example is called a training sample. In the mathematical model, each training sample is represented by an array or vector.</p>
              <p>Supervised learning algorithms include classification and regression.</p>
              <p>Classification algorithms are used when the outputs are restricted to a limited set of values.</p>
              <p>For a classification algorithm that filters emails, the input would be an incoming email.</p>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
