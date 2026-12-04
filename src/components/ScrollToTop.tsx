import { useEffect } from 'react'
import { useLocation } from 'react-router'
import { scrollArriba, ScrollTrigger } from '../lib/scroll'

export function ScrollToTop() {
  const { pathname } = useLocation()
  useEffect(() => {
    scrollArriba()
    const t = setTimeout(() => ScrollTrigger.refresh(), 400)
    return () => clearTimeout(t)
  }, [pathname])
  return null
}
