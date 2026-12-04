import { useEffect, useMemo, useRef, type RefObject } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { useGLTF } from '@react-three/drei'
import * as THREE from 'three'
import { Studio } from './Studio'
import { interpolar, keyframes, tramo, type ClaveAnim, type PoseAnim } from './anim'

const URL = '/models/tower.glb'
const URL_ANIM = '/models/tower-anim.json'
useGLTF.preload(URL)

// La animación del desmontaje viene de Blender (blender/scripts/make_anim.py) y allí mismo se
// comprueba que ninguna pieza atraviesa a otra (check_anim.py). Se descarga una sola vez.
type Pistas = Record<string, ClaveAnim[]>
let pistasCache: Pistas | null = null
let pistasPromesa: Promise<Pistas | null> | null = null
function cargarPistas() {
  pistasPromesa ??= fetch(URL_ANIM)
    .then((r) => r.json())
    .then((j: { parts: Pistas }) => (pistasCache = j.parts))
    .catch(() => null)
  return pistasPromesa
}
cargarPistas()

type Parte = { obj: THREE.Object3D; base: THREE.Vector3; rot: THREE.Euler }
const VENTILADORES = ['CoolerFan', 'CaseFanBlades', 'FrontFan1', 'FrontFan2']
const VERDE = new THREE.Color('#3dff7a')

// Hueco del lateral abierto (ejes del modelo): el polvo solo puede salir por aquí
const HUECO = { x: 0.108, y0: 0.04, y1: 0.43, z0: -0.2, z1: 0.185 }
// De dónde sale el polvo: ventilador del disipador, donde estaba la gráfica, ventiladores frontales y fuente
const FOCOS: [number, number, number, number][] = [
  [0.02, 0.35, -0.085, 0.05],
  [0.0, 0.245, -0.02, 0.045],
  [0.0, 0.245, -0.15, 0.045],
  [0.02, 0.31, 0.165, 0.05],
  [0.02, 0.185, 0.165, 0.05],
  [0.0, 0.125, -0.1, 0.03],
]

/** Textura de mota de polvo: un degradado radial suave dibujado en un canvas. */
function texturaPolvo() {
  const c = document.createElement('canvas')
  c.width = c.height = 64
  const g = c.getContext('2d')!
  const grad = g.createRadialGradient(32, 32, 0, 32, 32, 32)
  grad.addColorStop(0, 'rgba(255,255,255,0.9)')
  grad.addColorStop(0.35, 'rgba(255,255,255,0.35)')
  grad.addColorStop(1, 'rgba(255,255,255,0)')
  g.fillStyle = grad
  g.fillRect(0, 0, 64, 64)
  const t = new THREE.CanvasTexture(c)
  t.colorSpace = THREE.SRGBColorSpace
  return t
}

function Torre({ progreso }: { progreso: RefObject<number> }) {
  const { scene } = useGLTF(URL)
  const grupo = useRef<THREE.Group>(null)
  const suave = useRef(0)
  const pose = useRef<PoseAnim>({ pos: [0, 0, 0], rot: [0, 0, 0], visible: true })
  const { camera, size } = useThree()

  // Guardamos la pose original de cada pieza para moverla respecto a ella
  const partes = useMemo(() => {
    const p: Record<string, Parte | undefined> = {}
    scene.traverse((o) => {
      // la pose original se guarda una sola vez (el modelo se reutiliza entre montajes)
      o.userData.base ??= o.position.clone()
      o.userData.baseRot ??= o.rotation.clone()
      p[o.name] = { obj: o, base: o.userData.base as THREE.Vector3, rot: o.userData.baseRot as THREE.Euler }
      const m = o as THREE.Mesh
      if (m.isMesh && !m.userData.propio) {
        m.userData.propio = true
        // Materiales propios para poder tocarlos sin afectar a otros modelos
        m.material = Array.isArray(m.material) ? m.material.map((x) => x.clone()) : m.material.clone()
        const mat = m.material as THREE.MeshStandardMaterial
        if (mat.name === 'Glass') {
          // cristal templado tintado: poco color propio y reflejos marcados
          mat.envMapIntensity = 2.2
          mat.roughness = 0.03
          mat.depthWrite = false
          m.renderOrder = 2
        }
      }
    })
    return p
  }, [scene])

  const materialesSSD = useMemo(() => {
    const lista: THREE.MeshStandardMaterial[] = []
    partes.NewSSD?.obj.traverse((o) => {
      const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined
      if (m && 'emissive' in m) {
        m.userData.e0 ??= m.emissiveIntensity
        m.userData.luz ??= m.emissive.getHex() !== 0
        lista.push(m)
      }
    })
    return lista
  }, [partes])

  const brillo = useMemo(() => {
    const lista: THREE.MeshStandardMaterial[] = []
    scene.traverse((o) => {
      const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined
      if (m && m.name?.toLowerCase().includes('powerglow')) lista.push(m)
    })
    return lista
  }, [scene])

  // Polvo: motas redondas y suaves que salen de los ventiladores por el lateral abierto
  const polvo = useMemo(() => {
    const n = 360
    const origen = new Float32Array(n * 3)
    const vel = new Float32Array(n * 3)
    const fase = new Float32Array(n)
    for (let i = 0; i < n; i++) {
      const [fx, fy, fz, r] = FOCOS[i % FOCOS.length]
      origen[i * 3] = fx + (Math.random() - 0.5) * 0.06
      origen[i * 3 + 1] = fy + (Math.random() - 0.5) * 2 * r
      origen[i * 3 + 2] = fz + (Math.random() - 0.5) * 2 * r
      vel[i * 3] = 0.22 + Math.random() * 0.5 // siempre hacia el lado abierto (+X)
      vel[i * 3 + 1] = (Math.random() - 0.35) * 0.3
      vel[i * 3 + 2] = (Math.random() - 0.5) * 0.4
      fase[i] = Math.random()
    }
    const g = new THREE.BufferGeometry()
    g.setAttribute('position', new THREE.BufferAttribute(origen.slice(), 3))
    return { g, origen, vel, fase, n }
  }, [])
  const polvoMat = useRef<THREE.PointsMaterial>(null)
  const mota = useMemo(texturaPolvo, [])
  useEffect(() => () => mota.dispose(), [mota])

  useFrame((state, dt) => {
    // Suavizamos el scroll para que todo vaya "con mantequilla"
    suave.current = THREE.MathUtils.damp(suave.current, progreso.current ?? 0, 5, dt)
    const p = suave.current
    const t = state.clock.elapsedTime
    const g = grupo.current
    if (!g) return

    const ancho = size.width / size.height > 1.1
    // Giro general de la torre
    const idle = Math.sin(t * 0.4) * 0.06
    g.rotation.y =
      -0.55 + idle -
      0.75 * tramo(p, 0.08, 0.2) +
      0.75 * tramo(p, 0.84, 0.92) +
      Math.PI * 2 * tramo(p, 0.92, 1)
    // en pantallas anchas la torre va a la derecha: la tarjeta de texto ocupa la esquina inferior izquierda
    g.position.x = ancho ? 0.26 - 0.1 * tramo(p, 0.04, 0.14) + 0.08 * tramo(p, 0.94, 1) : 0
    g.position.y = Math.sin(t * 0.8) * 0.006

    // Piezas: cada una sigue su trayectoria de tower-anim.json
    const pistas = pistasCache
    if (pistas) {
      for (const nombre in pistas) {
        const pt = partes[nombre]
        if (!pt) continue
        const k = interpolar(pistas[nombre], p, pose.current)
        pt.obj.position.set(pt.base.x + k.pos[0], pt.base.y + k.pos[1], pt.base.z + k.pos[2])
        pt.obj.rotation.set(pt.rot.x + k.rot[0], pt.rot.y + k.rot[1], pt.rot.z + k.rot[2])
        pt.obj.visible = k.visible
      }
    }

    // 2 · Limpieza: el polvo sale de los ventiladores y se va por el lateral abierto
    const soplo = THREE.MathUtils.clamp((p - 0.215) / 0.15, 0, 1)
    const arr = polvo.g.attributes.position.array as Float32Array
    for (let i = 0; i < polvo.n; i++) {
      const k = Math.max(0, soplo * 1.25 - polvo.fase[i] * 0.25) * (0.7 + (i % 5) * 0.12)
      const x = polvo.origen[i * 3] + polvo.vel[i * 3] * k
      let y = polvo.origen[i * 3 + 1] + polvo.vel[i * 3 + 1] * k + (Math.sin(t * 0.9 + i) * 0.012 + 0.1 * k) * k
      let z = polvo.origen[i * 3 + 2] + polvo.vel[i * 3 + 2] * k + Math.cos(t * 0.7 + i * 1.7) * 0.012 * k
      if (x < HUECO.x) {
        // dentro de la caja: nunca a través de las paredes
        y = THREE.MathUtils.clamp(y, HUECO.y0, HUECO.y1)
        z = THREE.MathUtils.clamp(z, HUECO.z0, HUECO.z1)
      }
      arr[i * 3] = x
      arr[i * 3 + 1] = y
      arr[i * 3 + 2] = z
    }
    polvo.g.attributes.position.needsUpdate = true
    if (polvoMat.current) polvoMat.current.opacity = 0.5 * tramo(p, 0.215, 0.25) * (1 - tramo(p, 0.3, 0.37))

    // Ventiladores: cada vez giran con más alegría
    const giro = dt * (4 + 26 * tramo(p, 0.4, 0.9))
    for (const n of VENTILADORES) {
      const f = partes[n]?.obj
      if (f) f.rotation.z += giro
    }

    // 4 · El SSD late en verde cuando queda atornillado
    const pulso = tramo(p, 0.63, 0.655) * (1 - tramo(p, 0.7, 0.8)) * (0.6 + 0.4 * Math.sin(t * 6))
    materialesSSD.forEach((m) => {
      if (m.userData.luz) m.emissiveIntensity = (m.userData.e0 as number) + 4 * pulso
      else {
        m.emissive.copy(VERDE)
        m.emissiveIntensity = 0.35 * pulso
      }
    })

    // 6 · ¡Encendido!
    const on = tramo(p, 0.86, 0.92)
    brillo.forEach((m) => {
      m.emissiveIntensity = 0.4 + 6 * on * (0.85 + 0.15 * Math.sin(t * 3))
    })

    // Cámara
    const [cx, cy, cz, lx, ly, lz] = keyframes(p, [
      [0, [0, 0.3, 1.45, 0, 0.22, 0]],
      [0.14, [0.05, 0.36, 1.36, 0, 0.19, 0]],
      [0.3, [0.1, 0.42, 1.36, 0.0, 0.17, 0]],
      [0.42, [0.06, 0.52, 1.3, 0.0, 0.2, 0]],
      [0.56, [0.1, 0.46, 1.34, 0.0, 0.16, 0]],
      [0.7, [0.08, 0.48, 1.28, 0, 0.2, 0]],
      [0.86, [0, 0.36, 1.4, 0, 0.2, 0]],
      [1, [0, 0.28, 1.5, 0, 0.21, 0]],
    ])
    // en móvil la tarjeta ocupa el tercio inferior: alejamos la cámara y subimos la torre en el encuadre
    const historia = tramo(p, 0.06, 0.14) * (1 - tramo(p, 0.92, 0.98))
    const extra = size.width < 700 ? 0.35 + 0.62 * historia : 0
    camera.position.set(cx, cy + extra * 0.25, cz + extra)
    camera.lookAt(lx, ly - (size.width < 700 ? 0.13 * historia : 0), lz)
  })

  return (
    <group ref={grupo}>
      <primitive object={scene} />
      <points geometry={polvo.g} frustumCulled={false} renderOrder={3}>
        <pointsMaterial ref={polvoMat} map={mota} size={0.011} color="#d6d2c6" transparent opacity={0} depthWrite={false} sizeAttenuation />
      </points>
    </group>
  )
}

export default function TowerStory({ progreso, efectos = true, activo = true }: { progreso: RefObject<number>; efectos?: boolean; activo?: boolean }) {
  return (
    <Canvas frameloop={activo ? 'always' : 'never'} dpr={[1, 1.75]} camera={{ fov: 32, near: 0.01, far: 20, position: [0, 0.3, 1.3] }} gl={{ antialias: true, powerPreference: 'high-performance' }} shadows={false}>
      <Studio efectos={efectos} />
      <Torre progreso={progreso} />
    </Canvas>
  )
}
