import { useState, type FormEvent } from 'react'
import { useLocation } from 'react-router'
import { AnimatePresence, motion } from 'motion/react'
import { PageHero } from '../components/Fx'
import { enviarMensaje, MODO_DEMO } from '../lib/api'
import { CONTACTO } from '../lib/contacto'

const TIPOS = [
  { id: 'particular', label: 'Tengo un ordenador lento' },
  { id: 'empresa', label: 'Empresa o asociación' },
  { id: 'taller', label: 'Talleres para mayores' },
  { id: 'reacondicionado', label: 'Quiero un reacondicionado' },
  { id: 'otro', label: 'Otra cosa' },
] as const

type TipoId = (typeof TIPOS)[number]['id']

/** Mapa esquemático (sin servicios externos): La Rinconada, Sevilla y el radio de 15 km de la recogida local. */
function Mapa() {
  return (
    <svg viewBox="0 0 400 320" className="h-full w-full" role="img" aria-label="Mapa esquemático: el taller está en La Rinconada, al norte de Sevilla. La recogida local cubre 15 km a la redonda.">
      <defs>
        <radialGradient id="radio" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor="#3dff7a" stopOpacity="0.18" />
          <stop offset="100%" stopColor="#3dff7a" stopOpacity="0" />
        </radialGradient>
        <pattern id="rejilla" width="20" height="20" patternUnits="userSpaceOnUse">
          <path d="M20 0H0v20" fill="none" stroke="rgb(233 247 238 / 0.06)" />
        </pattern>
      </defs>
      <rect width="400" height="320" fill="url(#rejilla)" />
      {/* Guadalquivir (esquemático) */}
      <path d="M10 40 C80 70 120 60 150 110 S170 200 200 230 S260 300 330 310" fill="none" stroke="#2c6a8f" strokeWidth="7" strokeLinecap="round" opacity="0.55" />
      <circle cx="210" cy="110" r="105" fill="url(#radio)" stroke="#3dff7a" strokeOpacity="0.4" strokeDasharray="6 6" />
      <text x="300" y="40" fill="#3dff7a" fontFamily="VT323, monospace" fontSize="20">radio 15 km</text>
      {/* Sevilla */}
      <circle cx="195" cy="205" r="9" fill="#e9f7ee" opacity="0.8" />
      <text x="212" y="211" fill="#e9f7ee" fontFamily="Archivo, sans-serif" fontWeight="700" fontSize="17">Sevilla</text>
      {/* Taller */}
      <g transform="translate(210 110)">
        <path d="M0 0c-11-14-16-22-16-29a16 16 0 0 1 32 0c0 7-5 15-16 29z" transform="translate(0 -2)" fill="#3dff7a" />
        <circle cy="-31" r="6" fill="#030604" />
      </g>
      <text x="236" y="98" fill="#3dff7a" fontFamily="Archivo, sans-serif" fontWeight="800" fontSize="19">La Rinconada</text>
      <text x="236" y="118" fill="#93a89a" fontFamily="JetBrains Mono, monospace" fontSize="12">taller (con cita)</text>
    </svg>
  )
}

export default function Contacto() {
  const loc = useLocation()
  const previo = (loc.state ?? {}) as { tipo?: TipoId; mensaje?: string }
  const [tipo, setTipo] = useState<TipoId>(previo.tipo && TIPOS.some((t) => t.id === previo.tipo) ? previo.tipo : 'particular')
  const [estado, setEstado] = useState<'idle' | 'enviando' | 'ok' | 'error'>('idle')
  const [error, setError] = useState('')

  async function enviar(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const f = new FormData(e.currentTarget)
    setEstado('enviando')
    try {
      await enviarMensaje({
        nombre: String(f.get('nombre')).trim(),
        email: String(f.get('email')).trim(),
        tipo,
        mensaje: String(f.get('mensaje')).trim(),
      })
      setEstado('ok')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error desconocido')
      setEstado('error')
    }
  }

  return (
    <>
      <PageHero
        eyebrow="Contacto"
        title="Escríbeme"
        intro="Suelo contestar en el día, de lunes a viernes."
      />

      <section className="mx-auto grid max-w-6xl gap-8 px-5 md:grid-cols-[1.3fr_1fr]">
        <div>
          <div className="panel p-7 md:p-10">
            <div>
              <AnimatePresence mode="wait">
                {estado === 'ok' ? (
                  <motion.div key="ok" initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="py-10">
                    <p className="text-3xl font-bold">Mensaje enviado</p>
                    <p className="mt-3 text-lg text-bone/80">Te contesto al correo que me has dejado.</p>
                    {MODO_DEMO && <p className="mt-4 text-sm text-amber">Modo demo: el mensaje no se ha guardado en ninguna base de datos.</p>}
                    <button className="btn btn-ghost mt-8" onClick={() => setEstado('idle')}>Enviar otro</button>
                  </motion.div>
                ) : (
                  <motion.form key="form" onSubmit={enviar} exit={{ opacity: 0 }} className="grid gap-6">
                    <fieldset>
                      <legend className="label">¿De qué quieres hablar?</legend>
                      <div className="flex flex-wrap gap-2">
                        {TIPOS.map((t) => (
                          <button
                            type="button"
                            key={t.id}
                            onClick={() => setTipo(t.id)}
                            aria-pressed={tipo === t.id}
                            className={`rounded-md border px-4 py-2.5 font-semibold transition ${tipo === t.id ? 'border-phos bg-phos text-ink' : 'border-white/15 text-bone/80 hover:border-white/40'}`}
                          >
                            {t.label}
                          </button>
                        ))}
                      </div>
                    </fieldset>
                    <div className="grid gap-6 md:grid-cols-2">
                      <div>
                        <label className="label" htmlFor="c-nombre">Nombre</label>
                        <input id="c-nombre" name="nombre" required minLength={2} maxLength={120} className="field" autoComplete="name" />
                      </div>
                      <div>
                        <label className="label" htmlFor="c-email">Correo electrónico</label>
                        <input id="c-email" name="email" type="email" required className="field" autoComplete="email" />
                      </div>
                    </div>
                    <div>
                      <label className="label" htmlFor="c-mensaje">Mensaje</label>
                      <textarea
                        id="c-mensaje"
                        name="mensaje"
                        required
                        minLength={5}
                        maxLength={3000}
                        rows={6}
                        className="field"
                        defaultValue={previo.mensaje ?? ''}
                        placeholder="Cuéntame qué le pasa, qué modelo es o lo que necesites."
                      />
                    </div>
                    <button disabled={estado === 'enviando'} className="btn btn-phos justify-center text-lg disabled:opacity-60">
                      {estado === 'enviando' ? (
                        'Enviando...'
                      ) : (
                        'Enviar mensaje'
                      )}
                    </button>
                    {estado === 'error' && (
                      <p className="text-amber" role="alert">
                        No se ha enviado ({error}). Prueba otra vez o llámame al {CONTACTO.telefono}.
                      </p>
                    )}
                  </motion.form>
                )}
              </AnimatePresence>
            </div>
          </div>
        </div>

        <div className="grid content-start gap-6">
          <div className="panel aspect-[5/4] overflow-hidden p-2">
            <Mapa />
          </div>
          <dl className="grid gap-4 text-lg">
              {[
                { t: 'Teléfono', v: <a className="hover:text-phos" href={`tel:${CONTACTO.telefonoLink}`}>{CONTACTO.telefono}</a> },
                { t: 'WhatsApp', v: CONTACTO.whatsapp },
                { t: 'Correo', v: <a className="hover:text-phos" href={`mailto:${CONTACTO.email}`}>{CONTACTO.email}</a> },
                { t: 'Taller', v: CONTACTO.direccion },
                { t: 'Horario', v: CONTACTO.horario },
              ].map((x) => (
                <div key={x.t} className="flex flex-wrap justify-between gap-x-4 border-t border-white/10 pt-3">
                  <dt className="font-bold">{x.t}</dt>
                  <dd className="text-bone/80">{x.v}</dd>
                </div>
              ))}
          </dl>
        </div>
      </section>
    </>
  )
}
