import { lazy, Suspense, useCallback, useMemo, useState } from 'react'
import { Link } from 'react-router'
import { PageHero } from '../components/Fx'
import { REACONDICIONADOS, type Reacondicionado } from '../data/reacondicionados'
import { eur } from '../lib/precios'
import { Tarjeta } from '../components/tienda/Tarjeta'
import { Ficha } from '../components/tienda/Ficha'
import { RecorridoTienda } from '../components/tienda/RecorridoTienda'

const Panorama360 = lazy(() => import('../components/tienda/Panorama360').then((m) => ({ default: m.Panorama360 })))

const MAX = Math.max(...REACONDICIONADOS.map((r) => r.precio))
const MIN = Math.min(...REACONDICIONADOS.map((r) => r.precio))

export default function Reacondicionados() {
  const [tipo, setTipo] = useState<'todos' | Reacondicionado['tipo']>('todos')
  const [tope, setTope] = useState(MAX)
  const [abierto, setAbierto] = useState<string | null>(null)
  const cerrar = useCallback(() => setAbierto(null), [])

  const lista = useMemo(
    () => REACONDICIONADOS.filter((r) => (tipo === 'todos' || r.tipo === tipo) && r.precio <= tope).sort((a, b) => Number(!!a.vendido) - Number(!!b.vendido) || a.precio - b.precio),
    [tipo, tope],
  )

  return (
    <>
      <PageHero
        eyebrow="Tienda"
        title="Ordenadores de segunda mano que van bien."
        intro={<>Equipos que alguien iba a tirar y que he revisado pieza a pieza. Todos llevan SSD, Linux instalado y 1 año de garantía.</>}
      />

      <RecorridoTienda onAbrir={setAbierto} />

      <section className="mx-auto mt-16 max-w-6xl px-5">
        <h2 className="display mb-6 text-[2rem]">Todos los equipos</h2>
        <div className="flex flex-col gap-4 border-y hairline py-4 md:flex-row md:items-center md:justify-between">
          <div className="flex flex-wrap gap-1" role="group" aria-label="Tipo de equipo">
            {(
              [
                ['todos', 'Todos'],
                ['portatil', 'Portátiles'],
                ['sobremesa', 'Sobremesa'],
              ] as const
            ).map(([id, txt]) => (
              <button
                key={id}
                onClick={() => setTipo(id)}
                aria-pressed={tipo === id}
                className={`rounded-lg px-4 py-2 font-bold transition ${tipo === id ? 'bg-phos text-ink' : 'text-bone/80 hover:bg-white/10'}`}
              >
                {txt}
              </button>
            ))}
          </div>
          <label className="flex items-center gap-4">
            <span className="whitespace-nowrap font-bold">Hasta {eur(tope)}</span>
            <input
              type="range"
              min={MIN}
              max={MAX}
              step={5}
              value={tope}
              onChange={(e) => setTope(Number(e.target.value))}
              className="w-full accent-[#3dff7a] md:w-56"
              aria-label="Precio máximo"
            />
          </label>
        </div>

        <div className="mt-10 grid gap-x-5 gap-y-8 sm:grid-cols-2 lg:grid-cols-3">
          {lista.map((r) => (
            <Tarjeta key={r.id} r={r} />
          ))}
        </div>
        {lista.length === 0 && <p className="mt-10 text-center text-lg text-amber">Con ese precio ahora mismo no tengo nada. Sube un poco el límite.</p>}
        <p className="mt-8 text-sm text-mute">
          Son ejemplos de lo que suele pasar por el taller; lo que hay cambia cada semana. Si buscas algo en concreto, <Link to="/contacto" className="underline underline-offset-4 hover:text-phos">pregúntame</Link>.
        </p>
      </section>

      <Suspense fallback={null}>
        <Panorama360 onAbrir={setAbierto} />
      </Suspense>

      <section className="mx-auto mt-24 max-w-3xl px-5">
        <h2 className="display text-[2rem]">¿Tienes uno que ya no usas?</h2>
        <p className="mt-4 text-lg text-bone/80">
          Te lo compro o te lo descuento del precio de otro. Antes de nada te digo cuánto vale, y lo primero que hago cuando llega es borrar el disco de forma segura, con certificado. Si no tiene arreglo, lo llevo a reciclar como manda la ley de residuos electrónicos (RAEE).
        </p>
        <p className="mt-4">
          <Link to="/contacto" state={{ tipo: 'reacondicionado', mensaje: 'Hola, tengo un ordenador que ya no uso y quería saber si os interesa.' }} className="font-bold text-phos underline underline-offset-4">
            Contarme qué tienes
          </Link>
        </p>
      </section>
      <Ficha id={abierto} onClose={cerrar} />
    </>
  )
}
