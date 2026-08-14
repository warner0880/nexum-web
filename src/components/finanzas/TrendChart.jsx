import { useRef, useState } from 'react'
import { formatCOP, formatDateShort } from '../../lib/finanzasUtils'

const COLOR_INGRESOS = '#0ca30c'
const COLOR_GASTOS = '#d03b3b'
const WIDTH = 640
const HEIGHT = 220
const PAD_LEFT = 8
const PAD_RIGHT = 8
const PAD_TOP = 16
const PAD_BOTTOM = 28

export default function TrendChart({ series }) {
  const [hover, setHover] = useState(null)
  const containerRef = useRef(null)

  const max = Math.max(1, ...series.map((d) => Math.max(d.ingresos, d.gastos)))
  const plotW = WIDTH - PAD_LEFT - PAD_RIGHT
  const plotH = HEIGHT - PAD_TOP - PAD_BOTTOM
  const groupW = plotW / series.length
  const barW = Math.max(4, groupW * 0.32)
  const gap = 2

  const yFor = (v) => PAD_TOP + plotH - (v / max) * plotH
  const gridSteps = [0, 0.25, 0.5, 0.75, 1]

  const showTooltip = (e, label, value, color) => {
    const rect = containerRef.current.getBoundingClientRect()
    setHover({
      x: e.clientX - rect.left,
      y: e.clientY - rect.top,
      label,
      value,
      color,
    })
  }

  return (
    <div ref={containerRef} className="relative bg-navy-light/50 border border-white/10 rounded-2xl p-5">
      <div className="flex items-center justify-between mb-3">
        <p className="text-sm font-medium text-white/80">Últimos {series.length} días</p>
        <div className="flex items-center gap-4 text-xs text-white/60">
          <span className="flex items-center gap-1.5">
            <span className="inline-block w-2.5 h-2.5 rounded-sm" style={{ background: COLOR_INGRESOS }} />
            Ingresos
          </span>
          <span className="flex items-center gap-1.5">
            <span className="inline-block w-2.5 h-2.5 rounded-sm" style={{ background: COLOR_GASTOS }} />
            Gastos
          </span>
        </div>
      </div>

      <svg viewBox={`0 0 ${WIDTH} ${HEIGHT}`} className="w-full h-auto" onMouseLeave={() => setHover(null)}>
        {gridSteps.map((s) => (
          <line
            key={s}
            x1={PAD_LEFT}
            x2={WIDTH - PAD_RIGHT}
            y1={PAD_TOP + plotH * (1 - s)}
            y2={PAD_TOP + plotH * (1 - s)}
            stroke="rgba(255,255,255,0.08)"
            strokeWidth="1"
          />
        ))}
        <line
          x1={PAD_LEFT}
          x2={WIDTH - PAD_RIGHT}
          y1={PAD_TOP + plotH}
          y2={PAD_TOP + plotH}
          stroke="rgba(255,255,255,0.25)"
          strokeWidth="1"
        />

        {series.map((d, i) => {
          const groupX = PAD_LEFT + i * groupW + groupW / 2
          const hIngresos = (d.ingresos / max) * plotH
          const hGastos = (d.gastos / max) * plotH
          const showLabel = series.length <= 10 || i % 2 === 0

          return (
            <g key={d.fecha}>
              <rect
                x={groupX - gap / 2 - barW}
                y={yFor(d.ingresos)}
                width={barW}
                height={Math.max(1, hIngresos)}
                rx={2}
                fill={COLOR_INGRESOS}
                onMouseMove={(e) => showTooltip(e, `${formatDateShort(d.fecha)} · Ingresos`, d.ingresos, COLOR_INGRESOS)}
              />
              <rect
                x={groupX + gap / 2}
                y={yFor(d.gastos)}
                width={barW}
                height={Math.max(1, hGastos)}
                rx={2}
                fill={COLOR_GASTOS}
                onMouseMove={(e) => showTooltip(e, `${formatDateShort(d.fecha)} · Gastos`, d.gastos, COLOR_GASTOS)}
              />
              {showLabel && (
                <text
                  x={groupX}
                  y={HEIGHT - 8}
                  textAnchor="middle"
                  fontSize="9"
                  fill="rgba(255,255,255,0.45)"
                >
                  {formatDateShort(d.fecha)}
                </text>
              )}
            </g>
          )
        })}
      </svg>

      {hover && (
        <div
          className="pointer-events-none absolute z-10 rounded-lg bg-navy-dark border border-white/15 px-2.5 py-1.5 text-xs text-white shadow-xl"
          style={{ left: hover.x + 12, top: hover.y - 12 }}
        >
          <p className="text-white/60 mb-0.5">{hover.label}</p>
          <p className="font-semibold" style={{ color: hover.color }}>
            {formatCOP(hover.value)}
          </p>
        </div>
      )}
    </div>
  )
}
