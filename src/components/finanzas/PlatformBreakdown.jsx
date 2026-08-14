import { formatCOP } from '../../lib/finanzasUtils'

const COLOR_UBER = '#3987e5'
const COLOR_INDRIVER = '#d95926'

export default function PlatformBreakdown({ totals, title = 'Uber vs InDriver — este mes' }) {
  const total = totals.uber + totals.indriver
  const pctUber = total > 0 ? (totals.uber / total) * 100 : 0
  const pctIndriver = total > 0 ? (totals.indriver / total) * 100 : 0

  return (
    <div className="bg-navy-light/50 border border-white/10 rounded-2xl p-5">
      <p className="text-sm font-medium text-white/80 mb-4">{title}</p>

      <div className="w-full h-2.5 rounded-full overflow-hidden flex bg-white/5 mb-4">
        {total > 0 ? (
          <>
            <div style={{ width: `${pctUber}%`, background: COLOR_UBER }} />
            <div className="ml-0.5" style={{ width: `${Math.max(0, pctIndriver - 0.2)}%`, background: COLOR_INDRIVER }} />
          </>
        ) : (
          <div className="w-full bg-white/10" />
        )}
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <span className="flex items-center gap-1.5 text-xs text-white/60 mb-1">
            <span className="inline-block w-2.5 h-2.5 rounded-sm" style={{ background: COLOR_UBER }} />
            Uber
          </span>
          <p className="text-white font-semibold tabular-nums">{formatCOP(totals.uber)}</p>
          <p className="text-xs text-white/40">{pctUber.toFixed(0)}%</p>
        </div>
        <div>
          <span className="flex items-center gap-1.5 text-xs text-white/60 mb-1">
            <span className="inline-block w-2.5 h-2.5 rounded-sm" style={{ background: COLOR_INDRIVER }} />
            InDriver
          </span>
          <p className="text-white font-semibold tabular-nums">{formatCOP(totals.indriver)}</p>
          <p className="text-xs text-white/40">{pctIndriver.toFixed(0)}%</p>
        </div>
      </div>
    </div>
  )
}
