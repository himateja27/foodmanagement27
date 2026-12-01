import api from './api.js'

export const sendAIMessage = (payload) => api.post('/ai/chat/', payload).then(({ data }) => data)
export const getAIConversation = (id, sessionKey) => api.get(`/ai/conversations/${id}/`, { params: { session_key: sessionKey } }).then(({ data }) => data)
