import { useEffect, useRef, useState, type RefObject } from 'react'
import { AnimatePresence, motion } from 'motion/react'
import { ScrollStage } from '../ScrollStage'
import { REACONDICIONADOS } from '../../data/reacondicionados'
import { eur } from '../../lib/precios'
import { cargarJson, rutaFrame, type ManifestSecuencia } from './datos'

const BASE = '/tienda/seq/'
const SIN_PASOS: { desde: number; hasta: number }[] = []
// La secuencia ocupa el 88 % del scroll; el resto se queda en el último fotograma para poder pulsar los equipos
const FIN_SECUENCIA = 0.88

/** Orden de carga: primero y último, luego cada 16, cada 8, cada 4... así siempre hay algo cerca que pintar. */
function ordenCarga(n: number) {
  const orden: number[] = [0, n - 1]
  const visto = new Set(orden)
  for (let paso = 16; paso >= 1; paso /= 2) {
    for (let i = 0; i < n; i += paso) if (!visto.has(i)) (visto.add(i), orden.push(i))
  }
  return orden
}

/** Encaje tipo "object-fit: cover": escala y desplazamiento de la imagen dentro del contenedor. */
function cubrir(w: number, h: number, iw: number, ih: number) {
  const s = Math.max(w / iw, h / ih)
  return { s, ox: (w - iw * s) / 2, oy: (h - ih * s) / 2 }
}

function Lienzo({ m, progreso, activo, onAbrir }: { m: ManifestSecuencia; progreso: RefObject<number>; activo: boolean; onAbrir: (id: string) => void }) {
  const caja = useRef<HTMLDivElement>(null)
  const lienzo = useRef<HTMLCanvasElement>(null)
  const imgs = useRef<(HTMLImageElement | null)[]>([])
  const finalHd = useRef<HTMLImageElement | null>(null)
  const [tam, setTam] = useState({ w: 0, h: 0 })
  const [alFinal, setAlFinal] = useState(false)
  const [alPrincipio, setAlPrincipio] = useState(true)
  const [cargados, setCargados] = useState(0)

  // Precarga progresiva de los fotogramas
  useEffect(() => {
    imgs.current = new Array(m.frames).fill(null)
    let cancelado = false
    const cola = ordenCarga(m.frames)
    let enVuelo = 0
    const siguiente = () => {
      while (!cancelado && enVuelo < 6 && cola.length) {
        const i = cola.shift()!
        const img = new Image()
        img.decoding = 'async'
        img.src = BASE + rutaFrame(m.pattern, i + 1)
        enVuelo++
        img.onload = () => {
          enVuelo--
          if (cancelado) return
          imgs.current[i] = img
          setCargados((c) => c + 1)
          siguiente()
        }
        img.onerror = () => {
          enVuelo--
          siguiente()
        }
      }
    }
    siguiente()
    const hd = new Image()
    hd.src = BASE + 'final_hd.webp'
    hd.onload = () => !cancelado && (finalHd.current = hd)
    return () => {
      cancelado = true
    }
  }, [m])

  // Tamaño del contenedor
  useEffect(() => {
    const el = caja.current
    if (!el) return
    const ro = new ResizeObserver(([e]) => setTam({ w: e.contentRect.width, h: e.contentRect.height }))
    ro.observe(el)
    return () => ro.disconnect()
  }, [])

  // Bucle de pintado: solo mientras la sección está en pantalla
  useEffect(() => {
    if (!activo) return
    const c = lienzo.current
    const ctx = c?.getContext('2d')
    if (!c || !ctx) return
    let raf = 0
    let suave = progreso.current ?? 0
    let ultimo = '' // no repintamos si no cambia el fotograma
    const pintar = () => {
      raf = requestAnimationFrame(pintar)
      suave += ((progreso.current ?? 0) - suave) * 0.15
      const pSeq = Math.min(1, suave / FIN_SECUENCIA)
      const objetivo = Math.round(pSeq * (m.frames - 1))
      // el fotograma cargado más cercano
      let elegido: HTMLImageElement | null = null
      for (let d = 0; d < m.frames && !elegido; d++) elegido = imgs.current[objetivo - d] ?? imgs.current[objetivo + d] ?? null
      if (pSeq >= 1 && finalHd.current) elegido = finalHd.current
      const clave = elegido ? elegido.src + c.width : ''
      if (elegido && clave !== ultimo) {
        const { s, ox, oy } = cubrir(c.width, c.height, elegido.naturalWidth, elegido.naturalHeight)
        ctx.drawImage(elegido, ox, oy, elegido.naturalWidth * s, elegido.naturalHeight * s)
        ultimo = clave
      }
      const fin = suave >= FIN_SECUENCIA - 0.01
      setAlFinal((v) => (v === fin ? v : fin))
      const ini = suave < 0.08
      setAlPrincipio((v) => (v === ini ? v : ini))
    }
    pintar()
    return () => cancelAnimationFrame(raf)
  }, [activo, m, progreso, tam, cargados])

  const dpr = Math.min(2, typeof devicePixelRatio === 'number' ? devicePixelRatio : 1)
  const { s, ox, oy } = cubrir(tam.w, tam.h, m.width, m.height)

  return (
    <div ref={caja} className="absolute inset-0 bg-ink">
      <canvas ref={lienzo} width={Math.round(tam.w * dpr)} height={Math.round(tam.h * dpr)} className="h-full w-full" aria-hidden="true" />
      <div className="pointer-events-none absolute inset-0 bg-gradient-to-b from-ink/50 via-transparent to-ink/60" />

      <AnimatePresence>
        {alPrincipio && (
          <motion.div key="ini" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="absolute inset-x-0 bottom-10 px-5 text-center">
            <p className="display text-[clamp(2rem,4.5vw,3.6rem)]">Pasa, que está abierto.</p>
            <p className="mt-2 text-bone/75">Baja despacio para entrar.</p>
          </motion.div>
        )}
      </AnimatePresence>

      {alFinal && (
        <>
          {m.hotspots.map((h) => {
            const r = REACONDICIONADOS.find((x) => x.id === h.id)
            if (!r) return null
            const x = ox + h.x * m.width * s
            const y = oy + h.y * m.height * s
            if (x < 24 || x > tam.w - 24 || y < 80 || y > tam.h - 24) return null
            return (
              <motion.button
                key={h.id}
                initial={{ opacity: 0, scale: 0.6 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ duration: 0.3 }}
                onClick={() => onAbrir(h.id)}
                className="group absolute -translate-x-1/2 -translate-y-1/2 p-3"
                style={{ left: x, top: y }}
                aria-label={`${r.modelo}, ${r.vendido ? 'vendido' : eur(r.precio)}`}
              >
                <span className={`block h-6 w-6 rounded-full border-2 ${r.vendido ? 'border-bone/50 bg-ink/60' : 'border-phos bg-phos/25'} shadow-[0_0_0_6px_rgb(3_6_4/0.35)] transition group-hover:scale-125`} />
                <span className="pointer-events-none absolute left-1/2 top-11 -translate-x-1/2 whitespace-nowrap rounded-md bg-ink/90 px-2.5 py-1 text-sm font-bold opacity-0 transition group-hover:opacity-100 group-focus-visible:opacity-100">
                  {r.apodo ?? r.modelo} · {r.vendido ? 'vendido' : eur(r.precio)}
                </span>
              </motion.button>
            )
          })}
          <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="absolute inset-x-0 bottom-6 px-5 text-center text-bone/80">
            Toca un equipo para ver su ficha.
          </motion.p>
        </>
      )}

      {cargados < 2 && <p className="absolute inset-0 grid place-items-center pixel text-xl text-phos/70">abriendo la tienda...</p>}
    </div>
  )
}

/** Recorrido por la tienda virtual: secuencia de renders de Blender que avanza con el scroll. */
export function RecorridoTienda({ onAbrir }: { onAbrir: (id: string) => void }) {
  const [m, setM] = useState<ManifestSecuencia | null | undefined>(undefined)
  useEffect(() => {
    cargarJson<ManifestSecuencia>(BASE + 'manifest.json').then(setM)
  }, [])
  if (m === null) return null // todavía no se han renderizado
  if (!m) return <div className="h-svh" />
  return (
    <ScrollStage pantallas={4} pasos={SIN_PASOS}>
      {(progreso, _paso, visible) => <Lienzo m={m} progreso={progreso} activo={visible} onAbrir={onAbrir} />}
    </ScrollStage>
  )
}
