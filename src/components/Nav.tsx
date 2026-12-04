import { useEffect, useState } from 'react'
import { Link, NavLink, useLocation } from 'react-router'
import { AnimatePresence, motion } from 'motion/react'
import { Logo } from './Logo'
import { setGafas, useGafas } from '../hooks/useGafas'

export const ENLACES = [
  { to: '/como-funciona', label: 'Cómo funciona' },
  { to: '/precios', label: 'Precios' },
  { to: '/reacondicionados', label: 'Tienda' },
  { to: '/empresas', label: 'Empresas' },
  { to: '/talleres', label: 'Talleres' },
  { to: '/nosotros', label: 'Quién soy' },
  { to: '/contacto', label: 'Contacto' },
]

export function BotonGafas({ compacto = false }: { compacto?: boolean }) {
  const gafas = useGafas()
  return (
    <button
      onClick={() => setGafas(!gafas)}
      aria-pressed={gafas}
      title="Letra más grande y menos animaciones"
      className={`flex items-center gap-2 rounded-full px-3 py-2 text-sm font-bold transition ${gafas ? 'bg-phos text-ink' : 'text-bone/80 hover:bg-white/10'}`}
    >
      <svg width="22" height="14" viewBox="0 0 22 14" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
        <circle cx="5" cy="8" r="4" /><circle cx="17" cy="8" r="4" /><path d="M9 7.5c1.2-1 2.8-1 4 0M1 7 2.5 2M21 7 19.5 2" />
      </svg>
      {!compacto && <span>{gafas ? 'Modo gafas: sí' : 'Modo gafas'}</span>}
    </button>
  )
}

export function Nav() {
  const [abierto, setAbierto] = useState(false)
  const [scrolled, setScrolled] = useState(false)
  const loc = useLocation()
  useEffect(() => setAbierto(false), [loc.pathname])
  useEffect(() => {
    const f = () => setScrolled(scrollY > 30)
    f()
    addEventListener('scroll', f, { passive: true })
    return () => removeEventListener('scroll', f)
  }, [])

  return (
    <header className="fixed inset-x-0 top-0 z-50 flex justify-center px-3 pt-3">
      <nav
        className={`glass glass-pill glass-refract flex w-full max-w-6xl items-center justify-between gap-2 py-2 pl-4 pr-2 transition-all duration-500 ${scrolled ? 'bg-ink/70' : 'bg-ink/30'}`}
        aria-label="Principal"
      >
        <Link to="/" className="relative z-10 shrink-0 text-bone" aria-label="Reboot, inicio">
          <Logo size={30} />
        </Link>
        <ul className="relative z-10 hidden items-center gap-0.5 lg:flex">
          {ENLACES.map((e) => (
            <li key={e.to}>
              <NavLink
                to={e.to}
                className={({ isActive }) =>
                  `rounded-full px-3 py-2 text-[0.92rem] font-semibold transition ${isActive ? 'bg-white/12 text-bone' : 'text-bone/75 hover:text-bone'}`
                }
              >
                {e.label}
              </NavLink>
            </li>
          ))}
        </ul>
        <div className="relative z-10 flex items-center gap-1">
          <BotonGafas compacto />
          <Link to="/seguimiento" className="hidden rounded-full px-3 py-2 text-sm font-semibold text-bone/80 hover:text-bone sm:block">
            Mi pedido
          </Link>
          <Link to="/recogida" className="btn btn-phos whitespace-nowrap !px-4 !py-2.5 text-sm">
            <span className="hidden sm:inline">Pedir recogida</span>
            <span className="sm:hidden">Recogida</span>
          </Link>
          <button className="rounded-full p-2.5 lg:hidden" onClick={() => setAbierto((v) => !v)} aria-expanded={abierto} aria-label="Menú">
            <svg width="22" height="22" viewBox="0 0 22 22" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
              {abierto ? <path d="M5 5l12 12M17 5 5 17" /> : <path d="M3 7h16M3 15h16" />}
            </svg>
          </button>
        </div>
      </nav>
      <AnimatePresence>
        {abierto && (
          <motion.div
            initial={{ opacity: 0, y: -12, scale: 0.98 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -12, scale: 0.98 }}
            transition={{ duration: 0.35, ease: [0.16, 1, 0.3, 1] }}
            className="glass glass-solid absolute inset-x-3 top-[4.6rem] p-3 lg:hidden"
          >
            <ul className="relative z-10 grid gap-1">
              {[...ENLACES, { to: '/seguimiento', label: 'Seguir mi pedido' }].map((e) => (
                <li key={e.to}>
                  <NavLink to={e.to} className="display block rounded-2xl px-4 py-3 text-2xl hover:bg-white/8">
                    {e.label}
                  </NavLink>
                </li>
              ))}
            </ul>
          </motion.div>
        )}
      </AnimatePresence>
    </header>
  )
}
