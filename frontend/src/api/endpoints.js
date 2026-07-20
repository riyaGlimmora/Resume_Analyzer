import api from './client';

export const authApi = {
  register: (data) => api.post('/api/auth/register', data),
  login: (data) => api.post('/api/auth/login', data),
  me: () => api.get('/api/auth/me'),
};

export const resumeApi = {
  upload: (file) => {
    const formData = new FormData();
    formData.append('resume', file);
    return api.post('/api/resume/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  list: () => api.get('/api/resume/'),
  get: (id) => api.get(`/api/resume/${id}`),
  remove: (id) => api.delete(`/api/resume/${id}`),
};

export const analysisApi = {
  create: (resumeId) => api.post(`/api/analysis/${resumeId}`),
  get: (resumeId) => api.get(`/api/analysis/${resumeId}`),
};

export const interviewApi = {
  create: (resumeId, targetRole) => api.post(`/api/interview/${resumeId}`, { targetRole }),
  get: (resumeId) => api.get(`/api/interview/${resumeId}`),
};

export const dashboardApi = {
  get: (resumeId) => api.get(`/api/dashboard/${resumeId}`),
  downloadReport: (resumeId) =>
    api.get(`/api/dashboard/${resumeId}/report`, { responseType: 'blob' }),
};
