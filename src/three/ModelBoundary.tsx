import { Component, type ReactNode } from 'react'

// Si un modelo 3D no carga (o el navegador no tiene WebGL), enseñamos un plan B en vez de romper la página.
export class ModelBoundary extends Component<{ children: ReactNode; fallback?: ReactNode }, { error: boolean }> {
  state = { error: false }
  static getDerivedStateFromError() {
    return { error: true }
  }
  componentDidCatch(e: unknown) {
    console.warn('[Reboot] Escena 3D desactivada:', e)
  }
  render() {
    if (this.state.error)
      return this.props.fallback ?? (
        <div className="grid h-full w-full place-items-center">
          <p className="pixel text-2xl text-phos/70">[ aquí iba un PC en 3D, pero tu navegador está de parranda ]</p>
        </div>
      )
    return this.props.children
  }
}

export function webglDisponible() {
  try {
    const c = document.createElement('canvas')
    return !!(c.getContext('webgl2') || c.getContext('webgl'))
  } catch {
    return false
  }
}
