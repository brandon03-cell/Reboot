import { useNavigate } from 'react-router'
import { type Reacondicionado } from '../../data/reacondicionados'
import { eur } from '../../lib/precios'

function Dibujo({ tipo }: { tipo: Reacondicionado['tipo'] }) {
  return tipo === 'portatil' ? (
    <svg viewBox="0 0 200 120" className="h-full w-full" fill="none" strokeWidth="2.5" aria-hidden="true">
      <rect x="40" y="10" width="120" height="78" rx="6" className="fill-ink-3 stroke-bone/40" />
      <rect x="48" y="18" width="104" height="62" rx="2" className="fill-phos/10 stroke-phos/50" />
      <path d="M60 36h40M60 46h60M60 56h30" className="stroke-phos/60" strokeLinecap="round" />
      <path d="M22 92h156l-10 14H32z" className="fill-ink-3 stroke-bone/40" strokeLinejoin="round" />
      <path d="M86 98h28" className="stroke-bone/30" strokeLinecap="round" />
    </svg>
  ) : (
    <svg viewBox="0 0 200 120" className="h-full w-full" fill="none" strokeWidth="2.5" aria-hidden="true">
      <rect x="50" y="30" width="100" height="64" rx="8" className="fill-ink-3 stroke-bone/40" />
      <circle cx="68" cy="48" r="5" className="stroke-phos" />
      <path d="M84 48h50M84 60h50M84 72h50" className="stroke-bone/20" strokeLinecap="round" />
      <path d="M60 94v8M140 94v8" className="stroke-bone/40" strokeLinecap="round" />
    </svg>
  )
}

export function Tarjeta({ r }: { r: Reacondicionado }) {
  const navigate = useNavigate()
  return (
    <article className={`panel relative flex h-full flex-col p-5 ${r.vendido ? 'opacity-60' : ''}`}>
      {/* etiqueta de cartón colgada con su cordel */}
      <div className="absolute -top-2 right-5 z-10 rotate-[4deg]">
        <div className="mx-auto h-3 w-px bg-bone/40" />
        <div className="rounded-[3px] bg-[#d9c39a] px-3 py-1.5 text-center text-ink">
          <span className={`font-display block text-xl font-extrabold leading-none ${r.vendido ? 'line-through' : ''}`}>{eur(r.precio)}</span>
          <span className="text-[0.62rem] font-bold uppercase">IVA incl.</span>
        </div>
      </div>
      <div className="h-32">
        <Dibujo tipo={r.tipo} />
      </div>
      {r.apodo && <p className="pixel mt-1 text-xl text-phos">"{r.apodo}"</p>}
      <h3 className="display mt-1 text-xl">{r.modelo}</h3>
      <p className="mt-1 text-sm text-mute">{r.tipo === 'portatil' ? 'Portátil' : 'Sobremesa'}, {r.anio}</p>
      <p className="mt-3 text-bone/80">{r.frase}</p>
      <dl className="mt-4 grid grid-cols-[auto_1fr] gap-x-3 gap-y-0.5 text-sm text-bone/75">
        <dt className="text-mute">Procesador</dt><dd>{r.cpu.replace('Intel Core ', 'Core ')}</dd>
        <dt className="text-mute">Memoria</dt><dd>{r.ram}</dd>
        <dt className="text-mute">Disco</dt><dd>{r.disco}</dd>
        {r.pantalla && (<><dt className="text-mute">Pantalla</dt><dd>{r.pantalla}</dd></>)}
        <dt className="text-mute">Sistema</dt><dd>{r.sistema}</dd>
      </dl>
      <p className="mt-3 border-t hairline pt-3 text-sm text-amber/90">Estado: {r.estado}</p>
      <div className="mt-auto pt-5">
        {r.vendido ? (
          <p className="rounded-lg border border-white/15 py-2.5 text-center font-bold text-mute">Vendido</p>
        ) : (
          <button
            className="btn btn-ghost w-full justify-center"
            onClick={() =>
              navigate('/contacto', {
                state: {
                  tipo: 'reacondicionado',
                  mensaje: `Hola, me interesa el ${r.modelo} de ${eur(r.precio)}. ¿Sigue disponible?`,
                },
              })
            }
          >
            Preguntar por este
          </button>
        )}
      </div>
    </article>
  )
}
