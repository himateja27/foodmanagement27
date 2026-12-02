import api from './api.js'

export const getNotifications = () => api.get('/realtime/notifications/').then(({ data }) => data.results || data)
export const markNotificationRead = (id) => api.patch(`/realtime/notifications/${id}/read/`).then(({ data }) => data)
