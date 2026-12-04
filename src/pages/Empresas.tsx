import { useState } from 'react'
import { Link } from 'react-router'
import { PageHero } from '../components/Fx'
import { SERVICIO_BASE, eur } from '../lib/precios'

const PASOS = [
  {
    t: 'Me cuentas qué tenéis',
    d: 'Cuántos equipos, de qué tipo y para qué los usáis. Me vale una lista aproximada; si no la tenéis, me paso a verlos.',
  },
  {
    t: 'Te paso un presupuesto por lote',
    d: `En 48 horas laborables. Parto de ${eur(SERVICIO_BASE.precio)} por equipo con IVA y, a partir de 10 equipos, te doy un precio cerrado por todo el lote. Las piezas se suman según lo que necesite cada uno.`,
  },
  {
    t: 'Se recogen',
    d: 'Dentro del área de Sevilla los recoge en furgoneta eléctrica el repartidor con el que trabajo. Si estáis más lejos, van por mensajería en cajas.',
  },
  {
    t: 'Los renuevo por tandas',
    d: 'Si no os podéis quedar sin ordenadores, los hago de cinco en cinco: unos vuelven mientras se van otros. Todos con la misma configuración y los programas que usáis.',
  },
  {
    t: 'Vuelven con los papeles',
    d: 'Factura con el IVA desglosado, un certificado de borrado seguro por cada disco que retiro (con su número de serie) y una hoja con lo que lleva cada equipo.',
  },
]

export default function Empresas() {
  const [n, setN] = useState(10)
  const precioNuevo = 600 // supuesto orientativo, el mismo que en la página de inicio

  return (
    <>
      <PageHero
        eyebrow="Empresas, asociaciones y colegios"
        title="Arreglar los ordenadores de la oficina sale más barato."
        intro={<>Renuevo los equipos de oficinas pequeñas, asociaciones y colegios por lotes: les cambio lo que haga falta, les pongo Linux con los programas que usáis y borro los datos viejos con certificado.</>}
      />

      {/* ---------- CUENTAS ---------- */}
      <section className="mx-auto max-w-6xl px-5">
        <div className="panel grid gap-8 p-6 md:grid-cols-[1fr_1.2fr] md:items-center md:p-10">
          <div>
            <label htmlFor="n-equipos" className="display block text-3xl md:text-4xl">
              Tenemos <span className="text-phos">{n}</span> {n === 1 ? 'equipo' : 'equipos'}
            </label>
            <input id="n-equipos" type="range" min={1} max={50} value={n} onChange={(e) => setN(Number(e.target.value))} className="mt-6 w-full accent-[#3dff7a]" />
            <p className="hint">Pongo {eur(precioNuevo)} por equipo nuevo como referencia. Es una estimación, no el precio de ninguna tienda.</p>
          </div>
          <div className="grid gap-4">
            {[
              { label: 'Comprarlos nuevos', valor: n * precioNuevo, ancho: 1, color: 'bg-white/25' },
              { label: 'Renovarlos (desde)', valor: n * SERVICIO_BASE.precio, ancho: SERVICIO_BASE.precio / precioNuevo, color: 'bg-phos' },
            ].map((b) => (
              <div key={b.label}>
                <div className="flex justify-between gap-4 text-lg">
                  <span className="font-bold">{b.label}</span>
                  <span className="font-mono">{eur(b.valor)}</span>
                </div>
                <div className="mt-2 h-3 overflow-hidden rounded-sm bg-white/5">
                  <div className={`h-full rounded-sm ${b.color} transition-[width] duration-500`} style={{ width: `${b.ancho * 100}%` }} />
                </div>
              </div>
            ))}
            <p className="mt-2 text-xl">
              Diferencia: <strong className="text-phos">{eur(n * (precioNuevo - SERVICIO_BASE.precio))}</strong>, antes de sumar piezas.
            </p>
          </div>
        </div>
      </section>

      {/* ---------- PROCESO ---------- */}
      <section className="mx-auto mt-24 max-w-3xl px-5">
        <h2 className="display text-[2rem]">Cómo se hace un lote</h2>
        <ol className="mt-8 grid gap-7">
          {PASOS.map((p, i) => (
            <li key={p.t} className="grid grid-cols-[2.5rem_1fr] gap-3">
              <span className="pixel text-3xl leading-none text-phos">{i + 1}.</span>
              <div>
                <h3 className="text-xl font-bold">{p.t}</h3>
                <p className="mt-1.5 text-lg text-bone/80">{p.d}</p>
              </div>
            </li>
          ))}
        </ol>
      </section>

      {/* ---------- PARA QUIÉN Y PAPELEO ---------- */}
      <section className="mx-auto mt-20 max-w-3xl px-5">
        <p className="text-lg text-bone/80">
          Suele encajar con asociaciones de vecinos con dos ordenadores en el local, academias con un aula de portátiles que no pueden pasar a Windows 11, AMPAs que buscan equipos para el alumnado y oficinas pequeñas (gestorías, clínicas, talleres) con equipos lentos y datos que hay que borrar bien.
        </p>
        <p className="mt-5 text-lg text-bone/80">
          Estoy dado de alta como autónomo, así que la factura va en regla y con el IVA desglosado. Si después queréis revisión anual y soporte por teléfono, cada equipo puede ir con el plan{' '}
          <Link to="/precios#cuota" className="text-phos underline underline-offset-4">Siempre Encendido</Link>.
        </p>
        <p className="mt-10 text-lg">
          Para pedir presupuesto,{' '}
          <Link
            to="/contacto"
            state={{ tipo: 'empresa', mensaje: 'Hola, somos [nombre de la entidad] y tenemos unos [número] equipos que queremos renovar. ' }}
            className="font-bold text-phos underline underline-offset-4"
          >
            escríbeme con cuántos equipos tenéis
          </Link>{' '}
          y te contesto en 48 horas laborables.
        </p>
      </section>
    </>
  )
}
