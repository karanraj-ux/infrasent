import React, { useState, useEffect, useRef } from 'react';
import { useAuth } from '../context/AuthContext';
import { complaintsAPI, aiAPI } from '../services/api';
import { LeafletMap } from '../components/LeafletMap';
import { StatusBadge } from '../components/StatusBadge';
import { SeverityBadge } from '../components/SeverityBadge';
import { VoiceRecorder } from '../components/VoiceRecorder';
import { AIAnalysisModal } from '../components/AIAnalysisModal';
import { 
  PlusCircle, 
  Upload, 
  MapPin, 
  Sparkles, 
  CheckCircle, 
  AlertTriangle, 
  Clock, 
  Camera, 
  Compass, 
  ArrowRight,
  Filter,
  Search,
  Eye,
  Layers,
  ChevronRight,
  CheckCircle2,
  FileText,
  ThumbsUp,
  Award,
  ShieldCheck,
  ShieldAlert,
  Video,
  X,
  Building,
  Radio,
  Navigation,
  RefreshCw,
  Shield,
  Lock
} from 'lucide-react';
import { Link } from 'react-router-dom';

// Haversine distance in kilometers
const calculateDistanceKm = (lat1, lon1, lat2, lon2) => {
  if (lat1 == null || lon1 == null || lat2 == null || lon2 == null) return null;
  const R = 6371; // Earth radius in km
  const dLat = (lat2 - lat1) * (Math.PI / 180);
  const dLon = (lon2 - lon1) * (Math.PI / 180);
  const a = 
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos(lat1 * (Math.PI / 180)) * Math.cos(lat2 * (Math.PI / 180)) * 
    Math.sin(dLon / 2) * Math.sin(dLon / 2);
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  return R * c;
};

const formatDistance = (km) => {
  if (km == null) return null;
  if (km < 1) {
    return `${Math.round(km * 1000)} m away`;
  }
  return `${km.toFixed(1)} km away`;
};

const ISSUE_CATEGORIES = [
  "Potholes",
  "Garbage",
  "Water leakage",
  "Broken streetlights",
  "Drainage blockage",
  "Illegal dumping",
  "Fallen trees",
  "Traffic signal malfunction",
  "Stray animals",
  "Flooding"
];

export const CitizenDashboard = () => {
  const { user } = useAuth();
  const [complaints, setComplaints] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('list'); // 'list' or 'new'
  const [selectedComplaint, setSelectedComplaint] = useState(null);
  const [isAIModalOpen, setIsAIModalOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [userCredits, setUserCredits] = useState(user?.civic_credits || 180);

  // Live Location & Proximity State
  const [userLocation, setUserLocation] = useState({
    lat: 13.0031,
    lng: 77.5643,
    name: "Malleshwaram / Metro Central"
  });
  const [isLocating, setIsLocating] = useState(false);
  const [radiusFilter, setRadiusFilter] = useState('5km'); // '2km', '5km', '10km', 'all'
  const [viewStyle, setViewStyle] = useState('cards'); // 'cards' or 'map'
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [lastUpdatedTime, setLastUpdatedTime] = useState(() => {
    return localStorage.getItem('civicai_last_sync_time') || new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  });

  const handleUpvote = async (complaintId) => {
    try {
      const res = await complaintsAPI.upvote(complaintId);
      setComplaints(prev => prev.map(c => {
        if (c.id === complaintId) {
          return {
            ...c,
            upvote_count: res.upvote_count,
            is_community_verified: res.is_community_verified,
            user_has_upvoted: true
          };
        }
        return c;
      }));
      setUserCredits(prev => prev + 10);
    } catch (err) {
      console.warn("Upvote error", err);
    }
  };

  // Data fetcher
  const fetchComplaints = async () => {
    try {
      const data = await complaintsAPI.list();
      setComplaints(Array.isArray(data) ? data : []);
      const timeStr = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
      setLastUpdatedTime(timeStr);
      localStorage.setItem('civicai_last_sync_time', timeStr);
      localStorage.setItem('civicai_last_sync_epoch', Date.now().toString());
    } catch (err) {
      console.error("Failed to load citizen complaints", err);
    } finally {
      setLoading(false);
      setIsRefreshing(false);
    }
  };

  // Manual Update handler (efficient, on-demand, no data waste)
  const handleManualRefresh = async () => {
    setIsRefreshing(true);
    await fetchComplaints();
  };

  useEffect(() => {
    // Check 12h municipal sync window on initial visit
    const lastEpoch = parseInt(localStorage.getItem('civicai_last_sync_epoch') || '0', 10);
    const TWELVE_HOURS_MS = 12 * 60 * 60 * 1000;
    const now = Date.now();

    if (!lastEpoch || (now - lastEpoch) > TWELVE_HOURS_MS) {
      handleManualRefresh();
    } else {
      fetchComplaints();
    }

    // Auto-detect browser GPS once on mount if available
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (pos) => {
          setUserLocation({
            lat: pos.coords.latitude,
            lng: pos.coords.longitude,
            name: "My Live GPS"
          });
        },
        () => {},
        { enableHighAccuracy: false, timeout: 5000 }
      );
    }

    return () => {
      stopLiveCamera();
    };
  }, []);

  const handleRequestLiveGPS = () => {
    if (!navigator.geolocation) {
      alert("Geolocation is not supported by your browser.");
      return;
    }
    setIsLocating(true);
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setUserLocation({
          lat: pos.coords.latitude,
          lng: pos.coords.longitude,
          name: "My Live GPS"
        });
        setIsLocating(false);
        setRadiusFilter('5km');
      },
      (err) => {
        setIsLocating(false);
        alert("GPS location prompt was dismissed. Using Metro Central ward.");
      },
      { enableHighAccuracy: true, timeout: 8000 }
    );
  };

  const handleSetMetroPreset = () => {
    setUserLocation({
      lat: 13.0031,
      lng: 77.5643,
      name: "Malleshwaram / Metro Central"
    });
    setRadiusFilter('5km');
  };

  // New Complaint Form State
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [manualCategory, setManualCategory] = useState('');
  const [manualSeverity, setManualSeverity] = useState('Medium');
  const [address, setAddress] = useState('');
  const [landmark, setLandmark] = useState('');
  const [nearestLandmark, setNearestLandmark] = useState('');
  const [municipalWard, setMunicipalWard] = useState('Ward 14 - Metro Central');
  const [isLiveCapture, setIsLiveCapture] = useState(false);
  const [isAnonymous, setIsAnonymous] = useState(false);
  const [coords, setCoords] = useState({ lat: 13.0031, lng: 77.5643 });
  const [mediaFile, setMediaFile] = useState(null);
  const [mediaPreview, setMediaPreview] = useState(null);
  const [audioFile, setAudioFile] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [successComplaint, setSuccessComplaint] = useState(null);

  // Live Camera WebRTC State
  const [isCameraActive, setIsCameraActive] = useState(false);
  const videoRef = useRef(null);
  const streamRef = useRef(null);

  // Live AI Prediction Preview
  const [aiPredicting, setAiPredicting] = useState(false);
  const [aiPreview, setAiPreview] = useState(null);
  const [duplicateAlert, setDuplicateAlert] = useState(null);

  // Reverse Geocoding: Auto-attach nearest landmark & ward
  const fetchReverseGeocode = async (lat, lng) => {
    try {
      const res = await aiAPI.reverseGeocode(lat, lng);
      if (res) {
        setNearestLandmark(res.nearest_landmark);
        setMunicipalWard(res.municipal_ward);
        if (res.address && (!address || address.startsWith('GPS:') || address.startsWith('Selected Map Point'))) {
          setAddress(res.address);
        }
      }
    } catch (err) {
      console.warn("Reverse geocode fallback", err);
    }
  };

  // WebRTC Camera Handler
  const startLiveCamera = async () => {
    try {
      setIsCameraActive(true);
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: 'environment', width: { ideal: 1280 }, height: { ideal: 720 } },
        audio: false
      });
      streamRef.current = stream;
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        videoRef.current.play();
      }
    } catch (err) {
      console.warn("WebRTC camera access error:", err);
      alert("Camera access denied or unavailable. You can upload an image file instead.");
      setIsCameraActive(false);
    }
  };

  const stopLiveCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop());
      streamRef.current = null;
    }
    setIsCameraActive(false);
  };

  const captureLiveFrame = () => {
    if (!videoRef.current) return;
    const canvas = document.createElement('canvas');
    canvas.width = videoRef.current.videoWidth || 640;
    canvas.height = videoRef.current.videoHeight || 480;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(videoRef.current, 0, 0, canvas.width, canvas.height);

    // Add Live Watermark overlay (Anti-Spoof GPS & Timestamp)
    const timestampStr = new Date().toLocaleString();
    ctx.fillStyle = "rgba(0, 0, 0, 0.6)";
    ctx.fillRect(10, canvas.height - 45, canvas.width - 20, 35);
    ctx.font = "bold 13px Inter, sans-serif";
    ctx.fillStyle = "#ffffff";
    ctx.fillText(`LIVE CAPTURE: ${timestampStr} | GPS: ${coords.lat.toFixed(4)}, ${coords.lng.toFixed(4)}`, 20, canvas.height - 22);

    canvas.toBlob(async (blob) => {
      if (!blob) return;
      const file = new File([blob], `live_capture_${Date.now()}.jpg`, { type: 'image/jpeg' });
      setMediaFile(file);
      setMediaPreview(URL.createObjectURL(blob));
      setIsLiveCapture(true);
      stopLiveCamera();

      // Run AI inference on captured frame
      setAiPredicting(true);
      try {
        const formData = new FormData();
        formData.append('file', file);
        const res = await aiAPI.analyzeImage(formData);
        setAiPreview(res);
        if (res.is_valid_civic) {
          if (!title) setTitle(`Reported: ${res.detected_category} Issue`);
          setManualCategory(res.detected_category);
          checkDuplicateOnFly(coords.lat, coords.lng, title || res.detected_category, description, res.detected_category);
        } else {
          setManualCategory('');
        }
      } catch (e) {
        console.warn("AI capture inference error", e);
      } finally {
        setAiPredicting(false);
      }
    }, 'image/jpeg', 0.92);
  };

  // Auto GPS Location handler with reverse-geocoding
  const handleAutoGPS = () => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (pos) => {
          const newCoords = { lat: pos.coords.latitude, lng: pos.coords.longitude };
          setCoords(newCoords);
          setAddress(`GPS: ${newCoords.lat.toFixed(4)}, ${newCoords.lng.toFixed(4)}`);
          fetchReverseGeocode(newCoords.lat, newCoords.lng);
          checkDuplicateOnFly(newCoords.lat, newCoords.lng, title, description, manualCategory);
        },
        (err) => {
          console.warn("Geolocation permission denied, using city default center");
          setCoords({ lat: 28.6139, lng: 77.2090 });
          setAddress("Central City Plaza, Ring Road");
          fetchReverseGeocode(28.6139, 77.2090);
        }
      );
    }
  };

  // Image Selection & Instant Vision AI Inference
  const handleImageChange = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setMediaFile(file);
    setMediaPreview(URL.createObjectURL(file));
    setAiPredicting(true);

    try {
      const formData = new FormData();
      formData.append('file', file);
      const res = await aiAPI.analyzeImage(formData);

      setAiPreview(res);
      if (res.is_valid_civic) {
        if (!title) {
          setTitle(`Reported: ${res.detected_category} Issue`);
        }
        setManualCategory(res.detected_category);
        checkDuplicateOnFly(coords.lat, coords.lng, title || res.detected_category, description, res.detected_category);
      } else {
        setManualCategory('');
      }
    } catch (err) {
      console.warn("Instant AI preview failed", err);
    } finally {
      setAiPredicting(false);
    }
  };

  // Voice recording transcription complete
  const handleVoiceTranscribed = (transcript, blob) => {
    setDescription(prev => (prev ? `${prev} ${transcript}` : transcript));
    if (blob) setAudioFile(blob);

    // Run smart classification on transcribed text
    aiAPI.smartClassify(transcript).then(res => {
      if (!manualCategory) setManualCategory(res.category);
      if (!title) setTitle(`Reported: ${res.category}`);
      checkDuplicateOnFly(coords.lat, coords.lng, title || res.category, transcript, res.category);
    }).catch(console.error);
  };

  // Live duplicate checking
  const checkDuplicateOnFly = async (lat, lng, t, d, cat) => {
    if (!cat) return;
    try {
      const fd = new FormData();
      fd.append('latitude', lat);
      fd.append('longitude', lng);
      fd.append('title', t || cat);
      fd.append('description', d || cat);
      fd.append('category', cat);

      const res = await aiAPI.checkDuplicate(fd);
      if (res.is_duplicate) {
        setDuplicateAlert(res);
      } else {
        setDuplicateAlert(null);
      }
    } catch (e) {
      console.warn("Duplicate check error", e);
    }
  };

  // Form Submission
  const handleSubmitComplaint = async (e) => {
    e.preventDefault();
    setIsSubmitting(true);

    try {
      const fd = new FormData();
      fd.append('title', title || `${manualCategory || 'Civic'} Issue`);
      fd.append('description', description || 'Civic grievance reported with location verification.');
      fd.append('latitude', coords.lat);
      fd.append('longitude', coords.lng);
      fd.append('address', address || 'Urban Sector');
      fd.append('landmark', landmark || nearestLandmark || 'Main Road');
      if (nearestLandmark) fd.append('nearest_landmark', nearestLandmark);
      if (municipalWard) fd.append('municipal_ward', municipalWard);
      if (isLiveCapture) fd.append('is_live_capture', 'true');
      if (isAnonymous) fd.append('is_anonymous', 'true');
      if (manualCategory) fd.append('manual_category', manualCategory);
      if (manualSeverity) fd.append('manual_severity', manualSeverity);
      if (mediaFile) fd.append('media_file', mediaFile);
      if (audioFile) fd.append('audio_file', audioFile, 'voice.wav');

      const created = await complaintsAPI.create(fd);
      setSuccessComplaint(created);
      fetchComplaints();

      // Reset form
      setTitle('');
      setDescription('');
      setMediaFile(null);
      setMediaPreview(null);
      setAiPreview(null);
      setDuplicateAlert(null);
    } catch (err) {
      console.error("Submission failed", err);
      alert("Failed to submit complaint. Please check your inputs.");
    } finally {
      setIsSubmitting(false);
    }
  };

  const radiusNum = radiusFilter === '2km' ? 2 : radiusFilter === '5km' ? 5 : radiusFilter === '10km' ? 10 : null;

  const myComplaints = Array.isArray(complaints) ? complaints.map(c => {
    let dist = null;
    if (userLocation && c.latitude && c.longitude) {
      dist = calculateDistanceKm(userLocation.lat, userLocation.lng, c.latitude, c.longitude);
    }
    return { ...c, distance_km: dist };
  }).filter(c => {
    if (!c) return false;
    const titleStr = (c.title || '').toLowerCase();
    const numStr = (c.complaint_number || '').toLowerCase();
    const wardStr = (c.municipal_ward || '').toLowerCase();
    const q = (searchQuery || '').toLowerCase();
    const matchesSearch = titleStr.includes(q) || numStr.includes(q) || wardStr.includes(q);
    const matchesStatus = statusFilter === 'all' || c.status === statusFilter;
    const matchesRadius = radiusNum ? (c.distance_km !== null && c.distance_km <= radiusNum) : true;
    return matchesSearch && matchesStatus && matchesRadius;
  }).sort((a, b) => {
    if (userLocation && a.distance_km != null && b.distance_km != null) {
      return a.distance_km - b.distance_km;
    }
    return 0;
  }) : [];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      
      {/* Welcome Banner */}
      <div className="relative rounded-3xl p-6 sm:p-8 bg-gradient-to-r from-brand-600 via-indigo-600 to-brand-800 text-white shadow-xl overflow-hidden">
        <div className="relative z-10 max-w-2xl">
          <div className="flex flex-wrap items-center gap-2 mb-3">
            <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold bg-white/20 backdrop-blur-md text-white">
              <Sparkles className="w-3.5 h-3.5 mr-1 text-amber-300" />
              AI-Assisted Municipal Response System
            </span>
            <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-bold bg-amber-400/90 text-amber-950 shadow-sm backdrop-blur-md">
              <Award className="w-3.5 h-3.5 mr-1 text-amber-900" />
              Civic Karma: {userCredits} Credits
            </span>
            <span className="inline-flex items-center px-2.5 py-1 rounded-full text-[11px] font-medium bg-emerald-400/20 text-emerald-100 border border-emerald-300/30">
              <ShieldCheck className="w-3 h-3 mr-1 text-emerald-300" />
              Anti-Fake Protected
            </span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight">
            Welcome back, {user?.full_name?.split(' ')[0]} 👋
          </h1>
          <p className="mt-2 text-sm sm:text-base text-brand-100 leading-relaxed">
            Report civic hazards, track repair progress in real time, and let AI automatically prioritize and dispatch city field crews.
          </p>

          <div className="mt-6 flex flex-wrap gap-3">
            <button
              onClick={() => { setActiveTab('new'); setSuccessComplaint(null); }}
              className="inline-flex items-center space-x-2 px-5 py-2.5 rounded-xl bg-white text-brand-700 hover:bg-brand-50 font-bold text-xs shadow-md transition-all transform hover:-translate-y-0.5"
            >
              <PlusCircle className="w-4 h-4" />
              <span>Report New Issue</span>
            </button>
            <button
              onClick={() => setActiveTab('list')}
              className="inline-flex items-center space-x-2 px-5 py-2.5 rounded-xl bg-white/10 hover:bg-white/20 text-white font-medium text-xs backdrop-blur-sm border border-white/20 transition-all"
            >
              <Clock className="w-4 h-4" />
              <span>Track My Grievances ({complaints.length})</span>
            </button>
          </div>
        </div>

        {/* Decorative Grid BG */}
        <div className="absolute right-0 top-0 bottom-0 w-1/3 opacity-15 pointer-events-none hidden md:block">
          <svg className="w-full h-full" viewBox="0 0 100 100" fill="currentColor">
            <pattern id="grid" width="10" height="10" patternUnits="userSpaceOnUse">
              <circle cx="2" cy="2" r="1" />
            </pattern>
            <rect width="100" height="100" fill="url(#grid)" />
          </svg>
        </div>
      </div>

      {/* Tabs Switcher */}
      <div className="flex border-b border-slate-200 dark:border-slate-800 space-x-6 text-sm font-semibold">
        <button
          onClick={() => setActiveTab('list')}
          className={`pb-3 transition-colors relative ${activeTab === 'list' ? 'text-brand-600 dark:text-brand-400' : 'text-slate-500 hover:text-slate-800 dark:hover:text-slate-200'}`}
        >
          My Grievances & Status Timeline
          {activeTab === 'list' && (
            <span className="absolute bottom-0 left-0 right-0 h-0.5 bg-brand-600 dark:bg-brand-400 rounded-full" />
          )}
        </button>
        <button
          onClick={() => setActiveTab('new')}
          className={`pb-3 transition-colors relative flex items-center space-x-1.5 ${activeTab === 'new' ? 'text-brand-600 dark:text-brand-400' : 'text-slate-500 hover:text-slate-800 dark:hover:text-slate-200'}`}
        >
          <PlusCircle className="w-4 h-4" />
          <span>Report New Grievance (AI Assisted)</span>
          {activeTab === 'new' && (
            <span className="absolute bottom-0 left-0 right-0 h-0.5 bg-brand-600 dark:bg-brand-400 rounded-full" />
          )}
        </button>
      </div>

      {/* TAB 1: REPORT NEW COMPLAINT WIZARD */}
      {activeTab === 'new' && (
        <div className="space-y-6">
          {successComplaint ? (
            <div className="p-8 rounded-3xl bg-emerald-50 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-800 text-center space-y-4">
              <div className="w-16 h-16 rounded-full bg-emerald-500 text-white flex items-center justify-center mx-auto shadow-lg shadow-emerald-500/30">
                <CheckCircle2 className="w-8 h-8" />
              </div>
              <h2 className="text-xl font-bold text-emerald-900 dark:text-emerald-200">
                Grievance #{successComplaint.complaint_number} Registered!
              </h2>
              <p className="text-xs text-emerald-700 dark:text-emerald-400 max-w-lg mx-auto">
                AI has classified your grievance as <strong>{successComplaint.category}</strong> ({successComplaint.severity} Priority) and assigned it to the <strong>{successComplaint.department?.name || 'Department'}</strong>.
              </p>
              <div className="pt-2 flex justify-center space-x-3">
                <button
                  onClick={() => { setSelectedComplaint(successComplaint); setIsAIModalOpen(true); }}
                  className="px-4 py-2 rounded-xl bg-white dark:bg-slate-800 border border-emerald-300 dark:border-emerald-700 text-emerald-700 dark:text-emerald-300 font-semibold text-xs shadow-sm hover:bg-emerald-100/50"
                >
                  View AI Telemetry
                </button>
                <button
                  onClick={() => setActiveTab('list')}
                  className="px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-xs shadow-sm"
                >
                  Track In My Grievances
                </button>
              </div>
            </div>
          ) : (
            <form onSubmit={handleSubmitComplaint} className="grid grid-cols-1 lg:grid-cols-12 gap-8">
              
              {/* Left Column: Media & Voice Input */}
              <div className="lg:col-span-6 space-y-6">
                
                {/* Photo Upload with AI Vision & Live Camera */}
                <div className="p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
                  <div className="flex items-center justify-between">
                    <label className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 flex items-center space-x-1.5">
                      <Camera className="w-4 h-4 text-brand-500" />
                      <span>Issue Evidence (Live Camera / Photo)</span>
                    </label>
                    <div className="flex items-center space-x-2">
                      {!isCameraActive && (
                        <button
                          type="button"
                          onClick={startLiveCamera}
                          className="inline-flex items-center space-x-1 px-2.5 py-1 rounded-lg bg-brand-50 hover:bg-brand-100 dark:bg-brand-950/40 dark:hover:bg-brand-900/40 text-brand-600 dark:text-brand-400 font-bold text-[11px] border border-brand-200 dark:border-brand-800 transition-colors"
                        >
                          <Video className="w-3.5 h-3.5" />
                          <span>Live Camera</span>
                        </button>
                      )}
                      <span className="text-[10px] text-slate-400">YOLOv8 vision sentry</span>
                    </div>
                  </div>

                  {/* WebRTC Live Camera Viewfinder */}
                  {isCameraActive ? (
                    <div className="relative aspect-video rounded-2xl overflow-hidden bg-black border-2 border-brand-500 shadow-lg">
                      <video ref={videoRef} autoPlay playsInline className="w-full h-full object-cover" />
                      
                      {/* Viewfinder Target Reticle */}
                      <div className="absolute inset-0 pointer-events-none flex items-center justify-center">
                        <div className="w-36 h-36 border-2 border-dashed border-white/60 rounded-xl" />
                      </div>

                      <div className="absolute bottom-3 inset-x-0 flex items-center justify-center space-x-3 z-20">
                        <button
                          type="button"
                          onClick={captureLiveFrame}
                          className="px-5 py-2 rounded-xl bg-gradient-to-r from-emerald-500 to-teal-600 hover:from-emerald-600 hover:to-teal-700 text-white font-bold text-xs shadow-lg flex items-center space-x-1.5 cursor-pointer"
                        >
                          <Camera className="w-4 h-4" />
                          <span>Snap Evidence</span>
                        </button>
                        <button
                          type="button"
                          onClick={stopLiveCamera}
                          className="px-3 py-2 rounded-xl bg-slate-900/80 hover:bg-slate-900 text-white font-medium text-xs backdrop-blur-sm border border-white/20"
                        >
                          Cancel
                        </button>
                      </div>

                      <div className="absolute top-2 left-2 px-2 py-0.5 rounded bg-black/60 text-white text-[10px] font-mono flex items-center space-x-1">
                        <span className="w-2 h-2 rounded-full bg-rose-500 animate-ping" />
                        <span>LIVE WEBRTC FEED</span>
                      </div>
                    </div>
                  ) : (
                    <div className="relative border-2 border-dashed border-slate-300 dark:border-slate-700 rounded-2xl p-6 text-center hover:border-brand-500 transition-colors bg-slate-50/50 dark:bg-slate-800/30">
                      {mediaPreview ? (
                        <div className="relative aspect-video rounded-xl overflow-hidden shadow-inner group">
                          <img src={mediaPreview} alt="Preview" className="w-full h-full object-cover" />
                          
                          {/* Live capture badge if applicable */}
                          {isLiveCapture && (
                            <div className="absolute top-2 left-2 px-2.5 py-1 rounded-lg bg-emerald-600/90 text-white text-[10px] font-bold shadow-md flex items-center space-x-1">
                              <ShieldCheck className="w-3.5 h-3.5" />
                              <span>Optical Camera Stream Locked</span>
                            </div>
                          )}

                          <button
                            type="button"
                            onClick={() => { setMediaPreview(null); setMediaFile(null); startLiveCamera(); }}
                            className="absolute inset-0 bg-black/60 text-white flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity text-xs font-semibold space-x-1.5"
                          >
                            <Camera className="w-4 h-4 text-emerald-400" />
                            <span>Retake Live Camera Photo</span>
                          </button>
                        </div>
                      ) : (
                        <div className="flex flex-col items-center space-y-3 py-4">
                          <div className="w-12 h-12 rounded-2xl bg-emerald-50 dark:bg-emerald-950/50 text-emerald-600 dark:text-emerald-400 flex items-center justify-center shadow-sm">
                            <Camera className="w-6 h-6" />
                          </div>
                          <div>
                            <span className="text-xs font-bold text-slate-800 dark:text-slate-100 block">
                              Live Camera Viewport Required
                            </span>
                            <span className="text-[11px] text-slate-400 block mt-0.5">
                              Gallery file uploads are blocked to prevent stock photos & memes.
                            </span>
                          </div>

                          <div className="pt-2">
                            <button
                              type="button"
                              onClick={startLiveCamera}
                              className="inline-flex items-center space-x-2 px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs shadow-md shadow-emerald-600/25 transition-all"
                            >
                              <Camera className="w-4 h-4" />
                              <span>Open Live Camera</span>
                            </button>
                          </div>
                        </div>
                      )}
                    </div>
                  )}

                  {/* Live AI Vision Diagnostics Preview */}
                  {aiPredicting && (
                    <div className="flex items-center space-x-2 text-xs text-brand-600 dark:text-brand-400 animate-pulse font-medium">
                      <Sparkles className="w-4 h-4" />
                      <span>YOLOv8 analyzing visual attributes and hazards...</span>
                    </div>
                  )}

                  {aiPreview && (
                    aiPreview.is_valid_civic === false ? (
                      <div className="p-4 rounded-xl bg-rose-50 dark:bg-rose-950/40 border border-rose-300 dark:border-rose-800 text-xs space-y-2">
                        <div className="flex items-center space-x-2 text-rose-700 dark:text-rose-400 font-bold">
                          <ShieldAlert className="w-4 h-4 text-rose-600 flex-shrink-0" />
                          <span>Anti-Fake Guardrail Triggered: Non-Civic Image</span>
                        </div>
                        <p className="text-[11px] text-rose-600 dark:text-rose-300 leading-relaxed font-medium">
                          {aiPreview.guardrail_warning || aiPreview.guardrail_alert || "The uploaded image appears to be a pet, animal, selfie, or non-civic object. Civic grievances require clear photos of municipal infrastructure damage (potholes, garbage, water leaks)."}
                        </p>
                        <div className="flex items-center justify-between text-[10px] text-rose-500 pt-1 border-t border-rose-200 dark:border-rose-900/60 font-medium">
                          <span>Guardrail Status: {aiPreview.guardrail_status || 'REJECTED'}</span>
                          <span>Confidence: {Math.round((aiPreview.confidence || 0) * 100)}%</span>
                        </div>
                      </div>
                    ) : (
                      <div className="p-3.5 rounded-xl bg-brand-50 dark:bg-brand-950/30 border border-brand-200 dark:border-brand-800 text-xs space-y-2">
                        <div className="flex items-center justify-between">
                          <span className="font-bold text-brand-800 dark:text-brand-300 flex items-center space-x-1">
                            <Sparkles className="w-3.5 h-3.5 text-amber-500" />
                            <span>AI Verified: {aiPreview.detected_category}</span>
                          </span>
                          <span className="px-2 py-0.5 rounded-full bg-brand-200 dark:bg-brand-800 text-brand-900 dark:text-brand-200 font-bold text-[10px]">
                            {Math.round(aiPreview.confidence * 100)}% Confidence
                          </span>
                        </div>
                        <div className="flex flex-wrap gap-1.5 pt-1">
                          {aiPreview.detected_objects?.map((obj, i) => (
                            <span key={i} className="px-2 py-0.5 rounded bg-white dark:bg-slate-800 border border-brand-200 dark:border-brand-700 text-[10px] text-slate-700 dark:text-slate-300">
                              {obj.label}
                            </span>
                          ))}
                        </div>
                      </div>
                    )
                  )}
                </div>

                {/* Voice Input with Whisper */}
                <div className="p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-3">
                  <label className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300">
                    Voice Complaint (Speech to Text)
                  </label>
                  <VoiceRecorder onTranscriptionComplete={handleVoiceTranscribed} />
                </div>

                {/* Duplicate Alert Card if triggered */}
                {duplicateAlert && (
                  <div className="p-4 rounded-2xl bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-800 text-xs space-y-2">
                    <div className="flex items-center space-x-2 text-amber-800 dark:text-amber-300 font-bold">
                      <AlertTriangle className="w-4 h-4 text-amber-500 flex-shrink-0" />
                      <span>Similar Grievance Already Reported Nearby!</span>
                    </div>
                    <p className="text-amber-700 dark:text-amber-400 text-[11px] leading-relaxed">
                      AI found active complaint <strong>#{duplicateAlert.parent_complaint?.complaint_number}</strong> ({Math.round(duplicateAlert.similarity_score * 100)}% similarity) within 200m. Your report will be automatically linked to boost priority!
                    </p>
                  </div>
                )}

              </div>

              {/* Right Column: Issue Details & Interactive Location Picker */}
              <div className="lg:col-span-6 space-y-6">
                
                <div className="p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
                  <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300">
                    Grievance Details
                  </h3>

                  {/* Title */}
                  <div>
                    <label className="block text-xs font-medium text-slate-600 dark:text-slate-400 mb-1">Issue Title</label>
                    <input
                      type="text"
                      required
                      value={title}
                      onChange={(e) => setTitle(e.target.value)}
                      placeholder="e.g. Deep pothole near city center crossing"
                      className="w-full px-3.5 py-2 text-xs rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white focus:ring-2 focus:ring-brand-500 focus:outline-none"
                    />
                  </div>

                  {/* Category Selection (Manual Override or AI Confidence Low) */}
                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <label className="block text-xs font-medium text-slate-600 dark:text-slate-400 mb-1">
                        Category {aiPreview && <span className="text-brand-500 text-[10px]">(AI suggested)</span>}
                      </label>
                      <select
                        value={manualCategory}
                        onChange={(e) => setManualCategory(e.target.value)}
                        className="w-full px-3 py-2 text-xs rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white focus:ring-2 focus:ring-brand-500 focus:outline-none"
                      >
                        <option value="">Select or let AI detect</option>
                        {ISSUE_CATEGORIES.map(cat => (
                          <option key={cat} value={cat}>{cat}</option>
                        ))}
                      </select>
                    </div>

                    <div>
                      <label className="block text-xs font-medium text-slate-600 dark:text-slate-400 mb-1">Severity</label>
                      <select
                        value={manualSeverity}
                        onChange={(e) => setManualSeverity(e.target.value)}
                        className="w-full px-3 py-2 text-xs rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white focus:ring-2 focus:ring-brand-500 focus:outline-none"
                      >
                        <option value="Low">Low - Minor aesthetic issue</option>
                        <option value="Medium">Medium - Regular repair</option>
                        <option value="High">High - Traffic/health risk</option>
                        <option value="Critical">Critical - Immediate danger</option>
                      </select>
                    </div>
                  </div>

                  {/* Description */}
                  <div>
                    <label className="block text-xs font-medium text-slate-600 dark:text-slate-400 mb-1">Detailed Description</label>
                    <textarea
                      rows={3}
                      required
                      value={description}
                      onChange={(e) => setDescription(e.target.value)}
                      placeholder="Describe the issue, size, hazards, or timing..."
                      className="w-full px-3.5 py-2 text-xs rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white focus:ring-2 focus:ring-brand-500 focus:outline-none"
                    />
                  </div>

                  {/* Location Picker Map */}
                  <div className="space-y-2 pt-2 border-t border-slate-100 dark:border-slate-800">
                    <div className="flex items-center justify-between">
                      <label className="text-xs font-medium text-slate-600 dark:text-slate-400 flex items-center space-x-1">
                        <MapPin className="w-3.5 h-3.5 text-rose-500" />
                        <span>Pin Location on Map</span>
                      </label>

                      <button
                        type="button"
                        onClick={handleAutoGPS}
                        className="inline-flex items-center space-x-1 text-[11px] font-semibold text-brand-600 dark:text-brand-400 hover:underline"
                      >
                        <Compass className="w-3.5 h-3.5" />
                        <span>Auto-Detect My GPS</span>
                      </button>
                    </div>

                    <div className="h-44 w-full">
                      <LeafletMap
                        center={[coords.lat, coords.lng]}
                        zoom={14}
                        height="100%"
                        isPickerMode={true}
                        pickerLocation={coords}
                        onLocationSelect={(lat, lng) => {
                          setCoords({ lat, lng });
                          setAddress(`Selected Map Point (${lat.toFixed(4)}, ${lng.toFixed(4)})`);
                          fetchReverseGeocode(lat, lng);
                          checkDuplicateOnFly(lat, lng, title, description, manualCategory);
                        }}
                      />
                    </div>

                    {/* Nearest Municipal Landmark & Ward Auto-Attached */}
                    <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-800 space-y-2">
                      <div className="flex items-center justify-between text-[11px]">
                        <span className="font-bold text-slate-700 dark:text-slate-300 flex items-center space-x-1">
                          <Building className="w-3.5 h-3.5 text-brand-500" />
                          <span>Municipal Jurisdiction & Landmark</span>
                        </span>
                        <span className="px-2 py-0.5 rounded-full bg-emerald-100 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 font-bold text-[10px]">
                          Auto-Snapping Active
                        </span>
                      </div>
                      <div className="grid grid-cols-2 gap-2 text-xs">
                        <div className="p-2 rounded-lg bg-white dark:bg-slate-900 border border-slate-100 dark:border-slate-800">
                          <span className="text-[10px] text-slate-400 block font-semibold">Nearest Landmark</span>
                          <span className="text-slate-900 dark:text-white font-medium text-[11px] truncate block">
                            {nearestLandmark || landmark || "Main Road Junction"}
                          </span>
                        </div>
                        <div className="p-2 rounded-lg bg-white dark:bg-slate-900 border border-slate-100 dark:border-slate-800">
                          <span className="text-[10px] text-slate-400 block font-semibold">Civic Ward</span>
                          <span className="text-slate-900 dark:text-white font-medium text-[11px] truncate block">
                            {municipalWard || "Ward 14 - Metro Zone"}
                          </span>
                        </div>
                      </div>
                    </div>

                    <div className="grid grid-cols-2 gap-3 pt-1">
                      <input
                        type="text"
                        value={address}
                        onChange={(e) => setAddress(e.target.value)}
                        placeholder="Street address or road name"
                        className="px-3 py-1.5 text-xs rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
                      />
                      <input
                        type="text"
                        value={landmark}
                        onChange={(e) => setLandmark(e.target.value)}
                        placeholder="Nearby landmark override (optional)"
                        className="px-3 py-1.5 text-xs rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
                      />
                    </div>

                    {/* Indian Municipal Citizen Charter SLA Commitment */}
                    <div className="p-3 rounded-xl bg-amber-50/70 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-800/60 text-xs flex items-center justify-between">
                      <div className="flex items-center space-x-2">
                        <Clock className="w-4 h-4 text-amber-600 dark:text-amber-400 flex-shrink-0" />
                        <div>
                          <div className="font-bold text-amber-900 dark:text-amber-200 text-[11px]">
                            Indian Municipal Citizen's Charter Commitment
                          </div>
                          <div className="text-[10px] text-amber-700 dark:text-amber-400">
                            {manualSeverity === 'Critical' ? '🚨 24 Hours Emergency Rapid Response Van' : 
                             manualSeverity === 'High' ? '⚡ 48 Hours (2 Days) Standard Road Pavement/Sewer Team' : 
                             manualSeverity === 'Medium' ? '📅 72 Hours (3 Days) Lighting/Sanitation Crew' : 
                             '📋 7 Days (1 Week) General Maintenance SLA'}
                          </div>
                        </div>
                      </div>
                      <span className="px-2 py-0.5 rounded bg-amber-200/80 dark:bg-amber-900/60 text-amber-950 dark:text-amber-200 font-black text-[10px] whitespace-nowrap">
                        {manualSeverity === 'Critical' ? '24h SLA' : manualSeverity === 'High' ? '48h SLA' : manualSeverity === 'Medium' ? '72h SLA' : '7 Days'}
                      </span>
                    </div>

                    {/* Anonymous Whistleblower Protection Mode */}
                    <div className="p-3.5 rounded-2xl bg-amber-500/10 dark:bg-amber-950/30 border border-amber-500/30 flex items-center justify-between">
                      <div className="flex items-center space-x-3">
                        <div className="w-9 h-9 rounded-xl bg-amber-500/20 text-amber-600 dark:text-amber-400 flex items-center justify-center font-bold flex-shrink-0">
                          <Shield className="w-4 h-4" />
                        </div>
                        <div>
                          <div className="flex items-center space-x-1.5 font-bold text-xs text-amber-950 dark:text-amber-200">
                            <span>Anonymous Whistleblower Protection</span>
                            <span className="px-1.5 py-0.2 rounded bg-amber-500 text-white text-[9px] font-black">Anti-Threat</span>
                          </div>
                          <p className="text-[10px] text-amber-800 dark:text-amber-400 mt-0.5">
                            Conceal your name, phone, and profile from officers and public view to protect you from local intimidation.
                          </p>
                        </div>
                      </div>
                      <label className="relative inline-flex items-center cursor-pointer ml-2 flex-shrink-0">
                        <input
                          type="checkbox"
                          checked={isAnonymous}
                          onChange={(e) => setIsAnonymous(e.target.checked)}
                          className="sr-only peer"
                        />
                        <div className="w-10 h-5 bg-slate-200 peer-focus:outline-none rounded-full peer dark:bg-slate-700 peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-4 after:w-4 after:transition-all dark:border-slate-600 peer-checked:bg-amber-500"></div>
                      </label>
                    </div>
                  </div>

                  {/* Submit Button */}
                  <button
                    type="submit"
                    disabled={isSubmitting || (aiPreview && aiPreview.is_valid_civic === false)}
                    className="w-full py-3 px-4 rounded-xl bg-gradient-to-r from-brand-600 to-indigo-600 hover:from-brand-700 hover:to-indigo-700 text-white font-bold text-xs shadow-lg shadow-brand-500/25 flex items-center justify-center space-x-2 disabled:opacity-50 transition-all cursor-pointer"
                  >
                    {isSubmitting ? (
                      <>
                        <Sparkles className="w-4 h-4 animate-spin" />
                        <span>Submitting Grievance & Routing AI Dispatch...</span>
                      </>
                    ) : (aiPreview && aiPreview.is_valid_civic === false) ? (
                      <>
                        <ShieldAlert className="w-4 h-4 text-rose-300" />
                        <span>Submission Blocked: Replace Non-Civic Image</span>
                      </>
                    ) : (
                      <>
                        <CheckCircle className="w-4 h-4" />
                        <span>Submit Grievance (+50 Civic Karma)</span>
                      </>
                    )}
                  </button>

                </div>

              </div>

            </form>
          )}
        </div>
      )}

      {/* TAB 2: MY GRIEVANCES & TRACKING TIMELINE */}
      {activeTab === 'list' && (
        <div className="space-y-6">
          
          {/* Nearby Problems Radar & Live Auto-Update Bar */}
          <div className="p-4 sm:p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
            <div className="flex items-center space-x-3.5">
              <div className="w-11 h-11 rounded-2xl bg-blue-50 dark:bg-blue-950/60 text-blue-600 dark:text-blue-400 flex items-center justify-center font-bold shadow-sm">
                <Compass className="w-6 h-6 animate-pulse" />
              </div>
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <h3 className="text-sm font-bold text-slate-900 dark:text-white">
                    Nearby Civic Problems
                  </h3>
                  <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-blue-100 dark:bg-blue-900/60 text-blue-800 dark:text-blue-200 flex items-center space-x-1">
                    <span className="w-1.5 h-1.5 rounded-full bg-blue-600 dark:bg-blue-400"></span>
                    <span>{userLocation?.name || 'Location Active'}</span>
                  </span>
                </div>
                <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                  Showing <strong>{myComplaints.length}</strong> complaints sorted by nearest distance to your location.
                </p>
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-2 w-full md:w-auto justify-start md:justify-end">
              {/* Manual Update Button with 12h Cycle Indicator */}
              <div className="flex items-center space-x-2 mr-1">
                <button
                  type="button"
                  onClick={handleManualRefresh}
                  disabled={isRefreshing}
                  className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-xl bg-brand-50 hover:bg-brand-100 dark:bg-brand-950/50 dark:hover:bg-brand-900/50 text-brand-700 dark:text-brand-300 font-bold text-xs border border-brand-200/80 dark:border-brand-800/80 transition-all cursor-pointer shadow-sm disabled:opacity-50"
                  title="Manual Update: Click to refresh grievance feed"
                >
                  <RefreshCw className={`w-3.5 h-3.5 ${isRefreshing ? 'animate-spin text-brand-600' : 'text-brand-500'}`} />
                  <span>{isRefreshing ? 'Refreshing...' : 'Manual Update'}</span>
                </button>
                <div className="text-[11px] text-slate-500 dark:text-slate-400 hidden xl:flex items-center space-x-1">
                  <span>Synced: {lastUpdatedTime}</span>
                  <span className="text-[9px] px-1 py-0.2 rounded bg-slate-100 dark:bg-slate-800 text-slate-400">12h batch</span>
                </div>
              </div>

              {/* Location Selectors */}
              <button
                type="button"
                onClick={handleRequestLiveGPS}
                disabled={isLocating}
                className="inline-flex items-center space-x-1 px-3 py-1.5 rounded-xl bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 font-bold text-xs transition-colors"
                title="Detect your device GPS"
              >
                <Navigation className="w-3.5 h-3.5 text-rose-500" />
                <span>{isLocating ? 'Locating...' : 'Use My GPS'}</span>
              </button>
              <button
                type="button"
                onClick={handleSetMetroPreset}
                className="inline-flex items-center space-x-1 px-3 py-1.5 rounded-xl bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 font-bold text-xs transition-colors"
                title="Snap to Metro Central Ward"
              >
                <Building className="w-3.5 h-3.5 text-brand-500" />
                <span>Metro Central</span>
              </button>

              {/* Radius Filter Pills */}
              <div className="flex items-center bg-slate-100 dark:bg-slate-800 p-1 rounded-xl text-xs font-semibold">
                {[
                  { id: '2km', label: '< 2 km' },
                  { id: '5km', label: '< 5 km' },
                  { id: '10km', label: '< 10 km' },
                  { id: 'all', label: 'All City' }
                ].map((r) => (
                  <button
                    key={r.id}
                    onClick={() => setRadiusFilter(r.id)}
                    className={`px-2.5 py-1 rounded-lg transition-all ${
                      radiusFilter === r.id
                        ? 'bg-white dark:bg-slate-900 text-brand-600 dark:text-brand-400 shadow-sm font-bold'
                        : 'text-slate-500 hover:text-slate-900 dark:hover:text-slate-200'
                    }`}
                  >
                    {r.label}
                  </button>
                ))}
              </div>

              {/* View Toggle */}
              <div className="flex items-center bg-slate-100 dark:bg-slate-800 p-1 rounded-xl text-xs font-semibold">
                <button
                  onClick={() => setViewStyle('cards')}
                  className={`px-2.5 py-1 rounded-lg transition-all ${
                    viewStyle === 'cards'
                      ? 'bg-white dark:bg-slate-900 text-slate-900 dark:text-white shadow-sm font-bold'
                      : 'text-slate-500 hover:text-slate-900 dark:hover:text-slate-200'
                  }`}
                >
                  Cards
                </button>
                <button
                  onClick={() => setViewStyle('map')}
                  className={`px-2.5 py-1 rounded-lg transition-all ${
                    viewStyle === 'map'
                      ? 'bg-white dark:bg-slate-900 text-slate-900 dark:text-white shadow-sm font-bold'
                      : 'text-slate-500 hover:text-slate-900 dark:hover:text-slate-200'
                  }`}
                >
                  Nearby Map
                </button>
              </div>
            </div>
          </div>

          {/* Interactive Nearby Map View */}
          {viewStyle === 'map' && (
            <div className="rounded-2xl overflow-hidden border border-slate-200 dark:border-slate-800 shadow-sm space-y-3">
              <div className="p-3 bg-slate-50 dark:bg-slate-900 flex items-center justify-between text-xs">
                <span className="font-semibold text-slate-700 dark:text-slate-300 flex items-center space-x-1.5">
                  <Compass className="w-4 h-4 text-blue-500" />
                  <span>Showing {myComplaints.length} issues within proximity radar</span>
                </span>
                <span className="text-slate-400 text-[11px]">
                  Blue marker = Your location ({userLocation?.name})
                </span>
              </div>
              <div className="h-96 w-full">
                <LeafletMap
                  complaints={myComplaints}
                  userLocation={userLocation}
                  radiusKm={radiusNum}
                  height="100%"
                  onSelectComplaint={(c) => {
                    setSelectedComplaint(c);
                    setIsAIModalOpen(true);
                  }}
                />
              </div>
            </div>
          )}

          {/* Filters & Search */}
          <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
            <div className="relative w-full sm:w-80">
              <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
              <input
                type="text"
                placeholder="Search by complaint # or keywords..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-9 pr-4 py-2 text-xs rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-brand-500"
              />
            </div>

            <div className="flex items-center space-x-2 w-full sm:w-auto overflow-x-auto">
              {['all', 'submitted', 'assigned', 'in_progress', 'resolved'].map((s) => (
                <button
                  key={s}
                  onClick={() => setStatusFilter(s)}
                  className={`px-3 py-1.5 text-xs font-semibold rounded-lg capitalize whitespace-nowrap transition-colors ${statusFilter === s ? 'bg-brand-600 text-white shadow-sm' : 'bg-white dark:bg-slate-800 text-slate-600 dark:text-slate-300 border border-slate-200 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-700'}`}
                >
                  {s.replace('_', ' ')}
                </button>
              ))}
            </div>
          </div>

          {/* Complaints Grid */}
          {loading ? (
            <div className="p-12 text-center text-xs text-slate-400 animate-pulse">
              Loading complaints database...
            </div>
          ) : myComplaints.length === 0 ? (
            <div className="p-12 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-center space-y-3">
              <FileText className="w-8 h-8 text-slate-400 mx-auto" />
              <h3 className="text-sm font-bold text-slate-700 dark:text-slate-300">No grievances found nearby</h3>
              <p className="text-xs text-slate-400">
                No civic issues found within {radiusFilter}. Try selecting "All City" or expanding the radius.
              </p>
              <button
                onClick={() => setRadiusFilter('all')}
                className="px-4 py-2 rounded-xl bg-brand-600 text-white font-medium text-xs shadow-sm hover:bg-brand-700"
              >
                Show All City Issues
              </button>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
              {myComplaints.map((comp) => {
                const isResolved = comp.status === 'resolved';

                return (
                  <div
                    key={comp.id}
                    className="p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm hover:shadow-md transition-shadow flex flex-col justify-between space-y-4"
                  >
                    <div className="space-y-3">
                      {/* Top Header with Distance Badge */}
                      <div className="flex items-center justify-between">
                        <span className="font-mono text-[11px] font-bold text-slate-500 dark:text-slate-400">
                          {comp.complaint_number}
                        </span>
                        <div className="flex items-center space-x-1.5">
                          {comp.distance_km != null && (
                            <span className="px-2 py-0.5 rounded-full bg-blue-50 dark:bg-blue-950/70 border border-blue-200 dark:border-blue-800 text-blue-700 dark:text-blue-300 font-bold text-[10px] flex items-center space-x-1">
                              <Compass className="w-3 h-3 text-blue-500" />
                              <span>{formatDistance(comp.distance_km)}</span>
                            </span>
                          )}
                          <StatusBadge status={comp.status} />
                        </div>
                      </div>

                      {/* Real Photo Evidence (ONLY rendered if genuine photo exists; otherwise completely empty) */}
                      {comp.media && comp.media.length > 0 && comp.media[0].file_url ? (
                        <div className="relative aspect-video rounded-xl overflow-hidden shadow-inner bg-slate-100 dark:bg-slate-800 border border-slate-200/60 dark:border-slate-800/80">
                          <img
                            src={comp.media[0].file_url.startsWith('http') ? comp.media[0].file_url : `http://localhost:8000/${comp.media[0].file_url.replace(/^\/+/, '')}`}
                            alt={comp.title}
                            className="w-full h-full object-cover transition-transform duration-300 hover:scale-105"
                            onError={(e) => { e.target.parentElement.style.display = 'none'; }}
                          />
                          <div className="absolute top-2 right-2 px-2 py-0.5 rounded-md bg-black/65 backdrop-blur-md text-white text-[10px] font-semibold flex items-center space-x-1 shadow-sm">
                            <ShieldCheck className="w-3 h-3 text-emerald-400" />
                            <span>Real Citizen Photo</span>
                          </div>
                          {comp.is_live_capture && (
                            <div className="absolute bottom-2 left-2 px-2 py-0.5 rounded-md bg-emerald-600/90 backdrop-blur-md text-white text-[9px] font-bold flex items-center space-x-1 shadow-sm">
                              <Camera className="w-2.5 h-2.5" />
                              <span>Live Camera Verified</span>
                            </div>
                          )}
                        </div>
                      ) : null}

                      {/* Title & Category */}
                      <div>
                        <div className="flex items-center space-x-2 mb-1">
                          <SeverityBadge severity={comp.severity} />
                          <span className="text-[11px] font-medium text-slate-400">
                            {comp.category}
                          </span>
                          {comp.is_anonymous && (
                            <span className="px-1.5 py-0.2 rounded bg-amber-500/10 text-amber-700 dark:text-amber-400 border border-amber-500/30 text-[9px] font-bold flex items-center space-x-1">
                              <Shield className="w-2.5 h-2.5 text-amber-500" />
                              <span>Anonymous Whistleblower</span>
                            </span>
                          )}
                        </div>
                        <h4 className="text-sm font-bold text-slate-900 dark:text-white line-clamp-2">
                          {comp.title}
                        </h4>
                      </div>

                      {/* Description */}
                      <p className="text-xs text-slate-600 dark:text-slate-400 line-clamp-2 leading-relaxed">
                        {comp.description}
                      </p>

                      {/* Location snippet */}
                      <div className="space-y-1 text-[11px] text-slate-500 dark:text-slate-400">
                        <div className="flex items-center space-x-1.5">
                          <MapPin className="w-3.5 h-3.5 text-rose-500 flex-shrink-0" />
                          <span className="truncate">{comp.nearest_landmark || comp.address || 'Urban Sector'}</span>
                        </div>
                        {comp.municipal_ward && (
                          <div className="flex items-center space-x-1.5 text-[10px] text-slate-400 pl-5">
                            <Building className="w-3 h-3 text-brand-500" />
                            <span>{comp.municipal_ward}</span>
                            {comp.is_live_capture && (
                              <span className="ml-1 px-1.5 py-0.2 rounded bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-300 font-bold text-[9px]">
                                Live Camera
                              </span>
                            )}
                          </div>
                        )}
                      </div>

                      {/* Citizen Charter SLA Progress */}
                      <div className="p-2 rounded-lg bg-slate-50 dark:bg-slate-800/60 border border-slate-100 dark:border-slate-800 text-[10px] flex items-center justify-between">
                        <div className="flex items-center space-x-1 text-slate-500 dark:text-slate-400">
                          <Clock className="w-3 h-3 text-amber-500" />
                          <span>Govt SLA Charter:</span>
                        </div>
                        {isResolved ? (
                          <span className="font-bold text-emerald-600">Resolved (+50 Karma)</span>
                        ) : comp.is_overdue ? (
                          <span className="font-bold text-rose-600 dark:text-rose-400 animate-pulse">
                            ⚠️ Overdue ({comp.overdue_hours}h) • Escalated
                          </span>
                        ) : (
                          <span className="font-bold text-amber-700 dark:text-amber-400">
                            Within {comp.sla_hours || 48}h Target
                          </span>
                        )}
                      </div>

                      {/* Status Stepper Progression */}
                      <div className="pt-2 border-t border-slate-100 dark:border-slate-800">
                        <div className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider mb-1.5">
                          Status Lifecycle
                        </div>
                        <div className="flex items-center space-x-1 text-[10px]">
                          {['Submitted', 'Assigned', 'In Progress', 'Resolved'].map((step, idx) => {
                            const stepKey = step.toLowerCase().replace(' ', '_');
                            const isCurrent = comp.status === stepKey;
                            const isPast = (comp.status === 'resolved') || 
                                           (comp.status === 'in_progress' && idx <= 2) ||
                                           (comp.status === 'assigned' && idx <= 1) ||
                                           (comp.status === 'submitted' && idx === 0);

                            return (
                              <React.Fragment key={step}>
                                <div className={`flex items-center space-x-1 px-1.5 py-0.5 rounded ${isCurrent ? 'bg-brand-500 text-white font-bold' : (isPast ? 'bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300' : 'text-slate-400')}`}>
                                  <span>{step}</span>
                                </div>
                                {idx < 3 && <span className="text-slate-300 dark:text-slate-700">›</span>}
                              </React.Fragment>
                            );
                          })}
                        </div>
                      </div>

                      {/* Resolution note if completed */}
                      {isResolved && comp.resolution_remarks && (
                        <div className="p-2.5 rounded-xl bg-emerald-50 dark:bg-emerald-950/20 border border-emerald-200 dark:border-emerald-800/40 text-[11px] text-emerald-800 dark:text-emerald-300">
                          <strong>Resolution Proof:</strong> {comp.resolution_remarks}
                        </div>
                      )}
                    </div>

                    {/* Bottom Actions */}
                    <div className="pt-3 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between">
                      <div className="flex items-center space-x-2">
                        <button
                          onClick={() => handleUpvote(comp.id)}
                          className={`flex items-center space-x-1.5 px-2.5 py-1 rounded-lg text-xs font-semibold transition-all ${
                            comp.user_has_upvoted
                              ? 'bg-amber-100 text-amber-800 dark:bg-amber-900/40 dark:text-amber-300'
                              : 'bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 hover:bg-amber-50 hover:text-amber-600'
                          }`}
                          title="Upvote: I am affected by this issue (+10 Karma)"
                        >
                          <ThumbsUp className="w-3.5 h-3.5" />
                          <span>{comp.upvote_count || 0}</span>
                          {comp.is_community_verified && (
                            <span className="ml-1 px-1 py-0.2 rounded bg-amber-500 text-white text-[9px] font-bold">Verified</span>
                          )}
                        </button>

                        <button
                          onClick={() => { setSelectedComplaint(comp); setIsAIModalOpen(true); }}
                          className="text-xs font-semibold text-brand-600 dark:text-brand-400 hover:text-brand-700 flex items-center space-x-1"
                        >
                          <Sparkles className="w-3.5 h-3.5" />
                          <span>AI</span>
                        </button>
                      </div>

                      <Link
                        to={`/complaints/${comp.id}`}
                        className="text-xs font-semibold text-slate-700 dark:text-slate-300 hover:text-brand-600 flex items-center space-x-1"
                      >
                        <span>Dossier</span>
                        <ChevronRight className="w-3.5 h-3.5" />
                      </Link>
                    </div>

                  </div>
                );
              })}
            </div>
          )}

        </div>
      )}

      {/* AI Diagnosis Modal */}
      <AIAnalysisModal
        complaint={selectedComplaint}
        isOpen={isAIModalOpen}
        onClose={() => setIsAIModalOpen(false)}
      />

    </div>
  );
};
