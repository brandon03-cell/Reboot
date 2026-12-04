import { useEffect, useMemo, useRef, useState, type ReactNode } from 'react'
import { Link, useLocation } from 'react-router'
import { AnimatePresence, motion } from 'motion/react'
import { PageHero } from '../components/Fx'
import { CPChecker } from '../components/CPChecker'
import { BarraPasos } from '../components/recogida/BarraPasos'
import { Ticket } from '../components/precios/Ticket'
import { alternarOpcion, nombreOpcion, sugerir, tieneBateria, textoSintoma, type EstadoPresupuesto } from '../components/precios/datos'
import { OPCIONES, RECOGIDA, SINTOMAS, TIPOS_EQUIPO, calcularTotal, eur } from '../lib/precios'
import { analizarCP, type ResultadoCP } from '../lib/codigoPostal'
import { crearPedido, MODO_DEMO } from '../lib/api'
import { CONTACTO } from '../lib/contacto'

const PASOS = ['Tu equipo', 'Dónde', 'Cuándo', 'Tus datos', 'Resumen']
type Metodo = 'local' | 'mensajeria' | 'taller' | 'consultar'

const iso = (d: Date) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
function siguienteLaborable() {
  const d = new Date()
  d.setDate(d.getDate() + 1)
  while (d.getDay() === 0 || d.getDay() === 6) d.setDate(d.getDate() + 1)
  return iso(d)
}
const esFinde = (s: string) => {
  const d = new Date(s + 'T12:00:00').getDay()
  return d === 0 || d === 6
}
const fechaBonita = (s: string) => new Date(s + 'T12:00:00').toLocaleDateString('es-ES', { weekday: 'long', day: 'numeric', month: 'long' })

function Campo({ id, label, error, hint, children }: { id: string; label: string; error?: string; hint?: string; children: ReactNode }) {
  return (
    <div>
      <label htmlFor={id} className="label">{label}</label>
      {children}
      {hint && !error && <p id={`${id}-hint`} className="hint">{hint}</p>}
      {error && (
        <p id={`${id}-error`} className="mt-2 font-semibold text-amber" role="alert">
          {error}
        </p>
      )}
    </div>
  )
}

function Chip({ on, onClick, children, disabled }: { on: boolean; onClick: () => void; children: ReactNode; disabled?: boolean }) {
  return (
    <button
      type="button"
      aria-pressed={on}
      disabled={disabled}
      onClick={onClick}
      className={`rounded-md border px-4 py-2.5 text-left transition disabled:opacity-35 ${on ? 'border-phos bg-phos/15 font-semibold text-bone' : 'border-white/15 text-bone/80 hover:border-white/35'}`}
    >
      {children}
    </button>
  )
}

export default function Recogida() {
  const loc = useLocation()
  const previo = (loc.state ?? {}) as EstadoPresupuesto

  const [paso, setPaso] = useState(0)
  const [max, setMax] = useState(0)
  const [errores, setErrores] = useState<Record<string, string>>({})

  const [tipo, setTipo] = useState(previo.tipo ?? '')
  const [marca, setMarca] = useState('')
  const [sintomas, setSintomas] = useState<string[]>(previo.sintomas ?? [])
  const [opciones, setOpciones] = useState<string[]>(previo.opciones ?? [])
  const [cp, setCp] = useState(previo.cp ?? '')
  const [resCP, setResCP] = useState<ResultadoCP | null>(() => (previo.cp ? analizarCP(previo.cp) : null))
  const [alTaller, setAlTaller] = useState(previo.metodo === 'taller')
  const [fecha, setFecha] = useState('')
  const [franja, setFranja] = useState('')
  const [nombre, setNombre] = useState('')
  const [email, setEmail] = useState('')
  const [telefono, setTelefono] = useState('')
  const [direccion, setDireccion] = useState('')
  const [notas, setNotas] = useState('')
  const [rgpd, setRgpd] = useState(false)

  const [enviando, setEnviando] = useState(false)
  const [errorEnvio, setErrorEnvio] = useState('')
  const [codigo, setCodigo] = useState('')
  const [copiado, setCopiado] = useState(false)

  const titulo = useRef<HTMLHeadingElement>(null)
  // Solo movemos el foco cuando CAMBIA el paso (comparando con el anterior; así no salta al cargar la página,
  // ni siquiera con el doble montaje de StrictMode en desarrollo)
  const anterior = useRef({ paso, codigo })
  useEffect(() => {
    if (anterior.current.paso === paso && anterior.current.codigo === codigo) return
    anterior.current = { paso, codigo }
    titulo.current?.focus({ preventScroll: true })
    titulo.current?.scrollIntoView({ behavior: 'smooth', block: 'center' })
  }, [paso, codigo])

  const metodo: Metodo | null = alTaller ? 'taller' : resCP?.valido ? resCP.metodo : null
  const precioMetodo = metodo && metodo !== 'consultar' ? metodo : null
  const presupuesto = useMemo(() => calcularTotal(opciones, precioMetodo), [opciones, precioMetodo])
  const minFecha = useMemo(siguienteLaborable, [])

  useEffect(() => {
    if (tipo && !tieneBateria(tipo)) setOpciones((o) => o.filter((x) => x !== 'bateria'))
  }, [tipo])

  function validar(i: number) {
    const e: Record<string, string> = {}
    if (i === 0) {
      if (!tipo) e.tipo = 'Elige qué tipo de equipo es.'
    }
    if (i === 1) {
      if (!resCP?.valido) e.cp = resCP && !resCP.valido ? resCP.motivo : 'Pon tu código postal (5 números).'
    }
    if (i === 2 && metodo === 'local') {
      if (!fecha) e.fecha = 'Elige un día para que pase el repartidor.'
      else if (fecha < minFecha) e.fecha = `Lo antes posible es el ${fechaBonita(minFecha)}.`
      else if (esFinde(fecha)) e.fecha = 'Los fines de semana no hay recogidas. Elige de lunes a viernes.'
      if (!franja) e.franja = 'Elige mañana o tarde.'
    }
    if (i === 2 && metodo !== 'local' && fecha && esFinde(fecha)) e.fecha = 'Elige un día de lunes a viernes.'
    if (i === 3) {
      if (nombre.trim().length < 2) e.nombre = 'Pon tu nombre.'
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email.trim())) e.email = 'Ese email no parece correcto. Revisa que tenga @ y un punto.'
      if (telefono.replace(/\D/g, '').length < 9) e.telefono = 'Pon un teléfono de 9 cifras para poder avisarte.'
      if (metodo !== 'taller' && direccion.trim().length < 5) e.direccion = 'Falta la dirección de recogida.'
      if (!rgpd) e.rgpd = 'Para seguir tienes que aceptar el uso de tus datos.'
    }
    setErrores(e)
    return Object.keys(e).length === 0
  }

  const siguiente = () => {
    if (!validar(paso)) return
    const n = Math.min(PASOS.length - 1, paso + 1)
    setPaso(n)
    setMax((m) => Math.max(m, n))
  }
  const atras = () => {
    setErrores({})
    setPaso((p) => Math.max(0, p - 1))
  }

  async function enviar() {
    for (let i = 0; i < 4; i++) {
      if (!validar(i)) {
        setPaso(i)
        return
      }
    }
    if (!metodo || !resCP?.valido) return
    setEnviando(true)
    setErrorEnvio('')
    try {
      const c = await crearPedido({
        nombre: nombre.trim(),
        email: email.trim(),
        telefono: telefono.trim(),
        direccion: metodo === 'taller' ? 'Entrega en el taller' : direccion.trim(),
        cp: resCP.cp,
        municipio: resCP.municipio,
        metodo,
        fecha_preferida: fecha || undefined,
        franja: metodo === 'local' ? franja : undefined,
        tipo_equipo: tipo,
        marca_modelo: marca.trim() || undefined,
        sintomas,
        opciones,
        presupuesto_estimado: presupuesto.total,
        notas: notas.trim() || undefined,
      })
      setCodigo(c)
    } catch (err) {
      setErrorEnvio('No se ha podido enviar. Prueba otra vez o llámame al ' + CONTACTO.telefono + '.')
      console.error(err)
    } finally {
      setEnviando(false)
    }
  }

  const err = (k: string) => (errores[k] ? { 'aria-invalid': true, 'aria-describedby': `${k}-error` } : {})

  // ---------- Pantalla de éxito ----------
  if (codigo) {
    const pasosSiguientes =
      metodo === 'local'
        ? [`El ${fecha ? fechaBonita(fecha) : 'día acordado'} por la ${franja === 'manana' ? 'mañana' : 'tarde'} pasa el repartidor en bici de carga.`, 'Tenlo apagado y con su cargador. No hace falta caja.', 'Te llamo un rato antes.']
        : metodo === 'mensajeria'
          ? ['En 24 a 48 horas laborables te llega una caja acolchada a casa.', 'Mete el equipo y el cargador, ciérrala y espera al mensajero (te avisa él).', 'Cuando llegue al taller lo verás en el seguimiento.']
          : metodo === 'taller'
            ? ['Te llamo para darte cita en el taller de La Rinconada.', 'Tráelo con su cargador. Habrá café.']
            : ['Te escribo con el precio exacto del envío a tu zona.', 'Si te parece bien, te mando la caja.']
    return (
      <section className="mx-auto max-w-3xl px-5 pb-10 pt-32 md:pt-36">
        <h1 ref={titulo} tabIndex={-1} className="display text-[clamp(2.2rem,4.8vw,3.6rem)] outline-none">
          Hecho, {nombre.trim().split(' ')[0]}. Ya está pedida.
        </h1>
        <p className="mt-4 text-xl text-bone/80">Este es tu código de seguimiento. Apúntalo o haz una foto: te lo voy a pedir.</p>
        <div className="scanlines relative mt-8 max-w-lg overflow-hidden rounded-md border border-phos/40 bg-ink-2 p-7">
          <div className="relative">
            <p className="text-sm text-bone/65">Código de seguimiento</p>
            <p className="pixel mt-1 text-7xl tracking-[0.12em] text-phos text-glow md:text-8xl">{codigo}</p>
            <button
              type="button"
              className="btn btn-ghost mt-6"
              onClick={() => {
                navigator.clipboard?.writeText(codigo).then(() => {
                  setCopiado(true)
                  setTimeout(() => setCopiado(false), 2000)
                })
              }}
            >
              {copiado ? 'Copiado' : 'Copiar código'}
            </button>
            <p className="sr-only" aria-live="polite">{copiado ? 'Código copiado' : ''}</p>
          </div>
        </div>
        <div className="mt-10 max-w-xl">
          <h2 className="text-2xl font-bold">Y ahora qué</h2>
          <ol className="mt-3 list-decimal space-y-2 pl-6 text-lg marker:font-bold marker:text-phos">
            {pasosSiguientes.map((p, i) => <li key={i}>{p}</li>)}
          </ol>
          <p className="hint mt-4">Te lo mando también a {email.trim()}{MODO_DEMO ? ' (en modo demo no sale ningún email de verdad).' : '.'}</p>
        </div>
        <div className="mt-8 flex flex-wrap gap-3">
          <Link to={`/seguimiento?codigo=${encodeURIComponent(codigo)}&email=${encodeURIComponent(email.trim())}`} className="btn btn-phos text-lg">
            Ver el seguimiento
          </Link>
          <Link to="/" className="btn btn-ghost text-lg">Volver al inicio</Link>
        </div>
      </section>
    )
  }

  // ---------- Formulario por pasos ----------
  return (
    <>
      <PageHero
        eyebrow="Pedir recogida"
        title="Pedir la recogida"
        intro={<>Son cinco pasos. Si te atascas, llámame al {CONTACTO.telefono} y lo rellenamos juntos por teléfono.</>}
      />
      <section className="mx-auto grid max-w-6xl gap-10 px-5 lg:grid-cols-[1fr_340px]">
        <div>
          <BarraPasos pasos={PASOS} actual={paso} maxAlcanzado={max} onIr={(i) => { setErrores({}); setPaso(i) }} />

          <form
            className="mt-8"
            noValidate
            onSubmit={(e) => {
              e.preventDefault()
              if (paso < PASOS.length - 1) siguiente()
              else enviar()
            }}
          >
            <AnimatePresence mode="wait">
              <motion.div
                key={paso}
                initial={{ opacity: 0, x: 16 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -16 }}
                transition={{ duration: 0.2 }}
                className="panel p-6 md:p-10"
              >
                <div className="grid gap-8">
                  <h2 ref={titulo} tabIndex={-1} className="text-3xl font-bold outline-none">
                    {['Tu ordenador', 'Dónde lo recojo', 'Qué día te viene bien', 'Tus datos', 'Repasa que esté todo bien'][paso]}
                  </h2>

                  {paso === 0 && (
                    <>
                      <fieldset>
                        <legend className="label">¿Qué es?</legend>
                        <div className="grid grid-cols-2 gap-3 md:grid-cols-4" {...err('tipo')}>
                          {TIPOS_EQUIPO.map((t) => (
                            <label key={t.id} className={`cursor-pointer rounded-md border p-4 text-center font-bold transition ${tipo === t.id ? 'border-phos bg-phos/15 ring-1 ring-phos' : 'border-white/15 hover:border-white/35'}`}>
                              <input type="radio" name="tipo" className="sr-only" checked={tipo === t.id} onChange={() => setTipo(t.id)} />
                              {t.nombre}
                            </label>
                          ))}
                        </div>
                        {errores.tipo && <p id="tipo-error" className="mt-2 font-semibold text-amber" role="alert">{errores.tipo}</p>}
                      </fieldset>
                      <Campo id="marca" label="Marca y modelo (si lo sabes)" hint="Suele venir en una pegatina por debajo. Si no lo encuentras, déjalo en blanco.">
                        <input id="marca" className="field" value={marca} onChange={(e) => setMarca(e.target.value)} placeholder="Toshiba Satellite, HP Pavilion..." maxLength={120} />
                      </Campo>
                      <fieldset>
                        <legend className="label">¿Qué le pasa?</legend>
                        <div className="flex flex-wrap gap-2">
                          {SINTOMAS.map((s) => (
                            <Chip
                              key={s.id}
                              on={sintomas.includes(s.id)}
                              onClick={() => {
                                if (sintomas.includes(s.id)) setSintomas(sintomas.filter((x) => x !== s.id))
                                else {
                                  setSintomas([...sintomas, s.id])
                                  setOpciones((o) => s.sugiere.filter((x) => x !== 'bateria' || tieneBateria(tipo)).reduce(sugerir, o))
                                }
                              }}
                            >
                              {textoSintoma(s.id)}
                            </Chip>
                          ))}
                        </div>
                      </fieldset>
                      <fieldset>
                        <legend className="label">Piezas que quieres (opcional)</legend>
                        <div className="flex flex-wrap gap-2">
                          {OPCIONES.map((o) => (
                            <Chip key={o.id} on={opciones.includes(o.id)} disabled={o.id === 'bateria' && !!tipo && !tieneBateria(tipo)} onClick={() => setOpciones(alternarOpcion(opciones, o.id))}>
                              {o.nombre} ({o.precio === 0 ? 'gratis' : eur(o.precio)})
                            </Chip>
                          ))}
                        </div>
                        <p className="hint">Si no sabes qué piezas hacen falta, déjalo así: lo veo al revisarlo y te llamo antes de cambiar nada.</p>
                      </fieldset>
                    </>
                  )}

                  {paso === 1 && (
                    <>
                      <div {...err('cp')}>
                        <CPChecker
                          grande
                          valorInicial={cp}
                          onResultado={(r) => {
                            setResCP(r)
                            if (r.valido) setCp(r.cp)
                          }}
                        />
                        {errores.cp && <p id="cp-error" className="font-semibold text-amber" role="alert">{errores.cp}</p>}
                      </div>
                      <label className={`flex cursor-pointer items-start gap-4 rounded-md border p-5 transition ${alTaller ? 'border-phos bg-phos/10' : 'border-white/15 hover:border-white/35'}`}>
                        <input type="checkbox" checked={alTaller} onChange={(e) => setAlTaller(e.target.checked)} className="mt-1 h-6 w-6 accent-[#3dff7a]" />
                        <span>
                          <span className="block text-lg font-bold">Prefiero llevarlo yo al taller</span>
                          <span className="text-bone/70">{RECOGIDA.taller.detalle} Sin gastos de envío.</span>
                        </span>
                      </label>
                    </>
                  )}

                  {paso === 2 && (
                    <>
                      <p className="text-lg text-bone/80">
                        {metodo === 'local' && 'Elige día y franja y pasa a por él el repartidor en bici de carga.'}
                        {metodo === 'mensajeria' && 'La caja te llega en 24 a 48 horas laborables. Si quieres, dime qué día te viene mejor para que pase el mensajero.'}
                        {metodo === 'taller' && 'Te llamo para darte cita. Si ya sabes qué día te viene bien, dímelo.'}
                        {metodo === 'consultar' && 'Primero te paso el precio del envío a tu zona. Si quieres, dime qué día te viene bien.'}
                      </p>
                      <Campo id="fecha" label={metodo === 'local' ? 'Día de recogida' : 'Día preferido (opcional)'} error={errores.fecha} hint="De lunes a viernes.">
                        <input id="fecha" type="date" min={minFecha} className="field max-w-xs" value={fecha} onChange={(e) => setFecha(e.target.value)} {...err('fecha')} />
                      </Campo>
                      {fecha && !errores.fecha && <p className="text-lg">Apuntado: <strong className="text-phos">{fechaBonita(fecha)}</strong></p>}
                      {metodo === 'local' && (
                        <fieldset {...err('franja')}>
                          <legend className="label">Franja</legend>
                          <div className="grid gap-3 sm:grid-cols-2">
                            {[
                              { id: 'manana', t: 'Mañana', d: 'De 9:00 a 14:00' },
                              { id: 'tarde', t: 'Tarde', d: 'De 17:00 a 20:00' },
                            ].map((f) => (
                              <label key={f.id} className={`cursor-pointer rounded-md border p-5 transition ${franja === f.id ? 'border-phos bg-phos/15 ring-1 ring-phos' : 'border-white/15 hover:border-white/35'}`}>
                                <input type="radio" name="franja" className="sr-only" checked={franja === f.id} onChange={() => setFranja(f.id)} />
                                <span className="block text-xl font-bold">{f.t}</span>
                                <span className="text-bone/70">{f.d}</span>
                              </label>
                            ))}
                          </div>
                          {errores.franja && <p id="franja-error" className="mt-2 font-semibold text-amber" role="alert">{errores.franja}</p>}
                        </fieldset>
                      )}
                    </>
                  )}

                  {paso === 3 && (
                    <div className="grid gap-6 md:grid-cols-2">
                      <Campo id="nombre" label="Nombre" error={errores.nombre}>
                        <input id="nombre" className="field" autoComplete="name" value={nombre} onChange={(e) => setNombre(e.target.value)} maxLength={120} {...err('nombre')} />
                      </Campo>
                      <Campo id="telefono" label="Teléfono" error={errores.telefono}>
                        <input id="telefono" type="tel" inputMode="tel" className="field" autoComplete="tel" value={telefono} onChange={(e) => setTelefono(e.target.value)} maxLength={20} {...err('telefono')} />
                      </Campo>
                      <div className="md:col-span-2">
                        <Campo id="email" label="Email" error={errores.email} hint="Para mandarte el código y el presupuesto final.">
                          <input id="email" type="email" className="field" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} maxLength={160} {...err('email')} />
                        </Campo>
                      </div>
                      {metodo !== 'taller' && (
                        <div className="md:col-span-2">
                          <Campo id="direccion" label="Dirección de recogida" error={errores.direccion} hint={resCP?.valido ? `${resCP.municipio ? resCP.municipio + ', ' : ''}${resCP.cp} (${resCP.provincia})` : undefined}>
                            <input id="direccion" className="field" autoComplete="street-address" value={direccion} onChange={(e) => setDireccion(e.target.value)} placeholder="Calle, número, piso..." maxLength={200} {...err('direccion')} />
                          </Campo>
                        </div>
                      )}
                      <div className="md:col-span-2">
                        <Campo id="notas" label="¿Algo más que deba saber? (opcional)" hint="La contraseña del ordenador, programas que usas mucho, si el timbre no funciona...">
                          <textarea id="notas" rows={3} className="field resize-y" value={notas} onChange={(e) => setNotas(e.target.value)} maxLength={1000} />
                        </Campo>
                      </div>
                      <div className="md:col-span-2">
                        <label className="flex cursor-pointer items-start gap-4">
                          <input type="checkbox" checked={rgpd} onChange={(e) => setRgpd(e.target.checked)} className="mt-1 h-6 w-6 shrink-0 accent-[#3dff7a]" {...err('rgpd')} />
                          <span className="text-bone/85">
                            Acepto que Reboot use mis datos solo para esta recogida y la reparación. Solo se pasan a la empresa de reparto o de mensajería, y puedo pedir que se borren cuando quiera escribiendo a {CONTACTO.email}.
                          </span>
                        </label>
                        {errores.rgpd && <p id="rgpd-error" className="mt-2 font-semibold text-amber" role="alert">{errores.rgpd}</p>}
                      </div>
                    </div>
                  )}

                  {paso === 4 && (
                    <div className="grid gap-4 text-lg">
                      {[
                        { k: 'Equipo', v: `${TIPOS_EQUIPO.find((t) => t.id === tipo)?.nombre ?? ''}${marca ? `, ${marca}` : ''}`, p: 0 },
                        { k: 'Síntomas', v: sintomas.length ? sintomas.map(textoSintoma).join('; ') : 'Ninguno marcado', p: 0 },
                        { k: 'Piezas', v: opciones.length ? opciones.map(nombreOpcion).join(', ') : 'Las decido al revisarlo', p: 0 },
                        { k: 'Recogida', v: metodo === 'consultar' ? 'Envío especial (te paso el precio)' : metodo ? RECOGIDA[metodo].nombre : '', p: 1 },
                        { k: 'Cuándo', v: fecha ? `${fechaBonita(fecha)}${metodo === 'local' ? (franja === 'manana' ? ', por la mañana' : ', por la tarde') : ''}` : 'Te llamo para concretar', p: 2 },
                        { k: 'Tus datos', v: `${nombre}, ${telefono}, ${email}${metodo !== 'taller' ? `. ${direccion}, ${cp}` : ''}`, p: 3 },
                      ].map((f) => (
                        <div key={f.k} className="flex flex-wrap items-start justify-between gap-2 border-b border-white/10 pb-4">
                          <div className="min-w-0 flex-1">
                            <p className="text-sm font-bold text-phos">{f.k}</p>
                            <p className="mt-1 break-words">{f.v}</p>
                          </div>
                          <button type="button" className="text-sm font-semibold text-bone/70 underline underline-offset-4 hover:text-phos" onClick={() => setPaso(f.p)}>
                            Cambiar
                          </button>
                        </div>
                      ))}
                      {errorEnvio && <p className="rounded-md border border-alarm/50 bg-alarm/10 p-4 text-bone" role="alert">{errorEnvio}</p>}
                    </div>
                  )}

                  <div className="flex flex-wrap items-center justify-between gap-3 border-t border-white/10 pt-6">
                    {paso > 0 ? (
                      <button type="button" onClick={atras} className="btn btn-ghost">Atrás</button>
                    ) : (
                      <span />
                    )}
                    <button type="submit" disabled={enviando} className="btn btn-phos text-lg disabled:opacity-60">
                      {paso < PASOS.length - 1 ? 'Siguiente' : enviando ? 'Enviando...' : `Confirmar recogida (${eur(presupuesto.total)})`}
                    </button>
                  </div>
                </div>
              </motion.div>
            </AnimatePresence>
          </form>
        </div>

        <aside className="lg:sticky lg:top-28 lg:self-start">
          <div className="rotate-1">
            <Ticket lineas={presupuesto.lineas} base={presupuesto.base} iva={presupuesto.iva} total={presupuesto.total} numero="RECO" pie="Precio final tras el diagnóstico" />
          </div>
          {metodo === 'consultar' && <p className="hint text-amber">El envío a tu zona va aparte; te lo digo antes.</p>}
          <p className="hint text-center">No pagas nada ahora. Te confirmo el precio antes de tocar el equipo.</p>
        </aside>
      </section>
    </>
  )
}
