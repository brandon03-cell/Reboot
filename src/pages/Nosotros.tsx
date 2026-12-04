import { Link } from 'react-router'
import { PageHero } from '../components/Fx'
import { RECOGIDA, eur } from '../lib/precios'

const LOG: { cmd: string; out: string }[] = [
  { cmd: 'whoami', out: 'branson david, 24 años, Sevilla' },
  { cmd: 'cat estudios.txt', out: 'Desarrollo de aplicaciones web. Esta web la he programado yo.' },
  { cmd: 'history | grep portatil', out: 'desmontar el portátil de casa y volver a montarlo (casi a la primera)' },
  { cmd: 'ls distros_probadas/', out: 'ubuntu  mint  zorin  xubuntu  fedora  arch (mejor no preguntes)' },
  { cmd: 'sudo reboot', out: 'Reboot: arreglar ordenadores en vez de tirarlos. Empezando por los de la zona.' },
]

const NO_HAGO = [
  'Venderte un ordenador nuevo si el tuyo tiene arreglo.',
  'Cobrarte por decirte que no tiene arreglo.',
  'Hablarte en chino técnico, salvo que me lo pidas.',
  'Mirar tus fotos. Ni las de la boda ni las otras.',
  'Instalarte barras de herramientas ni programas que no has pedido.',
]

export default function Nosotros() {
  return (
    <>
      <PageHero eyebrow="Quién soy" title="Quién hay detrás" />

      <section className="mx-auto grid max-w-6xl gap-10 px-5 md:grid-cols-[1.1fr_1fr] md:items-start">
        <div className="grid gap-5 text-lg text-bone/85 md:text-xl">
          <p>
            Soy Branson David, tengo 24 años y me dedico al desarrollo web y a la informática. Empecé desmontando el portátil de casa (lo volví a montar casi a la primera) y desde entonces le pongo Linux a todo lo que pillo. Reboot es mi taller de La Rinconada. Lo que no me entra en la cabeza es que se tiren ordenadores que funcionan.
          </p>
          <p>
            Si el tuyo tiene arreglo, lo arreglo. Si no, te lo digo antes de cobrarte nada y lo llevo al punto limpio con el disco borrado. Tus archivos los copio solo para pasártelos al sistema nuevo y, cuando el equipo vuelve a tu casa, borro esa copia. Y los precios los ves antes: todo con IVA y presupuesto cerrado antes de tocar un tornillo.
          </p>
        </div>

        {/* terminal: se lee entera, sin trucos de scroll */}
        <div className="scanlines relative overflow-hidden rounded-lg border border-phos/25 bg-[#020403]">
          <p className="border-b border-white/10 px-4 py-2.5 font-mono text-sm text-mute">branson@taller: ~</p>
          <div className="relative z-10 p-5 font-mono text-[0.95rem] md:text-base">
            {LOG.map((l) => (
              <div key={l.cmd} className="mb-3">
                <p><span className="text-phos">$</span> {l.cmd}</p>
                <p className="text-bone/70">{l.out}</p>
              </div>
            ))}
            <p className="caret text-phos">$</p>
          </div>
        </div>
      </section>

      {/* ---------- LOGÍSTICA ---------- */}
      <section className="mx-auto mt-24 max-w-3xl px-5">
        <h2 className="display text-[2rem]">No, no soy yo el de la bici.</h2>
        <p className="mt-5 text-lg text-bone/85">
          Si vives a menos de 15 km del taller, recoge y entrega el ordenador una empresa de reparto de la zona, en bici de carga o en furgoneta eléctrica, por {eur(RECOGIDA.local.precio)} ida y vuelta. Conocen las calles y las escaleras mucho mejor que yo.
        </p>
        <p className="mt-4 text-lg text-bone/85">
          Si estás más lejos, te mando una caja acolchada y va y vuelve por mensajería a cualquier punto de la península por {eur(RECOGIDA.mensajeria.precio)}. Para Baleares, Canarias, Ceuta y Melilla te digo el precio antes, porque cambia.
        </p>
        <p className="mt-4 text-lg text-bone/85">
          En el taller, de momento, estoy yo solo, y atiendo con cita. Cuando haya más ordenadores que horas, lo primero será contratar a un técnico.
        </p>
      </section>

      {/* ---------- LO QUE NO HAGO ---------- */}
      <section className="mx-auto mt-20 max-w-4xl px-5">
        <div className="panel p-6 md:p-10">
          <h2 className="text-2xl font-bold">Lo que no hago</h2>
          <ul className="mt-6 grid gap-4">
            {NO_HAGO.map((t) => (
              <li key={t} className="flex items-start gap-4 text-lg md:text-xl">
                <span className="mt-0.5 font-mono font-bold text-alarm" aria-hidden="true">✕</span>
                <span>{t}</span>
              </li>
            ))}
          </ul>
        </div>
      </section>

      {/* ---------- RAEE ---------- */}
      <section className="mx-auto mt-24 max-w-3xl px-5">
        <h2 className="display text-[2rem]">Por qué un ordenador no va al contenedor</h2>
        <div className="mt-5 grid gap-4 text-lg text-bone/85">
          <p>
            Los aparatos eléctricos y electrónicos que se tiran se llaman RAEE (residuos de aparatos eléctricos y electrónicos). En España los regula el Real Decreto 110/2015 y no pueden ir al contenedor normal: hay que llevarlos a un punto limpio o devolverlos en la tienda cuando compras uno equivalente.
          </p>
          <p>
            Por dentro llevan metales, plásticos y baterías que se pueden recuperar, pero también sustancias que contaminan si acaban donde no deben. Y fabricar uno nuevo gasta materiales y energía.
          </p>
          <p>
            Así que lo mejor que se puede hacer con un ordenador que funciona es seguir usándolo. Cuando de verdad no tiene arreglo, me encargo yo de llevarlo al punto limpio, con el disco borrado antes.
          </p>
        </div>
        <p className="mt-10 text-lg">
          Si quieres que le eche un ojo al tuyo, <Link to="/recogida" className="font-bold text-phos underline underline-offset-4">pide la recogida</Link> o{' '}
          <Link to="/contacto" className="font-bold text-phos underline underline-offset-4">escríbeme</Link>.
        </p>
      </section>
    </>
  )
}
