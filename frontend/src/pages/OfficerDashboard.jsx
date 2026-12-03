import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { complaintsAPI, officersAPI } from '../services/api';
import { LeafletMap } from '../components/LeafletMap';
import { StatusBadge } from '../components/StatusBadge';
import { SeverityBadge } from '../components/SeverityBadge';
import { AIAnalysisModal } from '../components/AIAnalysisModal';
import { 
  ShieldCheck, 
  MapPin, 
  CheckCircle, 
  Clock, 
  AlertCircle, 
  Upload, 
  Send, 
  Camera, 
  Sparkles, 
  Layers, 
  Filter,
  CheckCircle2,
  ChevronRight,
  TrendingUp,
  Award
} from 'lucide-react';
import { Link } from 'react-router-dom';

export const OfficerDashboard = () => {
  const { user } = useAuth();
  const [complaints, setComplaints] = useState([]);
  const [loading, setLoading] = useState(true);
  const [viewMode, setViewMode] = useState('list'); // 'list' or 'map'
  const [statusFilter, setStatusFilter] = useState('all');
  const [selectedComplaint, setSelectedComplaint] = useState(null);
  const [isAIModalOpen, setIsAIModalOpen] = useState(false);

  // Resolution Action Modal State
  const [actionComplaint, setActionComplaint] = useState(null);
  const [newStatus, setNewStatus] = useState('in_progress');
  const [remarks, setRemarks] = useState('');
  const [proofPhoto, setProofPhoto] = useState(null);
  const [proofPreview, setProofPreview] = useState(null);
  const [isUpdating, setIsUpdating] = useState(false);

  useEffect(() => {
    fetchOfficerData();
  }, []);

  const fetchOfficerData = async () => {
    setLoading(true);
    try {
      const data = await complaintsAPI.list();
      setComplaints(data);
    } catch (err) {
      console.error("Failed to load officer tasks", err);
    } finally {
      setLoading(false);
    }
  };

  const handleOpenAction = (comp) => {
    setActionComplaint(comp);
    setNewStatus(comp.status === 'assigned' ? 'in_progress' : 'resolved');
    setRemarks('');
    setProofPhoto(null);
    setProofPreview(null);
  };

  const handleProofChange = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      setProofPhoto(file);
      setProofPreview(URL.createObjectURL(file));
    }
  };

  const handleStatusSubmit = async (e) => {
    e.preventDefault();
    if (!actionComplaint) return;
    setIsUpdating(true);

    try {
      if (newStatus === 'resolved') {
        const fd = new FormData();
        fd.append('resolution_remarks', remarks || 'Field repair completed and verified by duty officer.');
        if (proofPhoto) {
          fd.append('proof_photo', proofPhoto);
        }
        await complaintsAPI.resolve(actionComplaint.id, fd);
      } else {
        await complaintsAPI.updateStatus(actionComplaint.id, newStatus, remarks);
      }

      setActionComplaint(null);
      fetchOfficerData();
    } catch (err) {
      console.error("Status update failed", err);
      alert("Failed to update status. Please try again.");
    } finally {
      setIsUpdating(false);
    }
  };

  const filteredComplaints = Array.isArray(complaints) ? complaints.filter(c => {
    if (!c) return false;
    if (statusFilter === 'all') return true;
    return c.status === statusFilter;
  }) : [];

  const totalAssigned = Array.isArray(complaints) ? complaints.length : 0;
  const inProgressCount = Array.isArray(complaints) ? complaints.filter(c => c?.status === 'in_progress').length : 0;
  const resolvedCount = Array.isArray(complaints) ? complaints.filter(c => c?.status === 'resolved').length : 0;
  const criticalCount = Array.isArray(complaints) ? complaints.filter(c => c?.severity === 'Critical' && c?.status !== 'resolved').length : 0;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      
      {/* Officer Header Card */}
      <div className="p-6 rounded-3xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div className="flex items-center space-x-4">
          <div className="w-14 h-14 rounded-2xl bg-gradient-to-tr from-purple-600 to-indigo-600 text-white flex items-center justify-center shadow-lg shadow-purple-500/20 font-black text-xl">
            <ShieldCheck className="w-7 h-7" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <h1 className="text-xl font-bold text-slate-900 dark:text-white">
                Officer Field Operations Console
              </h1>
              <span className="px-2 py-0.5 rounded text-[11px] font-bold bg-purple-500/10 text-purple-600 dark:text-purple-400 border border-purple-500/20">
                Badge: RD-4402
              </span>
            </div>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Duty Officer: <strong>{user?.full_name}</strong> | Roads & Infrastructure | Sector 4 Downtown
            </p>
          </div>
        </div>

        {/* Action Toggle */}
        <div className="flex items-center space-x-2 bg-slate-100 dark:bg-slate-800 p-1 rounded-xl">
          <button
            onClick={() => setViewMode('list')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${viewMode === 'list' ? 'bg-white dark:bg-slate-900 text-slate-900 dark:text-white shadow-sm' : 'text-slate-500 hover:text-slate-800 dark:hover:text-slate-200'}`}
          >
            Tasks List View
          </button>
          <button
            onClick={() => setViewMode('map')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${viewMode === 'map' ? 'bg-white dark:bg-slate-900 text-slate-900 dark:text-white shadow-sm' : 'text-slate-500 hover:text-slate-800 dark:hover:text-slate-200'}`}
          >
            Assigned Field Map
          </button>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm">
          <span className="text-xs font-medium text-slate-500 dark:text-slate-400">Total Workload</span>
          <div className="text-2xl font-black text-slate-900 dark:text-white mt-1">{totalAssigned}</div>
          <span className="text-[11px] text-slate-400 mt-1 block">Assigned in your sector</span>
        </div>

        <div className="p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm">
          <span className="text-xs font-medium text-amber-600 dark:text-amber-400 flex items-center space-x-1">
            <Award className="w-3.5 h-3.5" />
            <span>Officer Karma Score</span>
          </span>
          <div className="text-2xl font-black text-amber-500 mt-1">
            {user?.performance_credits || 485} <span className="text-xs text-slate-400 font-normal">Credits</span>
          </div>
          <span className="text-[11px] text-amber-600 dark:text-amber-400 mt-1 block">+50 for on-time SLA closure</span>
        </div>

        <div className="p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm">
          <span className="text-xs font-medium text-emerald-600 dark:text-emerald-400">Completed & Verified</span>
          <div className="text-2xl font-black text-emerald-600 dark:text-emerald-400 mt-1">{resolvedCount}</div>
          <span className="text-[11px] text-emerald-500 font-medium mt-1 block">94.8% SLA compliance</span>
        </div>

        <div className="p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm">
          <span className="text-xs font-medium text-rose-600 dark:text-rose-400">Overdue SLA Penalties</span>
          <div className="text-2xl font-black text-rose-600 dark:text-rose-400 mt-1">
            {complaints.filter(c => c.is_overdue && c.status !== 'resolved').length}
          </div>
          <span className="text-[11px] text-rose-500 font-medium mt-1 block">-15 Credits / Day overdue</span>
        </div>
      </div>

      {/* MAP VIEW */}
      {viewMode === 'map' && (
        <div className="space-y-4">
          <div className="flex items-center justify-between text-xs font-medium text-slate-500 dark:text-slate-400">
            <span>Showing GPS coordinates of assigned field grievances with priority radii</span>
            <span>Total Points: {complaints.length}</span>
          </div>
          <LeafletMap
            complaints={complaints}
            height="520px"
            onSelectComplaint={(c) => { setSelectedComplaint(c); setIsAIModalOpen(true); }}
          />
        </div>
      )}

      {/* LIST / KANBAN VIEW */}
      {viewMode === 'list' && (
        <div className="space-y-6">
          
          {/* Status Filter Tabs */}
          <div className="flex items-center space-x-2 overflow-x-auto pb-1">
            {['all', 'assigned', 'in_progress', 'resolved'].map((s) => (
              <button
                key={s}
                onClick={() => setStatusFilter(s)}
                className={`px-3 py-1.5 text-xs font-semibold rounded-xl capitalize whitespace-nowrap transition-colors ${statusFilter === s ? 'bg-purple-600 text-white shadow-sm' : 'bg-white dark:bg-slate-900 text-slate-600 dark:text-slate-300 border border-slate-200 dark:border-slate-800 hover:bg-slate-100 dark:hover:bg-slate-800'}`}
              >
                {s.replace('_', ' ')}
              </button>
            ))}
          </div>

          {/* Complaints Table / Cards */}
          <div className="bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 dark:bg-slate-800/50 border-b border-slate-200 dark:border-slate-800 font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                  <tr>
                    <th className="py-3.5 px-4">Complaint #</th>
                    <th className="py-3.5 px-4">Grievance & Category</th>
                    <th className="py-3.5 px-4">Severity</th>
                    <th className="py-3.5 px-4">Municipal Ward & Landmark</th>
                    <th className="py-3.5 px-4">SLA Charter & Penalty Clock</th>
                    <th className="py-3.5 px-4">Status</th>
                    <th className="py-3.5 px-4 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                  {filteredComplaints.map((comp) => (
                    <tr key={comp.id} className={`hover:bg-slate-50/70 dark:hover:bg-slate-800/40 transition-colors ${comp.is_overdue && comp.status !== 'resolved' ? 'bg-rose-50/20 dark:bg-rose-950/10' : ''}`}>
                      <td className="py-4 px-4 font-mono font-bold text-brand-600 dark:text-brand-400 whitespace-nowrap">
                        {comp.complaint_number}
                      </td>
                      <td className="py-4 px-4 max-w-xs">
                        <div className="font-bold text-slate-900 dark:text-white line-clamp-1">{comp.title}</div>
                        <div className="text-slate-500 text-[11px] line-clamp-1">{comp.description}</div>
                        <div className="flex items-center space-x-1.5 mt-1">
                          <span className="text-[10px] font-medium text-slate-400 bg-slate-100 dark:bg-slate-800 px-1.5 py-0.5 rounded">
                            {comp.category}
                          </span>
                          {comp.is_live_capture && (
                            <span className="text-[10px] font-bold text-emerald-600 bg-emerald-50 dark:bg-emerald-950/40 px-1.5 py-0.5 rounded border border-emerald-200 dark:border-emerald-800">
                              Live Camera
                            </span>
                          )}
                          {comp.is_anonymous && (
                            <span className="text-[10px] font-bold text-amber-700 bg-amber-50 dark:bg-amber-950/40 px-1.5 py-0.5 rounded border border-amber-200 dark:border-amber-800">
                              🛡️ Whistleblower
                            </span>
                          )}
                        </div>
                      </td>
                      <td className="py-4 px-4 whitespace-nowrap">
                        <SeverityBadge severity={comp.severity} />
                      </td>
                      <td className="py-4 px-4 max-w-[200px] text-slate-600 dark:text-slate-300">
                        <div className="font-semibold text-slate-800 dark:text-slate-200 text-[11px] truncate">
                          {comp.nearest_landmark || comp.landmark || 'Main Arterial Road'}
                        </div>
                        <div className="text-[10px] text-slate-400 truncate">
                          🏛️ {comp.municipal_ward || 'Ward 14 Metro Zone'}
                        </div>
                      </td>
                      <td className="py-4 px-4 whitespace-nowrap">
                        {comp.status === 'resolved' ? (
                          <span className="text-[10px] font-bold text-emerald-600 flex items-center space-x-1">
                            <CheckCircle2 className="w-3.5 h-3.5" />
                            <span>Resolved On-Time (+50 pts)</span>
                          </span>
                        ) : comp.is_overdue ? (
                          <div className="space-y-0.5">
                            <span className="px-2 py-0.5 rounded-full bg-rose-100 text-rose-800 dark:bg-rose-950 dark:text-rose-300 font-bold text-[10px] flex items-center space-x-1 w-max animate-pulse">
                              <AlertCircle className="w-3 h-3 text-rose-600" />
                              <span>Overdue {comp.overdue_hours}h (-{comp.penalty_credits_deducted || 15} Karma)</span>
                            </span>
                            <div className="text-[9px] text-rose-500 font-semibold">
                              Escalated: Level {comp.escalation_level} (Commissioner)
                            </div>
                          </div>
                        ) : (
                          <div className="space-y-0.5">
                            <span className="px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 dark:bg-emerald-950/40 dark:text-emerald-300 text-[10px] font-bold flex items-center space-x-1 w-max">
                              <Clock className="w-3 h-3 text-emerald-600" />
                              <span>In SLA ({comp.sla_hours || 48}h Target)</span>
                            </span>
                            <div className="text-[9px] text-slate-400">
                              Indian Charter Target
                            </div>
                          </div>
                        )}
                      </td>
                      <td className="py-4 px-4 whitespace-nowrap">
                        <button
                          onClick={() => { setSelectedComplaint(comp); setIsAIModalOpen(true); }}
                          className="px-2.5 py-1 rounded-lg bg-brand-50 hover:bg-brand-100 dark:bg-brand-950/40 dark:hover:bg-brand-900/40 text-brand-600 dark:text-brand-400 font-semibold text-[11px]"
                          title="View AI Detection & Boxes"
                        >
                          <Sparkles className="w-3 h-3 inline mr-1" />
                          AI
                        </button>

                        <button
                          onClick={() => handleOpenAction(comp)}
                          className="px-3 py-1 rounded-lg bg-purple-600 hover:bg-purple-700 text-white font-semibold text-[11px] shadow-sm"
                        >
                          Update Status
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

        </div>
      )}

      {/* RESOLUTION / STATUS UPDATE DRAWER MODAL */}
      {actionComplaint && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/70 backdrop-blur-sm animate-in fade-in duration-200">
          <div className="relative w-full max-w-lg bg-white dark:bg-slate-900 rounded-2xl shadow-2xl border border-slate-200 dark:border-slate-800 overflow-hidden">
            
            <form onSubmit={handleStatusSubmit} className="p-6 space-y-4">
              <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
                <div>
                  <h3 className="text-base font-bold text-slate-900 dark:text-white">
                    Update Field Grievance Status
                  </h3>
                  <p className="text-xs text-slate-500 font-mono">
                    {actionComplaint.complaint_number}
                  </p>
                </div>
                <StatusBadge status={actionComplaint.status} />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">
                  Change Operational Status
                </label>
                <select
                  value={newStatus}
                  onChange={(e) => setNewStatus(e.target.value)}
                  className="w-full px-3 py-2 text-xs rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-purple-500 font-semibold"
                >
                  <option value="in_progress">In Progress (Field Crew On-Site)</option>
                  <option value="resolved">Resolved (Repair Executed & Completed)</option>
                  <option value="in_review">In Review (Awaiting Equipment)</option>
                  <option value="rejected">Rejected (Out of Municipal Jurisdiction)</option>
                </select>
              </div>

              {/* Resolution Remarks */}
              <div>
                <label className="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">
                  Official Officer Remarks & Details
                </label>
                <textarea
                  rows={3}
                  required
                  value={remarks}
                  onChange={(e) => setRemarks(e.target.value)}
                  placeholder="e.g. Cleared 35 meters of blocked stormwater pipeline using high-pressure jetting machine. Flow restored."
                  className="w-full px-3 py-2 text-xs rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-purple-500"
                />
              </div>

              {/* Completion Verification Photo Upload (Only when resolving) */}
              {newStatus === 'resolved' && (
                <div className="p-3.5 rounded-xl border border-dashed border-emerald-300 dark:border-emerald-800 bg-emerald-50/50 dark:bg-emerald-950/20 space-y-2">
                  <span className="text-xs font-bold text-emerald-800 dark:text-emerald-300 flex items-center space-x-1">
                    <Camera className="w-3.5 h-3.5" />
                    <span>Upload Completion Verification Photo (Proof of Work)</span>
                  </span>

                  {proofPreview ? (
                    <div className="relative aspect-video rounded-lg overflow-hidden border border-emerald-400">
                      <img src={proofPreview} alt="Proof" className="w-full h-full object-cover" />
                    </div>
                  ) : (
                    <label className="cursor-pointer flex flex-col items-center justify-center p-4 border border-dashed border-emerald-300 dark:border-emerald-700 rounded-lg bg-white dark:bg-slate-800 text-center">
                      <Upload className="w-5 h-5 text-emerald-600 dark:text-emerald-400 mb-1" />
                      <span className="text-xs font-semibold text-slate-700 dark:text-slate-200">
                        Upload repair proof photo
                      </span>
                      <input type="file" accept="image/*" onChange={handleProofChange} className="hidden" />
                    </label>
                  )}
                </div>
              )}

              {/* Action Buttons */}
              <div className="flex items-center justify-end space-x-2 pt-3 border-t border-slate-100 dark:border-slate-800">
                <button
                  type="button"
                  onClick={() => setActionComplaint(null)}
                  className="px-4 py-2 rounded-xl text-xs font-semibold text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isUpdating}
                  className="px-5 py-2 rounded-xl bg-purple-600 hover:bg-purple-700 text-white font-bold text-xs shadow-md transition-all disabled:opacity-50"
                >
                  {isUpdating ? 'Saving...' : 'Confirm Status Update'}
                </button>
              </div>

            </form>
          </div>
        </div>
      )}

      {/* AI Telemetry Modal */}
      <AIAnalysisModal
        complaint={selectedComplaint}
        isOpen={isAIModalOpen}
        onClose={() => setIsAIModalOpen(false)}
      />

    </div>
  );
};
