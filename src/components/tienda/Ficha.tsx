import { useEffect, useRef } from 'react'
import { AnimatePresence, motion } from 'motion/react'
import { REACONDICIONADOS } from '../../data/reacondicionados'
import { Tarjeta } from './Tarjeta'

/** Ficha de un equipo que se abre al pulsarlo dentro de la tienda (recorrido o 360°). */
export function Ficha({ id, onClose }: { id: string | null; onClose: () => void }) {
  const r = REACONDICIONADOS.find((x) => x.id === id)
  const cerrar = useRef<HTMLButtonElement>(null)

  useEffect(() => {
    if (!r) return
    const prev = document.activeElement as HTMLElement | null
    cerrar.current?.focus()
    const esc = (e: KeyboardEvent) => e.key === 'Escape' && onClose()
    addEventListener('keydown', esc)
    return () => {
      removeEventListener('keydown', esc)
      prev?.focus()
    }
  }, [r, onClose])

  return (
    <AnimatePresence>
      {r && (
        <motion.div
          className="fixed inset-0 z-[80] flex items-end justify-center bg-ink/70 p-3 backdrop-blur-sm md:items-center"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          onClick={onClose}
          role="dialog"
          aria-modal="true"
          aria-label={r.modelo}
        >
          <motion.div
            className="relative w-full max-w-sm"
            initial={{ y: 30 }}
            animate={{ y: 0 }}
            exit={{ y: 30 }}
            transition={{ duration: 0.25 }}
            onClick={(e) => e.stopPropagation()}
          >
            <button ref={cerrar} onClick={onClose} className="absolute -top-12 right-0 rounded-lg bg-bone px-3 py-2 font-bold text-ink">
              Cerrar
            </button>
            <Tarjeta r={r} />
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
