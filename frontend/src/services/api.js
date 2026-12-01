import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api',
  withCredentials: true,
  timeout: 15000
})

let accessToken = ''
let refreshPromise = null

export const setAccessToken = (token) => { accessToken = token || '' }
export const getAccessToken = () => accessToken

api.interceptors.request.use((config) => {
  if (accessToken) config.headers.Authorization = `Bearer ${accessToken}`
  return config
})

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config
    if (error.response?.status !== 401 || original?._retry || original?.url?.includes('/auth/login') || original?.url?.includes('/auth/token/refresh/')) return Promise.reject(error)
    original._retry = true
    refreshPromise ||= api.post('/auth/token/refresh/')
      .then(({ data }) => { setAccessToken(data.access); return data.access })
      .finally(() => { refreshPromise = null })
    try {
      await refreshPromise
      return api(original)
    } catch {
      setAccessToken('')
      return Promise.reject(error)
    }
  }
)

export const apiErrorMessage = (error) => error.response?.data?.detail || Object.values(error.response?.data || {})?.flat()?.[0] || error.message || 'Something went wrong. Please try again.'

export default api
