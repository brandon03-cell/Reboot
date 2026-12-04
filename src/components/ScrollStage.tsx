import { useEffect, useRef, useState, type ReactNode, type RefObject } from 'react'
import { ScrollTrigger } from '../lib/scroll'

/**
 * Sección alta (altura = `pantallas` x 100vh) con un escenario pegado arriba.
 * Calcula el progreso del scroll (0 → 1) y lo pasa por ref (para el 3D, sin re-renders)
 * y como "paso activo" (para los textos).
 */
export function ScrollStage({
  pantallas,
  pasos,
  children,
  className = '',
}: {
  pantallas: number
  pasos: { desde: number; hasta: number }[]
  children: (progreso: RefObject<number>, paso: number, visible: boolean, montado: boolean) => ReactNode
  className?: string
}) {
  const ref = useRef<HTMLElement>(null)
  const progreso = useRef(0)
  const [paso, setPaso] = useState(-1)
  const [visible, setVisible] = useState(false)
  // una vez visto, el 3D se queda montado (solo se pausa) para no crear contextos WebGL nuevos cada vez
  const [montado, setMontado] = useState(false)

  useEffect(() => {
    if (!ref.current) return
    const st = ScrollTrigger.create({
      trigger: ref.current,
      start: 'top top',
      end: 'bottom bottom',
      onUpdate: (s) => {
        progreso.current = s.progress
        const i = pasos.findIndex((x) => s.progress >= x.desde && s.progress < x.hasta)
        setPaso(i)
      },
    })
    const io = new IntersectionObserver(([e]) => {
      setVisible(e.isIntersecting)
      if (e.isIntersecting) setMontado(true)
    }, { rootMargin: '200px' })
    io.observe(ref.current)
    return () => {
      st.kill()
      io.disconnect()
    }
  }, [pasos])

  return (
    <section ref={ref} className={`relative ${className}`} style={{ height: `${pantallas * 100}svh` }}>
      <div className="sticky top-0 h-svh overflow-hidden">{children(progreso, paso, visible, montado)}</div>
    </section>
  )
}
