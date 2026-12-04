import { useState, type ReactNode } from 'react'
import { Link } from 'react-router'
import { PageHero, Reveal } from '../components/Fx'
import {
  EstilosIlustraciones,
  IlusDiagnostico,
  IlusLinux,
  IlusPedir,
  IlusQuirofano,
  IlusRecogida,
  IlusVuelta,
} from '../components/contenido/Ilustraciones'
import { RECOGIDA, SERVICIO_BASE, eur } from '../lib/precios'

const PASOS: { titulo: string; texto: string; nota: string; ilus: ReactNode }[] = [
  {
    titulo: 'Lo pides',
    texto: 'Rellenas la recogida en la web: qué equipo es, qué le pasa y dónde está. Te doy un código para que puedas ver por dónde va.',
    nota: 'No hace falta registrarse.',
    ilus: <IlusPedir />,
  },
  {
    titulo: 'Pasan a recogerlo',
    texto: `Si vives a menos de 15 km de La Rinconada, pasa el repartidor con el que trabajo, en bici de carga o furgoneta eléctrica (${eur(RECOGIDA.local.precio)} ida y vuelta). Si estás más lejos, te llega una caja acolchada y va por mensajería (${eur(RECOGIDA.mensajeria.precio)}).`,
    nota: 'También me lo puedes traer tú al taller, con cita.',
    ilus: <IlusRecogida />,
  },
  {
    titulo: 'Lo reviso y te paso el presupuesto',
    texto: 'Lo abro y miro el disco, la memoria, la batería y la temperatura. Te mando el presupuesto cerrado y no toco nada hasta que me digas que sí.',
    nota: 'Si no merece la pena arreglarlo, te lo digo y no te cobro la revisión.',
    ilus: <IlusDiagnostico />,
  },
  {
    titulo: 'Le cambio lo que haga falta',
    texto: 'Antes de nada copio todos tus archivos. Después lo limpio por dentro, le pongo pasta térmica nueva y cambio las piezas que hagan falta: disco SSD, más memoria o batería.',
    nota: 'Las piezas viejas te las devuelvo o las llevo a reciclar, como prefieras.',
    ilus: <IlusQuirofano />,
  },
  {
    titulo: 'Le pongo Linux y paso tus cosas',
    texto: 'Instalo el Linux que mejor le va a tu equipo y a lo que haces con él, y paso tus fotos, documentos, marcadores y contraseñas guardadas, cada cosa en su carpeta.',
    nota: 'En el escritorio te dejo a mano el correo, el banco y WhatsApp Web.',
    ilus: <IlusLinux />,
  },
  {
    titulo: 'Vuelve a casa',
    texto: 'Lo dejo encendido unas horas haciendo pruebas y te lo devuelvo con su ficha y, si lo pediste, el certificado de borrado del disco viejo.',
    nota: '6 meses de garantía en lo que he tocado.',
    ilus: <IlusVuelta />,
  },
]

const DISTROS = [
  {
    nombre: 'Linux Mint',
    para: 'Si vienes de Windows',
    texto: 'El menú abajo a la izquierda y la barra de tareas donde siempre. Casi todo el mundo se apaña desde el primer día. Es la que más pongo.',
  },
  {
    nombre: 'Zorin OS',
    para: 'Si quieres que se parezca mucho a Windows',
    texto: 'Está hecho para la gente que se cambia desde Windows y puede imitar bastante su aspecto. Va bien si en casa hay alguien que no quiere notar el cambio.',
  },
  {
    nombre: 'Xubuntu o Linux Lite',
    para: 'Si el equipo es muy antiguo',
    texto: 'Escritorios ligeros que gastan pocos recursos. Para portátiles con poca memoria que con otro sistema ya no tiran.',
  },
]

export default function ComoFunciona() {
  const [distro, setDistro] = useState(0)
  return (
    <>
      <EstilosIlustraciones />
      <PageHero
        eyebrow="Cómo funciona"
        title="Qué pasa desde que lo pides hasta que vuelve"
        intro={<>Tú lo pides y le abres la puerta al repartidor. Lo demás lo hago yo en el taller, en La Rinconada. Suele tardar entre 5 y 7 días laborables desde que llega (48 horas con el modo exprés).</>}
      />

      {/* ---------- PASOS ---------- */}
      <section className="mx-auto max-w-5xl px-5">
        <ol className="border-t hairline">
          {PASOS.map((p, i) => (
            <li key={p.titulo} className="grid gap-6 border-b hairline py-10 md:grid-cols-[1fr_260px] md:gap-12">
              <div>
                <p className="pixel text-xl text-phos">Paso {i + 1}</p>
                <h2 className="display mt-1 text-[1.9rem] leading-tight md:text-[2.2rem]">{p.titulo}</h2>
                <p className="mt-3 max-w-xl text-lg text-bone/80">{p.texto}</p>
                <p className="mt-3 text-mute">{p.nota}</p>
              </div>
              <div className="panel hidden self-center p-3 md:block">{p.ilus}</div>
            </li>
          ))}
        </ol>
        <p className="mt-8 text-lg text-bone/80">
          ¿Te encaja? <Link to="/recogida" className="font-bold text-phos underline underline-offset-4">Pide la recogida</Link> o, si antes quieres saber cuánto te va a costar,{' '}
          <Link to="/precios" className="font-bold text-phos underline underline-offset-4">calcula el precio</Link>.
        </p>
      </section>

      {/* ---------- DISTRIBUCIONES ---------- */}
      <section className="mx-auto mt-28 max-w-6xl px-5">
        <h2 className="display text-[2rem] md:text-[2.4rem]">Qué Linux te pongo</h2>
        <p className="mt-4 max-w-2xl text-lg text-bone/80">
          Linux no es un único sistema: hay varias versiones (las llaman distribuciones) y cada una tiene su estilo. Elijo según tu equipo y según lo que haces con él.
        </p>
        <div className="mt-10 grid gap-5 md:grid-cols-[1fr_1.4fr]">
          <div role="tablist" aria-label="Distribuciones" className="grid gap-2">
            {DISTROS.map((d, i) => (
              <button
                key={d.nombre}
                role="tab"
                aria-selected={distro === i}
                onClick={() => setDistro(i)}
                className={`rounded-lg border p-5 text-left transition ${distro === i ? 'border-phos bg-phos/10' : 'border-white/10 hover:border-white/30'}`}
              >
                <span className="display block text-2xl">{d.nombre}</span>
                <span className="mt-1 block text-bone/70">{d.para}</span>
              </button>
            ))}
          </div>
          <div className="scanlines relative min-h-[300px] overflow-hidden rounded-lg border border-phos/25 bg-[#020403] p-7" role="tabpanel">
            <div key={distro} className="relative z-10">
              <p className="pixel text-2xl text-phos">$ sudo apt install {DISTROS[distro].nombre.toLowerCase().split(' ')[0]}</p>
              <p className="display mt-5 text-4xl md:text-5xl">{DISTROS[distro].nombre}</p>
              <p className="mt-4 max-w-lg text-lg text-bone/85">{DISTROS[distro].texto}</p>
              <p className="mt-6 text-sm text-mute">En todas va lo mismo de serie: navegador, correo, LibreOffice para abrir tus Word y Excel, visor de fotos y copias de seguridad automáticas.</p>
            </div>
          </div>
        </div>
      </section>

      {/* ---------- END OF 10 ---------- */}
      <section className="mx-auto mt-24 max-w-3xl px-5">
        <Reveal>
          <p className="text-lg text-bone/80">
            Por cierto, no es una idea mía. Hay una campaña europea que se llama{' '}
            <a href="https://endof10.org/" target="_blank" rel="noreferrer" className="font-bold text-phos underline underline-offset-4">End of 10</a>{' '}
            y propone exactamente esto: que los ordenadores que se han quedado sin Windows 10 sigan funcionando con Linux en vez de acabar en el punto limpio. Tienen una lista de sitios donde te ayudan a hacer el cambio tú mismo, por si te animas.
          </p>
        </Reveal>
      </section>

      {/* ---------- CERTIFICADO ---------- */}
      <section className="mx-auto mt-28 grid max-w-6xl items-center gap-12 px-5 md:grid-cols-[1fr_1.1fr]">
        <div>
          <h2 className="display text-[2rem] md:text-[2.4rem]">El papel que vuelve con él</h2>
          <p className="mt-5 text-lg text-bone/80">
            Cada equipo vuelve con una ficha: qué tenía, qué le he cambiado y cuánto pesa lo que no ha ido a la basura. El CO₂ lo calculo con el dato que publica el fabricante de tu modelo; si no lo publica, pongo "sin dato".
          </p>
          <p className="mt-4 text-bone/70">Si lo pides, también te doy un certificado de borrado seguro del disco viejo. No cuesta nada.</p>
        </div>
        <Reveal>
          <div className="panel-paper relative rotate-[1.5deg] p-7 font-mono text-[0.95rem] text-ink shadow-[0_24px_50px_-24px_rgb(0_0_0/0.9)]">
            <p className="text-xs uppercase tracking-[0.25em] text-ink/50">Reboot, taller de La Rinconada</p>
            <p className="mt-3 font-display text-3xl font-extrabold tracking-tight">Certificado de renacimiento</p>
            <dl className="mt-6 grid grid-cols-[auto_1fr] gap-x-6 gap-y-2.5">
              <dt className="text-ink/55">Equipo</dt><dd>Portátil 14", fabricado en 2015</dd>
              <dt className="text-ink/55">Llegó con</dt><dd>Disco mecánico, 4 GB, Windows 10</dd>
              <dt className="text-ink/55">Cambios</dt><dd>SSD 512 GB, +8 GB RAM, pasta térmica, batería</dd>
              <dt className="text-ink/55">Sistema</dt><dd>Linux Mint</dd>
              <dt className="text-ink/55">Trasplante</dt><dd>Fotos, documentos y marcadores</dd>
              <dt className="text-ink/55">Peso salvado</dt><dd>se pesa en el taller</dd>
              <dt className="text-ink/55">CO₂ evitado</dt><dd>según el dato del fabricante</dd>
            </dl>
            <div className="mt-6 flex items-end justify-between border-t border-dashed border-ink/25 pt-4">
              <p className="text-xs text-ink/50">Ficha de ejemplo</p>
              <span className="grid h-20 w-20 -rotate-12 place-items-center rounded-full border-4 border-phos-dim text-center text-[0.65rem] font-bold uppercase leading-tight text-phos-dim">
                Reiniciado<br />con éxito
              </span>
            </div>
          </div>
        </Reveal>
      </section>

      <section className="mx-auto mt-20 max-w-6xl px-5">
        <p className="text-lg text-bone/80">
          La renovación completa cuesta {eur(SERVICIO_BASE.precio)} con IVA, más las piezas que necesite.{' '}
          <Link to="/recogida" className="font-bold text-phos underline underline-offset-4">Pedir la recogida</Link>
        </p>
      </section>
    </>
  )
}
