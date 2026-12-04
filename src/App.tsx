import { lazy, Suspense, useCallback, useEffect, useState } from 'react'
import { Outlet, useLocation } from 'react-router'
import { motion } from 'motion/react'
import { Nav } from './components/Nav'
import { Footer } from './components/Footer'
import { BootScreen } from './components/BootScreen'
import { LiquidGlassDefs } from './components/LiquidGlassDefs'
import { ScrollToTop } from './components/ScrollToTop'
import { useMovimiento } from './hooks/useGafas'
import { iniciarScrollSuave } from './lib/scroll'

export default function App() {
  const movimiento = useMovimiento()
  const loc = useLocation()
  const [boot, setBoot] = useState(() => loc.pathname === '/' && !sessionStorage.getItem('reboot-booted'))
  const fin = useCallback(() => {
    sessionStorage.setItem('reboot-booted', '1')
    setBoot(false)
  }, [])
  useEffect(() => iniciarScrollSuave(), [])

  return (
    <>
      <LiquidGlassDefs />
      {boot && movimiento && <BootScreen onDone={fin} />}
      <ScrollToTop />
      <a href="#contenido" className="sr-only focus:not-sr-only focus:fixed focus:left-3 focus:top-3 focus:z-[200] focus:rounded-full focus:bg-phos focus:px-4 focus:py-2 focus:text-ink">
        Saltar al contenido
      </a>
      <Nav />
      <motion.main
        id="contenido"
        key={loc.pathname}
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.4 }}
      >
        <Suspense fallback={<div className="grid min-h-svh place-items-center pixel text-2xl text-phos">cargando_</div>}>
          <Outlet />
        </Suspense>
      </motion.main>
      <Footer />
    </>
  )
}

export const paginas = {
  Inicio: lazy(() => import('./pages/Inicio')),
  ComoFunciona: lazy(() => import('./pages/ComoFunciona')),
  Precios: lazy(() => import('./pages/Precios')),
  Recogida: lazy(() => import('./pages/Recogida')),
  Seguimiento: lazy(() => import('./pages/Seguimiento')),
  Reacondicionados: lazy(() => import('./pages/Reacondicionados')),
  Empresas: lazy(() => import('./pages/Empresas')),
  Talleres: lazy(() => import('./pages/Talleres')),
  Nosotros: lazy(() => import('./pages/Nosotros')),
  Contacto: lazy(() => import('./pages/Contacto')),
  NoEncontrado: lazy(() => import('./pages/NoEncontrado')),
}
