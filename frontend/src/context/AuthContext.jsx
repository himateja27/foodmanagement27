import { useEffect, useMemo, useState } from 'react'
import api, { apiErrorMessage, setAccessToken } from '../services/api.js'
import AuthContext from './auth.js'

let restorePromise = null

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    restorePromise ||= api.post('/auth/session/restore/')
    restorePromise.then(async ({ data }) => {
        if (!data?.access) return
        setAccessToken(data.access)
        const profile = await api.get('/auth/profile/')
        setUser(profile.data)
      })
      .catch(() => setAccessToken(''))
      .finally(() => setLoading(false))
  }, [])

  const register = async (payload) => {
    const { data } = await api.post('/auth/register/', payload)
    setAccessToken(data.access)
    setUser(data.user)
    return data.user
  }

  const login = async (payload) => {
    const { data } = await api.post('/auth/login/', payload)
    setAccessToken(data.access)
    setUser(data.user)
    return data.user
  }

  const logout = async () => {
    try { await api.post('/auth/logout/') } finally {
      setAccessToken('')
      setUser(null)
    }
  }

  const value = useMemo(() => ({ user, loading, login, register, logout, errorMessage: apiErrorMessage }), [user, loading])
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
