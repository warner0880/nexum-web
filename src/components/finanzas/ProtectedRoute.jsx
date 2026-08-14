import { Navigate } from 'react-router-dom'
import { useAuth } from '../../lib/AuthContext'

export default function ProtectedRoute({ children }) {
  const { session, loading } = useAuth()

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-navy-dark text-white/70">
        Cargando…
      </div>
    )
  }

  if (!session) {
    return <Navigate to="/finanzas/login" replace />
  }

  return children
}
