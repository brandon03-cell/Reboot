import { useEffect, useState } from 'react'
import { Link, useLocation } from 'react-router'
import { motion } from 'motion/react'

const LINEAS = (ruta: string) => [
  'Kernel panic - not syncing: página no encontrada',
  `CPU: 0 PID: 404 Comm: navegador  Ruta: ${ruta}`,
  'Call Trace:',
  '  buscar_pagina+0x404/0x404',
  '  preguntar_al_disco+0x2a/0x50   [el disco dice que no sabe nada]',
  '  mirar_debajo_del_sofa+0x13/0x37',
  '  llamar_a_la_pagina+0x00/0x00   [no lo coge]',
  '---[ fin del rastro: se ha ido de parranda ]---',
]

export default function NoEncontrado() {
  const { pathname } = useLocation()
  const lineas = LINEAS(pathname)
  const [n, setN] = useState(0)

  useEffect(() => {
    if (n >= lineas.length) return
    const t = setTimeout(() => setN((v) => v + 1), 160)
    return () => clearTimeout(t)
  }, [n, lineas.length])

  return (
    <section className="relative flex min-h-svh items-center px-5 pb-20 pt-32">
      <div className="mx-auto w-full max-w-5xl">
        <div className="scanlines overflow-hidden rounded-lg border border-phos/25 bg-[#020403]">
          <div className="crt-flicker relative z-10 p-6 font-mono text-sm text-phos md:p-10 md:text-base">
            {lineas.slice(0, n).map((l, i) => (
              <p key={i} className={`whitespace-pre-wrap ${i === lineas.length - 1 ? 'text-amber' : ''}`}>
                {l}
              </p>
            ))}
            {n >= lineas.length && <p className="caret mt-2" />}
          </div>
        </div>

        <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 1.3, duration: 0.5 }} className="mt-14">
          <p className="pixel text-3xl text-phos">Error 404</p>
          <h1 className="display mt-2 text-[clamp(2.4rem,6vw,5rem)]">
            Esta página se ha ido <span className="text-phos">de parranda.</span>
          </h1>
          <p className="mt-6 max-w-xl text-xl text-bone/80">
            He buscado en el disco, en la memoria y debajo del sofá, y nada. Seguramente el enlace está mal escrito.
          </p>
          <div className="mt-10 flex flex-wrap gap-3">
            <Link to="/" className="btn btn-phos text-lg">Reiniciar (volver al inicio)</Link>
            <Link to="/contacto" className="btn btn-ghost text-lg">Avisarme del enlace roto</Link>
          </div>
        </motion.div>
      </div>
    </section>
  )
}
