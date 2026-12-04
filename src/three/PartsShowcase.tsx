import { Component, Suspense, useEffect, useMemo, useRef, useState, type ReactNode } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { Float, Html, useGLTF } from '@react-three/drei'
import * as THREE from 'three'
import { Studio } from './Studio'
import { PIEZAS, PiezasFallback, type PiezaId } from '../components/precios/piezas'
export type { PiezaId }

// Escaparate de piezas sueltas para la página de precios.
// Las piezas que el cliente ha elegido en la calculadora brillan y crecen.

const TAM = 0.16 // tamaño máximo de cada pieza en la escena (metros)

/** Si una pieza falla al cargar, simplemente no se dibuja (dentro del Canvas). */
class SinPieza extends Component<{ children: ReactNode }, { error: boolean }> {
  state = { error: false }
  static getDerivedStateFromError() {
    return { error: true }
  }
  render() {
    return this.state.error ? null : this.props.children
  }
}

function Pieza({ url, nombre, activa, incluida, pos, onPick }: { url: string; nombre: string; activa: boolean; incluida: boolean; pos: [number, number, number]; onPick?: () => void }) {
  const { scene } = useGLTF(url)
  const g = useRef<THREE.Group>(null)
  const [hover, setHover] = useState(false)

  const { obj, escala, mats, aspas, eje } = useMemo(() => {
    const obj = scene.clone(true)
    const mats: THREE.MeshStandardMaterial[] = []
    obj.traverse((o) => {
      const m = o as THREE.Mesh
      if (m.isMesh) {
        m.material = Array.isArray(m.material) ? m.material.map((x) => x.clone()) : m.material.clone()
        ;(Array.isArray(m.material) ? m.material : [m.material]).forEach((mm) => {
          if ('emissive' in mm) mats.push(mm as THREE.MeshStandardMaterial)
        })
      }
    })
    const caja = new THREE.Box3().setFromObject(obj)
    const tam = caja.getSize(new THREE.Vector3())
    const centro = caja.getCenter(new THREE.Vector3())
    obj.position.sub(centro)
    // Aspas del ventilador: giran sobre su eje más corto
    const aspas = obj.getObjectByName('FanBlades') ?? null
    let eje: 'x' | 'y' | 'z' = 'z'
    if (aspas) {
      const b = new THREE.Box3().setFromObject(aspas).getSize(new THREE.Vector3())
      eje = b.x <= b.y && b.x <= b.z ? 'x' : b.y <= b.z ? 'y' : 'z'
    }
    return { obj, escala: TAM / Math.max(tam.x, tam.y, tam.z, 0.001), mats, aspas, eje }
  }, [scene])

  useFrame((_, dt) => {
    const objetivo = escala * (activa ? 1.3 : hover ? 1.12 : 1)
    if (g.current) {
      const s = THREE.MathUtils.damp(g.current.scale.x, objetivo, 6, dt)
      g.current.scale.setScalar(s)
    }
    const brillo = activa ? 0.55 : incluida ? 0.12 : 0
    mats.forEach((m) => {
      m.emissive.set('#3dff7a')
      m.emissiveIntensity = THREE.MathUtils.damp(m.emissiveIntensity, brillo, 5, dt)
    })
    if (aspas) aspas.rotation[eje] += dt * (activa || incluida ? 9 : 2)
  })

  return (
    <group position={pos}>
      <Float speed={1.6} rotationIntensity={0.7} floatIntensity={0.5}>
        <group
          ref={g}
          scale={escala}
          rotation={[0.35, -0.5, 0]}
          onClick={(e) => {
            e.stopPropagation()
            onPick?.()
          }}
          onPointerOver={(e) => {
            e.stopPropagation()
            setHover(true)
            if (onPick) document.body.style.cursor = 'pointer'
          }}
          onPointerOut={() => {
            setHover(false)
            document.body.style.cursor = ''
          }}
        >
          <primitive object={obj} />
        </group>
      </Float>
      <Html center position={[0, -0.13, 0]} style={{ pointerEvents: 'none' }}>
        <div className={`whitespace-nowrap rounded px-2.5 py-1 text-xs font-semibold transition ${activa ? 'bg-phos text-ink' : incluida ? 'border border-phos/50 text-phos' : 'border border-white/20 text-bone/70'}`}>
          {nombre}
          {incluida && !activa ? ' (incluida)' : ''}
        </div>
      </Html>
    </group>
  )
}

function Escaparate({ disponibles, activas, incluidas, onPick }: { disponibles: typeof PIEZAS; activas: PiezaId[]; incluidas: PiezaId[]; onPick?: (id: PiezaId) => void }) {
  const { camera, size } = useThree()
  const aspecto = size.width / Math.max(size.height, 1)
  const fila = aspecto > 1.7
  const n = disponibles.length

  const posiciones = useMemo(() => {
    if (fila) {
      const sep = 0.27
      return disponibles.map((_, i) => [(i - (n - 1) / 2) * sep, 0.02, 0] as [number, number, number])
    }
    const cols = Math.min(3, n)
    return disponibles.map((_, i) => {
      const c = i % cols
      const r = Math.floor(i / cols)
      return [(c - (cols - 1) / 2) * 0.26, 0.15 - r * 0.32, 0] as [number, number, number]
    })
  }, [disponibles, fila, n])

  useEffect(() => {
    const tanV = Math.tan(THREE.MathUtils.degToRad(15))
    const anchoNecesario = fila ? ((n - 1) * 0.27) / 2 + 0.17 : 0.48
    const altoNecesario = fila ? 0.24 : n > 3 ? 0.42 : 0.26
    const z = Math.max(anchoNecesario / (tanV * aspecto), altoNecesario / tanV)
    camera.position.set(0, 0.06, z)
    camera.lookAt(0, fila ? 0 : -0.01, 0)
  }, [camera, aspecto, fila, n])

  return (
    <>
      {disponibles.map((p, i) => (
        <SinPieza key={p.id}>
          <Suspense fallback={null}>
            <Pieza
              url={p.url}
              nombre={p.nombre}
              activa={activas.includes(p.id)}
              incluida={incluidas.includes(p.id)}
              pos={posiciones[i]}
              onPick={onPick ? () => onPick(p.id) : undefined}
            />
          </Suspense>
        </SinPieza>
      ))}
    </>
  )
}

/** Comprueba qué .glb existen de verdad (el servidor de desarrollo devuelve index.html si falta un archivo). */
function usePiezasDisponibles() {
  const [lista, setLista] = useState<typeof PIEZAS | null>(null)
  useEffect(() => {
    let vivo = true
    Promise.all(
      PIEZAS.map((p) =>
        fetch(p.url, { method: 'HEAD' })
          .then((r) => (r.ok && !(r.headers.get('content-type') || '').includes('text/html') ? p : null))
          .catch(() => null),
      ),
    ).then((r) => vivo && setLista(r.filter(Boolean) as typeof PIEZAS))
    return () => {
      vivo = false
    }
  }, [])
  return lista
}

export default function PartsShowcase({
  activas,
  incluidas = [],
  onPick,
  efectos = true,
}: {
  activas: PiezaId[]
  incluidas?: PiezaId[]
  onPick?: (id: PiezaId) => void
  efectos?: boolean
}) {
  const disponibles = usePiezasDisponibles()
  if (disponibles === null) return <div className="grid h-full place-items-center pixel text-xl text-phos/60">sacando piezas del cajón_</div>
  if (disponibles.length === 0) return <PiezasFallback activas={activas} incluidas={incluidas} />
  return (
    <Canvas dpr={[1, 1.75]} camera={{ fov: 30, near: 0.01, far: 20, position: [0, 0.06, 1.4] }}>
      <Studio efectos={efectos} shadowY={-0.3} shadowScale={2.4} />
      <Escaparate disponibles={disponibles} activas={activas} incluidas={incluidas} onPick={onPick} />
    </Canvas>
  )
}
