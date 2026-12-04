import { useState, type FormEvent } from 'react'
import { PageHero } from '../components/Fx'
import { enviarMensaje } from '../lib/api'
import { CONTACTO } from '../lib/contacto'

const TEMAS = [
  { t: 'Videollamadas', d: 'Ver a los nietos en la pantalla del ordenador, que se ve más grande que en el móvil.' },
  { t: 'Fotos', d: 'Pasarlas del móvil al ordenador y guardarlas para no perderlas.' },
  { t: 'Correo', d: 'Mandar un archivo adjunto sin tener que llamar a nadie.' },
  { t: 'Banca online', d: 'Entrar en tu banco de forma segura y saber qué cosas no hay que hacer nunca.' },
  { t: 'Timos', d: 'Reconocer los mensajes falsos antes de picar.' },
  { t: 'Citas y trámites', d: 'Pedir cita en el médico o descargar un certificado.' },
]

const TIMOS = [
  { cebo: '"Su cuenta ha sido bloqueada. Pulse aquí."', verdad: 'Tu banco no te manda enlaces por SMS para desbloquear nada. Si dudas, llama al número que viene en tu tarjeta.' },
  { cebo: '"Hola, le llamo de Microsoft, su ordenador tiene un virus."', verdad: 'Microsoft no llama a nadie para avisar de virus. Cuelga y no dejes nunca que alguien entre en tu ordenador a distancia.' },
  { cebo: '"Mamá, se me ha roto el móvil, escríbeme a este número nuevo."', verdad: 'Antes de mandar dinero, llama al número de siempre. Si es tu hijo de verdad, no le va a importar.' },
  { cebo: '"Tiene un paquete pendiente. Pague 1,99 € de envío."', verdad: 'Es una forma de quedarse con los datos de tu tarjeta. Si esperas un paquete, mira el seguimiento en la web oficial.' },
]

function Formulario() {
  const [estado, setEstado] = useState<'idle' | 'enviando' | 'ok' | 'error'>('idle')
  const [error, setError] = useState('')

  async function enviar(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const f = new FormData(e.currentTarget)
    const mensaje = [
      `Solicitud de taller para: ${f.get('entidad')}`,
      `Localidad: ${f.get('localidad')}`,
      `Personas aproximadas: ${f.get('personas')}`,
      `Teléfono: ${f.get('telefono') || 'no indicado'}`,
      `Comentarios: ${f.get('comentarios') || '-'}`,
    ].join('\n')
    setEstado('enviando')
    try {
      await enviarMensaje({ nombre: String(f.get('nombre')), email: String(f.get('email')), tipo: 'taller', mensaje })
      setEstado('ok')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error desconocido')
      setEstado('error')
    }
  }

  if (estado === 'ok')
    return (
      <div className="py-6" role="status">
        <p className="display text-3xl">Recibido.</p>
        <p className="mt-3 text-xl text-bone/80">En unos días te llamo o te escribo para buscar fecha.</p>
      </div>
    )

  return (
    <form onSubmit={enviar} className="grid gap-5 text-lg md:grid-cols-2">
      <div>
        <label className="label" htmlFor="t-nombre">Tu nombre</label>
        <input id="t-nombre" name="nombre" required minLength={2} className="field" autoComplete="name" />
      </div>
      <div>
        <label className="label" htmlFor="t-email">Correo electrónico</label>
        <input id="t-email" name="email" type="email" required className="field" autoComplete="email" />
      </div>
      <div>
        <label className="label" htmlFor="t-entidad">Asociación o centro</label>
        <input id="t-entidad" name="entidad" required className="field" placeholder="Centro de mayores..." />
      </div>
      <div>
        <label className="label" htmlFor="t-localidad">Localidad</label>
        <input id="t-localidad" name="localidad" required className="field" placeholder="La Rinconada" />
      </div>
      <div>
        <label className="label" htmlFor="t-personas">¿Cuántas personas, más o menos?</label>
        <input id="t-personas" name="personas" type="number" min={1} max={60} required className="field" defaultValue={10} />
        <p className="hint">Los grupos son de 10 como mucho. Si sois más, se hacen varios.</p>
      </div>
      <div>
        <label className="label" htmlFor="t-telefono">Teléfono (si quieres)</label>
        <input id="t-telefono" name="telefono" type="tel" className="field" autoComplete="tel" />
      </div>
      <div className="md:col-span-2">
        <label className="label" htmlFor="t-comentarios">¿Hay algo que queráis aprender sí o sí?</label>
        <textarea id="t-comentarios" name="comentarios" rows={3} className="field" />
      </div>
      <div className="md:col-span-2">
        <button disabled={estado === 'enviando'} className="btn btn-phos w-full justify-center text-lg disabled:opacity-60">
          {estado === 'enviando' ? 'Enviando...' : 'Pedir un taller'}
        </button>
        {estado === 'error' && (
          <p className="mt-3 text-amber" role="alert">
            No se ha podido enviar ({error}). Prueba otra vez o llámame al {CONTACTO.telefono}.
          </p>
        )}
      </div>
    </form>
  )
}

export default function Talleres() {
  return (
    <div className="text-[1.1rem]">
      <PageHero
        eyebrow="Talleres para mayores"
        title="El ordenador|no muerde."
        intro={<>Clases cortas y con calma en centros de mayores y asociaciones de vecinos de La Rinconada y alrededores. Para las asociaciones son gratis.</>}
      />

      <section className="mx-auto max-w-3xl px-5">
        <p className="text-xl text-bone/85">
          Son dos tardes de hora y media, grupos de 10 como mucho, y no cuesta nada ni a la asociación ni a quien venga.
        </p>
        <p className="mt-4 text-xl text-bone/70">
          ¿Por qué gratis? Porque me gusta enseñarlo y, para qué engañarte, también es la mejor forma de que me conozcan en el pueblo. Llevo portátiles preparados para practicar; si alguien trae el suyo, mejor todavía.
        </p>
      </section>

      {/* ---------- TEMAS ---------- */}
      <section className="mx-auto mt-20 max-w-3xl px-5">
        <h2 className="display text-[2rem]">Qué se aprende</h2>
        <ul className="mt-6 border-t hairline">
          {TEMAS.map((x) => (
            <li key={x.t} className="border-b hairline py-5">
              <h3 className="text-2xl font-bold">{x.t}</h3>
              <p className="mt-1 text-xl text-bone/80">{x.d}</p>
            </li>
          ))}
        </ul>
      </section>

      {/* ---------- ANTITIMOS ---------- */}
      <section className="mx-auto mt-24 max-w-6xl px-5">
        <h2 className="display text-[clamp(2rem,4vw,3rem)]">Si suena raro, es que es raro.</h2>
        <p className="mt-4 max-w-2xl text-xl text-bone/80">Son los timos de siempre, pero por mensaje. En el taller practicamos a reconocerlos con ejemplos como estos:</p>
        <div className="mt-10 grid gap-5 md:grid-cols-2">
          {TIMOS.map((t, i) => (
            <div key={i} className="panel grid overflow-hidden sm:grid-cols-2">
              <div className="border-b border-amber/30 bg-amber/10 p-5 sm:border-b-0 sm:border-r">
                <p className="text-sm font-bold uppercase tracking-wide text-amber">Te llega esto</p>
                <p className="mt-2 text-xl font-bold leading-snug">{t.cebo}</p>
              </div>
              <div className="p-5">
                <p className="text-sm font-bold uppercase tracking-wide text-phos">Lo que pasa en realidad</p>
                <p className="mt-2 text-lg leading-snug text-bone/85">{t.verdad}</p>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* ---------- FORMULARIO ---------- */}
      <section className="mx-auto mt-24 max-w-4xl px-5" id="apuntarse">
        <h2 className="display text-[2rem]">Pedir un taller para tu asociación</h2>
        <div className="panel mt-8 p-6 md:p-9">
          <Formulario />
        </div>
        <p className="mt-6 text-lg text-mute">Si prefieres llamar: {CONTACTO.telefono}, {CONTACTO.horario.toLowerCase()}.</p>
      </section>
    </div>
  )
}
