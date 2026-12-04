import { ContactShadows, Environment, Lightformer } from '@react-three/drei'
import { Bloom, EffectComposer, Noise, ToneMapping, Vignette } from '@react-three/postprocessing'
import { ToneMappingMode } from 'postprocessing'

// Iluminación de "estudio de producto" sin descargar HDRIs: paneles de luz virtuales.
export function Studio({ shadowY = 0, shadowScale = 1.6, efectos = true }: { shadowY?: number; shadowScale?: number; efectos?: boolean }) {
  return (
    <>
      <color attach="background" args={['#030604']} />
      <fog attach="fog" args={['#030604', 2.2, 6]} />
      <ambientLight intensity={0.45} />
      {/* principal cálida y suave, relleno frío y contraluz para recortar la silueta */}
      <directionalLight position={[2.2, 3.5, 3.5]} intensity={3.2} color="#fff3e6" />
      <directionalLight position={[-3, 1.4, 2.5]} intensity={1.1} color="#dde7ff" />
      <directionalLight position={[-2.5, 3, -3.5]} intensity={2.4} color="#cfe0ff" />
      <pointLight position={[-1.2, 0.6, -1]} intensity={0.9} color="#3dff7a" distance={4} />
      <spotLight position={[0, 3, 0.5]} angle={0.5} penumbra={1} intensity={9} />
      <Environment resolution={256} frames={1}>
        <Lightformer form="rect" intensity={4} position={[0, 4, 0]} rotation-x={Math.PI / 2} scale={[6, 3, 1]} />
        <Lightformer form="rect" intensity={2.6} position={[-4, 1, 1]} rotation-y={Math.PI / 2} scale={[4, 2, 1]} />
        <Lightformer form="rect" intensity={1.8} position={[4, 1, -1]} rotation-y={-Math.PI / 2} scale={[4, 2, 1]} />
        {/* caja de luz grande detrás de la cámara: da reflejos largos al cristal y a los metales */}
        <Lightformer form="rect" intensity={1.6} position={[0.5, 1.6, 6]} rotation-y={Math.PI} scale={[9, 3.5, 1]} />
        <Lightformer form="rect" intensity={3} color="#dfeaff" position={[2.5, 2.5, -4]} scale={[1.2, 5, 1]} />
        <Lightformer form="ring" color="#3dff7a" intensity={1.1} position={[-2, 1.5, -3]} scale={1.5} />
      </Environment>
      <ContactShadows position={[0, shadowY, 0]} opacity={0.75} scale={shadowScale} blur={2.6} far={1} resolution={512} color="#000" />
      {efectos && (
        <EffectComposer multisampling={0}>
          <Bloom mipmapBlur luminanceThreshold={0.85} intensity={0.9} radius={0.6} />
          <Noise opacity={0.035} />
          <Vignette offset={0.25} darkness={0.85} />
          {/* el compositor desactiva el mapeo de tonos del renderer: lo aplicamos al final (curva fílmica ACES) */}
          <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
        </EffectComposer>
      )}
    </>
  )
}
