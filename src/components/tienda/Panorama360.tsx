import { Suspense, useEffect, useMemo, useRef, useState, type RefObject } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { OrbitControls, useTexture } from '@react-three/drei'
import * as THREE from 'three'
import type { OrbitControls as OrbitControlsImpl } from 'three-stdlib'
import { REACONDICIONADOS } from '../../data/reacondicionados'
import { eur } from '../../lib/precios'
import { useMovimiento } from '../../hooks/useGafas'
import { ModelBoundary, webglDisponible } from '../../three/ModelBoundary'
import { cargarJson, type ManifestPano } from './datos'

const BASE = '/tienda/pano/'
const RADIO = 10

/**
 * Coordenadas de la imagen equirectangular (u,v con origen arriba a la izquierda) → dirección 3D.
 * Es la misma fórmula que usa THREE.SphereGeometry, con la X invertida porque miramos la esfera desde dentro.
 */
function direccion(u: number, v: number) {
  const phi = u * Math.PI * 2
  const theta = v * Math.PI
  return new THREE.Vector3(Math.cos(phi) * Math.sin(theta), Math.cos(theta), Math.sin(phi) * Math.sin(theta))
}

function Esfera({ url }: { url: string }) {
  const tex = useTexture(url)
  useMemo(() => {
    tex.colorSpace = THREE.SRGBColorSpace
    tex.anisotropy = 8
  }, [tex])
  return (
    <mesh scale={[-1, 1, 1]}>
      <sphereGeometry args={[RADIO, 96, 64]} />
      <meshBasicMaterial map={tex} side={THREE.BackSide} toneMapped={false} />
    </mesh>
  )
}

function Mirada({ inicio, controles }: { inicio: { u: number; v: number }; controles: RefObject<OrbitControlsImpl | null> }) {
  const { camera } = useThree()
  useEffect(() => {
    // la cámara se pone "detrás" del centro para que OrbitControls mire hacia la dirección de inicio
    const d = direccion(inicio.u, inicio.v)
    camera.position.copy(d.multiplyScalar(-0.01))
    controles.current?.update()
  }, [camera, inicio, controles])
  return null
}

/** Cada fotograma calcula dónde cae cada equipo en pantalla y mueve su botón (los botones viven fuera del lienzo). */
function Proyector({ pano, botones }: { pano: ManifestPano; botones: RefObject<(HTMLElement | null)[]> }) {
  const { camera, size } = useThree()
  const dirs = useMemo(() => pano.hotspots.map((h) => direccion(h.u, h.v).multiplyScalar(RADIO * 0.9)), [pano])
  const v = useMemo(() => new THREE.Vector3(), [])
  useFrame(() => {
    dirs.forEach((d, i) => {
      const el = botones.current?.[i]
      if (!el) return
      v.copy(d).project(camera)
      const dentro = v.z < 1 && Math.abs(v.x) < 1.05 && Math.abs(v.y) < 1.05
      el.style.display = dentro ? 'block' : 'none'
      if (dentro) el.style.transform = `translate(${((v.x + 1) / 2) * size.width}px, ${((1 - v.y) / 2) * size.height}px) translate(-50%, -50%)`
    })
  })
  return null
}

function Escena({ pano, url, botones }: { pano: ManifestPano; url: string; botones: RefObject<(HTMLElement | null)[]> }) {
  const mov = useMovimiento()
  const controles = useRef<OrbitControlsImpl | null>(null)
  const [tocado, setTocado] = useState(false)
  return (
    <>
      <Suspense fallback={null}>
        <Esfera url={url} />
      </Suspense>
      <Mirada inicio={pano.inicio} controles={controles} />
      <OrbitControls
        ref={controles}
        enableZoom={false}
        enablePan={false}
        rotateSpeed={-0.35}
        autoRotate={mov && !tocado}
        autoRotateSpeed={-0.25}
        enableDamping
        dampingFactor={0.08}
        onStart={() => setTocado(true)}
      />
      <Proyector pano={pano} botones={botones} />
    </>
  )
}

/** Panorámica 360° de la tienda virtual (render equirectangular de Blender). */
export function Panorama360({ onAbrir }: { onAbrir: (id: string) => void }) {
  const [pano, setPano] = useState<ManifestPano | null | undefined>(undefined)
  const [pantallaCompleta, setPantallaCompleta] = useState(false)
  const caja = useRef<HTMLDivElement>(null)
  const botones = useRef<(HTMLElement | null)[]>([])

  useEffect(() => {
    cargarJson<ManifestPano>(BASE + 'pano.json').then(setPano)
  }, [])
  useEffect(() => {
    const f = () => setPantallaCompleta(!!document.fullscreenElement)
    document.addEventListener('fullscreenchange', f)
    return () => document.removeEventListener('fullscreenchange', f)
  }, [])

  // 8K en ordenadores con GPU que lo admita; 4K en móviles
  const url = useMemo(() => {
    let max = 4096
    try {
      const gl = document.createElement('canvas').getContext('webgl2')
      max = gl ? (gl.getParameter(gl.MAX_TEXTURE_SIZE) as number) : 4096
    } catch {
      /* sin WebGL2: nos quedamos con 4K */
    }
    return innerWidth > 900 && max >= 8192 ? BASE + 'pano_8k.webp' : BASE + 'pano_4k.webp'
  }, [])

  if (!pano || !webglDisponible()) return null

  return (
    <section className="mx-auto mt-24 max-w-6xl px-5">
      <h2 className="display text-[2rem]">Mira alrededor</h2>
      <p className="mt-2 max-w-2xl text-bone/75">Arrastra para girar y toca un equipo para ver su ficha. La tienda es virtual (el taller de verdad está en mi casa), pero los equipos son los que hay.</p>
      <div ref={caja} className="relative mt-6 h-[70svh] min-h-[420px] overflow-hidden rounded-xl border hairline bg-ink-2">
        <ModelBoundary>
          <Canvas camera={{ fov: 75, near: 0.001, far: 100, position: [0, 0, 0.01] }} dpr={[1, 2]}>
            <Escena pano={pano} url={url} botones={botones} />
          </Canvas>
        </ModelBoundary>
        {pano.hotspots.map((h, i) => {
          const r = REACONDICIONADOS.find((x) => x.id === h.id)
          if (!r) return null
          const texto = `${r.modelo}, ${r.vendido ? 'vendido' : eur(r.precio)}`
          return (
            <button
              key={h.id}
              ref={(el) => {
                botones.current[i] = el
              }}
              onClick={() => onAbrir(h.id)}
              className="group absolute left-0 top-0 hidden p-3"
              aria-label={texto}
            >
              <span className={`block h-6 w-6 rounded-full border-2 shadow-[0_0_0_6px_rgb(3_6_4/0.35)] transition group-hover:scale-125 ${r.vendido ? 'border-bone/50 bg-ink/60' : 'border-phos bg-phos/25'}`} />
              <span className="pointer-events-none absolute left-1/2 top-11 -translate-x-1/2 whitespace-nowrap rounded-md bg-ink/90 px-2.5 py-1 text-sm font-bold text-bone opacity-0 transition group-hover:opacity-100 group-focus-visible:opacity-100">
                {r.apodo ?? r.modelo} · {r.vendido ? 'vendido' : eur(r.precio)}
              </span>
            </button>
          )
        })}
        <button
          onClick={() => (pantallaCompleta ? document.exitFullscreen() : caja.current?.requestFullscreen())}
          className="absolute right-3 top-3 rounded-lg bg-ink/80 px-3 py-2 text-sm font-bold ring-1 ring-white/20 hover:bg-ink"
        >
          {pantallaCompleta ? 'Salir de pantalla completa' : 'Pantalla completa'}
        </button>
      </div>
      {/* lo mismo en lista, para teclado y lectores de pantalla */}
      <ul className="sr-only">
        {pano.hotspots.map((h) => {
          const r = REACONDICIONADOS.find((x) => x.id === h.id)
          return r ? (
            <li key={h.id}>
              <button onClick={() => onAbrir(h.id)}>{r.modelo}, {r.vendido ? 'vendido' : eur(r.precio)}</button>
            </li>
          ) : null
        })}
      </ul>
    </section>
  )
}
