import { useState } from 'react'
import { CATEGORIAS_GASTO, PLATAFORMAS, todayISO } from '../../lib/finanzasUtils'

export default function RecordForm({ onAddIngreso, onAddGasto }) {
  const [tipo, setTipo] = useState('ingreso') // 'ingreso' | 'gasto'
  const [fecha, setFecha] = useState(todayISO())
  const [plataforma, setPlataforma] = useState(PLATAFORMAS[0].value)
  const [categoria, setCategoria] = useState(CATEGORIAS_GASTO[0])
  const [monto, setMonto] = useState('')
  const [nota, setNota] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  const resetAmountFields = () => {
    setMonto('')
    setNota('')
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    const montoNum = Number(monto)
    if (!montoNum || montoNum <= 0) {
      setError('Ingresa un monto válido mayor a 0.')
      return
    }
    setError('')
    setSubmitting(true)
    try {
      if (tipo === 'ingreso') {
        await onAddIngreso({ fecha, plataforma, monto: montoNum, nota })
      } else {
        await onAddGasto({ fecha, categoria, monto: montoNum, nota })
      }
      resetAmountFields()
    } catch (err) {
      setError(err.message || 'No se pudo guardar el registro.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="bg-navy-light/50 border border-white/10 rounded-2xl p-5">
      <div className="flex gap-2 mb-4">
        <button
          type="button"
          onClick={() => setTipo('ingreso')}
          className={`flex-1 rounded-lg text-sm font-semibold py-2 transition-colors ${
            tipo === 'ingreso' ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40' : 'bg-white/5 text-white/60 border border-white/10'
          }`}
        >
          Ingreso
        </button>
        <button
          type="button"
          onClick={() => setTipo('gasto')}
          className={`flex-1 rounded-lg text-sm font-semibold py-2 transition-colors ${
            tipo === 'gasto' ? 'bg-orange-500/20 text-orange-300 border border-orange-500/40' : 'bg-white/5 text-white/60 border border-white/10'
          }`}
        >
          Gasto
        </button>
      </div>

      <div className="grid grid-cols-2 gap-3 mb-3">
        <div>
          <label className="block text-xs font-medium text-white/60 mb-1">Fecha</label>
          <input
            type="date"
            required
            value={fecha}
            max={todayISO()}
            onChange={(e) => setFecha(e.target.value)}
            className="w-full rounded-lg bg-white/5 border border-white/15 text-white px-3 py-2 text-sm outline-none focus:border-accent-light [color-scheme:dark]"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-white/60 mb-1">Monto (COP)</label>
          <input
            type="number"
            required
            min="1"
            step="100"
            value={monto}
            onChange={(e) => setMonto(e.target.value)}
            placeholder="0"
            className="w-full rounded-lg bg-white/5 border border-white/15 text-white px-3 py-2 text-sm outline-none focus:border-accent-light"
          />
        </div>
      </div>

      <div className="mb-3">
        {tipo === 'ingreso' ? (
          <>
            <label className="block text-xs font-medium text-white/60 mb-1">Plataforma</label>
            <select
              value={plataforma}
              onChange={(e) => setPlataforma(e.target.value)}
              className="w-full rounded-lg bg-white/5 border border-white/15 text-white px-3 py-2 text-sm outline-none focus:border-accent-light"
            >
              {PLATAFORMAS.map((p) => (
                <option key={p.value} value={p.value} className="bg-navy-dark">
                  {p.label}
                </option>
              ))}
            </select>
          </>
        ) : (
          <>
            <label className="block text-xs font-medium text-white/60 mb-1">Categoría</label>
            <select
              value={categoria}
              onChange={(e) => setCategoria(e.target.value)}
              className="w-full rounded-lg bg-white/5 border border-white/15 text-white px-3 py-2 text-sm outline-none focus:border-accent-light"
            >
              {CATEGORIAS_GASTO.map((c) => (
                <option key={c} value={c} className="bg-navy-dark">
                  {c}
                </option>
              ))}
            </select>
          </>
        )}
      </div>

      <div className="mb-4">
        <label className="block text-xs font-medium text-white/60 mb-1">Nota (opcional)</label>
        <input
          type="text"
          value={nota}
          onChange={(e) => setNota(e.target.value)}
          placeholder={tipo === 'ingreso' ? 'Ej. turno de la tarde' : 'Ej. cambio de aceite'}
          className="w-full rounded-lg bg-white/5 border border-white/15 text-white px-3 py-2 text-sm outline-none focus:border-accent-light"
        />
      </div>

      {error && <p className="text-sm text-red-300 mb-3">{error}</p>}

      <button
        type="submit"
        disabled={submitting}
        className="w-full rounded-lg bg-accent hover:bg-accent-dark disabled:opacity-60 text-white text-sm font-semibold py-2.5 transition-colors"
      >
        {submitting ? 'Guardando…' : `Registrar ${tipo === 'ingreso' ? 'ingreso' : 'gasto'}`}
      </button>
    </form>
  )
}
