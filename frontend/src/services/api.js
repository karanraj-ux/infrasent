import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api';
export const BACKEND_ORIGIN = API_BASE_URL.startsWith('http')
  ? API_BASE_URL.replace(/\/api\/?$/, '')
  : '';
export const resolveBackendUrl = (path) => {
  if (!path) return path;
  if (path.startsWith('http://') || path.startsWith('https://') || path.startsWith('blob:')) return path;
  return `${BACKEND_ORIGIN}${path.startsWith('/') ? path : `/${path}`}`;
};

const api = axios.create({
  baseURL: API_BASE_URL,
});

// Auto-attach JWT token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('civicai_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth API
export const authAPI = {
  login: async (email, password) => {
    const res = await api.post('/auth/login', { email, password });
    return res.data;
  },
  register: async (userData) => {
    const res = await api.post('/auth/register', userData);
    return res.data;
  },
  getMe: async () => {
    const res = await api.get('/auth/me');
    return res.data;
  }
};

// Complaints API
export const complaintsAPI = {
  list: async (params) => {
    const res = await api.get('/complaints', { params });
    return res.data;
  },
  get: async (id) => {
    const res = await api.get(`/complaints/${id}`);
    return res.data;
  },
  create: async (formData) => {
    const res = await api.post('/complaints', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return res.data;
  },
  updateStatus: async (id, status, remarks) => {
    const res = await api.patch(`/complaints/${id}/status`, { status, remarks });
    return res.data;
  },
  assignOfficer: async (id, officerId, remarks) => {
    const res = await api.post(`/complaints/${id}/assign`, { officer_id: officerId, remarks });
    return res.data;
  },
  resolve: async (id, formData) => {
    const res = await api.post(`/complaints/${id}/resolve`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return res.data;
  },
  upvote: async (id) => {
    const res = await api.post(`/complaints/${id}/upvote`);
    return res.data;
  },
  getTimeline: async (id) => {
    const res = await api.get(`/complaints/${id}/timeline`);
    return res.data;
  },
  auditClosure: async (id, testMode = 'real', proofFile = null, beforeFile = null) => {
    const fd = new FormData();
    if (beforeFile instanceof File) {
      fd.append('before_photo', beforeFile);
    }
    if (proofFile instanceof File) {
      fd.append('proof_photo', proofFile);
      fd.append('test_mode', 'custom');
    } else if (proofFile instanceof FormData) {
      return (await api.post(`/complaints/${id}/audit-closure`, proofFile, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })).data;
    } else {
      fd.append('test_mode', testMode);
    }
    const res = await api.post(`/complaints/${id}/audit-closure`, fd, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return res.data;
  },
  communityVote: async (id, vote) => {
    const res = await api.post(`/complaints/${id}/community-vote`, { vote });
    return res.data;
  }
};

// AI API
export const aiAPI = {
  analyzeImage: async (formData) => {
    const res = await api.post('/ai/analyze-image', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return res.data;
  },
  transcribeVoice: async (formData) => {
    const res = await api.post('/ai/transcribe-voice', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return res.data;
  },
  checkDuplicate: async (formData) => {
    const res = await api.post('/ai/check-duplicate', formData);
    return res.data;
  },
  smartClassify: async (text, visionCategory) => {
    const params = new URLSearchParams();
    params.append('text', text);
    if (visionCategory) params.append('vision_category', visionCategory);
    const res = await api.post('/ai/smart-classify', params);
    return res.data;
  },
  reverseGeocode: async (lat, lng) => {
    const res = await api.get('/ai/reverse-geocode', { params: { lat, lng } });
    return res.data;
  }
};

// Departments API
export const departmentsAPI = {
  list: async () => {
    const res = await api.get('/departments');
    return res.data;
  }
};

// Officers API
export const officersAPI = {
  list: async (departmentId) => {
    const res = await api.get('/officers', { params: { department_id: departmentId } });
    return res.data;
  },
  getMe: async () => {
    const res = await api.get('/officers/me');
    return res.data;
  }
};

// Analytics API
export const analyticsAPI = {
  getOverview: async () => {
    const res = await api.get('/analytics/overview');
    return res.data;
  },
  getCategories: async () => {
    const res = await api.get('/analytics/categories');
    return res.data;
  },
  getDepartments: async () => {
    const res = await api.get('/analytics/departments');
    return res.data;
  },
  getOfficers: async () => {
    const res = await api.get('/analytics/officers');
    return res.data;
  },
  getHeatmap: async () => {
    const res = await api.get('/analytics/heatmap');
    return res.data;
  },
  getMonthlyTrends: async () => {
    const res = await api.get('/analytics/monthly-trends');
    return res.data;
  }
};

// Notifications API
export const notificationsAPI = {
  list: async () => {
    const res = await api.get('/notifications');
    return res.data;
  },
  markRead: async (id) => {
    const res = await api.patch(`/notifications/${id}/read`);
    return res.data;
  },
  markAllRead: async () => {
    const res = await api.post('/notifications/mark-all-read');
    return res.data;
  }
};

// Headless Municipal Sync API
export const headlessSyncAPI = {
  getStatus: async () => {
    const res = await api.get('/headless-sync/status');
    return res.data;
  },
  triggerSync: async () => {
    const res = await api.post('/headless-sync/trigger');
    return res.data;
  },
  ingest: async (payload) => {
    const res = await api.post('/headless-sync/ingest', payload);
    return res.data;
  }
};

// Autonomous Agent Orchestrator API
export const agentsAPI = {
  getTelemetry: async () => {
    const res = await api.get('/agents/telemetry');
    return res.data;
  },
  getPublicLedger: async (limit = 25) => {
    const res = await api.get('/agents/ledger', { params: { limit } });
    return res.data;
  },
  dispatchPortal: async (complaintId) => {
    const res = await api.post(`/agents/dispatch/${complaintId}`);
    return res.data;
  },
  importTicket: async (payload) => {
    const res = await api.post('/agents/import-ticket', payload);
    return res.data;
  },
  triggerWatchdogSweep: async () => {
    const res = await api.post('/agents/watchdog/sweep');
    return res.data;
  },
  scrapeLive: async (limit = 3) => {
    const res = await api.post('/agents/scrape-live', null, { params: { limit } });
    return res.data;
  }
};

export default api;
