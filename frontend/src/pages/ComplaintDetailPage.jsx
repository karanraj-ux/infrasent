import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { complaintsAPI, resolveBackendUrl } from '../services/api';
import { StatusBadge } from '../components/StatusBadge';
import { SeverityBadge } from '../components/SeverityBadge';
import { AIAnalysisModal } from '../components/AIAnalysisModal';
import { LeafletMap } from '../components/LeafletMap';
import { 
  ArrowLeft, 
  MapPin, 
  Calendar, 
  Clock, 
  User, 
  Building, 
  ShieldCheck, 
  Shield,
  Sparkles, 
  CheckCircle2, 
  FileText,
  Camera,
  Layers,
  Activity
} from 'lucide-react';

export const ComplaintDetailPage = () => {
  const { id } = useParams();
  const [complaint, setComplaint] = useState(null);
  const [timeline, setTimeline] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isAIModalOpen, setIsAIModalOpen] = useState(false);

  useEffect(() => {
    fetchComplaintDetails();
  }, [id]);

  const fetchComplaintDetails = async () => {
    setLoading(true);
    try {
      const [compData, timelineData] = await Promise.all([
        complaintsAPI.get(id),
        complaintsAPI.getTimeline(id)
      ]);
      setComplaint(compData);
      setTimeline(timelineData);
    } catch (err) {
      console.error("Failed to load complaint dossier", err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-5xl mx-auto px-4 py-16 text-center text-xs text-slate-400 animate-pulse">
        Retrieving civic grievance dossier #{id}...
      </div>
    );
  }

  if (!complaint) {
    return (
      <div className="max-w-5xl mx-auto px-4 py-16 text-center space-y-3">
        <h2 className="text-base font-bold text-slate-900 dark:text-white">Grievance Record Not Found</h2>
        <Link to="/citizen" className="text-xs font-semibold text-brand-600 hover:underline">
          Return to Portal
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      
      {/* Top Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 dark:border-slate-800 pb-6">
        <div className="space-y-2">
          <Link
            to="/citizen"
            className="inline-flex items-center space-x-1.5 text-xs font-medium text-slate-500 hover:text-brand-600 transition-colors"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Back to Grievances</span>
          </Link>

          <div className="flex items-center space-x-3">
            <h1 className="text-xl sm:text-2xl font-black text-slate-900 dark:text-white">
              {complaint.title}
            </h1>
            <StatusBadge status={complaint.status} />
          </div>

          <div className="flex flex-wrap items-center gap-3 text-xs text-slate-500 dark:text-slate-400">
            <span className="font-mono font-bold text-brand-600 dark:text-brand-400">
              {complaint.complaint_number}
            </span>
            <span>•</span>
            <SeverityBadge severity={complaint.severity} />
            <span>•</span>
            <span className="flex items-center space-x-1">
              <Calendar className="w-3.5 h-3.5" />
              <span>{new Date(complaint.created_at).toLocaleDateString()}</span>
            </span>
            {complaint.is_anonymous && (
              <>
                <span>•</span>
                <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-amber-500/10 text-amber-700 dark:text-amber-400 border border-amber-500/30 flex items-center space-x-1">
                  <Shield className="w-3 h-3 text-amber-500" />
                  <span>Whistleblower Identity Protected</span>
                </span>
              </>
            )}
          </div>
        </div>

        <button
          onClick={() => setIsAIModalOpen(true)}
          className="inline-flex items-center space-x-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-brand-600 to-indigo-600 text-white font-bold text-xs shadow-md shadow-brand-500/25 hover:from-brand-700 hover:to-indigo-700 transition-all self-start sm:self-center"
        >
          <Sparkles className="w-4 h-4 text-amber-300" />
          <span>Inspect AI Telemetry</span>
        </button>
      </div>

      {/* Main Grid: Details & Media vs Audit Timeline */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        
        {/* Left Column: Dossier Details & Visual Comparison */}
        <div className="lg:col-span-7 space-y-6">
          
          {/* Issue Summary Card */}
          <div className="p-6 rounded-3xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400">
              Grievance Description & Context
            </h3>
            <p className="text-sm text-slate-700 dark:text-slate-300 leading-relaxed">
              {complaint.description}
            </p>

            <div className="grid grid-cols-2 gap-4 pt-3 border-t border-slate-100 dark:border-slate-800 text-xs">
              <div>
                <span className="text-slate-400 block mb-0.5">Assigned Department</span>
                <span className="font-bold text-slate-900 dark:text-white flex items-center space-x-1">
                  <Building className="w-3.5 h-3.5 text-brand-500" />
                  <span>{complaint.department?.name || 'Municipal Works'}</span>
                </span>
              </div>
              <div>
                <span className="text-slate-400 block mb-0.5">Assigned Officer</span>
                <span className="font-bold text-slate-900 dark:text-white flex items-center space-x-1">
                  <ShieldCheck className="w-3.5 h-3.5 text-purple-500" />
                  <span>{complaint.assigned_officer?.badge_number ? `Badge #${complaint.assigned_officer.badge_number}` : 'Field Dispatch In Queue'}</span>
                </span>
              </div>
            </div>

            <div className="flex items-center space-x-2 text-xs text-slate-500 pt-2 border-t border-slate-100 dark:border-slate-800">
              <MapPin className="w-4 h-4 text-rose-500 flex-shrink-0" />
              <span>{complaint.address || 'Urban Sector'} (GPS: {complaint.latitude?.toFixed(4)}, {complaint.longitude?.toFixed(4)})</span>
            </div>
          </div>

          {/* Before & After Photo Comparison */}
          <div className="p-6 rounded-3xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400 flex items-center space-x-1.5">
                <Camera className="w-4 h-4 text-brand-500" />
                <span>Visual Verification Proofs</span>
              </h3>
              <span className="text-xs text-slate-400">Before & After</span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {/* Original Complaint Photo */}
              <div className="space-y-2">
                <span className="text-xs font-semibold text-slate-500">1. Citizen Reported Photo</span>
                <div className="aspect-video rounded-2xl overflow-hidden bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 flex items-center justify-center">
                  {complaint.media?.[0]?.file_url ? (
                    <img
                      src={resolveBackendUrl(complaint.media[0].file_url)}
                      alt="Reported"
                      className="w-full h-full object-cover"
                      onError={(e) => {
                        e.target.parentElement.innerHTML = '<div class="p-4 text-center text-xs text-slate-400">Image unavailable</div>';
                      }}
                    />
                  ) : (
                    <div className="p-4 text-center text-xs text-slate-400">
                      No citizen photo attached (Text-only grievance)
                    </div>
                  )}
                </div>
              </div>

              {/* Completion Photo */}
              <div className="space-y-2">
                <span className="text-xs font-semibold text-emerald-600 dark:text-emerald-400">
                  2. Field Officer Repair Proof
                </span>
                <div className="aspect-video rounded-2xl overflow-hidden bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 flex items-center justify-center">
                  {complaint.completion_photo_url ? (
                    <img
                      src={resolveBackendUrl(complaint.completion_photo_url)}
                      alt="Completed Repair"
                      className="w-full h-full object-cover"
                    />
                  ) : (
                    <div className="p-4 text-center text-xs text-slate-400">
                      <Camera className="w-6 h-6 mx-auto mb-1 opacity-50" />
                      <span>Pending resolution proof upload by duty officer</span>
                    </div>
                  )}
                </div>
              </div>
            </div>

            {complaint.resolution_remarks && (
              <div className="p-4 rounded-2xl bg-emerald-50 dark:bg-emerald-950/20 border border-emerald-200 dark:border-emerald-800 text-xs text-emerald-900 dark:text-emerald-300">
                <strong>Officer Resolution Remarks:</strong> {complaint.resolution_remarks}
              </div>
            )}
          </div>

          {/* Geolocation Map */}
          <div className="p-6 rounded-3xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-3">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400">
              Location Verification
            </h3>
            <div className="h-60 w-full">
              <LeafletMap
                center={[complaint.latitude, complaint.longitude]}
                zoom={15}
                height="100%"
                complaints={[complaint]}
                showHeatCircles={false}
              />
            </div>
          </div>

        </div>

        {/* Right Column: Audit Logs Timeline */}
        <div className="lg:col-span-5 space-y-6">
          <div className="p-6 rounded-3xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-5">
            <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400 flex items-center space-x-1.5">
                <Activity className="w-4 h-4 text-brand-500" />
                <span>Auditable Action Trail</span>
              </h3>
              <span className="text-[11px] font-mono text-slate-400">{timeline.length} events</span>
            </div>

            <div className="space-y-6 relative before:absolute before:inset-0 before:left-3.5 before:w-0.5 before:bg-slate-200 dark:before:bg-slate-800">
              {timeline.map((log) => (
                <div key={log.id} className="relative flex items-start space-x-4 pl-8 text-xs">
                  {/* Timeline dot */}
                  <div className="absolute left-2 top-0.5 w-3.5 h-3.5 rounded-full bg-brand-500 border-2 border-white dark:border-slate-900" />

                  <div className="space-y-1 flex-1">
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-slate-900 dark:text-white capitalize">
                        {log.action.replace('_', ' ')}
                      </span>
                      <span className="text-[10px] text-slate-400">
                        {new Date(log.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                      </span>
                    </div>

                    <p className="text-slate-600 dark:text-slate-400 text-[11px] leading-relaxed">
                      {log.details}
                    </p>

                    {log.new_state && (
                      <div className="pt-0.5">
                        <StatusBadge status={log.new_state} />
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>

          </div>
        </div>

      </div>

      {/* AI Telemetry Modal */}
      <AIAnalysisModal
        complaint={complaint}
        isOpen={isAIModalOpen}
        onClose={() => setIsAIModalOpen(false)}
      />

    </div>
  );
};
