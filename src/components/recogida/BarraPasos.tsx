/** Indicador de pasos con pinta de barra de carga de arranque. */
export function BarraPasos({ pasos, actual, maxAlcanzado, onIr }: { pasos: string[]; actual: number; maxAlcanzado: number; onIr: (i: number) => void }) {
  const total = pasos.length
  const pct = Math.round(((actual + 1) / total) * 100)
  const bloques = 20
  const llenos = Math.round((pct / 100) * bloques)
  return (
    <div className="scanlines relative overflow-hidden rounded-md border border-phos/30 bg-ink-2 p-5">
      <div className="relative flex flex-wrap items-center justify-between gap-3">
        <p className="pixel text-2xl text-phos md:text-3xl">
          <span aria-hidden="true">[{'■'.repeat(llenos)}{'□'.repeat(bloques - llenos)}]</span> {pct}%
        </p>
        <p className="text-sm text-bone/70">
          Paso {actual + 1} de {total}: <strong className="text-bone">{pasos[actual]}</strong>
        </p>
      </div>
      <ol className="relative mt-4 flex flex-wrap gap-2" aria-label="Pasos del formulario">
        {pasos.map((p, i) => {
          const hecho = i < actual
          const ahora = i === actual
          const accesible = i <= maxAlcanzado
          return (
            <li key={p}>
              <button
                type="button"
                disabled={!accesible || ahora}
                onClick={() => onIr(i)}
                aria-current={ahora ? 'step' : undefined}
                className={`rounded-md px-3 py-1.5 text-sm transition ${ahora ? 'bg-phos font-bold text-ink' : hecho ? 'border border-phos/50 text-phos hover:bg-phos/10' : accesible ? 'border border-white/25 text-bone/80 hover:bg-white/5' : 'border border-white/10 text-bone/40'}`}
              >
                {i + 1}. {p}
                {hecho && <span className="sr-only"> (hecho)</span>}
              </button>
            </li>
          )
        })}
      </ol>
    </div>
  )
}
