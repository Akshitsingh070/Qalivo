import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { FileText, Sparkles, ArrowRight, Loader2 } from 'lucide-react';
import { useAppStore } from '../stores/appStore';
import { startConversion, getJobStatus } from '../services/api';
import type { HandwritingStyle, InkColor, PaperStyle, GenerationEngine } from '../types';

const STYLES: { id: HandwritingStyle; label: string; font: string }[] = [
  { id: 'neat', label: 'Neat Student', font: "'Kalam', cursive" },
  { id: 'casual', label: 'Casual Natural', font: "'Caveat', cursive" },
  { id: 'cursive', label: 'Cursive', font: "'Dancing Script', cursive" },
  { id: 'rounded', label: 'Rounded', font: "'Patrick Hand', cursive" },
  { id: 'slanted', label: 'Slightly Slanted', font: "'Kalam', cursive" },
];

const PAPERS = [
  { id: 'ruled' as PaperStyle, label: 'Ruled Notebook', bg: 'repeating-linear-gradient(transparent, transparent 35px, #bfdbfe 35px, #bfdbfe 36px), #fffef0' },
  { id: 'plain' as PaperStyle, label: 'Plain Paper', bg: '#fffff8' },
  { id: 'grid' as PaperStyle, label: 'Grid Paper', bg: 'repeating-linear-gradient(#dbeafe 0, #dbeafe 1px, transparent 0, transparent), repeating-linear-gradient(90deg, #dbeafe 0, #dbeafe 1px, transparent 0, transparent), #fffff8' },
];

const INK_COLORS = [
  { id: 'blue' as InkColor, label: 'Blue', color: '#1e40af' },
  { id: 'black' as InkColor, label: 'Black', color: '#111827' },
  { id: 'red' as InkColor, label: 'Red', color: '#991b1b' },
];

function SliderField({ label, value, min, max, step, onChange }: { label: string; value: number; min: number; max: number; step: number; onChange: (v: number) => void }) {
  return (
    <div>
      <div className="flex justify-between text-sm mb-1">
        <span className="text-gray-600">{label}</span>
        <span className="font-medium text-gray-900">{value}</span>
      </div>
      <input type="range" min={min} max={max} step={step} value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-brand-600" />
    </div>
  );
}

export default function EditorPage() {
  const navigate = useNavigate();
  const { currentDocument, settings, updateSettings, setCurrentJob } = useAppStore();
  const [converting, setConverting] = useState(false);
  const [progress, setProgress] = useState(0);
  const [progressMsg, setProgressMsg] = useState('');
  const previewColor = INK_COLORS.find(c => c.id === settings.inkColor)?.color || '#1e40af';
  const previewFont = STYLES.find(s => s.id === settings.style)?.font || "'Kalam', cursive";
  const previewBg = PAPERS.find(p => p.id === settings.paper)?.bg || '';

  useEffect(() => {
    if (!currentDocument) navigate('/upload');
  }, [currentDocument, navigate]);

  const handleConvert = async () => {
    if (!currentDocument) return;
    setConverting(true);
    setProgress(10);
    setProgressMsg('Starting conversion...');
    try {
      const job = await startConversion(currentDocument.id, settings);
      setCurrentJob(job);
      let attempts = 0;
      const poll = setInterval(async () => {
        attempts++;
        const status = await getJobStatus(job.id);
        setProgress(status.progress || Math.min(10 + attempts * 10, 90));
        setProgressMsg(status.message || 'Processing...');
        if (status.status === 'completed' || status.status === 'failed') {
          clearInterval(poll);
          setCurrentJob(status);
          if (status.status === 'completed') {
            setProgress(100);
            setTimeout(() => navigate('/preview'), 500);
          } else {
            setConverting(false);
          }
        }
      }, 2000);
    } catch {
      setConverting(false);
    }
  };

  if (!currentDocument) return null;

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
        <span className="text-sm text-gray-500 truncate max-w-48">{currentDocument.filename}</span>
        <span className="text-gray-300">›</span>
        <span className="text-sm text-gray-500">Customize</span>
      </nav>

      <div className="flex-1 flex overflow-hidden">
        {/* Settings Panel */}
        <div className="w-80 bg-white border-r border-gray-100 overflow-y-auto flex-shrink-0">
          <div className="p-6 space-y-8">
            {/* Engine */}
            <div>
              <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3">Generation Engine</h3>
              <div className="grid grid-cols-2 gap-2">
                {(['font', 'ai'] as GenerationEngine[]).map((eng) => (
                  <button key={eng} onClick={() => updateSettings({ engine: eng })}
                    className={`p-3 rounded-xl border text-sm font-medium text-center transition-all ${settings.engine === eng ? 'border-brand-400 bg-brand-50 text-brand-700' : 'border-gray-200 text-gray-600 hover:border-gray-300'}`}>
                    {eng === 'font' ? '📝 Font-Based' : '🤖 AI Engine'}
                    {eng === 'ai' && <div className="text-xs text-gray-400 font-normal mt-0.5">Beta</div>}
                  </button>
                ))}
              </div>
            </div>

            {/* Style */}
            <div>
              <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3">Handwriting Style</h3>
              <div className="space-y-2">
                {STYLES.map((s) => (
                  <button key={s.id} onClick={() => updateSettings({ style: s.id })}
                    className={`w-full p-3 rounded-xl border text-left transition-all ${settings.style === s.id ? 'border-brand-400 bg-brand-50' : 'border-gray-200 hover:border-gray-300'}`}>
                    <span style={{ fontFamily: s.font, fontSize: '15px', color: previewColor }}>{s.label}</span>
                  </button>
                ))}
              </div>
            </div>

            {/* Ink */}
            <div>
              <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3">Ink Colour</h3>
              <div className="flex gap-3">
                {INK_COLORS.map((c) => (
                  <button key={c.id} onClick={() => updateSettings({ inkColor: c.id })}
                    title={c.label}
                    className={`w-9 h-9 rounded-full border-2 transition-all ${settings.inkColor === c.id ? 'border-gray-900 scale-110' : 'border-transparent'}`}
                    style={{ backgroundColor: c.color }} />
                ))}
              </div>
            </div>

            {/* Paper */}
            <div>
              <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3">Paper Style</h3>
              <div className="space-y-2">
                {PAPERS.map((p) => (
                  <button key={p.id} onClick={() => updateSettings({ paper: p.id })}
                    className={`w-full p-3 rounded-xl border text-sm font-medium text-left transition-all ${settings.paper === p.id ? 'border-brand-400 bg-brand-50 text-brand-700' : 'border-gray-200 text-gray-600 hover:border-gray-300'}`}>
                    {p.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Fine Tuning */}
            <div>
              <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-4">Fine Tuning</h3>
              <div className="space-y-5">
                <SliderField label="Font Size" value={settings.fontSize} min={12} max={28} step={1} onChange={(v) => updateSettings({ fontSize: v })} />
                <SliderField label="Line Spacing" value={settings.lineSpacing} min={1} max={3} step={0.1} onChange={(v) => updateSettings({ lineSpacing: v })} />
                <SliderField label="Letter Spacing" value={settings.letterSpacing} min={-2} max={5} step={0.5} onChange={(v) => updateSettings({ letterSpacing: v })} />
                <SliderField label="Writing Slant (°)" value={settings.writingSlant} min={-15} max={15} step={1} onChange={(v) => updateSettings({ writingSlant: v })} />
                <SliderField label="Writing Density" value={settings.writingDensity} min={0.5} max={1} step={0.05} onChange={(v) => updateSettings({ writingDensity: v })} />
              </div>
            </div>
          </div>
        </div>

        {/* Preview + Action */}
        <div className="flex-1 flex flex-col p-8 overflow-auto">
          <div className="flex-1 flex flex-col items-center">
            <h2 className="text-xl font-bold text-gray-900 mb-6 self-start">Live Preview</h2>

            {/* Notebook page preview */}
            <div className="w-full max-w-xl rounded-xl overflow-hidden shadow-xl border border-gray-200">
              <div className="relative p-10 min-h-96"
                style={{ background: previewBg, backgroundSize: previewBg.includes('grid') ? '28px 28px' : 'auto' }}>
                {settings.paper === 'ruled' && (
                  <div className="absolute left-14 top-0 bottom-0 w-px bg-red-300 opacity-60" />
                )}
                <div className="pl-6" style={{ fontFamily: previewFont, fontSize: `${settings.fontSize}px`, color: previewColor, lineHeight: settings.lineSpacing, letterSpacing: `${settings.letterSpacing}px`, transform: `skewX(${settings.writingSlant}deg)` }}>
                  <p>The quick brown fox jumps over the lazy dog.</p>
                  <p>Machine learning is a powerful technique.</p>
                  <p>This is how your document will look.</p>
                  <p>Natural handwriting variations are applied.</p>
                  <p>Each line is carefully placed on the page.</p>
                </div>
              </div>
            </div>

            <div className="mt-8 card p-4 w-full max-w-xl">
              <div className="flex justify-between text-sm text-gray-600 mb-1">
                <span>Document</span>
                <span className="font-medium">{currentDocument.filename}</span>
              </div>
              <div className="flex justify-between text-sm text-gray-600">
                <span>Pages</span>
                <span className="font-medium">{currentDocument.pageCount || '—'}</span>
              </div>
            </div>
          </div>

          {/* Convert button */}
          <div className="mt-6 max-w-xl w-full mx-auto">
            {converting ? (
              <div className="card p-6">
                <div className="flex justify-between text-sm mb-3">
                  <span className="text-gray-600 flex items-center gap-2"><Loader2 className="w-4 h-4 animate-spin" />{progressMsg}</span>
                  <span className="font-semibold text-brand-600">{progress}%</span>
                </div>
                <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
                  <motion.div className="h-full bg-gradient-to-r from-brand-500 to-accent-500 rounded-full"
                    animate={{ width: `${progress}%` }} transition={{ duration: 0.5 }} />
                </div>
              </div>
            ) : (
              <button onClick={handleConvert} className="btn-primary w-full justify-center py-4 text-base">
                <Sparkles className="w-5 h-5" />
                Generate Handwritten PDF
                <ArrowRight className="w-5 h-5" />
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
