import React, { useState, useEffect, useRef } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  XCircle,
  Layers,
  MapPin,
  RefreshCw,
  ThumbsUp,
  ThumbsDown,
  ExternalLink,
  ShieldAlert,
  Cpu,
  Upload,
  FileSearch,
  Activity,
  Clock
} from 'lucide-react';
import { complaintsAPI, agentsAPI, resolveBackendUrl } from '../services/api';

export const ClosureAuditPage = () => {
  const [complaints, setComplaints] = useState([]);
  const [selectedComp, setSelectedComp] = useState(null);
  const [testMode, setTestMode] = useState('real');
  const [beforeFile, setBeforeFile] = useState(null);
  const [beforePreview, setBeforePreview] = useState(null);
  const [customFile, setCustomFile] = useState(null);
  const [customPreview, setCustomPreview] = useState(null);
  const [auditLoading, setAuditLoading] = useState(false);
  const [auditResult, setAuditResult] = useState(null);
  const [voteSubmitted, setVoteSubmitted] = useState(null);

  const [portalInjecting, setPortalInjecting] = useState(false);
  const [injectedTicket, setInjectedTicket] = useState(null);

  const [telemetry, setTelemetry] = useState(null);
  const [ledger, setLedger] = useState([]);
  const [sweeping, setSweeping] = useState(false);
  const [scraping, setScraping] = useState(false);
  const [scrapeMsg, setScrapeMsg] = useState(null);
  const [liveSseStatus, setLiveSseStatus] = useState('CONNECTING');
  const [lastLiveEvent, setLastLiveEvent] = useState(null);

  const [showImport, setShowImport] = useState(false);
  const [importId, setImportId] = useState('BBMP-2025-88412');
  const [importPortal, setImportPortal] = useState('BBMP Sahaaya 311');
  const [importWard, setImportWard] = useState('Ward 104 - Hoskote Transit Corridor');
  const [importDays, setImportDays] = useState(18);
  const [importing, setImporting] = useState(false);
  const [importMsg, setImportMsg] = useState(null);

  const fileInputRef = useRef(null);
  const beforeInputRef = useRef(null);

  useEffect(() => {
    loadAll();
    const es = new EventSource(resolveBackendUrl('/api/agents/stream'));
    es.onmessage = (e) => {
      try {
        const evt = JSON.parse(e.data);
        if (evt.type === 'CONNECTED' || evt.type === 'HEARTBEAT') {
          setLiveSseStatus('LIVE_STREAM');
        } else {
          setLiveSseStatus('LIVE_STREAM');
          setLastLiveEvent(evt);
          loadAll();
        }
      } catch {}
    };
    es.onerror = () => setLiveSseStatus('RECONNECTING');
    return () => es.close();
  }, []);

  const loadAll = async () => {
    await Promise.all([loadComplaints(), loadTelemetry(), loadLedger()]);
  };

  const loadComplaints = async () => {
    try {
      const data = await complaintsAPI.list({ limit: 50 });
      const sorted = [...data].sort((a, b) => {
        const aLive = a.external_sync_id?.startsWith('KAMARTOD') ? 1 : 0;
        const bLive = b.external_sync_id?.startsWith('KAMARTOD') ? 1 : 0;
        return bLive - aLive;
      });
      setComplaints(sorted);
      if (sorted.length > 0 && !selectedComp) {
        setSelectedComp(sorted[0]);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const loadTelemetry = async () => {
    try {
      const data = await agentsAPI.getTelemetry();
      setTelemetry(data);
    } catch (err) {
      console.error(err);
    }
  };

  const loadLedger = async () => {
    try {
      const data = await agentsAPI.getPublicLedger(15);
      setLedger(data);
    } catch (err) {
      console.error(err);
    }
  };

  const runAudit = async (mode = testMode, fileOverride = null, beforeOverride = null) => {
    if (!selectedComp) return;
    setAuditLoading(true);
    setAuditResult(null);
    setVoteSubmitted(null);
    try {
      const afterToUse = fileOverride || (mode === 'custom' ? customFile : null);
      const beforeToUse = beforeOverride || beforeFile;
      const res = await complaintsAPI.auditClosure(selectedComp.id, mode, afterToUse, beforeToUse);
      setAuditResult(res);
      await loadAll();
    } catch (err) {
      console.error(err);
    } finally {
      setAuditLoading(false);
    }
  };

  const handleBeforePhotoSelect = (e) => {
    const f = e.target.files?.[0];
    if (!f) return;
    setBeforeFile(f);
    setBeforePreview(URL.createObjectURL(f));
    setAuditResult(null);
  };

  const handleCustomPhotoSelect = (e) => {
    const f = e.target.files?.[0];
    if (!f) return;
    setCustomFile(f);
    setCustomPreview(URL.createObjectURL(f));
    setTestMode('custom');
    runAudit('custom', f, beforeFile);
  };

  const handleCommunityVote = async (vote) => {
    if (!selectedComp) return;
    try {
      await complaintsAPI.communityVote(selectedComp.id, vote);
      setVoteSubmitted(vote);
      await loadAll();
    } catch (err) {
      console.error(err);
    }
  };

  const runZeroApiPortalDispatch = async () => {
    if (!selectedComp) return;
    setPortalInjecting(true);
    setInjectedTicket(null);
    try {
      const res = await agentsAPI.dispatchPortal(selectedComp.id);
      setInjectedTicket(res);
      await loadAll();
    } catch (err) {
      console.error(err);
    } finally {
      setPortalInjecting(false);
    }
  };

  const handleImportExistingTicket = async (e) => {
    e.preventDefault();
    if (!importId.trim()) return;
    setImporting(true);
    setImportMsg(null);
    try {
      const res = await agentsAPI.importTicket({
        external_ticket_id: importId.trim(),
        portal_source: importPortal,
        municipal_ward: importWard,
        days_open: Number(importDays) || 14,
        category: 'Potholes',
        address: 'Outer Ring Road - Hoskote Junction, Bengaluru'
      });
      setImportMsg(res.message);
      const updated = await complaintsAPI.list({ limit: 15 });
      setComplaints(updated);
      const found = updated.find((c) => c.id === res.complaint_id);
      if (found) setSelectedComp(found);
      await Promise.all([loadTelemetry(), loadLedger()]);
    } catch (err) {
      console.error(err);
    } finally {
      setImporting(false);
    }
  };

  const handleWatchdogSweep = async () => {
    setSweeping(true);
    try {
      await agentsAPI.triggerWatchdogSweep();
      await loadAll();
    } catch (err) {
      console.error(err);
    } finally {
      setSweeping(false);
    }
  };

  const handleScrapeLive = async () => {
    setScraping(true);
    setScrapeMsg(null);
    try {
      const res = await agentsAPI.scrapeLive(5);
      setScrapeMsg(`Scraped ${res.fetched} real Bengaluru potholes (${res.ingested_count} new with photos & OSM wards) from kamartod.in Open Data.`);
      await loadAll();
    } catch (err) {
      setScrapeMsg('Live scrape failed (check internet connection).');
      console.error(err);
    } finally {
      setScraping(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-24 pb-10 space-y-8">
      {/* Page Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-200 dark:border-slate-800 pb-6">
        <div>
          <div className="flex items-center space-x-2">
            <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20">
              Autonomous Multi-Agent Engine v2.0
            </span>
            <span className="text-xs text-slate-400 font-mono">
              CV: Masked ORB/AKAZE + RANSAC Homography
            </span>
          </div>
          <h1 className="text-2xl font-black text-slate-900 dark:text-white mt-1.5 tracking-tight">
            Closure Verification &amp; Public Accountability Ledger
          </h1>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1 max-w-2xl">
            Contractors cannot close complaints with unrelated photos. Our CV auditor masks the defect zone and aligns static background landmarks (poles, curbs, walls) via RANSAC homography.
          </p>
        </div>

        {/* Action Buttons: Legacy Portal Trap + Existing Ticket Audit + Zero-API Dispatch */}
        <div className="flex flex-wrap items-center gap-2.5">
          <a
            href={resolveBackendUrl('/mock-gov-portal/bbmp-sahaaya')}
            target="_blank"
            rel="noreferrer"
            className="flex items-center space-x-1.5 px-3.5 py-2.5 rounded-xl bg-rose-600/15 hover:bg-rose-600/25 text-rose-300 text-xs font-bold border border-rose-500/30 transition-all"
          >
            <ExternalLink className="w-3.5 h-3.5" />
            <span>Open BBMP Portal Trap</span>
          </a>

          <button
            onClick={handleScrapeLive}
            disabled={scraping}
            className="flex items-center space-x-2 px-3.5 py-2.5 rounded-xl bg-emerald-600/15 hover:bg-emerald-600/25 text-emerald-300 text-xs font-bold border border-emerald-500/30 transition-all disabled:opacity-50"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${scraping ? 'animate-spin' : ''}`} />
            <span>{scraping ? 'Scraping kamartod.in...' : 'Scrape kamartod.in (India)'}</span>
          </button>

          <button
            onClick={() => setShowImport(!showImport)}
            className="flex items-center space-x-2 px-3.5 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-100 text-xs font-bold border border-slate-700 transition-all"
          >
            <FileSearch className="w-3.5 h-3.5 text-amber-400" />
            <span>Existing Ticket Audit</span>
          </button>

          <button
            onClick={runZeroApiPortalDispatch}
            disabled={portalInjecting || !selectedComp}
            className="flex items-center space-x-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white text-xs font-bold shadow-md shadow-blue-500/20 transition-all disabled:opacity-50"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${portalInjecting ? 'animate-spin' : ''}`} />
            <span>{portalInjecting ? 'Dispatching via Zero-API Proxy...' : 'Dispatch via Zero-API Proxy'}</span>
          </button>
        </div>
      </div>

      {/* Live Scrape Banner */}
      {scrapeMsg && (
        <div className="p-3.5 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-xs font-semibold text-emerald-300">
          {scrapeMsg}
        </div>
      )}

      {/* Existing Ticket Audit Import Drawer */}
      {showImport && (
        <form
          onSubmit={handleImportExistingTicket}
          className="p-5 rounded-2xl bg-amber-500/10 border border-amber-500/30 space-y-4"
        >
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-sm font-bold text-amber-300">
                Existing Ticket Audit Mode (Import Ignored / Falsely Closed Gov Ticket)
              </h3>
              <p className="text-xs text-slate-400">
                Already filed on BBMP Sahaaya or CPGRAMS? Enter your Ticket ID to calculate SLA debt and enroll it in the Public Watchdog Ledger.
              </p>
            </div>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
            <input
              type="text"
              value={importId}
              onChange={(e) => setImportId(e.target.value)}
              placeholder="Gov Ticket ID (e.g. BBMP-2025-88412)"
              className="px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-xs text-white font-mono"
            />
            <select
              value={importPortal}
              onChange={(e) => setImportPortal(e.target.value)}
              className="px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-xs text-white"
            >
              <option>BBMP Sahaaya 311</option>
              <option>CPGRAMS National Portal</option>
              <option>MCD 311 Delhi</option>
            </select>
            <input
              type="text"
              value={importWard}
              onChange={(e) => setImportWard(e.target.value)}
              placeholder="Ward Name"
              className="px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-xs text-white"
            />
            <div className="flex space-x-2">
              <input
                type="number"
                min="1"
                value={importDays}
                onChange={(e) => setImportDays(e.target.value)}
                placeholder="Days Open"
                className="w-24 px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-xs text-white"
              />
              <button
                type="submit"
                disabled={importing}
                className="flex-1 px-4 py-2 rounded-xl bg-amber-600 hover:bg-amber-500 text-white text-xs font-bold transition-all"
              >
                {importing ? 'Importing...' : 'Import & Track'}
              </button>
            </div>
          </div>
          {importMsg && (
            <p className="text-xs font-semibold text-emerald-400">{importMsg}</p>
          )}
        </form>
      )}

      {/* Zero-API Proxy Live Execution Banner */}
      {injectedTicket && (
        <div className="p-4 rounded-2xl bg-indigo-500/10 border border-indigo-500/30 text-indigo-900 dark:text-indigo-200 space-y-3">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 rounded-xl bg-indigo-600 text-white flex items-center justify-center font-bold shrink-0">
                ✓
              </div>
              <div>
                <div className="flex items-center space-x-2">
                  <p className="text-xs font-bold uppercase tracking-wider text-indigo-400">
                    Zero-API Proxy Agent — Real HTTP Dispatch Complete ({injectedTicket.duration_ms}ms)
                  </p>
                </div>
                <p className="text-sm font-semibold mt-0.5">
                  Injected into {injectedTicket.portal}. Official Gov Ticket:{' '}
                  <span className="font-mono text-indigo-300 font-bold bg-indigo-500/15 px-1.5 py-0.5 rounded">
                    {injectedTicket.ticket_id}
                  </span>{' '}
                  ({injectedTicket.ward_verified})
                </p>
              </div>
            </div>
            <a
              href={`https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(selectedComp?.address || 'Hoskote, Bengaluru')}`}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center space-x-1 px-2.5 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-[11px] font-bold shadow-sm transition-colors shrink-0"
            >
              <ExternalLink className="w-3 h-3" />
              <span>Verify on Map</span>
            </a>
          </div>
          {injectedTicket.trace_steps && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-2 pt-2 border-t border-indigo-500/20">
              {injectedTicket.trace_steps.map((s, idx) => (
                <div key={idx} className="p-2 rounded-lg bg-slate-900/60 border border-indigo-500/20 text-[11px]">
                  <div className="font-bold text-indigo-300">{s.step}</div>
                  <div className="text-slate-400 mt-0.5">{s.detail}</div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Main Grid: Ticket Selector & Live Side-by-Side CV Engine */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Left Column: Ticket Selector List */}
        <div className="lg:col-span-4 space-y-4">
          <h2 className="text-xs font-bold uppercase tracking-wider text-slate-400 flex items-center justify-between">
            <span>Select Ticket to Audit</span>
            <span className="text-[11px] text-brand-500 font-semibold">{complaints.length} Records</span>
          </h2>

          <div className="space-y-2.5 max-h-[680px] overflow-y-auto pr-1">
            {complaints.map((c) => {
              const isSelected = selectedComp?.id === c.id;
              return (
                <div
                  key={c.id}
                  onClick={() => {
                    setSelectedComp(c);
                    setAuditResult(null);
                    setVoteSubmitted(null);
                  }}
                  className={`p-3.5 rounded-xl border cursor-pointer transition-all ${
                    isSelected
                      ? 'bg-brand-500/10 border-brand-500/50 shadow-sm'
                      : 'bg-white dark:bg-slate-900 border-slate-200/80 dark:border-slate-800 hover:border-slate-300 dark:hover:border-slate-700'
                  }`}
                >
                  <div className="flex items-center justify-between mb-1.5">
                    <span className="text-[11px] font-mono font-bold text-slate-500 dark:text-slate-400">
                      #{c.complaint_number}
                    </span>
                    <div className="flex items-center space-x-1.5">
                      {c.is_overdue && (
                        <span className="text-[9px] font-bold px-1.5 py-0.5 rounded bg-rose-500/15 text-rose-400 border border-rose-500/30">
                          OVERDUE {Math.round(c.overdue_hours || 0)}h
                        </span>
                      )}
                      <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                        c.status === 'resolved'
                          ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                          : 'bg-amber-500/10 text-amber-400 border border-amber-500/20'
                      }`}>
                        {c.status.toUpperCase()}
                      </span>
                    </div>
                  </div>
                  <h3 className="text-xs font-bold text-slate-900 dark:text-white line-clamp-1">
                    {c.title}
                  </h3>
                  <div className="flex items-center justify-between mt-2 text-[11px] text-slate-500 dark:text-slate-400">
                    <span className="flex items-center space-x-1 truncate">
                      <MapPin className="w-3 h-3 text-brand-500 shrink-0" />
                      <span className="truncate">{c.municipal_ward || c.address}</span>
                    </span>
                    {c.external_sync_id && (
                      <span className="font-mono text-[10px] text-indigo-400 shrink-0 ml-2">
                        {c.external_sync_id}
                      </span>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Right Column: Side-by-Side CV Audit Canvas */}
        <div className="lg:col-span-8 space-y-6">
          {selectedComp ? (
            <div className="bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 p-6 shadow-sm space-y-6">
              {/* Header Details */}
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 dark:border-slate-800 pb-4">
                <div>
                  <div className="flex items-center space-x-2">
                    <span className="text-xs font-mono font-bold text-brand-500">
                      #{selectedComp.complaint_number}
                    </span>
                    <span className="text-xs font-bold px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300">
                      {selectedComp.category}
                    </span>
                    {selectedComp.external_sync_id && (
                      <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-indigo-500/15 text-indigo-400 border border-indigo-500/30">
                        Gov ID: {selectedComp.external_sync_id}
                      </span>
                    )}
                  </div>
                  <h2 className="text-lg font-bold text-slate-900 dark:text-white mt-1">
                    {selectedComp.title}
                  </h2>
                  <p className="text-xs text-slate-400 mt-1 leading-relaxed max-w-2xl">
                    {selectedComp.description}
                  </p>
                  <div className="flex flex-wrap items-center gap-3 mt-2 text-[11px] text-slate-400">
                    <span>Severity: <b className="text-amber-400">{selectedComp.severity}</b></span>
                    <span>Upvotes: <b className="text-white">{selectedComp.upvote_count}</b></span>
                    <span>GPS: <b className="font-mono text-slate-300">{selectedComp.latitude?.toFixed(4)}, {selectedComp.longitude?.toFixed(4)}</b></span>
                    <a
                      href={`https://www.google.com/maps/search/?api=1&query=${selectedComp.latitude},${selectedComp.longitude}`}
                      target="_blank"
                      rel="noreferrer"
                      className="text-cyan-400 hover:underline font-semibold inline-flex items-center space-x-1"
                    >
                      <ExternalLink className="w-3 h-3" />
                      <span>Open Site on Map</span>
                    </a>
                  </div>
                </div>

                {/* Interactive Mode Selector + Custom Upload */}
                <div className="flex flex-wrap items-center gap-1.5 p-1 rounded-xl bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700">
                  <button
                    onClick={() => { setTestMode('real'); runAudit('real'); }}
                    className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${
                      testMode === 'real' ? 'bg-emerald-600 text-white shadow-sm' : 'text-slate-600 dark:text-slate-400 hover:text-white'
                    }`}
                  >
                    Real Repair
                  </button>
                  <button
                    onClick={() => { setTestMode('ambiguous'); runAudit('ambiguous'); }}
                    className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${
                      testMode === 'ambiguous' ? 'bg-amber-600 text-white shadow-sm' : 'text-slate-600 dark:text-slate-400 hover:text-white'
                    }`}
                  >
                    Ambiguous Angle
                  </button>
                  <button
                    onClick={() => { setTestMode('fake'); runAudit('fake'); }}
                    className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${
                      testMode === 'fake' ? 'bg-rose-600 text-white shadow-sm' : 'text-slate-600 dark:text-slate-400 hover:text-white'
                    }`}
                  >
                    Fake Photo
                  </button>
                  <input
                    ref={beforeInputRef}
                    type="file"
                    accept="image/*"
                    onChange={handleBeforePhotoSelect}
                    className="hidden"
                  />
                  <button
                    onClick={() => beforeInputRef.current?.click()}
                    className={`px-3 py-1.5 rounded-lg text-xs font-bold flex items-center space-x-1 transition-all ${
                      beforePreview ? 'bg-cyan-600 text-white shadow-sm' : 'text-cyan-400 hover:text-white'
                    }`}
                  >
                    <Upload className="w-3 h-3" />
                    <span>Upload Before</span>
                  </button>
                  <input
                    ref={fileInputRef}
                    type="file"
                    accept="image/*"
                    onChange={handleCustomPhotoSelect}
                    className="hidden"
                  />
                  <button
                    onClick={() => fileInputRef.current?.click()}
                    className={`px-3 py-1.5 rounded-lg text-xs font-bold flex items-center space-x-1 transition-all ${
                      testMode === 'custom' ? 'bg-indigo-600 text-white shadow-sm' : 'text-indigo-400 hover:text-white'
                    }`}
                  >
                    <Upload className="w-3 h-3" />
                    <span>Upload After</span>
                  </button>
                </div>
              </div>

              {/* Side-by-Side Photo Comparison Display */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
                      1. Citizen Original Report
                    </span>
                    <span className="text-[10px] font-mono text-emerald-500 font-semibold">
                      GPS + Live Frame Verified
                    </span>
                  </div>
                  <div className="aspect-video rounded-xl overflow-hidden bg-slate-950 border border-slate-200 dark:border-slate-800 relative flex items-center justify-center">
                    {beforePreview ? (
                      <>
                        <img
                          src={beforePreview}
                          alt="Manual Before"
                          className="w-full h-full object-cover"
                        />
                        <div className="absolute top-2 left-2 px-2 py-0.5 rounded bg-cyan-600/90 text-[10px] font-bold text-white">
                          BEFORE: Manual Uploaded Photo
                        </div>
                      </>
                    ) : selectedComp.media?.length > 0 ? (
                      <>
                        <img
                          src={resolveBackendUrl(selectedComp.media[0].file_url)}
                          alt="Before"
                          className="w-full h-full object-cover"
                        />
                        <div className="absolute top-2 left-2 px-2 py-0.5 rounded bg-black/70 backdrop-blur-md text-[10px] font-bold text-white">
                          BEFORE: Citizen Defect Photo
                        </div>
                      </>
                    ) : (
                      <div className="p-4 text-center space-y-2">
                        <span className="px-2 py-0.5 rounded bg-amber-500/20 text-amber-300 text-[10px] font-bold">
                          GOV PORTAL HAS NO PHOTO ATTACHED
                        </span>
                        <p className="text-xs text-slate-400">
                          Scraped from public 311 text feed ({selectedComp.external_sync_id || selectedComp.complaint_number}).
                          Click &quot;Upload Before&quot; to test a real site photo manually.
                        </p>
                      </div>
                    )}
                  </div>
                </div>

                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
                      2. Contractor Completion Proof
                    </span>
                    <span className="text-[10px] font-mono text-brand-500 font-semibold">
                      {testMode === 'custom' ? 'Custom Uploaded Proof' : 'Field Crew Submission'}
                    </span>
                  </div>
                  <div className="aspect-video rounded-xl overflow-hidden bg-slate-950 border border-slate-200 dark:border-slate-800 relative">
                    <img
                      src={
                        testMode === 'custom' && customPreview
                          ? customPreview
                          : auditResult?.after_photo_url
                          ? resolveBackendUrl(auditResult.after_photo_url)
                          : testMode === 'fake'
                          ? resolveBackendUrl('/uploads/civic_evidence/streetlight_fixed.jpg')
                          : selectedComp.category === 'Broken streetlights'
                          ? resolveBackendUrl('/uploads/civic_evidence/streetlight_fixed.jpg')
                          : resolveBackendUrl('/uploads/civic_evidence/potholes_fixed.jpg')
                      }
                      alt="After"
                      className="w-full h-full object-cover"
                    />
                    <div className={`absolute top-2 left-2 px-2 py-0.5 rounded text-[10px] font-bold text-white shadow-sm ${
                      testMode === 'fake'
                        ? 'bg-rose-600/90'
                        : testMode === 'ambiguous'
                        ? 'bg-amber-600/90'
                        : 'bg-emerald-600/90'
                    }`}>
                      {testMode === 'fake'
                        ? 'AFTER: Mismatched Scene'
                        : testMode === 'ambiguous'
                        ? 'AFTER: Perspective/Lighting Shift'
                        : testMode === 'custom'
                        ? 'AFTER: Custom Photo'
                        : 'AFTER: Asphalt Paved Patch'}
                    </div>
                  </div>
                </div>
              </div>

              {/* Execute Audit Button */}
              {!auditResult && (
                <div className="text-center pt-2">
                  <button
                    onClick={() => runAudit(testMode)}
                    disabled={auditLoading}
                    className="inline-flex items-center space-x-2 px-6 py-3 rounded-xl bg-brand-600 hover:bg-brand-500 text-white text-sm font-bold shadow-lg shadow-brand-500/20 transition-all disabled:opacity-50"
                  >
                    <Layers className={`w-4 h-4 ${auditLoading ? 'animate-spin' : ''}`} />
                    <span>{auditLoading ? 'Running Masked ORB/AKAZE + RANSAC...' : 'Execute Structural CV Audit'}</span>
                  </button>
                </div>
              )}

              {/* Audit Results Card + Live Keypoint Proof Visualization */}
              {auditResult && (
                <div className={`p-5 rounded-2xl border transition-all space-y-4 ${
                  auditResult.audit_result.tier === 1
                    ? 'bg-emerald-500/10 border-emerald-500/40 text-emerald-900 dark:text-emerald-100'
                    : auditResult.audit_result.tier === 2
                    ? 'bg-amber-500/10 border-amber-500/40 text-amber-900 dark:text-amber-100'
                    : 'bg-rose-500/10 border-rose-500/40 text-rose-900 dark:text-rose-100'
                }`}>
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-black/10 dark:border-white/10">
                    <div className="flex items-center space-x-2.5">
                      {auditResult.audit_result.tier === 1 && <CheckCircle2 className="w-6 h-6 text-emerald-500" />}
                      {auditResult.audit_result.tier === 2 && <AlertTriangle className="w-6 h-6 text-amber-500" />}
                      {auditResult.audit_result.tier === 3 && <ShieldAlert className="w-6 h-6 text-rose-500" />}
                      <div>
                        <h4 className="text-base font-black">
                          {auditResult.audit_result.tier_name}
                        </h4>
                        <p className="text-xs opacity-80 font-mono">
                          {auditResult.audit_result.detector_used} | {auditResult.audit_result.inliers_count} RANSAC Inliers | {auditResult.audit_result.processing_ms}ms
                        </p>
                      </div>
                    </div>

                    <div className="flex items-center space-x-2">
                      <div className="px-3 py-1 rounded-lg bg-black/10 dark:bg-white/10 text-center">
                        <span className="text-[10px] uppercase font-bold block opacity-75">Background Match</span>
                        <span className="text-sm font-black font-mono">{auditResult.audit_result.background_match_score}%</span>
                      </div>
                      <div className="px-3 py-1 rounded-lg bg-black/10 dark:bg-white/10 text-center">
                        <span className="text-[10px] uppercase font-bold block opacity-75">Defect Cleared</span>
                        <span className="text-sm font-black font-mono">{auditResult.audit_result.defect_cleared_score}%</span>
                      </div>
                    </div>
                  </div>

                  <p className="text-xs font-medium leading-relaxed">
                    {auditResult.audit_result.explanation}
                  </p>

                  {/* Engine Comparison & Rejection Decision Breakdown */}
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-[11px]">
                    <div className="p-2.5 rounded-xl bg-black/20 border border-white/10">
                      <div className="opacity-70 text-[10px] uppercase font-bold">Keypoints (B / A)</div>
                      <div className="font-mono font-bold mt-0.5">
                        {auditResult.audit_result.keypoints_before ?? '-'} / {auditResult.audit_result.keypoints_after ?? '-'}
                      </div>
                    </div>
                    <div className="p-2.5 rounded-xl bg-black/20 border border-white/10">
                      <div className="opacity-70 text-[10px] uppercase font-bold">RANSAC Homography</div>
                      <div className="font-mono font-bold mt-0.5">
                        {auditResult.audit_result.homography_aligned ? 'ALIGNED' : 'FAILED'} ({auditResult.audit_result.inliers_count} inliers)
                      </div>
                    </div>
                    <div className="p-2.5 rounded-xl bg-black/20 border border-white/10">
                      <div className="opacity-70 text-[10px] uppercase font-bold">Rejection Rule</div>
                      <div className="font-mono font-bold mt-0.5">&lt; 45% Match = Blocked</div>
                    </div>
                    <div className="p-2.5 rounded-xl bg-black/20 border border-white/10">
                      <div className="opacity-70 text-[10px] uppercase font-bold">Approval Rule</div>
                      <div className="font-mono font-bold mt-0.5">&ge; 75% + Defect Delta</div>
                    </div>
                  </div>

                  {/* Live OpenCV Annotated Keypoint Match Proof Image */}
                  {auditResult.audit_result.audit_viz_url && (
                    <div className="space-y-1.5">
                      <div className="text-[11px] font-bold uppercase tracking-wider opacity-80">
                        Live OpenCV RANSAC Keypoint Alignment &amp; Masked Defect ROI Proof
                      </div>
                      <img
                        src={resolveBackendUrl(auditResult.audit_result.audit_viz_url)}
                        alt="OpenCV RANSAC Keypoint Alignment Proof"
                        className="w-full rounded-xl border border-white/15 shadow-md"
                      />
                    </div>
                  )}

                  {auditResult.audit_result.tier === 2 && (
                    <div className="p-4 rounded-xl bg-amber-500/15 border border-amber-500/30 space-y-3">
                      <div className="flex items-center justify-between">
                        <p className="text-xs font-bold text-amber-200">
                          Human Safety Gate: Ward Citizen Peer Confirmation Required
                        </p>
                        <span className="text-[10px] font-semibold text-amber-400">1-Tap Verification</span>
                      </div>
                      {voteSubmitted ? (
                        <div className="p-2.5 rounded-lg bg-black/40 text-center text-xs font-bold text-emerald-400">
                          ✓ Vote Recorded: {voteSubmitted === 'APPROVE' ? 'Approved (Ticket Closed)' : 'Rejected (Sent for Re-dispatch)'}
                        </div>
                      ) : (
                        <div className="flex items-center space-x-3">
                          <button
                            onClick={() => handleCommunityVote('APPROVE')}
                            className="flex-1 py-2 px-3 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold flex items-center justify-center space-x-1.5"
                          >
                            <ThumbsUp className="w-3.5 h-3.5" />
                            <span>Confirm Repaired (+10 Karma)</span>
                          </button>
                          <button
                            onClick={() => handleCommunityVote('REJECT')}
                            className="flex-1 py-2 px-3 rounded-lg bg-rose-600 hover:bg-rose-500 text-white text-xs font-bold flex items-center justify-center space-x-1.5"
                          >
                            <ThumbsDown className="w-3.5 h-3.5" />
                            <span>Reject Fake / Incomplete</span>
                          </button>
                        </div>
                      )}
                    </div>
                  )}

                  {auditResult.audit_result.tier === 3 && (
                    <div className="p-3 rounded-xl bg-rose-600/20 border border-rose-600/30 text-rose-200 text-xs font-bold flex items-center space-x-2">
                      <XCircle className="w-4 h-4 text-rose-500 shrink-0" />
                      <span>Closure Blocked on Public Accountability Ledger. Ticket remains OPEN &amp; flagged.</span>
                    </div>
                  )}
                </div>
              )}
            </div>
          ) : (
            <div className="p-12 text-center text-slate-400 bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800">
              Select a complaint ticket from the left column to run the closure audit.
            </div>
          )}
        </div>
      </div>

      {/* Live Multi-Agent Engine Telemetry & Public Accountability Ledger */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 pt-4 border-t border-slate-200 dark:border-slate-800">
        {/* Agent Orchestrator Telemetry */}
        <div className="lg:col-span-5 bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 p-5 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <Cpu className="w-4 h-4 text-cyan-400" />
              <h3 className="text-sm font-bold text-slate-900 dark:text-white">
                Autonomous Agent Orchestrator
              </h3>
              <span className={`px-2 py-0.5 rounded-full text-[9px] font-bold ${
                liveSseStatus === 'LIVE_STREAM'
                  ? 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/30'
                  : 'bg-amber-500/15 text-amber-400'
              }`}>
                {liveSseStatus === 'LIVE_STREAM' ? 'SSE LIVE' : liveSseStatus}
              </span>
            </div>
            <button
              onClick={handleWatchdogSweep}
              disabled={sweeping}
              className="px-3 py-1.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-[11px] font-bold flex items-center space-x-1.5 disabled:opacity-50"
            >
              <Activity className={`w-3 h-3 ${sweeping ? 'animate-spin' : ''}`} />
              <span>{sweeping ? 'Sweeping...' : 'Run Watchdog Sweep'}</span>
            </button>
          </div>

          {lastLiveEvent && (
            <div className="p-2.5 rounded-xl bg-cyan-500/10 border border-cyan-500/30 text-[11px] text-cyan-200">
              <span className="font-bold text-cyan-400">LIVE SSE EVENT ({lastLiveEvent.type}):</span>{' '}
              {lastLiveEvent.summary || `${lastLiveEvent.agent_name || 'WATCHDOG'} updated`}
            </div>
          )}

          {telemetry && (
            <>
              <div className="grid grid-cols-2 gap-2.5">
                {telemetry.agents.map((ag) => (
                  <div key={ag.id} className="p-2.5 rounded-xl bg-slate-950/60 border border-slate-800">
                    <div className="flex items-center justify-between">
                      <span className="text-[11px] font-bold text-white">{ag.name}</span>
                      <span className="w-2 h-2 rounded-full bg-emerald-400" />
                    </div>
                    <div className="text-[10px] text-slate-400 font-mono mt-0.5">{ag.model}</div>
                  </div>
                ))}
              </div>

              {telemetry.ward_risk_ranking && telemetry.ward_risk_ranking.length > 0 && (
                <div className="space-y-1.5">
                  <div className="text-[10px] font-bold uppercase tracking-wider text-rose-400">
                    Ward Mobility Risk Index (Top Hazard Corridors)
                  </div>
                  <div className="grid grid-cols-1 gap-1.5">
                    {telemetry.ward_risk_ranking.slice(0, 3).map((w, idx) => (
                      <div key={idx} className="flex items-center justify-between px-2.5 py-1.5 rounded-lg bg-slate-950/50 border border-slate-800 text-[11px]">
                        <span className="text-slate-200 truncate max-w-[200px]">{w.ward}</span>
                        <span className="font-mono font-bold text-rose-400">
                          Risk {w.risk_score}/100 ({w.open_count} open)
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div className="space-y-1.5 max-h-56 overflow-y-auto pr-1">
                <div className="text-[10px] font-bold uppercase tracking-wider text-slate-400">
                  Recent Agent Execution Log ({telemetry.metrics.total_agent_runs} runs)
                </div>
                {telemetry.recent_runs.slice(0, 6).map((r) => (
                  <div key={r.id} className="p-2.5 rounded-lg bg-slate-950/50 border border-slate-800/80 text-[11px]">
                    <div className="flex items-center justify-between">
                      <span className="font-mono font-bold text-cyan-400">{r.agent_name}</span>
                      <span className="text-[10px] text-slate-400 font-mono">{r.duration_ms}ms</span>
                    </div>
                    <p className="text-slate-300 mt-0.5 line-clamp-2">{r.summary}</p>
                  </div>
                ))}
              </div>
            </>
          )}
        </div>

        {/* Public Accountability Ledger */}
        <div className="lg:col-span-7 bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 p-5 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <Clock className="w-4 h-4 text-rose-400" />
              <h3 className="text-sm font-bold text-slate-900 dark:text-white">
                Public Accountability Ledger (Ward-by-Ward SLA &amp; Audit Proof)
              </h3>
            </div>
            <span className="text-[11px] font-mono text-slate-400">
              {ledger.length} Tracked Tickets
            </span>
          </div>

          <div className="overflow-x-auto max-h-80 overflow-y-auto">
            <table className="w-full text-left text-xs">
              <thead className="text-[10px] uppercase text-slate-400 border-b border-slate-800">
                <tr>
                  <th className="py-2 pr-3">Ticket / Gov ID</th>
                  <th className="py-2 pr-3">Ward</th>
                  <th className="py-2 pr-3">SLA Status</th>
                  <th className="py-2">CV Audit Verdict</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70">
                {ledger.map((row) => (
                  <tr
                    key={row.id}
                    onClick={() => setSelectedComp(complaints.find((c) => c.id === row.id) || selectedComp)}
                    className="hover:bg-slate-800/40 cursor-pointer"
                  >
                    <td className="py-2.5 pr-3">
                      <div className="font-mono font-bold text-white">#{row.complaint_number}</div>
                      {row.external_sync_id && (
                        <div className="text-[10px] font-mono text-indigo-400">{row.external_sync_id}</div>
                      )}
                    </td>
                    <td className="py-2.5 pr-3 text-slate-300 max-w-[170px] truncate">
                      {row.municipal_ward || row.address}
                    </td>
                    <td className="py-2.5 pr-3">
                      {row.is_overdue ? (
                        <span className="px-2 py-0.5 rounded bg-rose-500/15 text-rose-400 font-bold text-[10px]">
                          +{Math.round(row.overdue_hours || 0)}h OVERDUE (L{row.escalation_level})
                        </span>
                      ) : (
                        <span className="px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-400 font-bold text-[10px]">
                          {row.status.toUpperCase()}
                        </span>
                      )}
                    </td>
                    <td className="py-2.5">
                      {row.audit_status ? (
                        <span className={`font-mono font-bold text-[10px] ${
                          row.audit_tier === 1
                            ? 'text-emerald-400'
                            : row.audit_tier === 2
                            ? 'text-amber-400'
                            : 'text-rose-400'
                        }`}>
                          {row.audit_status} ({row.background_match_score}%)
                        </span>
                      ) : (
                        <span className="text-slate-500 text-[10px]">Pending Audit</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};
