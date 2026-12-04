import { lazy, Suspense, useEffect, useMemo, useState, type ReactNode } from 'react'
import { Link, useLocation, useNavigate } from 'react-router'
import { AnimatePresence, motion } from 'motion/react'
import { PageHero } from '../components/Fx'
import { CPChecker } from '../components/CPChecker'
import { Ticket } from '../components/precios/Ticket'
import {
  NOTAS_SINTOMA,
  OPCION_DE_PIEZA,
  PIEZA_DE_OPCION,
  PIEZAS_INCLUIDAS,
  alternarOpcion,
  sugerir,
  textoSintoma,
  tieneBateria,
  type EstadoPresupuesto,
} from '../components/precios/datos'
import { ModelBoundary, webglDisponible } from '../three/ModelBoundary'
import { PiezasFallback, type PiezaId } from '../components/precios/piezas'
import { useGafas } from '../hooks/useGafas'
import {
  CUOTA_MANTENIMIENTO,
  OPCIONES,
  RECOGIDA,
  SERVICIO_BASE,
  SINTOMAS,
  TIPOS_EQUIPO,
  calcularTotal,
  eur,
  type MetodoRecogida,
} from '../lib/precios'

const PartsShowcase = lazy(() => import('../three/PartsShowcase'))

const ICONO_EQUIPO: Record<string, ReactNode> = {
  portatil: <path d="M10 14h44v26H10zM4 44h56l-4 6H8z" />,
  torre: <path d="M20 6h24v52H20zM26 14h12M26 20h12M32 46a3 3 0 1 0 0 .1" />,
  aio: <path d="M6 8h52v34H6zM26 42l-4 12h20l-4-12M18 54h28" />,
  mac: <path d="M10 14h44v26H10zM4 44h56l-4 6H8zM32 22c2-4 6-4 6-4M28 27a6 6 0 1 0 10 0" />,
}

function Paso({ n, titulo, sub, children }: { n: number; titulo: string; sub?: string; children: ReactNode }) {
  return (
    <section className="border-t border-white/10 pt-8">
      <div className="mb-5">
        <p className="text-sm font-bold text-phos">Paso {n} de 4</p>
        <h2 className="mt-1 text-2xl font-bold md:text-3xl">{titulo}</h2>
        {sub && <p className="mt-1 text-bone/70">{sub}</p>}
      </div>
      {children}
    </section>
  )
}

function Check({ on }: { on: boolean }) {
  return (
    <span className={`grid h-7 w-7 shrink-0 place-items-center rounded-md border-2 transition ${on ? 'border-phos bg-phos text-ink' : 'border-white/30'}`} aria-hidden="true">
      {on && (
        <svg viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round">
          <path d="M3 8.5 6.5 12 13 4.5" />
        </svg>
      )}
    </span>
  )
}

export default function Precios() {
  const gafas = useGafas()
  const navigate = useNavigate()
  const loc = useLocation()
  const [tipo, setTipo] = useState<string>('portatil')
  const [sintomas, setSintomas] = useState<string[]>([])
  const [opciones, setOpciones] = useState<string[]>([])
  const [metodo, setMetodo] = useState<MetodoRecogida | null>(null)
  const [cp, setCp] = useState('')
  const [consultar, setConsultar] = useState(false)

  // Si vienen desde /precios#cuota, bajamos a la cuota
  useEffect(() => {
    if (loc.hash !== '#cuota') return
    const t = setTimeout(() => document.getElementById('cuota')?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 600)
    return () => clearTimeout(t)
  }, [loc.hash])

  // Las torres y los todo en uno no llevan batería
  useEffect(() => {
    if (!tieneBateria(tipo)) setOpciones((o) => o.filter((x) => x !== 'bateria'))
  }, [tipo])

  const toggleSintoma = (id: string) => {
    if (sintomas.includes(id)) {
      setSintomas(sintomas.filter((s) => s !== id))
      return
    }
    setSintomas([...sintomas, id])
    const s = SINTOMAS.find((x) => x.id === id)
    if (s) {
      setOpciones((o) => s.sugiere.filter((x) => x !== 'bateria' || tieneBateria(tipo)).reduce(sugerir, o))
    }
  }

  const { lineas, total, base, iva } = useMemo(() => calcularTotal(opciones, metodo), [opciones, metodo])

  const activas = useMemo(() => [...new Set(opciones.map((o) => PIEZA_DE_OPCION[o]).filter(Boolean))] as PiezaId[], [opciones])
  const elegirPieza = (id: PiezaId) => {
    const op = OPCION_DE_PIEZA[id]
    if (!op) return
    if (op === 'bateria' && !tieneBateria(tipo)) return
    // si ya hay una opción de esa pieza (p. ej. SSD 256), la quitamos; si no, añadimos la recomendada
    const existente = opciones.find((o) => PIEZA_DE_OPCION[o] === id)
    setOpciones(existente ? opciones.filter((o) => o !== existente) : alternarOpcion(opciones, op))
  }

  const irARecogida = () => {
    const estado: EstadoPresupuesto = { tipo, sintomas, opciones, cp: cp || undefined, metodo: metodo ?? undefined }
    navigate('/recogida', { state: estado })
  }

  const grupos: { id: string; titulo: string; nota?: string }[] = [
    { id: 'disco', titulo: 'Disco (SSD)', nota: 'Elige uno o ninguno. El disco viejo te lo devuelvo, o lo borro y te doy el certificado.' },
    { id: 'ram', titulo: 'Memoria RAM', nota: 'Se suma a la que ya tiene, si la placa lo permite.' },
    { id: 'bateria', titulo: 'Batería' },
    { id: 'extra', titulo: 'Extras' },
  ]

  const notas = sintomas.filter((s) => NOTAS_SINTOMA[s] && !(s === 'bateria' && !tieneBateria(tipo)))

  return (
    <>
      <PageHero eyebrow="Precios" title="Cuánto te va a costar" intro="Marca lo que le pasa y elige piezas; el ticket se va sumando solo." />

      {/* Escaparate 3D de piezas */}
      <section className="mx-auto max-w-6xl px-5">
        <div className="panel relative h-[340px] overflow-hidden md:h-[300px]">
          <div className="absolute inset-0" aria-hidden="true">
            {webglDisponible() ? (
              <ModelBoundary fallback={<PiezasFallback activas={activas} incluidas={PIEZAS_INCLUIDAS} />}>
                <Suspense fallback={<div className="grid h-full place-items-center pixel text-xl text-phos/60">sacando piezas del cajón_</div>}>
                  <PartsShowcase activas={activas} incluidas={PIEZAS_INCLUIDAS} onPick={elegirPieza} efectos={!gafas} />
                </Suspense>
              </ModelBoundary>
            ) : (
              <PiezasFallback activas={activas} incluidas={PIEZAS_INCLUIDAS} />
            )}
          </div>
          <p className="pointer-events-none absolute left-5 top-4 z-10 text-sm text-bone/65">
            Toca una pieza para añadirla. Las que brillan van en tu presupuesto.
          </p>
        </div>
      </section>

      {/* Calculadora */}
      <section className="mx-auto mt-12 grid max-w-6xl gap-12 px-5 lg:grid-cols-[1fr_390px]">
        <div className="grid gap-12">
          <Paso n={1} titulo="¿Qué equipo es?">
            <fieldset>
              <legend className="sr-only">Tipo de equipo</legend>
              <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
                {TIPOS_EQUIPO.map((t) => {
                  const on = tipo === t.id
                  return (
                    <label key={t.id} className={`panel flex cursor-pointer flex-col items-center gap-3 p-5 text-center transition ${on ? 'border-phos ring-1 ring-phos' : 'opacity-80 hover:opacity-100'}`}>
                      <input type="radio" name="tipo" value={t.id} checked={on} onChange={() => setTipo(t.id)} className="sr-only" />
                      <svg viewBox="0 0 64 64" className={`relative z-10 h-14 w-14 ${on ? 'text-phos' : 'text-bone/70'}`} fill="none" stroke="currentColor" strokeWidth="3" strokeLinejoin="round" strokeLinecap="round" aria-hidden="true">
                        {ICONO_EQUIPO[t.id]}
                      </svg>
                      <span className="relative z-10 font-bold">{t.nombre}</span>
                      {on && <span className="text-sm text-phos">Elegido</span>}
                    </label>
                  )
                })}
              </div>
            </fieldset>
          </Paso>

          <Paso n={2} titulo="¿Qué le pasa?" sub="Marca todo lo que te suene.">
            <div className="grid gap-3 md:grid-cols-2">
              {SINTOMAS.map((s) => {
                const on = sintomas.includes(s.id)
                return (
                  <label key={s.id} className={`flex cursor-pointer items-center gap-4 rounded-lg border p-4 text-lg transition ${on ? 'border-phos bg-phos/10' : 'border-white/15 hover:border-white/35'}`}>
                    <input type="checkbox" checked={on} onChange={() => toggleSintoma(s.id)} className="sr-only" />
                    <Check on={on} />
                    <span>{textoSintoma(s.id)}</span>
                  </label>
                )
              })}
            </div>
            <AnimatePresence>
              {notas.length > 0 && (
                <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: 'auto' }} exit={{ opacity: 0, height: 0 }} className="overflow-hidden">
                  <div className="scanlines relative mt-5 rounded-md border border-phos/30 bg-ink-2 p-5">
                    <p className="pixel mb-2 text-2xl text-phos">&gt; diagnóstico_previo.txt</p>
                    <ul className="grid gap-2 text-bone/85" aria-live="polite">
                      {notas.map((s) => (
                        <motion.li key={s} initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }}>
                          <strong>{textoSintoma(s)}</strong>: {NOTAS_SINTOMA[s]}
                        </motion.li>
                      ))}
                    </ul>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </Paso>

          <Paso n={3} titulo="Piezas" sub={`La renovación (${eur(SERVICIO_BASE.precio)}) ya incluye limpieza, pasta térmica, Linux y el trasplante de tus archivos.`}>
            <div className="grid gap-8">
              {grupos.map((g) => {
                const ops = OPCIONES.filter((o) => o.grupo === g.id)
                const sinBateria = g.id === 'bateria' && !tieneBateria(tipo)
                return (
                  <div key={g.id}>
                    <h3 className="mb-1 text-lg font-bold">{g.titulo}</h3>
                    {g.nota && <p className="hint mb-3 !mt-0">{g.nota}</p>}
                    {sinBateria && <p className="hint mb-3 !mt-0">Las torres y los todo en uno no llevan batería.</p>}
                    <div className="grid gap-3 md:grid-cols-3">
                      {ops.map((o) => {
                        const on = opciones.includes(o.id)
                        const off = o.id === 'bateria' && sinBateria
                        return (
                          <button
                            key={o.id}
                            type="button"
                            aria-pressed={on}
                            disabled={off}
                            onClick={() => setOpciones(alternarOpcion(opciones, o.id))}
                            className={`group relative flex flex-col items-start gap-2 overflow-hidden rounded-lg border p-5 text-left transition disabled:cursor-not-allowed disabled:opacity-35 ${on ? 'border-phos bg-phos/10' : 'border-white/15 hover:border-white/35'}`}
                          >
                            <span className="flex w-full items-center justify-between gap-2">
                              <span className="text-lg font-bold">{o.nombre}</span>
                              <Check on={on} />
                            </span>
                            <span className="text-sm text-bone/70">{o.detalle}</span>
                            <span className={`display mt-auto text-2xl ${on ? 'text-phos' : ''}`}>{o.precio === 0 ? 'Gratis' : `+${eur(o.precio)}`}</span>
                          </button>
                        )
                      })}
                    </div>
                  </div>
                )
              })}
            </div>
          </Paso>

          <Paso n={4} titulo="¿Cómo llega al taller?" sub="Pon tu código postal y te digo si va la bici o la caja.">
            <div className="grid gap-6 md:grid-cols-[1fr_1.2fr]">
              <CPChecker
                valorInicial={cp}
                onResultado={(r) => {
                  if (!r.valido) return
                  setCp(r.cp)
                  setConsultar(r.metodo === 'consultar')
                  setMetodo(r.metodo === 'consultar' ? null : r.metodo)
                }}
              />
              <fieldset className="grid gap-3">
                <legend className="label">O elige tú</legend>
                {(Object.keys(RECOGIDA) as MetodoRecogida[]).map((m) => {
                  const on = metodo === m
                  return (
                    <label key={m} className={`flex cursor-pointer items-start gap-4 rounded-lg border p-4 transition ${on ? 'border-phos bg-phos/10' : 'border-white/15 hover:border-white/35'}`}>
                      <input type="radio" name="metodo" checked={on} onChange={() => setMetodo(m)} className="sr-only" />
                      <span className={`mt-1 grid h-6 w-6 shrink-0 place-items-center rounded-full border-2 ${on ? 'border-phos' : 'border-white/30'}`} aria-hidden="true">
                        {on && <span className="h-3 w-3 rounded-full bg-phos" />}
                      </span>
                      <span className="flex-1">
                        <span className="flex flex-wrap items-baseline justify-between gap-2">
                          <span className="font-bold">{RECOGIDA[m].nombre}</span>
                          <span className="font-mono text-phos">{RECOGIDA[m].precio === 0 ? 'Gratis' : eur(RECOGIDA[m].precio)}</span>
                        </span>
                        <span className="mt-1 block text-sm text-bone/70">{RECOGIDA[m].detalle}</span>
                      </span>
                    </label>
                  )
                })}
                {consultar && <p className="hint text-amber">Para islas, Ceuta y Melilla te digo el precio del envío aparte.</p>}
              </fieldset>
            </div>
          </Paso>
        </div>

        {/* Ticket pegajoso */}
        <aside className="lg:sticky lg:top-28 lg:self-start">
          <div className="-rotate-1 transition hover:rotate-0">
            <Ticket lineas={lineas} base={base} iva={iva} total={total} numero={String(1000 + lineas.length * 37 + Math.round(total)).slice(-4)} />
          </div>
          <button onClick={irARecogida} className="btn btn-phos mt-6 w-full justify-center text-lg">
            Pedir recogida con este presupuesto
          </button>
          <p className="hint text-center">Precio orientativo. Te confirmo el final después de revisarlo, antes de tocar nada.</p>
        </aside>
      </section>

      {/* Barra inferior en móvil */}
      <div className="fixed inset-x-3 bottom-3 z-30 lg:hidden">
        <div className="panel flex items-center justify-between gap-3 py-3 pl-5 pr-3 shadow-xl">
          <span className="relative z-10">
            <span className="block text-sm text-bone/65">Total estimado</span>
            <motion.span key={total} initial={{ y: 8, opacity: 0 }} animate={{ y: 0, opacity: 1 }} className="display block text-3xl text-phos">
              {eur(total)}
            </motion.span>
          </span>
          <button onClick={irARecogida} className="btn btn-phos relative z-10 !px-4">Pedir recogida</button>
        </div>
      </div>

      {/* Arreglar o comprar */}
      <section className="mx-auto mt-28 max-w-4xl px-5">
        <h2 className="text-3xl font-bold">Arreglarlo o comprar otro</h2>
        <div className="mt-8 grid gap-6">
          {[
            { t: 'Tu presupuesto en Reboot', v: total, c: 'bg-phos', nota: 'Con tus fotos y programas dentro.' },
            { t: 'Un portátil nuevo normalito', v: 600, c: 'bg-white/25', nota: 'Vacío, y toca configurarlo todo otra vez.' },
          ].map((b) => (
            <div key={b.t}>
              <div className="mb-2 flex flex-wrap items-baseline justify-between gap-2">
                <span className="text-lg font-bold">{b.t}</span>
                <span className="display text-3xl">{eur(b.v)}</span>
              </div>
              <div className="h-4 overflow-hidden rounded-sm bg-white/5">
                <motion.div
                  className={`h-full ${b.c}`}
                  initial={{ width: 0 }}
                  whileInView={{ width: `${Math.min(100, (b.v / 600) * 100)}%` }}
                  viewport={{ once: true }}
                  transition={{ duration: 0.8, ease: 'easeOut' }}
                />
              </div>
              <p className="hint">{b.nota}</p>
            </div>
          ))}
          <p className="text-lg">Te ahorras unos <strong>{eur(Math.max(0, 600 - total))}</strong>.</p>
        </div>
      </section>

      {/* Cuota */}
      <section id="cuota" className="mx-auto mt-20 max-w-6xl scroll-mt-28 px-5">
        <div className="panel grid gap-10 p-8 md:grid-cols-[1fr_1.1fr] md:p-12">
          <div>
            <p className="eyebrow">Mantenimiento</p>
            <h2 className="display mt-3 text-4xl md:text-5xl">{CUOTA_MANTENIMIENTO.nombre}</h2>
            <p className="mt-5 flex items-baseline gap-2">
              <span className="display text-6xl text-phos">{CUOTA_MANTENIMIENTO.precio}&nbsp;€</span>
              <span className="text-xl text-bone/70">al mes</span>
            </p>
            <p className="mt-4 text-lg text-bone/80">Son {CUOTA_MANTENIMIENTO.precio} € al mes y te das de baja cuando quieras.</p>
            <Link to="/contacto" className="btn btn-phos mt-7">Apuntarme</Link>
          </div>
          <div>
            <p className="mb-3 font-bold">Qué incluye</p>
            <ul className="grid gap-3 text-lg">
              {CUOTA_MANTENIMIENTO.incluye.map((x) => (
                <li key={x} className="flex items-start gap-3 border-b border-white/10 pb-3">
                  <Check on />
                  <span>{x}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </section>

      {/* Nota honesta */}
      <section className="mx-auto mt-16 max-w-3xl px-5">
        <p className="border-l-4 border-phos pl-5 text-lg leading-relaxed text-bone/85">
          El precio de esta página es una estimación. Cuando el ordenador llega al taller lo reviso y te confirmo el precio final <strong>antes de tocar nada</strong>. Si no te convence, te lo devuelvo tal cual y solo pagas el envío (si me lo traes tú, no pagas nada). Todos los precios llevan el IVA incluido.
        </p>
      </section>
    </>
  )
}
