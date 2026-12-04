import { lazy, Suspense } from 'react'
import { Link } from 'react-router'
import { AnimatePresence, motion } from 'motion/react'
import { ScrollStage } from '../components/ScrollStage'
import { Reveal, ScrollWords, SplitTitle } from '../components/Fx'
import { CPChecker } from '../components/CPChecker'
import { ModelBoundary, webglDisponible } from '../three/ModelBoundary'
import { PASOS_TORRE } from '../three/pasos'
import { useGafas } from '../hooks/useGafas'
import { CUOTA_MANTENIMIENTO, SERVICIO_BASE, eur } from '../lib/precios'

const TowerStory = lazy(() => import('../three/TowerStory'))
const LaptopBoot = lazy(() => import('../three/LaptopBoot'))

const TEXTOS_TORRE = [
  { t: 'Le quito la tapa', d: 'Y miro cómo está por dentro: temperaturas, disco, memoria y batería si es un portátil.' },
  { t: 'Fuera polvo', d: 'Limpio ventiladores y rejillas. Si sonaba como un secador, deja de sonar.' },
  { t: 'Pasta térmica nueva', d: 'La de fábrica, a los diez años, está seca como el yeso. Con la nueva el procesador no se calienta tanto.' },
  { t: 'Disco duro fuera, SSD dentro', d: 'Es el cambio que más se nota. Un PC que tardaba minutos en encender suele quedarse en unos veinte segundos.' },
  { t: 'Más memoria', d: 'Si tiene 4 GB lo subo a 8 o 16, y puedes tener el correo y el navegador abiertos sin que se cuelgue.' },
  { t: 'Linux', d: 'No pagas licencia y se actualiza durante años. Te lo dejo preparado para lo que tú usas.' },
]

const PASOS_PORTATIL = [
  { desde: 0.05, hasta: 0.36 },
  { desde: 0.36, hasta: 0.62 },
  { desde: 0.62, hasta: 1.01 },
]
const TEXTOS_PORTATIL = [
  { t: 'Un Toshiba de 2013', d: 'Batería muerta y tres minutos para encender. Estaba en un cajón esperando el punto limpio.' },
  { t: 'Ya enciende', d: 'Batería nueva, SSD y un Linux ligero.' },
  { t: 'Todo en su sitio', d: 'Fotos, documentos, marcadores y contraseñas guardadas, en las mismas carpetas de antes. A esto lo llamo el trasplante.' },
]

const FAQ = [
  { q: '¿Linux es un virus?', a: 'No. Es un sistema operativo gratuito, como Windows pero sin licencia. Android está basado en él y casi todos los servidores de internet lo usan. A los virus de toda la vida les cuesta mucho entrar.' },
  { q: '¿Voy a perder mis fotos?', a: 'No. Antes de tocar nada hago una copia de todo, y luego lo paso al sistema nuevo en las mismas carpetas.' },
  { q: '¿Podré usar WhatsApp, el correo y el banco?', a: 'Sí, desde el navegador (Firefox o Chrome), igual que ahora. Te dejo los accesos en el escritorio y, si quieres, las contraseñas guardadas.' },
  { q: '¿Y si no me apaño con Linux?', a: 'Te lo dejo con un aspecto parecido al que tenías. Tienes 6 meses de garantía, me puedes llamar y hay talleres para aprender. Si aun así no te convence, lo hablamos.' },
  { q: '¿Y si mi ordenador no tiene arreglo?', a: 'Te lo digo antes de cobrarte nada. Si no merece la pena, lo llevo al punto limpio con el disco borrado y te descuento 30 € en uno de los reacondicionados.' },
  { q: '¿Cuánto tarda?', a: 'Normalmente entre 5 y 7 días laborables desde que llega al taller. Con el modo exprés, 48 horas.' },
]

const SERVICIOS = [
  { to: '/precios', nombre: 'Renovación', linea: 'Limpieza, pasta térmica, Linux y tus archivos pasados. Las piezas, aparte.', precio: `desde ${eur(SERVICIO_BASE.precio)}` },
  { to: '/reacondicionados', nombre: 'Ordenadores de segunda mano', linea: 'Equipos que me han dejado, revisados y con un año de garantía.', precio: 'desde 95 €' },
  { to: '/precios#cuota', nombre: CUOTA_MANTENIMIENTO.nombre, linea: 'Una revisión al año y me llamas cuando tengas dudas.', precio: `${eur(CUOTA_MANTENIMIENTO.precio)}/mes` },
  { to: '/empresas', nombre: 'Oficinas, asociaciones y colegios', linea: 'Varios equipos a la vez, con factura y certificado de borrado de cada disco.', precio: 'presupuesto' },
  { to: '/talleres', nombre: 'Talleres para mayores', linea: 'Dos tardes para aprender a usarlo, en centros de mayores y asociaciones.', precio: 'gratis' },
]

function Tarjeta({ paso, textos, total }: { paso: number; textos: { t: string; d: string }[]; total: number }) {
  return (
    <AnimatePresence mode="wait">
      {paso >= 0 && (
        <motion.div
          key={paso}
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -10 }}
          transition={{ duration: 0.35 }}
          className="glass glass-refract w-full max-w-md p-6"
        >
          <p className="pixel text-xl text-phos">paso {paso + 1} de {total}</p>
          <h3 className="display mt-1 text-3xl md:text-4xl">{textos[paso].t}</h3>
          <p className="mt-2 text-lg text-bone/80">{textos[paso].d}</p>
        </motion.div>
      )}
    </AnimatePresence>
  )
}

function Escena3D({ children }: { children: React.ReactNode }) {
  if (!webglDisponible()) return null
  return (
    <ModelBoundary>
      <Suspense fallback={<div className="grid h-full place-items-center pixel text-xl text-phos/60">cargando el 3D...</div>}>{children}</Suspense>
    </ModelBoundary>
  )
}

export default function Inicio() {
  const gafas = useGafas()

  return (
    <>
      {/* Portada + desmontaje de la torre con el scroll */}
      <ScrollStage pantallas={gafas ? 5 : 7} pasos={PASOS_TORRE}>
        {(progreso, paso, visible, montado) => {
          const enHero = paso === -1 && (progreso.current ?? 0) < 0.5
          const alFinal = paso === -1 && (progreso.current ?? 0) >= 0.5
          return (
            <>
              <div className="absolute inset-0">{montado && <Escena3D><TowerStory progreso={progreso} efectos={!gafas} activo={visible} /></Escena3D>}</div>
              <div className="pointer-events-none absolute inset-0 bg-gradient-to-r from-ink/80 via-ink/20 to-transparent md:via-transparent" />
              <AnimatePresence>
                {enHero && (
                  <motion.div
                    key="hero"
                    className="absolute inset-0 flex items-end bg-gradient-to-t from-ink via-ink/70 to-ink/10 px-5 pb-[12vh] pt-28 md:items-center md:bg-none md:pb-0"
                    exit={{ opacity: 0, x: -40 }}
                    transition={{ duration: 0.4 }}
                  >
                    <div className="mx-auto w-full max-w-6xl">
                      <div className="max-w-[min(100%,46rem)]">
                        <p className="mb-5 text-bone/70">Arreglo de ordenadores en La Rinconada (Sevilla)</p>
                        <SplitTitle animar text="Tu PC|no está muerto." className="display text-[clamp(2.6rem,5.8vw,5.6rem)]" delay={0.1} />
                        <SplitTitle animar text="Está de parranda." as="p" className="display text-[clamp(2.6rem,5.8vw,5.6rem)] text-phos" delay={0.45} />
                        <p className="mt-7 max-w-md text-xl text-bone/80">
                          Te lo recojo, le cambio lo que haga falta, le pongo Linux y te lo devuelvo con todas tus fotos y archivos.
                        </p>
                        <div className="pointer-events-auto mt-7 flex flex-wrap gap-3">
                          <Link to="/recogida" className="btn btn-phos">Pedir recogida</Link>
                          <Link to="/precios" className="btn btn-ghost">¿Cuánto cuesta?</Link>
                        </div>
                      </div>
                    </div>
                  </motion.div>
                )}
                {alFinal && (
                  <motion.div key="fin" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} className="absolute inset-x-0 bottom-[10vh] px-5 text-center md:left-0 md:right-auto md:top-1/2 md:bottom-auto md:w-1/2 md:-translate-y-1/2 md:text-left">
                    <div className="mx-auto max-w-xl md:ml-[max(1.25rem,calc((100vw-72rem)/2))]">
                      <p className="display text-[clamp(2.4rem,5vw,4.6rem)]">Y vuelve a casa<br /><span className="text-phos">como nuevo, pero tuyo.</span></p>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
              <div className="absolute inset-x-0 bottom-6 flex justify-start px-5 md:bottom-12">
                <div className="mx-auto w-full max-w-6xl">
                  <Tarjeta paso={paso} textos={TEXTOS_TORRE} total={TEXTOS_TORRE.length} />
                </div>
              </div>
              <AnimatePresence>
                {enHero && (
                  <motion.p exit={{ opacity: 0 }} className="fx-only absolute bottom-6 left-1/2 hidden -translate-x-1/2 text-sm text-mute md:block">
                    Baja despacio y lo desmonto
                  </motion.p>
                )}
              </AnimatePresence>
            </>
          )
        }}
      </ScrollStage>

      {/* El problema */}
      <section className="mx-auto max-w-6xl px-5 pb-28 pt-32">
        <ScrollWords
          className="display max-w-5xl text-[clamp(1.9rem,4.4vw,3.8rem)] leading-[1.05]"
          text="Windows 10 ya no recibe actualizaciones de seguridad gratis, y muchos ordenadores que van bien no pueden pasar a Windows 11. Tirarlos es tirar dinero. Yo prefiero *arreglarlos.*"
        />
        <p className="mt-10 max-w-xl text-lg text-bone/75">
          La renovación completa son {eur(SERVICIO_BASE.precio)}, piezas aparte. Un portátil nuevo normalito ronda los 600 €, y luego hay que pasarle todo.
        </p>
      </section>

      {/* Portátil que arranca */}
      <ScrollStage pantallas={gafas ? 3 : 4} pasos={PASOS_PORTATIL}>
        {(progreso, paso, visible, montado) => (
          <>
            <div className="absolute inset-0">{montado && <Escena3D><LaptopBoot progreso={progreso} efectos={!gafas} activo={visible} /></Escena3D>}</div>
            <div className="absolute inset-x-0 bottom-6 px-5 md:bottom-12">
              <div className="mx-auto flex w-full max-w-6xl justify-end">
                <Tarjeta paso={paso} textos={TEXTOS_PORTATIL} total={TEXTOS_PORTATIL.length} />
              </div>
            </div>
          </>
        )}
      </ScrollStage>

      {/* Lo que hago: lista tipo ticket en vez de rejilla de tarjetas */}
      <section className="mx-auto max-w-4xl px-5 pt-32">
        <h2 className="display text-[clamp(1.8rem,3.4vw,2.6rem)]">Lo que hago en el taller</h2>
        <ul className="mt-8 border-t border-dashed border-bone/25">
          {SERVICIOS.map((s) => (
            <li key={s.to} className="border-b border-dashed border-bone/25">
              <Link to={s.to} className="group grid gap-1 py-5 transition-colors hover:bg-white/[0.03] md:grid-cols-[1fr_auto] md:items-baseline md:gap-8 md:px-2">
                <span>
                  <span className="text-xl font-bold group-hover:text-phos">{s.nombre}</span>
                  <span className="mt-1 block text-bone/70">{s.linea}</span>
                </span>
                <span className="font-mono text-lg text-phos md:text-right">{s.precio}</span>
              </Link>
            </li>
          ))}
        </ul>
      </section>

      {/* Recogida */}
      <section className="mx-auto mt-28 grid max-w-6xl items-start gap-10 px-5 md:grid-cols-[1fr_1.1fr]">
        <div>
          <h2 className="display text-[clamp(1.8rem,3.4vw,2.6rem)]">Cómo llega tu ordenador al taller</h2>
          <p className="mt-5 text-lg text-bone/80">
            Si vives a menos de 15 km de La Rinconada, pasa a por él un repartidor en bici de carga (es una empresa de reparto de aquí, yo no pedaleo). Si estás más lejos, te mando una caja acolchada y va por mensajería. También me lo puedes traer tú.
          </p>
        </div>
        <Reveal className="panel p-6 md:p-8">
          <CPChecker grande />
          <Link to="/recogida" className="btn btn-phos mt-2 w-full justify-center">Pedir la recogida</Link>
        </Reveal>
      </section>

      {/* Preguntas: abiertas, sin acordeón (son cortas y hay gente mayor leyendo) */}
      <section className="mx-auto mt-28 max-w-4xl px-5">
        <h2 className="display text-[clamp(1.8rem,3.4vw,2.6rem)]">Lo que me pregunta tu abuela<br /><span className="text-bone/60">(y tú también)</span></h2>
        <dl className="mt-10 grid gap-x-12 gap-y-8 md:grid-cols-2">
          {FAQ.map((f) => (
            <div key={f.q}>
              <dt className="text-xl font-bold">{f.q}</dt>
              <dd className="mt-2 text-bone/75">{f.a}</dd>
            </div>
          ))}
        </dl>
      </section>

      {/* Cierre: el único grande de la web */}
      <section className="mx-auto mt-32 max-w-6xl px-5">
        <div className="border-y border-phos/30 py-16 text-center md:py-20">
          <h2 className="display text-[clamp(2.6rem,7vw,6rem)]">¿Lo despertamos?</h2>
          <p className="mx-auto mt-4 max-w-md text-lg text-bone/75">Pide la recogida y te escribo para confirmar el día. Si prefieres hablar antes, llámame.</p>
          <div className="mt-8 flex flex-wrap justify-center gap-3">
            <Link to="/recogida" className="btn btn-phos text-lg">Pedir recogida</Link>
            <Link to="/como-funciona" className="btn btn-ghost text-lg">Cómo funciona</Link>
          </div>
        </div>
      </section>
    </>
  )
}
