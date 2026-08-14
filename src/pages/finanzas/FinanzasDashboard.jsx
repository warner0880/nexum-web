import { useMemo } from 'react'
import { useAuth } from '../../lib/AuthContext'
import { useFinanzas } from '../../lib/useFinanzas'
import {
  buildDailySeries,
  filterFromISO,
  platformTotals,
  startOfMonthISO,
  startOfWeekISO,
  sumMonto,
  todayISO,
} from '../../lib/finanzasUtils'
import RecordForm from '../../components/finanzas/RecordForm'
import SummaryCards from '../../components/finanzas/SummaryCards'
import TrendChart from '../../components/finanzas/TrendChart'
import PlatformBreakdown from '../../components/finanzas/PlatformBreakdown'
import RecordsTable from '../../components/finanzas/RecordsTable'

function periodTotals(ingresos, gastos, sinceISO) {
  return {
    ingresos: sumMonto(filterFromISO(ingresos, sinceISO)),
    gastos: sumMonto(filterFromISO(gastos, sinceISO)),
  }
}

export default function FinanzasDashboard() {
  const { user, signOut } = useAuth()
  const { ingresos, gastos, loading, error, addIngreso, addGasto, deleteIngreso, deleteGasto } = useFinanzas()

  const today = todayISO()
  const weekStart = startOfWeekISO(today)
  const monthStart = startOfMonthISO(today)

  const hoy = useMemo(() => periodTotals(ingresos, gastos, today), [ingresos, gastos, today])
  const semana = useMemo(() => periodTotals(ingresos, gastos, weekStart), [ingresos, gastos, weekStart])
  const mes = useMemo(() => periodTotals(ingresos, gastos, monthStart), [ingresos, gastos, monthStart])

  const serie = useMemo(() => buildDailySeries(ingresos, gastos, 14), [ingresos, gastos])

  const totalesPlataforma = useMemo(
    () => platformTotals(filterFromISO(ingresos, monthStart)),
    [ingresos, monthStart]
  )

  const registros = useMemo(() => {
    const combinados = [
      ...ingresos.map((r) => ({ ...r, tipo: 'ingreso' })),
      ...gastos.map((r) => ({ ...r, tipo: 'gasto' })),
    ]
    combinados.sort((a, b) => b.fecha.localeCompare(a.fecha) || b.created_at.localeCompare(a.created_at))
    return combinados.slice(0, 30)
  }, [ingresos, gastos])

  const handleDelete = async (record) => {
    if (record.tipo === 'ingreso') await deleteIngreso(record.id)
    else await deleteGasto(record.id)
  }

  return (
    <div className="min-h-screen bg-navy-dark">
      <header className="border-b border-white/10">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 py-4 flex items-center justify-between">
          <div>
            <h1 className="text-white font-semibold">Uber / InDriver</h1>
            <p className="text-xs text-white/40">{user?.email}</p>
          </div>
          <button
            type="button"
            onClick={signOut}
            className="text-xs text-white/50 hover:text-white/90 border border-white/15 rounded-lg px-3 py-1.5 transition-colors"
          >
            Cerrar sesión
          </button>
        </div>
      </header>

      <main className="max-w-5xl mx-auto px-4 sm:px-6 py-6 space-y-6">
        {error && (
          <p className="text-sm rounded-lg bg-red-500/10 border border-red-500/30 text-red-300 px-3 py-2">
            {error}
          </p>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-[320px_1fr] gap-6 items-start">
          <RecordForm onAddIngreso={addIngreso} onAddGasto={addGasto} />

          <div className="space-y-6">
            <SummaryCards hoy={hoy} semana={semana} mes={mes} />

            <div className="grid grid-cols-1 lg:grid-cols-[1fr_260px] gap-6 items-start">
              <TrendChart series={serie} />
              <PlatformBreakdown totals={totalesPlataforma} />
            </div>
          </div>
        </div>

        {loading ? (
          <p className="text-sm text-white/40">Cargando registros…</p>
        ) : (
          <RecordsTable records={registros} onDelete={handleDelete} />
        )}
      </main>
    </div>
  )
}
