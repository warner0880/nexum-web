import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../../lib/AuthContext'

export default function FinanzasLogin() {
  const { signIn, signUp } = useAuth()
  const navigate = useNavigate()
  const [mode, setMode] = useState('login') // 'login' | 'signup'
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [info, setInfo] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setInfo('')
    setSubmitting(true)
    try {
      if (mode === 'login') {
        const { error: err } = await signIn(email, password)
        if (err) throw err
        navigate('/finanzas')
      } else {
        const { data, error: err } = await signUp(email, password)
        if (err) throw err
        if (data.session) {
          navigate('/finanzas')
        } else {
          setInfo('Cuenta creada. Revisa tu correo para confirmar el acceso antes de iniciar sesión.')
          setMode('login')
        }
      }
    } catch (err) {
      setError(err.message || 'Ocurrió un error, intenta de nuevo.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-navy-dark px-4">
      <div className="w-full max-w-sm bg-navy-light/60 border border-white/10 rounded-2xl p-8 shadow-2xl">
        <h1 className="text-xl font-semibold text-white mb-1">Uber / InDriver</h1>
        <p className="text-sm text-white/60 mb-6">
          {mode === 'login' ? 'Inicia sesión para registrar tu día.' : 'Crea tu cuenta para empezar a registrar.'}
        </p>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-white/70 mb-1">Correo</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full rounded-lg bg-white/5 border border-white/15 text-white px-3 py-2 text-sm outline-none focus:border-accent-light"
              placeholder="tucorreo@ejemplo.com"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-white/70 mb-1">Contraseña</label>
            <input
              type="password"
              required
              minLength={6}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full rounded-lg bg-white/5 border border-white/15 text-white px-3 py-2 text-sm outline-none focus:border-accent-light"
              placeholder="••••••••"
            />
          </div>

          {error && (
            <p className="text-sm rounded-lg bg-red-500/10 border border-red-500/30 text-red-300 px-3 py-2">
              {error}
            </p>
          )}
          {info && (
            <p className="text-sm rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 px-3 py-2">
              {info}
            </p>
          )}

          <button
            type="submit"
            disabled={submitting}
            className="w-full rounded-lg bg-accent hover:bg-accent-dark disabled:opacity-60 text-white text-sm font-semibold py-2.5 transition-colors"
          >
            {submitting ? 'Cargando…' : mode === 'login' ? 'Iniciar sesión' : 'Crear cuenta'}
          </button>
        </form>

        <button
          type="button"
          onClick={() => {
            setMode(mode === 'login' ? 'signup' : 'login')
            setError('')
            setInfo('')
          }}
          className="w-full text-center text-xs text-white/50 hover:text-white/80 mt-5 transition-colors"
        >
          {mode === 'login' ? '¿No tienes cuenta? Crear una' : '¿Ya tienes cuenta? Inicia sesión'}
        </button>
      </div>
    </div>
  )
}
