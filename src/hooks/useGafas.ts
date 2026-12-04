import { useEffect, useState, useSyncExternalStore } from 'react'

// "Modo gafas": letra grande y casi sin animaciones. Se recuerda entre visitas.
const KEY = 'reboot-gafas'
const listeners = new Set<() => void>()
let gafas = typeof localStorage !== 'undefined' && localStorage.getItem(KEY) === '1'

function aplicar() {
  document.documentElement.classList.toggle('gafas', gafas)
}
if (typeof document !== 'undefined') aplicar()

export function setGafas(v: boolean) {
  gafas = v
  localStorage.setItem(KEY, v ? '1' : '0')
  aplicar()
  listeners.forEach((l) => l())
}

export function useGafas() {
  return useSyncExternalStore(
    (l) => (listeners.add(l), () => listeners.delete(l)),
    () => gafas,
  )
}

// Animaciones "pesadas": desactivadas con modo gafas o si el sistema pide menos movimiento
export function useMovimiento() {
  const g = useGafas()
  const [reduce, setReduce] = useState(() => matchMedia('(prefers-reduced-motion: reduce)').matches)
  useEffect(() => {
    const m = matchMedia('(prefers-reduced-motion: reduce)')
    const f = () => setReduce(m.matches)
    m.addEventListener('change', f)
    return () => m.removeEventListener('change', f)
  }, [])
  return !g && !reduce
}
