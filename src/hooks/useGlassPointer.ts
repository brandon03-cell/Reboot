import { useEffect } from 'react'

// Mueve el reflejo de todos los elementos .glass siguiendo el ratón.
export function useGlassPointer() {
  useEffect(() => {
    let raf = 0
    const onMove = (e: PointerEvent) => {
      cancelAnimationFrame(raf)
      raf = requestAnimationFrame(() => {
        document.querySelectorAll<HTMLElement>('.glass').forEach((el) => {
          const r = el.getBoundingClientRect()
          if (r.bottom < -200 || r.top > innerHeight + 200) return
          el.style.setProperty('--mx', `${e.clientX - r.left}px`)
          el.style.setProperty('--my', `${e.clientY - r.top}px`)
        })
      })
    }
    addEventListener('pointermove', onMove, { passive: true })
    return () => removeEventListener('pointermove', onMove)
  }, [])
}
