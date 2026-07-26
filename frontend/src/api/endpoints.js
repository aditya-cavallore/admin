import api from './client'

export const authApi = {
  login: (email, password) =>
    api.post('/api/auth/login', { email, password }).then((r) => r.data),
  me: () => api.get('/api/auth/me').then((r) => r.data),
}

export const usersApi = {
  list: (q) => api.get('/api/users', { params: { q } }).then((r) => r.data),
  create: (data) => api.post('/api/users', data).then((r) => r.data),
  update: (id, data) => api.patch(`/api/users/${id}`, data).then((r) => r.data),
  remove: (id) => api.delete(`/api/users/${id}`).then((r) => r.data),
}

export const horsesApi = {
  list: (params) => api.get('/api/horses', { params }).then((r) => r.data),
  create: (data) => api.post('/api/horses', data).then((r) => r.data),
  update: (id, data) => api.patch(`/api/horses/${id}`, data).then((r) => r.data),
  remove: (id) => api.delete(`/api/horses/${id}`).then((r) => r.data),
}

export const imagesApi = {
  list: (params) => api.get('/api/leg-images', { params }).then((r) => r.data),
  create: (data) => api.post('/api/leg-images', data).then((r) => r.data),
  update: (id, data) => api.patch(`/api/leg-images/${id}`, data).then((r) => r.data),
  remove: (id) => api.delete(`/api/leg-images/${id}`).then((r) => r.data),
}

export const trainingApi = {
  list: (params) => api.get('/api/training-sessions', { params }).then((r) => r.data),
  create: (data) => api.post('/api/training-sessions', data).then((r) => r.data),
  update: (id, data) =>
    api.patch(`/api/training-sessions/${id}`, data).then((r) => r.data),
  remove: (id) => api.delete(`/api/training-sessions/${id}`).then((r) => r.data),
}

export const statsApi = {
  overview: () => api.get('/api/stats/overview').then((r) => r.data),
  recentImages: (limit = 8) =>
    api.get('/api/stats/recent-images', { params: { limit } }).then((r) => r.data),
  dailyCoverage: (days = 7) =>
    api.get('/api/stats/daily-coverage', { params: { days } }).then((r) => r.data),
}

// Shared domain constants.
export const LEGS = [
  { value: 'front_left', label: 'Front Left' },
  { value: 'front_right', label: 'Front Right' },
  { value: 'hind_left', label: 'Hind Left' },
  { value: 'hind_right', label: 'Hind Right' },
]
export const SESSIONS = [
  { value: 'morning', label: 'Morning' },
  { value: 'evening', label: 'Evening' },
]
export const legLabel = (v) => LEGS.find((l) => l.value === v)?.label || v
