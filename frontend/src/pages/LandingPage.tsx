import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';
import { ArrowRight, FileText, Sparkles, Download, ChevronDown, Check, Zap, Shield, Layers } from 'lucide-react';

const fadeUp = {
  hidden: { opacity: 0, y: 24 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.5 } },
};

const stagger = {
  visible: { transition: { staggerChildren: 0.1 } },
};

const STYLES = [
  { name: 'Neat Student', font: "'Kalam', cursive", color: '#1e40af', desc: 'Clean, legible student handwriting' },
  { name: 'Casual Natural', font: "'Caveat', cursive", color: '#1e3a8a', desc: 'Relaxed everyday handwriting' },
  { name: 'Cursive', font: "'Dancing Script', cursive", color: '#1d4ed8', desc: 'Flowing connected letters' },
  { name: 'Rounded', font: "'Patrick Hand', cursive", color: '#2563eb', desc: 'Soft rounded letterforms' },
];

const FEATURES = [
  { icon: Zap, title: 'Two Engines', desc: 'Font-based for instant results, AI-powered for maximum realism.' },
  { icon: Layers, title: 'Notebook Rendering', desc: 'Ruled lines, red margin, A4 format — just like real notebook paper.' },
  { icon: Shield, title: 'Privacy First', desc: 'Your documents are processed securely and deleted automatically.' },
  { icon: Download, title: 'Compressed Output', desc: 'Three export modes to balance quality vs. file size.' },
];

const HOW_IT_WORKS = [
  { step: '01', title: 'Upload Your PDF', desc: 'Drag and drop any PDF — text-based or scanned.' },
  { step: '02', title: 'Customize Style', desc: 'Pick handwriting style, ink colour, and paper type.' },
  { step: '03', title: 'Generate & Preview', desc: 'Our engine renders your document page by page.' },
  { step: '04', title: 'Download', desc: 'Export as a compressed, print-ready PDF.' },
];

const FAQS = [
  { q: 'What types of PDFs are supported?', a: 'Text-based, scanned, and mixed PDFs are all supported. Scanned pages go through OCR automatically.' },
  { q: 'Is this real handwriting or just a font?', a: 'We offer both. Font-based generation uses licensed handwriting fonts. AI generation uses a custom-trained model.' },
  { q: 'Are my documents stored permanently?', a: 'No. Documents are automatically deleted after 24 hours. We never use your content for training without explicit consent.' },
  { q: 'Can I collect custom handwriting styles?', a: 'Yes. Our dataset collection system allows volunteers to contribute their handwriting styles with full licensing consent.' },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-white">
      {/* Nav */}
      <nav className="fixed top-0 left-0 right-0 z-50 bg-white/80 backdrop-blur-md border-b border-gray-100">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-gradient-to-br from-brand-500 to-accent-500 rounded-lg flex items-center justify-center">
              <FileText className="w-4 h-4 text-white" />
            </div>
            <span className="font-bold text-xl">Qalivo</span>
          </div>
          <div className="hidden md:flex items-center gap-8 text-sm font-medium text-gray-600">
            <a href="#features" className="hover:text-gray-900 transition-colors">Features</a>
            <a href="#how-it-works" className="hover:text-gray-900 transition-colors">How It Works</a>
            <a href="#pricing" className="hover:text-gray-900 transition-colors">Pricing</a>
            <a href="#faq" className="hover:text-gray-900 transition-colors">FAQ</a>
          </div>
          <div className="flex items-center gap-3">
            <Link to="/dashboard" className="btn-secondary text-sm py-2 px-4">Sign In</Link>
            <Link to="/upload" className="btn-primary text-sm py-2 px-4">Get Started</Link>
          </div>
        </div>
      </nav>

      {/* Hero */}
      <section className="pt-32 pb-24 px-6">
        <div className="max-w-4xl mx-auto text-center">
          <motion.div initial="hidden" animate="visible" variants={stagger}>
            <motion.div variants={fadeUp} className="inline-flex items-center gap-2 px-4 py-2 bg-brand-50 text-brand-700 rounded-full text-sm font-medium mb-6">
              <Sparkles className="w-4 h-4" />
              AI-Powered Handwriting Generation
            </motion.div>
            <motion.h1 variants={fadeUp} className="text-5xl md:text-7xl font-extrabold text-gray-900 leading-tight mb-6">
              Turn Your Documents Into{' '}
              <span className="bg-gradient-to-r from-brand-600 to-accent-500 bg-clip-text text-transparent">
                Handwritten Notes.
              </span>
            </motion.h1>
            <motion.p variants={fadeUp} className="text-xl text-gray-500 max-w-2xl mx-auto mb-10">
              Transform digital PDFs into beautiful, natural-looking handwritten notebook pages. Powered by real AI — not just a font.
            </motion.p>
            <motion.div variants={fadeUp} className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link to="/upload" className="btn-primary text-base px-8 py-4">
                Upload a PDF <ArrowRight className="w-5 h-5" />
              </Link>
              <a href="#how-it-works" className="btn-secondary text-base px-8 py-4">
                See How It Works <ChevronDown className="w-5 h-5" />
              </a>
            </motion.div>
          </motion.div>
        </div>
      </section>

      {/* Before/After Comparison */}
      <section className="py-20 px-6 bg-gray-50">
        <div className="max-w-6xl mx-auto">
          <motion.div initial="hidden" whileInView="visible" viewport={{ once: true }} variants={stagger}
            className="text-center mb-16">
            <motion.h2 variants={fadeUp} className="text-4xl font-bold text-gray-900 mb-4">See the Difference</motion.h2>
            <motion.p variants={fadeUp} className="text-lg text-gray-500">From digital text to realistic handwritten notes</motion.p>
          </motion.div>
          <div className="grid md:grid-cols-2 gap-8">
            <motion.div initial="hidden" whileInView="visible" viewport={{ once: true }} variants={fadeUp}
              className="card p-6">
              <div className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-4 flex items-center gap-2">
                <FileText className="w-4 h-4" /> Original PDF
              </div>
              <div className="bg-gray-50 rounded-xl p-6 font-mono text-sm text-gray-700 leading-7 border border-gray-100">
                <p className="font-bold mb-2">Chapter 1: Introduction to Machine Learning</p>
                <p>Machine learning is a subset of artificial intelligence that provides systems the ability to automatically learn and improve from experience without being explicitly programmed.</p>
                <p className="mt-3">The process begins with observations of data, such as examples, direct experience, or instruction.</p>
              </div>
            </motion.div>
            <motion.div initial="hidden" whileInView="visible" viewport={{ once: true }} variants={fadeUp}
              className="card p-6">
              <div className="text-xs font-semibold text-brand-600 uppercase tracking-wider mb-4 flex items-center gap-2">
                <Sparkles className="w-4 h-4" /> Handwritten Output
              </div>
              <div className="rounded-xl p-6 leading-9 border border-blue-100 relative overflow-hidden"
                style={{ background: 'repeating-linear-gradient(transparent, transparent 35px, #bfdbfe 35px, #bfdbfe 36px), #fffef0' }}>
                <div className="absolute left-14 top-0 bottom-0 w-px bg-red-300 opacity-60" />
                <div className="pl-8 text-blue-900" style={{ fontFamily: "'Kalam', cursive", fontSize: '17px' }}>
                  <p className="font-bold mb-1">Chapter 1: Introduction to Machine Learning</p>
                  <p>Machine learning is a subset of artificial intelligence that provides systems the ability to automatically learn and improve.</p>
                  <p className="mt-2">The process begins with observations of data...</p>
                </div>
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Style Gallery */}
      <section className="py-20 px-6">
        <div className="max-w-6xl mx-auto">
          <motion.div initial="hidden" whileInView="visible" viewport={{ once: true }} variants={stagger}
            className="text-center mb-16">
            <motion.h2 variants={fadeUp} className="text-4xl font-bold text-gray-900 mb-4">Handwriting Styles</motion.h2>
            <motion.p variants={fadeUp} className="text-lg text-gray-500">Choose from multiple styles or let AI match your own</motion.p>
          </motion.div>
          <motion.div initial="hidden" whileInView="visible" viewport={{ once: true }} variants={stagger}
            className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {STYLES.map((s) => (
              <motion.div key={s.name} variants={fadeUp}
                className="card p-5 hover:shadow-md transition-shadow cursor-pointer hover:border-brand-200 group">
                <div className="rounded-lg p-4 mb-4 relative overflow-hidden"
                  style={{ background: 'repeating-linear-gradient(transparent, transparent 28px, #dbeafe 28px, #dbeafe 29px), #fffef5' }}>
                  <div className="absolute left-8 top-0 bottom-0 w-px bg-red-200" />
                  <p className="pl-4 leading-8" style={{ fontFamily: s.font, fontSize: '16px', color: s.color }}>
                    The quick brown fox jumps over the lazy dog.
                  </p>
                </div>
                <h3 className="font-semibold text-gray-900 group-hover:text-brand-700 transition-colors">{s.name}</h3>
                <p className="text-sm text-gray-500 mt-1">{s.desc}</p>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="py-20 px-6 bg-gray-50">
        <div className="max-w-6xl mx-auto">
          <motion.div initial="hidden" whileInView="visible" viewport={{ once: true }} variants={stagger}
            className="text-center mb-16">
            <motion.h2 variants={fadeUp} className="text-4xl font-bold text-gray-900 mb-4">Built for Serious Use</motion.h2>
          </motion.div>
          <motion.div initial="hidden" whileInView="visible" viewport={{ once: true }} variants={stagger}
            className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {FEATURES.map((f) => (
              <motion.div key={f.title} variants={fadeUp} className="card p-6">
                <div className="w-11 h-11 bg-brand-50 rounded-xl flex items-center justify-center mb-4">
                  <f.icon className="w-5 h-5 text-brand-600" />
                </div>
                <h3 className="font-semibold text-gray-900 mb-2">{f.title}</h3>
                <p className="text-sm text-gray-500 leading-relaxed">{f.desc}</p>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="py-20 px-6">
        <div className="max-w-4xl mx-auto">
          <motion.div initial="hidden" whileInView="visible" viewport={{ once: true }} variants={stagger}
            className="text-center mb-16">
            <motion.h2 variants={fadeUp} className="text-4xl font-bold text-gray-900 mb-4">How It Works</motion.h2>
          </motion.div>
          <div className="space-y-8">
            {HOW_IT_WORKS.map((step) => (
              <motion.div key={step.step} initial="hidden" whileInView="visible" viewport={{ once: true }} variants={fadeUp}
                className="flex gap-6 items-start">
                <div className="w-14 h-14 bg-gradient-to-br from-brand-500 to-accent-500 rounded-2xl flex items-center justify-center text-white font-bold text-lg flex-shrink-0">
                  {step.step}
                </div>
                <div className="pt-2">
                  <h3 className="font-semibold text-xl text-gray-900 mb-1">{step.title}</h3>
                  <p className="text-gray-500">{step.desc}</p>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Pricing */}
      <section id="pricing" className="py-20 px-6 bg-gray-50">
        <div className="max-w-4xl mx-auto text-center">
          <motion.div initial="hidden" whileInView="visible" viewport={{ once: true }} variants={stagger}>
            <motion.h2 variants={fadeUp} className="text-4xl font-bold text-gray-900 mb-4">Simple Pricing</motion.h2>
            <motion.p variants={fadeUp} className="text-lg text-gray-500 mb-12">Start free. Scale as you grow.</motion.p>
            <div className="grid md:grid-cols-3 gap-6">
              {[
                { name: 'Free', price: '$0', features: ['5 conversions / month', 'Font engine only', '20 pages per PDF', 'Standard quality'], cta: 'Get Started', highlight: false },
                { name: 'Pro', price: '$12', features: ['100 conversions / month', 'Font + AI engine', 'Unlimited pages', 'High quality export', 'Priority processing'], cta: 'Start Pro', highlight: true },
                { name: 'Team', price: '$39', features: ['Unlimited conversions', 'All engines', 'Team workspace', 'API access', 'Custom styles'], cta: 'Contact Sales', highlight: false },
              ].map((plan) => (
                <motion.div key={plan.name} variants={fadeUp}
                  className={`card p-8 ${plan.highlight ? 'border-brand-400 shadow-lg shadow-brand-100 ring-2 ring-brand-400' : ''}`}>
                  {plan.highlight && (
                    <div className="text-xs font-bold text-brand-600 uppercase tracking-wider mb-3">Most Popular</div>
                  )}
                  <h3 className="font-bold text-2xl text-gray-900 mb-1">{plan.name}</h3>
                  <div className="text-4xl font-extrabold text-gray-900 mb-1">{plan.price}<span className="text-base font-normal text-gray-400">/mo</span></div>
                  <ul className="mt-6 mb-8 space-y-3 text-left">
                    {plan.features.map((f) => (
                      <li key={f} className="flex items-center gap-2 text-sm text-gray-600">
                        <Check className="w-4 h-4 text-brand-500 flex-shrink-0" /> {f}
                      </li>
                    ))}
                  </ul>
                  <Link to="/upload" className={`w-full text-center block py-3 px-6 rounded-xl font-semibold transition-all ${plan.highlight ? 'bg-brand-600 hover:bg-brand-700 text-white' : 'bg-gray-100 hover:bg-gray-200 text-gray-800'}`}>
                    {plan.cta}
                  </Link>
                </motion.div>
              ))}
            </div>
          </motion.div>
        </div>
      </section>

      {/* FAQ */}
      <section id="faq" className="py-20 px-6">
        <div className="max-w-3xl mx-auto">
          <motion.div initial="hidden" whileInView="visible" viewport={{ once: true }} variants={stagger}>
            <motion.h2 variants={fadeUp} className="text-4xl font-bold text-gray-900 mb-12 text-center">FAQ</motion.h2>
            <div className="space-y-6">
              {FAQS.map((faq) => (
                <motion.div key={faq.q} variants={fadeUp} className="card p-6">
                  <h3 className="font-semibold text-gray-900 mb-2">{faq.q}</h3>
                  <p className="text-gray-500 text-sm leading-relaxed">{faq.a}</p>
                </motion.div>
              ))}
            </div>
          </motion.div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-24 px-6 bg-gradient-to-br from-brand-600 to-accent-600">
        <motion.div initial="hidden" whileInView="visible" viewport={{ once: true }} variants={stagger}
          className="max-w-3xl mx-auto text-center">
          <motion.h2 variants={fadeUp} className="text-4xl font-bold text-white mb-4">
            Ready to Transform Your Documents?
          </motion.h2>
          <motion.p variants={fadeUp} className="text-brand-100 text-lg mb-8">
            Join thousands of students and professionals using Qalivo.
          </motion.p>
          <motion.div variants={fadeUp}>
            <Link to="/upload" className="inline-flex items-center gap-2 px-8 py-4 bg-white hover:bg-gray-50 text-brand-700 font-bold rounded-xl transition-all shadow-lg">
              Upload Your First PDF <ArrowRight className="w-5 h-5" />
            </Link>
          </motion.div>
        </motion.div>
      </section>

      {/* Footer */}
      <footer className="py-12 px-6 bg-gray-900 text-gray-400">
        <div className="max-w-7xl mx-auto flex flex-col md:flex-row justify-between gap-8">
          <div>
            <div className="flex items-center gap-2 mb-3">
              <div className="w-7 h-7 bg-gradient-to-br from-brand-500 to-accent-500 rounded-lg flex items-center justify-center">
                <FileText className="w-3.5 h-3.5 text-white" />
              </div>
              <span className="font-bold text-white">Qalivo</span>
            </div>
            <p className="text-sm max-w-xs">AI-powered handwriting generation platform. Turn PDFs into realistic handwritten notebook pages.</p>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-8 text-sm">
            <div>
              <h4 className="font-semibold text-white mb-3">Product</h4>
              <ul className="space-y-2"><li><a href="#" className="hover:text-white">Features</a></li><li><a href="#" className="hover:text-white">Pricing</a></li><li><a href="#" className="hover:text-white">API</a></li></ul>
            </div>
            <div>
              <h4 className="font-semibold text-white mb-3">Legal</h4>
              <ul className="space-y-2"><li><a href="#" className="hover:text-white">Privacy</a></li><li><a href="#" className="hover:text-white">Terms</a></li><li><a href="#" className="hover:text-white">Dataset Licensing</a></li></ul>
            </div>
            <div>
              <h4 className="font-semibold text-white mb-3">Company</h4>
              <ul className="space-y-2"><li><a href="#" className="hover:text-white">About</a></li><li><a href="#" className="hover:text-white">Blog</a></li><li><a href="#" className="hover:text-white">Contact</a></li></ul>
            </div>
          </div>
        </div>
        <div className="max-w-7xl mx-auto mt-10 pt-6 border-t border-gray-800 text-sm text-center">
          © 2026 Qalivo. All rights reserved.
        </div>
      </footer>
    </div>
  );
}
