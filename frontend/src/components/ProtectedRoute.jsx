import { Navigate, useLocation } from 'react-router-dom'
import useAuth from '../context/useAuth.js'

export default function ProtectedRoute({ children, roles }) {
  const { user, loading } = useAuth()
  const location = useLocation()
  if (loading) return <div className="page-loader"><span className="spinner-border text-danger" /> Restoring session...</div>
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />
  return !roles || roles.includes(user.role) ? children : <Navigate to="/" replace />
}
