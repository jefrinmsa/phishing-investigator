import React, { useState, useEffect } from 'react';
import { analyzeEmail, getHistory, getAnalysisDetails } from '../services/api';
import { 
  Shield, ShieldAlert, ShieldCheck, AlertTriangle, Loader2, 
  Globe, Clock, FileText, Server, AlertCircle, Sparkles, Database, 
  Mail, Download, Printer, ArrowRight
} from 'lucide-react';
import { MapContainer, TileLayer, Marker, Popup, Polyline } from 'react-leaflet';
import L from 'leaflet';

// Create custom colored markers for Leaflet map to bypass default image issues
const originMarkerIcon = L.divIcon({
  html: `<div class="pulse-marker bg-red-500 ring-red-500" style="background-color: #ef4444; width: 14px; height: 14px; border-radius: 50%; box-shadow: 0 0 8px #ef4444;"></div>`,
  className: 'custom-leaflet-marker-origin',
  iconSize: [14, 14],
  iconAnchor: [7, 7]
});

const relayMarkerIcon = L.divIcon({
  html: `<div class="pulse-marker bg-blue-500 ring-blue-500" style="background-color: #3b82f6; width: 12px; height: 12px; border-radius: 50%; box-shadow: 0 0 6px #3b82f6;"></div>`,
  className: 'custom-leaflet-marker-relay',
  iconSize: [12, 12],
  iconAnchor: [6, 6]
});

const landingMarkerIcon = L.divIcon({
  html: `<div class="pulse-marker bg-emerald-500 ring-emerald-500" style="background-color: #10b981; width: 12px; height: 12px; border-radius: 50%; box-shadow: 0 0 6px #10b981;"></div>`,
  className: 'custom-leaflet-marker-landing',
  iconSize: [12, 12],
  iconAnchor: [6, 6]
});

const PRESETS = [
  {
    label: "PayPal Phish",
    badge: "Phishing",
    color: "bg-red-500/10 text-red-400 border-red-500/20 hover:border-red-500/40",
    raw_email: `From: billing-security@paypal-security.com
To: victim@example.com
Subject: Urgent: Your account has been suspended!
Date: Fri, 28 Aug 2026 08:00:00 +0530
Authentication-Results: mx.google.com; spf=fail; dmarc=fail
Received: from mail-relay.cloudflare.com (104.16.0.1) by receiver.com; Fri, 28 Aug 2026 08:05:00 +0530
Received: from suspicious-mailserver.com (185.112.144.1) by mail-relay.cloudflare.com; Fri, 28 Aug 2026 08:01:00 +0530

Dear Customer, we detected unauthorized activity on your PayPal account. Click http://paypal-security.com/login to verify your identity immediately or your account will be deleted permanently.`
  },
  {
    label: "GitHub Safe",
    badge: "Legitimate",
    color: "bg-emerald-500/10 text-emerald-400 border-emerald-500/20 hover:border-emerald-500/40",
    raw_email: `From: notifications@github.com
To: dev-user@example.com
Subject: GitHub: Password changed successfully
Date: Fri, 28 Aug 2026 08:10:00 +0530
Authentication-Results: mx.google.com; spf=pass; dkim=pass; dmarc=pass
Received: from mail.github.com (140.82.115.1) by receiver.com; Fri, 28 Aug 2026 08:11:00 +0530

Hi user, this is to inform you that your GitHub account password was recently changed. If this wasn't you, secure your account.`
  },
  {
    label: "CEO Request",
    badge: "CEO Impersonation",
    color: "bg-amber-500/10 text-amber-400 border-amber-500/20 hover:border-amber-500/40",
    raw_email: `From: executive-ceo@googlemail.com
To: accountant@example.com
Subject: Quick Request - Are you at your desk?
Date: Fri, 28 Aug 2026 08:15:00 +0530
Authentication-Results: mx.google.com; spf=none; dmarc=none
Received: from mail-sender.googlemail.com (142.250.190.46) by receiver.com; Fri, 28 Aug 2026 08:16:00 +0530

I am in a meeting. Need you to purchase 5 Apple gift cards for a client immediately and send me the codes.`
  }
];

export default function Dashboard() {
  const [rawEmail, setRawEmail] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [history, setHistory] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('overview');
  const [victimActioned, setVictimActioned] = useState(false);

  // Load history on mount
  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    setHistoryLoading(true);
    try {
      const data = await getHistory(15);
      setHistory(data.items || []);
    } catch (err) {
      console.error("Failed to load history", err);
    } finally {
      setHistoryLoading(false);
    }
  };

  const handlePresetClick = (preset) => {
    setRawEmail(preset.raw_email);
  };

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (event) => {
      setRawEmail(event.target.result);
    };
    reader.readAsText(file);
  };

  const handleSubmit = async (e) => {
    if (e) e.preventDefault();
    if (!rawEmail.trim()) {
      setError('Please paste an email header/body or upload an .eml file first.');
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const data = await analyzeEmail({ raw_email: rawEmail });
      setResult(data);
      // Refresh history list
      fetchHistory();
    } catch (err) {
      setError('Failed to analyze raw email. Is the backend running?');
    } finally {
      setLoading(false);
    }
  };

  const handleHistoryItemClick = async (analysisId) => {
    setLoading(true);
    setError(null);
    try {
      const details = await getAnalysisDetails(analysisId);
      setResult(details);
    } catch (err) {
      setError(`Failed to retrieve analysis details for ${analysisId}`);
    } finally {
      setLoading(false);
    }
  };

  const exportJSON = () => {
    if (!result) return;
    const jsonString = `data:text/json;charset=utf-8,${encodeURIComponent(
      JSON.stringify(result, null, 2)
    )}`;
    const downloadAnchor = document.createElement('a');
    downloadAnchor.setAttribute('href', jsonString);
    downloadAnchor.setAttribute('download', `PhishGuard-Case-${result.analysis_id}.json`);
    document.body.appendChild(downloadAnchor);
    downloadAnchor.click();
    downloadAnchor.remove();
  };

  const triggerPrint = () => {
    window.print();
  };

  const getScoreColorClass = (score) => {
    if (score > 60) return { text: 'text-red-500', bg: 'bg-red-500/10', border: 'border-red-500/20', stroke: '#ef4444', glow: 'glow-card-danger' };
    if (score > 30) return { text: 'text-amber-500', bg: 'bg-amber-500/10', border: 'border-amber-500/20', stroke: '#f59e0b', glow: 'glow-card-warning' };
    return { text: 'text-emerald-500', bg: 'bg-emerald-500/10', border: 'border-emerald-500/20', stroke: '#10b981', glow: 'glow-card-success' };
  };

  const getSeverityColor = (severity) => {
    switch (severity.toLowerCase()) {
      case 'critical': return 'text-red-500 bg-red-500/10 border-red-500/20';
      case 'high': return 'text-orange-500 bg-orange-500/10 border-orange-500/20';
      case 'medium': return 'text-amber-500 bg-amber-500/10 border-amber-500/20';
      default: return 'text-blue-500 bg-blue-500/10 border-blue-500/20';
    }
  };

  // Compile coordinate list for Leaflet route mapping
  const hopCoordinates = result && result.hop_chain
    ? result.hop_chain.filter(h => h.latitude && h.longitude).map(h => [h.latitude, h.longitude])
    : [];

  const hasHops = hopCoordinates.length > 0;
  const hasLandingGeo = result && result.geolocation && result.geolocation.latitude && result.geolocation.longitude;

  return (
    <div className="space-y-6 print:space-y-4 print:text-black">
      {/* Header Presets Section - Hidden on Print */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 p-4 glass-panel bg-slate-900/30 print:hidden">
        <div className="flex items-center gap-2">
          <Sparkles className="w-5 h-5 text-blue-400" />
          <div>
            <h3 className="font-semibold text-sm text-gray-200">Interactive Demo Presets</h3>
            <p className="text-xs text-gray-400">Instantly populate inputs with predefined simulation templates</p>
          </div>
        </div>
        <div className="flex flex-wrap gap-2">
          {PRESETS.map((preset, idx) => (
            <button
              key={idx}
              type="button"
              onClick={() => handlePresetClick(preset)}
              className={`px-3 py-1.5 rounded-lg border text-xs font-medium cursor-pointer transition-all ${preset.color}`}
            >
              {preset.label}
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-4 gap-8">
        
        {/* LEFT COLUMN: Input & History (Col Span 1) - Hidden on Print */}
        <div className="xl:col-span-1 space-y-6 print:hidden">
          {/* Email Analyzer Input Panel */}
          <div className="glass-panel p-6">
            <h2 className="text-lg font-bold mb-4 flex items-center gap-2 text-gray-100">
              <ShieldAlert className="w-5 h-5 text-blue-500" />
              Analyze New Threat
            </h2>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-gray-400 mb-1">
                  Upload .eml File
                </label>
                <input 
                  type="file"
                  accept=".eml"
                  onChange={handleFileUpload}
                  className="w-full text-xs text-slate-400 file:mr-3 file:py-1.5 file:px-3 file:rounded-lg file:border-0 file:text-xs file:font-semibold file:bg-blue-600/10 file:text-blue-400 hover:file:bg-blue-600/20 file:cursor-pointer"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-gray-400 mb-1">
                  Raw Email Block (Headers + Body)
                </label>
                <textarea 
                  required
                  rows={14}
                  className="w-full bg-slate-950/50 border border-slate-800 rounded-lg px-3 py-2 text-xs font-mono focus:ring-1 focus:ring-blue-500 focus:outline-none transition-all text-gray-200"
                  value={rawEmail}
                  onChange={e => setRawEmail(e.target.value)}
                  placeholder="Paste headers and body here, or drop an .eml file above..."
                />
              </div>
              <button 
                type="submit" 
                disabled={loading}
                className="w-full bg-blue-600 hover:bg-blue-500 text-white text-sm font-semibold py-2.5 rounded-lg transition-all flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50"
              >
                {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : 'Run Analysis Pipeline'}
              </button>
            </form>
            {error && (
              <div className="mt-4 p-3 bg-red-950/30 border border-red-500/20 text-red-400 rounded-lg text-xs flex gap-2 items-center">
                <AlertCircle className="w-4 h-4 flex-shrink-0" />
                <span>{error}</span>
              </div>
            )}
          </div>

          {/* Audit History Panel */}
          <div className="glass-panel p-6 bg-slate-900/10">
            <h2 className="text-sm font-bold mb-4 flex items-center gap-2 text-gray-400 uppercase tracking-wider">
              <Clock className="w-4 h-4 text-slate-500" />
              Investigation Log
            </h2>
            <div className="space-y-2 max-h-[220px] overflow-y-auto pr-1">
              {historyLoading && history.length === 0 ? (
                <div className="flex justify-center py-6 text-slate-600">
                  <Loader2 className="w-5 h-5 animate-spin" />
                </div>
              ) : history.length > 0 ? (
                history.map((item, idx) => {
                  const style = getScoreColorClass(item.risk_score);
                  return (
                    <button
                      key={idx}
                      onClick={() => handleHistoryItemClick(item.analysis_id)}
                      className="w-full p-2.5 rounded-lg border border-slate-800 bg-slate-950/20 hover:bg-slate-900/60 hover:border-slate-700 text-left transition-all text-xs flex justify-between items-center cursor-pointer group"
                    >
                      <div className="truncate pr-2">
                        <p className="font-semibold text-gray-200 group-hover:text-blue-400 truncate">{item.analysis_id}</p>
                        <p className="text-gray-500 text-[10px]">{new Date(item.created_at).toLocaleString()}</p>
                      </div>
                      <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${style.bg} ${style.text}`}>
                        {item.risk_score}
                      </span>
                    </button>
                  );
                })
              ) : (
                <p className="text-slate-600 text-xs py-4 text-center">No entries found</p>
              )}
            </div>
          </div>
        </div>

        {/* RIGHT COLUMN: Results Details (Col Span 3) */}
        <div className="xl:col-span-3 space-y-6 print:col-span-4 print:text-black">
          {result ? (
            <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500 print:space-y-4">
              
              {/* Score Display Row */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6 print:grid-cols-3">
                
                {/* 1. Main Gauge widget */}
                <div className={`glass-panel p-6 flex items-center gap-6 md:col-span-2 ${getScoreColorClass(result.risk_score).glow} print:border-slate-300 print:text-black`}>
                  <div className="relative flex-shrink-0 w-24 h-24">
                    <svg className="w-full h-full transform -rotate-95" viewBox="0 0 100 100">
                      <circle cx="50" cy="50" r="42" stroke="rgba(255,255,255,0.05)" strokeWidth="8" fill="transparent" />
                      <circle 
                        cx="50" 
                        cy="50" 
                        r="42" 
                        stroke={getScoreColorClass(result.risk_score).stroke} 
                        strokeWidth="8" 
                        fill="transparent"
                        strokeDasharray={2 * Math.PI * 42}
                        strokeDashoffset={2 * Math.PI * 42 * (1 - result.risk_score / 100)}
                        className="progress-circle"
                      />
                    </svg>
                    <div className="absolute inset-0 flex flex-col items-center justify-center">
                      <span className="text-2xl font-black text-gray-100 print:text-black">{result.risk_score}</span>
                      <span className="text-[10px] text-gray-500 font-bold uppercase tracking-widest">Score</span>
                    </div>
                  </div>
                  <div>
                    <h3 className="text-xs font-bold text-gray-500 uppercase tracking-widest mb-1">Threat Assessment</h3>
                    <div className="flex items-center gap-2 mb-2">
                      <span className={`text-xl font-extrabold uppercase tracking-wide ${getScoreColorClass(result.risk_score).text}`}>
                        {result.classification}
                      </span>
                      <span className="text-slate-700">|</span>
                      <span className="text-xs text-gray-400 print:text-slate-600">Confidence: {(result.confidence * 100).toFixed(1)}%</span>
                    </div>
                    <p className="text-xs text-gray-400 leading-relaxed max-w-md print:text-slate-700">
                      Aggregated risk based on natural language analysis, domain reputation markers, threat intelligence lookup paths, and DNS records.
                    </p>
                  </div>
                </div>

                {/* 2. Actions & Auth Status Card */}
                <div className="glass-panel p-6 bg-slate-900/10 print:border-slate-300 print:text-black">
                  <div className="flex justify-between items-start mb-3">
                    <h3 className="text-xs font-bold text-gray-500 uppercase tracking-widest">Authentication</h3>
                    <div className="flex gap-2 print:hidden">
                      <button 
                        onClick={exportJSON}
                        title="Export Case File (JSON)"
                        className="p-1 rounded bg-slate-800/80 hover:bg-slate-700 border border-slate-700 hover:border-slate-600 text-slate-400 hover:text-slate-200 cursor-pointer"
                      >
                        <Download className="w-3.5 h-3.5" />
                      </button>
                      <button 
                        onClick={triggerPrint}
                        title="Print PDF Report"
                        className="p-1 rounded bg-slate-800/80 hover:bg-slate-700 border border-slate-700 hover:border-slate-600 text-slate-400 hover:text-slate-200 cursor-pointer"
                      >
                        <Printer className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>
                  <div className="grid grid-cols-3 gap-2 text-center">
                    <div className={`p-2 rounded-lg border text-xs ${result.email_authentication.spf === 'pass' ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20' : 'bg-red-500/10 text-red-400 border-red-500/20'}`}>
                      <p className="text-[9px] text-slate-500 font-bold uppercase mb-0.5">SPF</p>
                      <p className="font-extrabold text-[10px]">{result.email_authentication.spf.toUpperCase()}</p>
                    </div>
                    <div className={`p-2 rounded-lg border text-xs ${result.email_authentication.dkim === 'pass' ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20' : 'bg-slate-500/10 text-slate-400 border-slate-500/20'}`}>
                      <p className="text-[9px] text-slate-500 font-bold uppercase mb-0.5">DKIM</p>
                      <p className="font-extrabold text-[10px]">{result.email_authentication.dkim.toUpperCase()}</p>
                    </div>
                    <div className={`p-2 rounded-lg border text-xs ${result.email_authentication.dmarc === 'pass' ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20' : 'bg-red-500/10 text-red-400 border-red-500/20'}`}>
                      <p className="text-[9px] text-slate-500 font-bold uppercase mb-0.5">DMARC</p>
                      <p className="font-extrabold text-[10px]">{result.email_authentication.dmarc.toUpperCase()}</p>
                    </div>
                  </div>
                </div>

              </div>

              {/* Action / Victim Checkbox - Hidden on Print */}
              <div className="flex flex-col sm:flex-row gap-4 items-center justify-between p-3 rounded-xl border border-slate-800 bg-slate-900/20 print:hidden">
                <label className="flex items-center gap-2 text-xs text-slate-300 cursor-pointer select-none">
                  <input 
                    type="checkbox" 
                    checked={victimActioned}
                    onChange={e => setVictimActioned(e.target.checked)}
                    className="rounded border-slate-700 bg-slate-950 text-blue-600 focus:ring-blue-500 cursor-pointer w-4 h-4"
                  />
                  <span className="font-medium">Mark case: Victim clicked link or input credentials</span>
                </label>
                {result.is_genai_phishing && (
                  <span className="px-2.5 py-1 rounded bg-purple-500/15 border border-purple-500/30 text-purple-400 font-bold text-[10px] flex items-center gap-1 animate-pulse">
                    <Sparkles className="w-3 h-3" /> GenAI Signature Detected
                  </span>
                )}
              </div>

              {/* Campaign Correlation Link banner */}
              {result.campaign_matches_count > 0 && (
                <div className="p-4 rounded-xl border border-amber-500/20 bg-amber-500/5 flex items-center justify-between gap-4">
                  <div className="flex items-center gap-3">
                    <AlertTriangle className="w-5 h-5 text-amber-500 flex-shrink-0" />
                    <div>
                      <h4 className="text-xs font-bold uppercase tracking-wider text-amber-400">Campaign threat link identified</h4>
                      <p className="text-xs text-gray-300 mt-0.5">
                        Matches sending infrastructure coordinates of active Campaign <span className="font-mono text-blue-400 font-bold">{result.campaign_id}</span>. {result.campaign_matches_count} other suspicious emails match this campaign.
                      </p>
                    </div>
                  </div>
                </div>
              )}

              {/* TASK 8 - Incident Response Mock Panel */}
              {result.risk_score > 60 && victimActioned && (
                <div className="p-4 rounded-xl border border-red-500/30 bg-red-950/20 space-y-3 animate-in zoom-in-95 duration-200">
                  <h4 className="text-xs font-bold uppercase tracking-wider text-red-400 flex items-center gap-1.5">
                    <ShieldAlert className="w-4 h-4 animate-bounce" />
                    Incident Response Orchestrator
                  </h4>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
                    <div className="p-3 rounded bg-slate-950/40 border border-slate-800 space-y-1">
                      <p className="font-bold text-red-400">🛡️ Account Remediation</p>
                      <p className="text-slate-400">Force password resets and expire active sessions for the targeted user.</p>
                    </div>
                    <div className="p-3 rounded bg-slate-950/40 border border-slate-800 space-y-1">
                      <p className="font-bold text-red-400">📧 Gateway Rule</p>
                      <p className="text-slate-400">Quarantine incoming mails from domain across exchange relays.</p>
                    </div>
                  </div>
                  {result.campaign_matches_count > 0 && (
                    <div className="text-xs text-slate-300 bg-slate-950/50 p-2.5 rounded border border-slate-800/60 font-medium">
                      📢 <strong>Blast Radius Actioned:</strong> Dispatched alerts to the {result.campaign_matches_count} other recipients sharing this template.
                    </div>
                  )}
                </div>
              )}

              {/* Tab Navigation - Hidden on Print */}
              <div className="border-b border-slate-800 flex gap-6 text-sm print:hidden">
                {['overview', 'indicators', 'network', 'raw'].map(tab => (
                  <button
                    key={tab}
                    onClick={() => setActiveTab(tab)}
                    className={`pb-3 font-semibold tracking-wide border-b-2 cursor-pointer transition-all uppercase text-xs ${activeTab === tab ? 'text-blue-400 border-blue-500' : 'text-gray-500 border-transparent hover:text-gray-300'}`}
                  >
                    {tab === 'network' ? 'Network & Geolocation Path' : tab}
                  </button>
                ))}
              </div>

              {/* Tab Content Display */}
              <div className="glass-panel p-6 bg-slate-900/10 min-h-[300px] print:border-slate-300 print:text-black">
                
                {/* 1. Overview Tab */}
                {(activeTab === 'overview' || window.matchMedia('print').matches) && (
                  <div className="space-y-6">
                    <div className="p-4 rounded-xl border border-blue-500/20 bg-blue-500/5 print:border-slate-300">
                      <h4 className="text-xs font-bold uppercase tracking-wider text-blue-400 mb-2">Recommended Mitigation Action</h4>
                      <p className="text-sm text-gray-200 leading-relaxed font-semibold print:text-black">{result.recommendation}</p>
                    </div>

                    {/* Threat Score Breakdown Section */}
                    <div>
                      <h4 className="text-xs font-bold uppercase tracking-wider text-gray-400 mb-3">Forensic Score Breakdown</h4>
                      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                        <div className="p-3 rounded-lg border border-slate-800 bg-slate-950/20 text-center">
                          <p className="text-[10px] text-slate-500 font-bold uppercase mb-1">Header Score</p>
                          <p className={`text-lg font-black ${getScoreColorClass(result.header_score).text}`}>{result.header_score}/100</p>
                        </div>
                        <div className="p-3 rounded-lg border border-slate-800 bg-slate-950/20 text-center">
                          <p className="text-[10px] text-slate-500 font-bold uppercase mb-1">Content Score</p>
                          <p className={`text-lg font-black ${getScoreColorClass(result.content_score).text}`}>{result.content_score}/100</p>
                        </div>
                        <div className="p-3 rounded-lg border border-slate-800 bg-slate-950/20 text-center">
                          <p className="text-[10px] text-slate-500 font-bold uppercase mb-1">URL Score</p>
                          <p className={`text-lg font-black ${getScoreColorClass(result.url_score).text}`}>{result.url_score}/100</p>
                        </div>
                      </div>
                    </div>

                    {/* Matched Trigger Phrases */}
                    {result.trigger_phrases && result.trigger_phrases.length > 0 && (
                      <div>
                        <h4 className="text-xs font-bold uppercase tracking-wider text-gray-400 mb-2">Trigger Phrases Detected</h4>
                        <div className="flex flex-wrap gap-2">
                          {result.trigger_phrases.map((phrase, idx) => (
                            <span key={idx} className="px-2.5 py-1 rounded bg-red-500/10 border border-red-500/20 text-red-400 font-mono text-xs uppercase font-semibold">
                              {phrase}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                      <div className="p-4 rounded-xl border border-slate-800 bg-slate-950/20 print:border-slate-300">
                        <h4 className="text-xs font-bold uppercase tracking-wider text-gray-400 mb-3 flex items-center gap-1.5">
                          <Mail className="w-3.5 h-3.5 text-slate-500" />
                          Content Classification
                        </h4>
                        <div className="space-y-2">
                          <div className="flex justify-between text-xs">
                            <span className="text-slate-500">ML Prediction:</span>
                            <span className="font-semibold text-gray-200 print:text-black">{result.ml_analysis.prediction.toUpperCase()}</span>
                          </div>
                          <div className="flex justify-between text-xs">
                            <span className="text-slate-500">Model Confidence:</span>
                            <span className="font-semibold text-gray-200 print:text-black">{(result.ml_analysis.confidence * 100).toFixed(2)}%</span>
                          </div>
                        </div>
                      </div>
                      <div className="p-4 rounded-xl border border-slate-800 bg-slate-950/20 print:border-slate-300">
                        <h4 className="text-xs font-bold uppercase tracking-wider text-gray-400 mb-3 flex items-center gap-1.5">
                          <Database className="w-3.5 h-3.5 text-slate-500" />
                          Case Metadata
                        </h4>
                        <div className="space-y-2">
                          <div className="flex justify-between text-xs">
                            <span className="text-slate-500">Unique Case ID:</span>
                            <span className="font-semibold text-slate-300 font-mono print:text-black">{result.analysis_id}</span>
                          </div>
                          <div className="flex justify-between text-xs">
                            <span className="text-slate-500">Analysis Created:</span>
                            <span className="font-semibold text-slate-300 print:text-black">{new Date(result.created_at).toLocaleString()}</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
                
                {/* 2. Indicators Tab */}
                {(activeTab === 'indicators' && !window.matchMedia('print').matches) && (
                  <div className="space-y-4">
                    <h4 className="text-xs font-bold uppercase tracking-wider text-gray-400 mb-2">Flagged IOC Timeline</h4>
                    {result.indicators.length > 0 ? (
                      <div className="space-y-3">
                        {result.indicators.map((ind, idx) => (
                          <div key={idx} className="p-3 rounded-lg border border-slate-800 bg-slate-950/30 flex gap-3 text-xs items-start">
                            <span className={`px-2 py-0.5 rounded text-[10px] font-bold border uppercase flex-shrink-0 ${getSeverityColor(ind.severity)}`}>
                              {ind.severity}
                            </span>
                            <div>
                              <p className="font-semibold text-gray-200">{ind.message}</p>
                              {ind.value && <p className="text-[10px] text-slate-500 font-mono mt-1 select-all">IOC Value: {ind.value}</p>}
                            </div>
                          </div>
                        ))}
                      </div>
                    ) : (
                      <div className="flex flex-col items-center justify-center py-12 text-slate-500">
                        <ShieldCheck className="w-12 h-12 text-emerald-500/30 mb-2" />
                        <p className="text-xs">No suspicious indicators identified for this email payload.</p>
                      </div>
                    )}
                  </div>
                )}

                {/* 3. Network & GeoIP Tab */}
                {(activeTab === 'network' && !window.matchMedia('print').matches) && (
                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                    
                    {/* Telemetry info */}
                    <div className="space-y-6">
                      
                      <div>
                        <h4 className="text-xs font-bold uppercase tracking-wider text-gray-400 mb-3 flex items-center gap-1.5">
                          <Globe className="w-3.5 h-3.5 text-blue-400" />
                          Source Geolocation Telemetry
                        </h4>
                        <div className="p-4 rounded-xl border border-slate-800 bg-slate-950/20 space-y-2 text-xs">
                          <div className="flex justify-between">
                            <span className="text-slate-500">Landing Page Domain Host IP:</span>
                            <span className="font-mono text-gray-200">{result.geolocation.ip_address}</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-slate-500">Country / Region:</span>
                            <span className="text-gray-200 font-semibold">{result.geolocation.country || 'Unknown'}</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-slate-500">City Location:</span>
                            <span className="text-gray-200 font-semibold">{result.geolocation.city || 'Unknown'}</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-slate-500">ISP Provider:</span>
                            <span className="text-gray-200 font-semibold truncate max-w-[200px]">{result.geolocation.isp || 'Unknown'}</span>
                          </div>
                        </div>
                      </div>

                      {/* Hop list chain */}
                      <div>
                        <h4 className="text-xs font-bold uppercase tracking-wider text-gray-400 mb-3 flex items-center gap-1.5">
                          <Server className="w-3.5 h-3.5 text-blue-400" />
                          Received Header Hop Chain Path
                        </h4>
                        <div className="space-y-2">
                          {result.hop_chain && result.hop_chain.length > 0 ? (
                            result.hop_chain.map((hop, idx) => (
                              <div key={idx} className="p-2.5 rounded-lg border border-slate-800 bg-slate-950/20 flex justify-between items-center text-xs">
                                <div className="flex items-center gap-2">
                                  <span className={`w-5 h-5 rounded-full flex items-center justify-center font-bold text-[10px] ${hop.is_origin ? 'bg-red-500/20 text-red-400' : 'bg-blue-500/20 text-blue-400'}`}>
                                    {hop.hop_index}
                                  </span>
                                  <div>
                                    <p className="font-mono text-gray-200 font-bold">{hop.ip_address}</p>
                                    <p className="text-[10px] text-slate-500">{hop.city}, {hop.country} ({hop.isp})</p>
                                  </div>
                                </div>
                                <span className={`px-2 py-0.5 rounded text-[9px] font-extrabold uppercase ${hop.is_origin ? 'bg-red-500/10 text-red-400 border border-red-500/20' : 'bg-slate-800 text-slate-400'}`}>
                                  {hop.is_origin ? 'Origin' : 'Relay'}
                                </span>
                              </div>
                            ))
                          ) : (
                            <p className="text-xs text-slate-500 italic">No received hop tracing header entries available.</p>
                          )}
                        </div>
                      </div>

                      <div>
                        <h4 className="text-xs font-bold uppercase tracking-wider text-gray-400 mb-3 flex items-center gap-1.5">
                          <Shield className="w-3.5 h-3.5 text-blue-400" />
                          Threat Intelligence Lookup Feed
                        </h4>
                        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                          <div className="p-3 rounded-lg border border-slate-800 bg-slate-950/20 text-center">
                            <p className="text-[9px] text-slate-500 font-bold mb-1">VirusTotal</p>
                            {result.threat_intelligence.virustotal && result.threat_intelligence.virustotal.status === 'available' ? (
                              <p className="font-bold text-xs text-red-400">{result.threat_intelligence.virustotal.malicious} malicious</p>
                            ) : (
                              <p className="text-xs text-slate-600 font-semibold">Unavailable</p>
                            )}
                          </div>
                          <div className="p-3 rounded-lg border border-slate-800 bg-slate-950/20 text-center">
                            <p className="text-[9px] text-slate-500 font-bold mb-1">PhishTank</p>
                            {result.threat_intelligence.phishtank && result.threat_intelligence.phishtank.status === 'available' ? (
                              <p className={`font-bold text-xs ${result.threat_intelligence.phishtank.is_phishing ? 'text-red-400' : 'text-emerald-400'}`}>
                                {result.threat_intelligence.phishtank.is_phishing ? 'Phishing' : 'Clean'}
                              </p>
                            ) : (
                              <p className="text-xs text-slate-600 font-semibold">Unavailable</p>
                            )}
                          </div>
                          <div className="p-3 rounded-lg border border-slate-800 bg-slate-950/20 text-center">
                            <p className="text-[9px] text-slate-500 font-bold mb-1">urlscan.io</p>
                            {result.threat_intelligence.urlscan && result.threat_intelligence.urlscan.status === 'available' ? (
                              <p className={`font-bold text-xs ${result.threat_intelligence.urlscan.malicious ? 'text-red-400' : 'text-emerald-400'}`}>
                                {result.threat_intelligence.urlscan.malicious ? 'Malicious' : 'Clean'}
                              </p>
                            ) : (
                              <p className="text-xs text-slate-600 font-semibold">Unavailable</p>
                            )}
                          </div>
                        </div>
                      </div>

                    </div>

                    {/* Geolocation Map Path */}
                    <div className="h-full min-h-[360px] w-full border border-slate-800 rounded-xl overflow-hidden relative">
                      {hasHops || hasLandingGeo ? (
                        <MapContainer 
                          center={
                            hasHops 
                              ? hopCoordinates[0] 
                              : [result.geolocation.latitude, result.geolocation.longitude]
                          } 
                          zoom={3} 
                          scrollWheelZoom={false}
                          style={{ height: '360px', width: '100%' }}
                        >
                          <TileLayer
                            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                          />
                          
                          {/* Draw multi-hop connecting lines */}
                          {hasHops && (
                            <Polyline positions={hopCoordinates} color="#3b82f6" weight={3} dashArray="5, 8" />
                          )}

                          {/* Plot Received IP hops */}
                          {result.hop_chain && result.hop_chain.map((h, i) => {
                            if (!h.latitude || !h.longitude) return null;
                            return (
                              <Marker 
                                key={i}
                                position={[h.latitude, h.longitude]} 
                                icon={h.is_origin ? originMarkerIcon : relayMarkerIcon}
                              >
                                <Popup>
                                  <div className="text-xs font-semibold text-slate-900 leading-normal">
                                    <p className="font-bold border-b pb-1 mb-1 border-slate-200">
                                      {h.is_origin ? '🔴 Originating Mail Host' : `🔵 Relay Hop ${h.hop_index}`}
                                    </p>
                                    <p>IP: {h.ip_address}</p>
                                    <p>Loc: {h.city}, {h.country}</p>
                                    <p className="text-[10px] text-slate-500 font-mono">ISP: {h.isp}</p>
                                  </div>
                                </Popup>
                              </Marker>
                            );
                          })}

                          {/* Plot Landing page IP */}
                          {hasLandingGeo && (
                            <Marker 
                              position={[result.geolocation.latitude, result.geolocation.longitude]} 
                              icon={landingMarkerIcon}
                            >
                              <Popup>
                                <div className="text-xs font-semibold text-slate-900 leading-normal">
                                  <p className="font-bold border-b pb-1 mb-1 border-slate-200 text-emerald-600">🟢 Landing Page Host</p>
                                  <p>IP: {result.geolocation.ip_address}</p>
                                  <p>Loc: {result.geolocation.city}, {result.geolocation.country}</p>
                                </div>
                              </Popup>
                            </Marker>
                          )}
                        </MapContainer>
                      ) : (
                        <div className="h-full min-h-[360px] flex flex-col items-center justify-center bg-slate-950/40 text-slate-600 p-4 text-center">
                          <Globe className="w-10 h-10 mb-2 text-slate-700 animate-pulse" />
                          <p className="text-xs">No GeoIP coordinates resolved. Submit a payload containing URLs to render map location.</p>
                        </div>
                      )}
                    </div>

                  </div>
                )}

                {/* 4. Payload Tab */}
                {(activeTab === 'raw' && !window.matchMedia('print').matches) && (
                  <div className="space-y-4">
                    <div>
                      <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">Subject Header</h4>
                      <p className="p-3 bg-slate-950/50 border border-slate-800 rounded-lg text-xs font-mono text-slate-300">
                        {result.subject || "No Subject"}
                      </p>
                    </div>
                    <div>
                      <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">Extracted URLs Link List</h4>
                      <div className="space-y-2">
                        {result.urls.length > 0 ? result.urls.map((u, idx) => (
                          <div key={idx} className="p-3 bg-slate-950/30 border border-slate-800 rounded-lg text-xs flex justify-between items-center font-mono">
                            <span className="text-blue-400 truncate max-w-sm md:max-w-md">{u.url}</span>
                            <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${u.risk_level === 'high' ? 'bg-red-500/10 text-red-400 border border-red-500/20' : 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'}`}>
                              Risk: {u.risk_level}
                            </span>
                          </div>
                        )) : (
                          <p className="text-xs text-slate-500">No URL links extracted from email body.</p>
                        )}
                      </div>
                    </div>
                  </div>
                )}

              </div>

            </div>
          ) : (
            <div className="h-full flex flex-col items-center justify-center text-slate-500 min-h-[420px] border border-dashed border-slate-800 rounded-2xl bg-slate-950/10">
              <Shield className="w-16 h-16 mb-4 text-blue-500/20 animate-pulse" />
              <h3 className="font-bold text-gray-300 mb-1">Threat Analyst Panel</h3>
              <p className="text-xs text-slate-600 max-w-xs text-center leading-relaxed">
                Configure presets or paste raw email details on the left, then trigger the engine pipeline to calculate full forensics analysis.
              </p>
            </div>
          )}
        </div>

      </div>
    </div>
  );
}
