import { useEffect, useMemo, useRef, type RefObject } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { useGLTF } from '@react-three/drei'
import * as THREE from 'three'
import { Studio } from './Studio'
import { keyframes, tramo } from './anim'
import { dibujarPantalla, PANTALLA_H, PANTALLA_W } from './pantalla'

const URL = '/models/laptop.glb'
useGLTF.preload(URL)

// Rotación de la tapa (eje X local) cuando está cerrada, relativa a la abierta con la que se exportó.
// Valor según blender/README.md
export const TAPA_CERRADA_DELTA = 1.83

function Portatil({ progreso }: { progreso: RefObject<number> }) {
  const { scene } = useGLTF(URL)
  const grupo = useRef<THREE.Group>(null)
  const suave = useRef(0)
  const { camera, size } = useThree()

  const { tapa, pantalla, abiertaX, ctx, tex, bateria, bateriaBase } = useMemo(() => {
    const tapa = scene.getObjectByName('LaptopLid')
    const pantalla = scene.getObjectByName('Screen') as THREE.Mesh | undefined
    const bateria = scene.getObjectByName('LaptopBattery')
    const canvas = document.createElement('canvas')
    canvas.width = PANTALLA_W
    canvas.height = PANTALLA_H
    const ctx = canvas.getContext('2d')!
    const tex = new THREE.CanvasTexture(canvas)
    tex.colorSpace = THREE.SRGBColorSpace
    tex.anisotropy = 8
    tex.flipY = false // los UV de glTF empiezan arriba a la izquierda
    // Guardamos la pose original en userData: el modelo se reutiliza si la escena se vuelve a montar
    if (tapa) tapa.userData.abiertaX ??= tapa.rotation.x
    if (bateria) bateria.userData.base ??= bateria.position.clone()
    return { tapa, pantalla, abiertaX: (tapa?.userData.abiertaX as number) ?? 0, ctx, tex, bateria, bateriaBase: bateria?.userData.base as THREE.Vector3 | undefined }
  }, [scene])

  // El material se asigna en un efecto (no en useMemo) para que siempre use ESTE canvas
  useEffect(() => {
    if (!pantalla) return
    const anterior = pantalla.material
    const mat = new THREE.MeshBasicMaterial({ map: tex, toneMapped: false, side: THREE.DoubleSide })
    pantalla.material = mat
    return () => {
      pantalla.material = anterior
      mat.dispose()
      tex.dispose()
    }
  }, [pantalla, tex])

  useFrame((state, dt) => {
    suave.current = THREE.MathUtils.damp(suave.current, progreso.current ?? 0, 5, dt)
    const p = suave.current
    const t = state.clock.elapsedTime
    if (tapa) tapa.rotation.x = abiertaX + TAPA_CERRADA_DELTA * (1 - tramo(p, 0.08, 0.38))
    if (bateria && bateriaBase) {
      // la batería nueva entra por detrás al principio
      bateria.position.z = bateriaBase.z - 0.25 * (1 - tramo(p, 0, 0.1))
    }
    dibujarPantalla(ctx, tramo(p, 0.3, 1) , t)
    tex.needsUpdate = true

    if (grupo.current) {
      grupo.current.rotation.y = -0.5 + 0.5 * tramo(p, 0.05, 0.45) + Math.sin(t * 0.3) * 0.03
      // en pantallas anchas lo apartamos a la izquierda para que la tarjeta de texto no tape la pantalla
      grupo.current.position.x = size.width / size.height > 1.1 ? -0.05 * tramo(p, 0.3, 0.6) : 0
    }
    const [cx, cy, cz, lx, ly, lz] = keyframes(p, [
      [0, [0.25, 0.45, 0.75, 0, 0.02, 0]],
      [0.4, [0, 0.28, 0.7, 0, 0.1, 0]],
      [0.7, [0, 0.2, 0.48, 0, 0.13, -0.04]],
      [1, [0, 0.18, 0.42, 0, 0.13, -0.05]],
    ])
    const extra = size.width < 700 ? 0.3 : 0
    camera.position.set(cx, cy + extra * 0.2, cz + extra)
    camera.lookAt(lx, ly, lz)
  })

  return (
    <group ref={grupo}>
      <primitive object={scene} />
    </group>
  )
}

export default function LaptopBoot({ progreso, efectos = true, activo = true }: { progreso: RefObject<number>; efectos?: boolean; activo?: boolean }) {
  return (
    <Canvas frameloop={activo ? 'always' : 'never'} dpr={[1, 1.75]} camera={{ fov: 30, near: 0.01, far: 20, position: [0.25, 0.45, 0.75] }}>
      <Studio efectos={efectos} shadowScale={1.2} />
      <Portatil progreso={progreso} />
    </Canvas>
  )
}
