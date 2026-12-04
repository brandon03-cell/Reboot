import { useEffect, useRef } from 'react'

const g = (x: number, m: number, s: number) => Math.exp(-((x - m) ** 2) / (2 * s * s))

/** Forma de un latido (onda P, complejo QRS y onda T) para una fase 0..1 */
function latido(f: number) {
  return 0.12 * g(f, 0.12, 0.025) - 0.18 * g(f, 0.235, 0.009) + 1 * g(f, 0.26, 0.011) - 0.32 * g(f, 0.29, 0.011) + 0.26 * g(f, 0.5, 0.045)
}

/**
 * Monitor cardiaco: cuanto más avanzado el pedido (vida 0..1), más fuerte y rápido late.
 * Barrido de izquierda a derecha como en los monitores de hospital.
 */
export function Ecg({ vida, animar = true, className = '' }: { vida: number; animar?: boolean; className?: string }) {
  const ref = useRef<HTMLCanvasElement>(null)
  const vidaRef = useRef(vida)
  vidaRef.current = vida

  useEffect(() => {
    const c = ref.current
    if (!c) return
    const ctx = c.getContext('2d')!
    let w = 0
    let h = 0
    let buf: Float32Array = new Float32Array(0)
    const dpr = Math.min(2, devicePixelRatio || 1)
    const medir = () => {
      w = Math.max(1, Math.floor(c.clientWidth))
      h = Math.max(1, Math.floor(c.clientHeight))
      c.width = w * dpr
      c.height = h * dpr
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
      buf = new Float32Array(w).fill(NaN)
    }
    medir()
    const ro = new ResizeObserver(medir)
    ro.observe(c)

    const valor = (t: number) => {
      const v = vidaRef.current
      const bpm = 28 + 50 * v
      const amp = 0.12 + 0.88 * v
      const fase = (t * bpm) / 60
      const ruido = (Math.sin(t * 37) + Math.sin(t * 91.3)) * 0.012 * (1.2 - v)
      return latido(fase - Math.floor(fase)) * amp + ruido
    }

    const pintar = (cursor: number) => {
      ctx.clearRect(0, 0, w, h)
      // cuadrícula
      ctx.strokeStyle = 'rgba(61,255,122,0.07)'
      ctx.lineWidth = 1
      for (let x = 0; x < w; x += 24) {
        ctx.beginPath()
        ctx.moveTo(x + 0.5, 0)
        ctx.lineTo(x + 0.5, h)
        ctx.stroke()
      }
      for (let y = 0; y < h; y += 24) {
        ctx.beginPath()
        ctx.moveTo(0, y + 0.5)
        ctx.lineTo(w, y + 0.5)
        ctx.stroke()
      }
      // trazo
      const base = h * 0.62
      const esc = h * 0.5
      ctx.strokeStyle = '#3dff7a'
      ctx.lineWidth = 2.2
      ctx.shadowColor = '#3dff7a'
      ctx.shadowBlur = 10
      ctx.lineJoin = 'round'
      ctx.beginPath()
      let dentro = false
      for (let x = 0; x < w; x++) {
        const v = buf[x]
        // hueco delante del cursor
        if (Number.isNaN(v) || (x > cursor && x < cursor + 18)) {
          dentro = false
          continue
        }
        const y = base - v * esc
        if (!dentro) ctx.moveTo(x, y)
        else ctx.lineTo(x, y)
        dentro = true
      }
      ctx.stroke()
      // punto brillante del cursor
      const vy = buf[Math.max(0, Math.min(w - 1, Math.floor(cursor)))]
      if (!Number.isNaN(vy)) {
        ctx.fillStyle = '#e9f7ee'
        ctx.beginPath()
        ctx.arc(cursor, base - vy * esc, 3.2, 0, Math.PI * 2)
        ctx.fill()
      }
      ctx.shadowBlur = 0
    }

    if (!animar) {
      // Dibujo estático: varios latidos de muestra
      for (let x = 0; x < w; x++) buf[x] = valor(x / 140)
      pintar(-100)
      return () => ro.disconnect()
    }

    let raf = 0
    let ultimo = performance.now()
    let cursor = 0
    let t = 0
    const vel = 150 // px por segundo
    const bucle = (ahora: number) => {
      const dt = Math.min(0.05, (ahora - ultimo) / 1000)
      ultimo = ahora
      const pasos = vel * dt
      for (let i = 0; i < pasos; i++) {
        t += 1 / vel
        cursor = (cursor + 1) % w
        buf[Math.floor(cursor)] = valor(t)
      }
      pintar(cursor)
      raf = requestAnimationFrame(bucle)
    }
    raf = requestAnimationFrame(bucle)
    return () => {
      cancelAnimationFrame(raf)
      ro.disconnect()
    }
  }, [animar])

  return <canvas ref={ref} className={`block h-full w-full ${className}`} aria-hidden="true" />
}
