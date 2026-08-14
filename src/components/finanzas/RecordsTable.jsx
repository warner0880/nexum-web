import { PLATAFORMAS, formatCOP } from '../../lib/finanzasUtils'

const PLATAFORMA_LABEL = Object.fromEntries(PLATAFORMAS.map((p) => [p.value, p.label]))

export default function RecordsTable({ records, onDelete }) {
  return (
    <div className="bg-navy-light/50 border border-white/10 rounded-2xl overflow-hidden">
      <p className="text-sm font-medium text-white/80 px-5 pt-5 pb-3">Últimos registros</p>

      {records.length === 0 ? (
        <p className="text-sm text-white/40 px-5 pb-5">Aún no has registrado nada.</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-xs text-white/40 border-t border-white/10">
                <th className="font-medium px-5 py-2">Fecha</th>
                <th className="font-medium px-5 py-2">Tipo</th>
                <th className="font-medium px-5 py-2">Detalle</th>
                <th className="font-medium px-5 py-2 text-right">Monto</th>
                <th className="px-5 py-2" />
              </tr>
            </thead>
            <tbody>
              {records.map((r) => (
                <tr key={`${r.tipo}-${r.id}`} className="border-t border-white/5">
                  <td className="px-5 py-2.5 text-white/70 whitespace-nowrap">{r.fecha}</td>
                  <td className="px-5 py-2.5">
                    <span
                      className={`inline-block px-2 py-0.5 rounded-full text-xs font-medium ${
                        r.tipo === 'ingreso'
                          ? 'bg-emerald-500/15 text-emerald-300'
                          : 'bg-orange-500/15 text-orange-300'
                      }`}
                    >
                      {r.tipo === 'ingreso' ? 'Ingreso' : 'Gasto'}
                    </span>
                  </td>
                  <td className="px-5 py-2.5 text-white/70">
                    {r.tipo === 'ingreso' ? PLATAFORMA_LABEL[r.plataforma] : r.categoria}
                    {r.nota ? <span className="text-white/40"> · {r.nota}</span> : null}
                  </td>
                  <td className="px-5 py-2.5 text-right text-white font-medium tabular-nums whitespace-nowrap">
                    {formatCOP(r.monto)}
                  </td>
                  <td className="px-5 py-2.5 text-right">
                    <button
                      type="button"
                      onClick={() => onDelete(r)}
                      className="text-white/30 hover:text-red-400 transition-colors text-xs"
                      aria-label="Eliminar registro"
                    >
                      Eliminar
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
