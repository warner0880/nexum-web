import { formatCOP } from '../../lib/finanzasUtils'

function Card({ title, ingresos, gastos }) {
  const neto = ingresos - gastos
  const netoColor = neto >= 0 ? 'text-[#0ca30c]' : 'text-[#d03b3b]'

  return (
    <div className="bg-navy-light/50 border border-white/10 rounded-2xl p-5">
      <p className="text-xs font-medium text-white/50 mb-3">{title}</p>
      <div className="space-y-1.5 mb-3">
        <div className="flex items-center justify-between text-sm">
          <span className="text-white/60">Ingresos</span>
          <span className="text-white font-medium tabular-nums">{formatCOP(ingresos)}</span>
        </div>
        <div className="flex items-center justify-between text-sm">
          <span className="text-white/60">Gastos</span>
          <span className="text-white font-medium tabular-nums">{formatCOP(gastos)}</span>
        </div>
      </div>
      <div className="flex items-center justify-between pt-3 border-t border-white/10">
        <span className="text-xs text-white/50">Neto</span>
        <span className={`text-base font-semibold tabular-nums ${netoColor}`}>{formatCOP(neto)}</span>
      </div>
    </div>
  )
}

export default function SummaryCards({ hoy, semana, mes }) {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
      <Card title="Hoy" ingresos={hoy.ingresos} gastos={hoy.gastos} />
      <Card title="Esta semana" ingresos={semana.ingresos} gastos={semana.gastos} />
      <Card title="Este mes" ingresos={mes.ingresos} gastos={mes.gastos} />
    </div>
  )
}
