import { StrictMode, createElement, type ComponentType } from 'react'
import { createRoot } from 'react-dom/client'
import { createBrowserRouter, RouterProvider } from 'react-router'
import App, { paginas as P } from './App'
import './styles.css'

const r = (C: ComponentType) => createElement(C)

const router = createBrowserRouter([
  {
    path: '/',
    element: <App />,
    children: [
      { index: true, element: r(P.Inicio) },
      { path: 'como-funciona', element: r(P.ComoFunciona) },
      { path: 'precios', element: r(P.Precios) },
      { path: 'recogida', element: r(P.Recogida) },
      { path: 'seguimiento', element: r(P.Seguimiento) },
      { path: 'reacondicionados', element: r(P.Reacondicionados) },
      { path: 'empresas', element: r(P.Empresas) },
      { path: 'talleres', element: r(P.Talleres) },
      { path: 'nosotros', element: r(P.Nosotros) },
      { path: 'contacto', element: r(P.Contacto) },
      { path: '*', element: r(P.NoEncontrado) },
    ],
  },
])

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <RouterProvider router={router} />
  </StrictMode>,
)
