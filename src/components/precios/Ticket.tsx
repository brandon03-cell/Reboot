import { useMemo } from 'react'
import { AnimatePresence, motion } from 'motion/react'
import { eur } from '../../lib/precios'

type Linea = { nombre: string; precio: number }

/** Código de barras falso pero muy convincente, generado a partir de un texto. */
function CodigoBarras({ texto }: { texto: string }) {
  const barras = useMemo(() => {
    let h = 7
    const out: number[] = []
    for (let i = 0; i < 46; i++) {
      h = (h * 31 + texto.charCodeAt(i % texto.length)) % 997
      out.push(1 + (h % 3))
    }
    return out
  }, [texto])
  let x = 0
  return (
    <svg viewBox="0 0 160 36" className="h-10 w-full" aria-hidden="true" preserveAspectRatio="none">
      {barras.map((w, i) => {
        const r = i % 2 === 0 ? <rect key={i} x={x} y={0} width={w} height={36} fill="#1b1b1b" /> : null
        x += w + 0.6
        return r
      })}
    </svg>
  )
}

/** Ticket de papel térmico que "imprime" las líneas al añadirlas. */
export function Ticket({
  lineas,
  base,
  iva,
  total,
  numero = '0001',
  pie = 'Gracias por no tirarlo.',
}: {
  lineas: Linea[]
  base: number
  iva: number
  total: number
  numero?: string
  pie?: string
}) {
  const fecha = new Date().toLocaleDateString('es-ES', { day: '2-digit', month: '2-digit', year: 'numeric' })
  return (
    <div className="receipt relative px-6 pb-10 pt-7 text-[0.95rem] shadow-[0_30px_80px_-30px_rgb(0_0_0/0.9)]" role="region" aria-label="Presupuesto estimado">
      <div className="text-center">
        <p className="text-lg font-bold tracking-[0.25em]">REBOOT</p>
        <p className="text-xs tracking-widest">REPARACIÓN DE ORDENADORES</p>
        <p className="text-xs">La Rinconada (Sevilla)</p>
      </div>
      <div className="my-4 flex justify-between border-y border-dashed border-black/40 py-2 text-xs">
        <span>PRESUPUESTO Nº {numero}</span>
        <span>{fecha}</span>
      </div>
      <ul className="space-y-0.5" aria-live="polite">
        <AnimatePresence initial={false}>
          {lineas.map((l) => (
            <motion.li
              key={l.nombre}
              layout
              initial={{ height: 0, opacity: 0, clipPath: 'inset(0 0 100% 0)' }}
              animate={{ height: 'auto', opacity: 1, clipPath: 'inset(0 0 0% 0)' }}
              exit={{ height: 0, opacity: 0 }}
              transition={{ duration: 0.45, ease: [0.16, 1, 0.3, 1] }}
              className="overflow-hidden"
            >
              <div className="flex items-baseline gap-2 py-1">
                <span className="uppercase">{l.nombre}</span>
                <span className="min-w-4 flex-1 translate-y-[-3px] border-b border-dotted border-black/40" aria-hidden="true" />
                <span className="tabular-nums">{l.precio === 0 ? 'GRATIS' : eur(l.precio)}</span>
              </div>
            </motion.li>
          ))}
        </AnimatePresence>
      </ul>
      <motion.div layout className="mt-4 space-y-1 border-t border-dashed border-black/40 pt-3 text-sm">
        <div className="flex justify-between"><span>BASE IMPONIBLE</span><span className="tabular-nums">{eur(base)}</span></div>
        <div className="flex justify-between"><span>IVA 21 %</span><span className="tabular-nums">{eur(iva)}</span></div>
      </motion.div>
      <motion.div layout className="mt-3 flex items-baseline justify-between border-y-2 border-black py-2">
        <span className="text-lg font-bold">TOTAL</span>
        <motion.span key={total} initial={{ scale: 1.25 }} animate={{ scale: 1 }} className="text-3xl font-bold tabular-nums">
          {eur(total)}
        </motion.span>
      </motion.div>
      <p className="mt-2 text-center text-xs">IVA INCLUIDO. PRECIO ESTIMADO</p>
      <motion.div layout className="mt-5">
        <CodigoBarras texto={lineas.map((l) => l.nombre).join('') + total} />
        <p className="mt-2 text-center text-xs tracking-widest">*** {pie.toUpperCase()} ***</p>
      </motion.div>
    </div>
  )
}
