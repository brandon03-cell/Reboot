import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, useSearchParams } from 'react-router'
import { AnimatePresence, motion } from 'motion/react'
import { PageHero } from '../components/Fx'
import { Ecg } from '../components/seguimiento/Ecg'
import { consultarPedido, ESTADOS, MODO_DEMO, type Seguimiento as TSeguimiento } from '../lib/api'
import { TIPOS_EQUIPO } from '../lib/precios'
import { useMovimiento } from '../hooks/useGafas'
import { CONTACTO } from '../lib/contacto'

const METODOS: Record<string, string> = {
  local: 'Recogida local en bici',
  mensajeria: 'Mensajería',
  taller: 'Entregado en el taller',
  consultar: 'Envío especial',
}

const fecha = (s: string) => new Date(s).toLocaleString('es-ES', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })

function Monitor({ p, refresco }: { p: TSeguimiento; refresco: boolean }) {
  const mov = useMovimiento()
  const idx = Math.max(0, ESTADOS.findIndex((e) => e.id === p.estado))
  const vida = idx / (ESTADOS.length - 1)
  const estado = ESTADOS[idx]
  const bpm = Math.round(28 + 50 * vida)
  const equipo = TIPOS_EQUIPO.find((t) => t.id === p.tipo_equipo)?.nombre ?? p.tipo_equipo

  return (
    <motion.div initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }} className="grid gap-6 lg:grid-cols-[1.5fr_1fr]">
      {/* Monitor */}
      <div className="scanlines relative overflow-hidden rounded-md border border-phos/30 bg-[#020703]">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-phos/20 px-5 py-3 font-mono text-xs uppercase tracking-widest text-phos/80">
          <span>Reboot, planta de recuperación</span>
          {refresco && (
            <span className="flex items-center gap-2">
              <span className={`h-2 w-2 rounded-full bg-phos ${mov ? 'animate-pulse' : ''}`} aria-hidden="true" />
              Se actualiza solo
            </span>
          )}
        </div>
        <div className="grid gap-4 p-5 md:grid-cols-[1fr_auto]">
          <div className="crt-flicker grid gap-1 font-mono text-sm text-bone/85">
            <p><span className="text-phos/70">PACIENTE ·</span> {p.marca_modelo || equipo}</p>
            <p><span className="text-phos/70">TITULAR ··</span> {p.nombre}</p>
            <p><span className="text-phos/70">INGRESO ··</span> {fecha(p.created_at)}</p>
            <p><span className="text-phos/70">TRASLADO ·</span> {METODOS[p.metodo] ?? p.metodo}</p>
            <p><span className="text-phos/70">CÓDIGO ···</span> {p.codigo}</p>
          </div>
          <div className="text-right" aria-label={`Constantes: ${bpm} pulsaciones por minuto`}>
            <p className="pixel text-7xl leading-none text-phos text-glow">{bpm}</p>
            <p className="font-mono text-xs text-phos/70">♥ BPM</p>
          </div>
        </div>
        <div className="h-44 px-2 md:h-56">
          <Ecg vida={vida} animar={mov} />
        </div>
        <div className="border-t border-phos/20 p-5 md:p-7">
          <p className="font-mono text-xs uppercase tracking-widest text-phos/80">Estado actual, {idx + 1} de {ESTADOS.length}</p>
          <AnimatePresence mode="wait">
            <motion.div key={estado.id} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}>
              <h2 className="display mt-2 text-5xl text-bone md:text-6xl">{estado.titulo}</h2>
              <p className="mt-3 text-xl text-bone/80">{estado.chiste}</p>
            </motion.div>
          </AnimatePresence>
          <div className="mt-5 h-2 overflow-hidden rounded-full bg-white/10" role="progressbar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(vida * 100)} aria-label="Progreso de la reparación">
            <motion.div className="h-full bg-phos shadow-[0_0_14px_rgb(61_255_122)]" initial={{ width: 0 }} animate={{ width: `${Math.max(4, vida * 100)}%` }} transition={{ duration: 1.2, ease: [0.16, 1, 0.3, 1] }} />
          </div>
        </div>
      </div>

      {/* Historial */}
      <div className="panel p-6 md:p-8">
        <div>
          <h2 className="mb-5 text-xl font-bold">Historia clínica</h2>
          <ol className="relative grid gap-0">
            {ESTADOS.map((e, i) => {
              const ev = p.eventos.find((x) => x.estado === e.id)
              const hecho = i < idx
              const ahora = i === idx
              return (
                <li key={e.id} className="relative flex gap-4 pb-5 last:pb-0" aria-current={ahora ? 'step' : undefined}>
                  {i < ESTADOS.length - 1 && <span className={`absolute left-[15px] top-8 h-[calc(100%-1.75rem)] w-0.5 ${hecho ? 'bg-phos' : 'bg-white/12'}`} aria-hidden="true" />}
                  <span
                    className={`relative z-10 grid h-8 w-8 shrink-0 place-items-center rounded-full border-2 text-sm font-bold ${hecho ? 'border-phos bg-phos text-ink' : ahora ? 'border-phos bg-phos/15 text-phos' : 'border-white/20 text-bone/40'}`}
                    aria-hidden="true"
                  >
                    {hecho ? (
                      <svg viewBox="0 0 16 16" width="14" height="14" fill="none" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round"><path d="M3 8.5 6.5 12 13 4.5" /></svg>
                    ) : ahora ? (
                      <span className="h-2.5 w-2.5 rounded-full bg-phos" />
                    ) : (
                      i + 1
                    )}
                  </span>
                  <div className="pt-0.5">
                    <p className={`font-bold ${ahora ? 'text-phos' : hecho ? 'text-bone' : 'text-bone/45'}`}>
                      {e.titulo}
                      <span className="sr-only">{hecho ? ' (hecho)' : ahora ? ' (ahora)' : ' (pendiente)'}</span>
                    </p>
                    <p className="font-mono text-xs text-bone/55">{ev ? fecha(ev.fecha) : ahora ? 'ahora mismo' : 'pendiente'}</p>
                    {ev?.nota && <p className="mt-1 text-sm text-bone/75">{ev.nota}</p>}
                  </div>
                </li>
              )
            })}
          </ol>
        </div>
      </div>
    </motion.div>
  )
}

export default function Seguimiento() {
  const [params, setParams] = useSearchParams()
  const [codigo, setCodigo] = useState(params.get('codigo') ?? '')
  const [email, setEmail] = useState(params.get('email') ?? '')
  const [cargando, setCargando] = useState(false)
  const [resultado, setResultado] = useState<TSeguimiento | null>(null)
  const [noEncontrado, setNoEncontrado] = useState(false)
  const [error, setError] = useState('')
  const consulta = useRef<{ c: string; e: string } | null>(null)

  const buscar = useCallback(async (c: string, e: string, silencioso = false) => {
    if (!silencioso) {
      setCargando(true)
      setNoEncontrado(false)
      setError('')
    }
    try {
      const r = await consultarPedido(c, e)
      setResultado(r)
      setNoEncontrado(!r)
      consulta.current = r ? { c, e } : null
    } catch (err) {
      console.error(err)
      if (!silencioso) setError('No he podido conectar. Prueba otra vez en un momento.')
    } finally {
      if (!silencioso) setCargando(false)
    }
  }, [])

  // Si llegan con ?codigo=...&email=..., buscamos directamente
  useEffect(() => {
    const c = params.get('codigo')
    const e = params.get('email')
    if (c && (e || c.toUpperCase() === 'RB-DEMO')) buscar(c, e ?? 'demo@reboot')
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  // En modo demo el pedido avanza solo: refrescamos cada 20 s
  useEffect(() => {
    if (!resultado || !(resultado.demo || MODO_DEMO)) return
    const id = setInterval(() => consulta.current && buscar(consulta.current.c, consulta.current.e, true), 20000)
    return () => clearInterval(id)
  }, [resultado, buscar])

  const enviar = (ev: React.FormEvent) => {
    ev.preventDefault()
    const c = codigo.trim().toUpperCase()
    const esDemo = c === 'RB-DEMO'
    if (!/^RB-[A-Z0-9]{4,6}$/.test(c)) {
      setError('El código tiene esta pinta: RB-7K2QX. Lo tienes en el email de confirmación.')
      return
    }
    if (!esDemo && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email.trim())) {
      setError('Pon el mismo email que usaste al pedir la recogida.')
      return
    }
    setParams({ codigo: c, ...(email.trim() ? { email: email.trim() } : {}) }, { replace: true })
    buscar(c, email.trim() || 'demo@reboot')
  }

  return (
    <>
      <PageHero
        eyebrow="Seguimiento"
        title="¿Cómo va|mi paciente?"
        intro="Pon tu código y tu correo y mira por dónde va."
      />
      <section className="mx-auto max-w-6xl px-5">
        <form onSubmit={enviar} noValidate className="panel p-6 md:p-8">
          <div className="grid items-end gap-5 md:grid-cols-[1fr_1.4fr_auto]">
            <div>
              <label htmlFor="codigo" className="label">Código de seguimiento</label>
              <input
                id="codigo"
                className="field pixel text-3xl uppercase tracking-[0.15em]"
                placeholder="RB-XXXXX"
                value={codigo}
                onChange={(e) => setCodigo(e.target.value.toUpperCase())}
                autoComplete="off"
                maxLength={9}
                aria-describedby="seg-hint"
              />
            </div>
            <div>
              <label htmlFor="email-seg" className="label">Email</label>
              <input id="email-seg" type="email" className="field" autoComplete="email" placeholder="el que usaste al pedirlo" value={email} onChange={(e) => setEmail(e.target.value)} />
            </div>
            <button type="submit" disabled={cargando} className="btn btn-phos justify-center text-lg disabled:opacity-60">
              {cargando ? 'Buscando...' : 'Ver cómo va'}
            </button>
          </div>
          <p id="seg-hint" className="hint mt-4">
            Para ver un ejemplo, prueba con{' '}
            <button
              type="button"
              className="font-mono font-bold text-phos underline underline-offset-4"
              onClick={() => {
                setCodigo('RB-DEMO')
                setError('')
                setParams({ codigo: 'RB-DEMO' }, { replace: true })
                buscar('RB-DEMO', email.trim() || 'demo@reboot')
              }}
            >
              RB-DEMO
            </button>{' '}
            y cualquier email.
          </p>
          {error && <p className="mt-4 font-semibold text-amber" role="alert">{error}</p>}
        </form>

        <div className="mt-10" aria-live="polite">
          {cargando && !resultado && (
            <div className="grid h-60 place-items-center">
              <p className="pixel text-3xl text-phos caret">buscando en la planta</p>
            </div>
          )}
          {noEncontrado && !cargando && (
            <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="panel border-amber/40 p-8 md:p-10">
              <p className="pixel text-5xl text-amber">404</p>
              <h2 className="mt-3 text-3xl font-bold">No encuentro ese pedido</h2>
              <p className="mt-3 max-w-xl text-lg text-bone/80">
                Revisa el código (empieza por RB-) y que el email sea el mismo que usaste al pedir la recogida. Si sigue sin salir, llámame al {CONTACTO.telefono} y lo busco a mano.
              </p>
              <Link to="/recogida" className="btn btn-ghost mt-8">¿Aún no has pedido la recogida?</Link>
            </motion.div>
          )}
          {resultado && <Monitor p={resultado} refresco={!!(resultado.demo || MODO_DEMO)} />}
          {resultado?.demo && (
            <p className="hint mt-4">
              {resultado.codigo === 'RB-DEMO' ? 'Es un pedido de ejemplo.' : 'Modo demo: tu pedido avanza una fase cada 40 segundos para que veas cómo funciona.'}
            </p>
          )}
        </div>
      </section>
    </>
  )
}
