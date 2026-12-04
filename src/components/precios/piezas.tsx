// Lista de piezas del escaparate (sin three.js, para no cargarlo de más)
export type PiezaId = 'ssd' | 'nvme' | 'ram' | 'fan' | 'battery' | 'thermalpaste'

export const PIEZAS: { id: PiezaId; url: string; nombre: string }[] = [
  { id: 'ssd', url: '/models/ssd.glb', nombre: 'SSD' },
  { id: 'nvme', url: '/models/nvme.glb', nombre: 'SSD NVMe' },
  { id: 'ram', url: '/models/ram.glb', nombre: 'Memoria RAM' },
  { id: 'fan', url: '/models/fan.glb', nombre: 'Ventilador' },
  { id: 'battery', url: '/models/battery.glb', nombre: 'Batería' },
  { id: 'thermalpaste', url: '/models/thermalpaste.glb', nombre: 'Pasta térmica' },
]

export function PiezasFallback({ activas, incluidas }: { activas: PiezaId[]; incluidas: PiezaId[] }) {
  return (
    <div className="flex h-full flex-wrap content-center items-center justify-center gap-3 p-6">
      {PIEZAS.map((p) => {
        const a = activas.includes(p.id)
        const inc = incluidas.includes(p.id)
        return (
          <span key={p.id} className={`rounded-md px-4 py-3 font-mono text-sm ${a ? 'bg-phos text-ink' : inc ? 'border border-phos/50 text-phos' : 'border border-white/15 text-bone/60'}`}>
            {p.nombre}
          </span>
        )
      })}
    </div>
  )
}

