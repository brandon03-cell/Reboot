import { useEffect, useState } from 'react'
import { AnimatePresence, motion } from 'motion/react'
import { LogoMark } from './Logo'

// Pantalla de arranque tipo BIOS. Sale una vez por visita y se salta con cualquier tecla o clic.
const LINEAS: [string, string?][] = [
  ['REBOOT BIOS v2.7  (C) Taller de La Rinconada'],
  ['Procesador ............................', 'cansado pero vivo'],
  ['Memoria: 2048 MB ......................', 'ampliable'],
  ['Disco duro mecánico de 2012 ...........', 'ruidoso'],
  ['Buscando Windows 10 ...................', 'sin soporte'],
  ['Buscando ganas de vivir ...............', 'OK'],
  ['Cargando segunda oportunidad ..........', 'OK'],
  [''],
  ['Pulsa cualquier tecla o espera sentado_'],
]

export function BootScreen({ onDone }: { onDone: () => void }) {
  const [n, setN] = useState(0)
  const [fase, setFase] = useState<'post' | 'logo' | 'fin'>('post')

  useEffect(() => {
    const salir = () => setFase('fin')
    addEventListener('keydown', salir)
    addEventListener('pointerdown', salir)
    return () => {
      removeEventListener('keydown', salir)
      removeEventListener('pointerdown', salir)
    }
  }, [])

  useEffect(() => {
    if (fase !== 'post') return
    if (n >= LINEAS.length) {
      const t = setTimeout(() => setFase('logo'), 450)
      return () => clearTimeout(t)
    }
    const t = setTimeout(() => setN((v) => v + 1), n === 0 ? 350 : 190 + Math.random() * 170)
    return () => clearTimeout(t)
  }, [n, fase])

  useEffect(() => {
    if (fase === 'logo') {
      const t = setTimeout(() => setFase('fin'), 1500)
      return () => clearTimeout(t)
    }
    if (fase === 'fin') {
      const t = setTimeout(onDone, 700)
      return () => clearTimeout(t)
    }
  }, [fase, onDone])

  return (
    <AnimatePresence>
      {fase !== 'fin' && (
        <motion.div
          key="boot"
          className="scanlines fixed inset-0 z-[100] flex flex-col bg-ink"
          exit={{ clipPath: 'inset(50% 0 50% 0)', filter: 'brightness(3)' }}
          transition={{ duration: 0.6, ease: [0.7, 0, 0.84, 0] }}
          aria-hidden="true"
        >
          {fase === 'post' ? (
            <div className="crt-flicker pixel p-6 text-[clamp(1.1rem,2.6vw,1.9rem)] leading-snug text-phos text-glow md:p-12">
              {LINEAS.slice(0, n).map(([a, b], i) => (
                <p key={i} className="min-h-[1.2em] whitespace-pre-wrap">
                  {a}{' '}
                  {b && <span className={b === 'OK' ? 'text-bone' : 'text-amber'}>{b}</span>}
                </p>
              ))}
            </div>
          ) : (
            <motion.div className="m-auto flex flex-col items-center gap-6 text-bone" initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }}>
              <LogoMark size={120} animated />
              <p className="pixel text-2xl text-phos">reiniciando...</p>
            </motion.div>
          )}
        </motion.div>
      )}
    </AnimatePresence>
  )
}
