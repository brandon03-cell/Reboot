import { useMemo, useState } from 'react'
import { AnimatePresence, motion } from 'motion/react'
import { analizarCP, type ResultadoCP } from '../lib/codigoPostal'
import { RECOGIDA, eur } from '../lib/precios'

export function IconoBici({ className = '' }: { className?: string }) {
  return (
    <svg viewBox="0 0 120 64" className={className} fill="none" stroke="currentColor" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <circle cx="18" cy="48" r="13" />
      <circle cx="100" cy="48" r="13" />
      <path d="M18 48h30l14-22h22l16 22M48 48 38 26h-8M62 26l-6-12h-8" />
      <rect x="64" y="8" width="28" height="18" rx="3" className="fill-phos/20" />
    </svg>
  )
}
export function IconoCaja({ className = '' }: { className?: string }) {
  return (
    <svg viewBox="0 0 120 64" className={className} fill="none" stroke="currentColor" strokeWidth="4" strokeLinejoin="round" aria-hidden="true">
      <path d="M30 18 60 6l30 12v32L60 62 30 50z" className="fill-phos/10" />
      <path d="M30 18l30 12 30-12M60 30v32M45 12l30 12" />
    </svg>
  )
}

/** Comprueba el código postal y dice si va la bici o la caja. */
export function CPChecker({ onResultado, grande = false, valorInicial = '' }: { onResultado?: (r: ResultadoCP) => void; grande?: boolean; valorInicial?: string }) {
  const [cp, setCp] = useState(valorInicial)
  const r = useMemo(() => (cp.replace(/\D/g, '').length === 5 ? analizarCP(cp) : null), [cp])

  return (
    <div>
      <label htmlFor="cp-check" className="label">Tu código postal</label>
      <input
        id="cp-check"
        inputMode="numeric"
        autoComplete="postal-code"
        maxLength={5}
        placeholder="41309"
        value={cp}
        onChange={(e) => {
          const v = e.target.value.replace(/\D/g, '').slice(0, 5)
          setCp(v)
          if (v.length === 5) onResultado?.(analizarCP(v))
        }}
        className={`field pixel tracking-[0.3em] ${grande ? '!py-4 text-4xl' : 'text-3xl'}`}
      />
      <div aria-live="polite" className="min-h-[7.5rem]">
        <AnimatePresence mode="wait">
          {r && (
            <motion.div
              key={r.valido ? r.metodo + r.cp : 'error'}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="mt-4 flex items-start gap-4"
            >
              {!r.valido ? (
                <p className="text-amber">{r.motivo}</p>
              ) : (
                <>
                  {r.metodo === 'local' ? (
                    <motion.div initial={{ x: -60 }} animate={{ x: 0 }} transition={{ type: 'spring', stiffness: 80 }}>
                      <IconoBici className="h-14 w-24 shrink-0 text-phos" />
                    </motion.div>
                  ) : (
                    <motion.div initial={{ rotate: -20, scale: 0.6 }} animate={{ rotate: 0, scale: 1 }} transition={{ type: 'spring' }}>
                      <IconoCaja className="h-14 w-24 shrink-0 text-phos" />
                    </motion.div>
                  )}
                  <div>
                    <p className="text-lg font-bold">
                      {r.metodo === 'local' ? 'Va la bici' : r.metodo === 'mensajeria' ? 'Va la caja' : 'Te escribo con el precio'}
                      {r.metodo !== 'consultar' && <span className="ml-2 text-phos">{eur(RECOGIDA[r.metodo].precio)} ida y vuelta</span>}
                    </p>
                    <p className="text-bone/75">{r.mensaje}</p>
                  </div>
                </>
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  )
}
