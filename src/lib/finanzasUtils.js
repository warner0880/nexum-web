export const PLATAFORMAS = [
  { value: 'uber', label: 'Uber' },
  { value: 'indriver', label: 'InDriver' },
]

export const CATEGORIAS_GASTO = ['Gasolina', 'Mantenimiento', 'Comida', 'Peajes', 'Lavado', 'Otro']

export function todayISO() {
  return toISODate(new Date())
}

export function toISODate(date) {
  const d = new Date(date)
  const offset = d.getTimezoneOffset()
  const local = new Date(d.getTime() - offset * 60 * 1000)
  return local.toISOString().slice(0, 10)
}

function parseISODate(iso) {
  const [y, m, d] = iso.split('-').map(Number)
  return new Date(y, m - 1, d)
}

export function startOfWeekISO(iso) {
  const d = parseISODate(iso)
  const day = d.getDay() // 0 = domingo
  const diff = day === 0 ? -6 : 1 - day // lunes como inicio de semana
  d.setDate(d.getDate() + diff)
  return toISODate(d)
}

export function startOfMonthISO(iso) {
  const d = parseISODate(iso)
  return toISODate(new Date(d.getFullYear(), d.getMonth(), 1))
}

export function sumMonto(records) {
  return records.reduce((acc, r) => acc + Number(r.monto), 0)
}

export function filterFromISO(records, sinceISO) {
  return records.filter((r) => r.fecha >= sinceISO)
}

export function formatCOP(value) {
  return new Intl.NumberFormat('es-CO', {
    style: 'currency',
    currency: 'COP',
    maximumFractionDigits: 0,
  }).format(value || 0)
}

export function formatDateShort(iso) {
  const d = parseISODate(iso)
  return d.toLocaleDateString('es-CO', { day: '2-digit', month: 'short' })
}

/** Serie diaria de ingresos vs gastos para los últimos `days` días (incluye hoy). */
export function buildDailySeries(ingresos, gastos, days = 14) {
  const today = parseISODate(todayISO())
  const series = []
  for (let i = days - 1; i >= 0; i--) {
    const d = new Date(today)
    d.setDate(d.getDate() - i)
    const iso = toISODate(d)
    const ingresosDia = sumMonto(ingresos.filter((r) => r.fecha === iso))
    const gastosDia = sumMonto(gastos.filter((r) => r.fecha === iso))
    series.push({ fecha: iso, ingresos: ingresosDia, gastos: gastosDia })
  }
  return series
}

export function platformTotals(ingresos) {
  const totals = { uber: 0, indriver: 0 }
  for (const r of ingresos) {
    if (totals[r.plataforma] !== undefined) totals[r.plataforma] += Number(r.monto)
  }
  return totals
}

export function categoryTotals(gastos) {
  const totals = {}
  for (const cat of CATEGORIAS_GASTO) totals[cat] = 0
  for (const r of gastos) {
    if (totals[r.categoria] !== undefined) totals[r.categoria] += Number(r.monto)
  }
  return totals
}
