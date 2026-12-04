// Pequeñas ilustraciones animadas (SVG + CSS) para los pasos de "Cómo funciona".
// Las animaciones se paran solas en "modo gafas" (styles.css reduce la duración de todas).

const CSS = `
@keyframes cf-click { 0%,60%,100% { transform: translate(0,0) } 30% { transform: translate(-14px,-18px) } 45% { transform: translate(-14px,-18px) scale(.85) } }
@keyframes cf-check { 0%,45% { stroke-dashoffset: 40 } 65%,100% { stroke-dashoffset: 0 } }
@keyframes cf-ride { 0% { transform: translateX(-150px) } 100% { transform: translateX(170px) } }
@keyframes cf-spin { to { transform: rotate(360deg) } }
@keyframes cf-ecg { from { stroke-dashoffset: 300 } to { stroke-dashoffset: 0 } }
@keyframes cf-lupa { 0%,100% { transform: translate(0,0) } 50% { transform: translate(60px,8px) } }
@keyframes cf-chip { 0%,20% { transform: translateY(-46px); opacity: 0 } 50%,80% { transform: translateY(0); opacity: 1 } 100% { transform: translateY(0); opacity: 0 } }
@keyframes cf-destornillador { 0%,100% { transform: rotate(-18deg) } 50% { transform: rotate(18deg) } }
@keyframes cf-vuela { 0% { transform: translate(0,0) scale(.6); opacity: 0 } 15% { opacity: 1 } 85% { opacity: 1 } 100% { transform: translate(150px,-10px) scale(1); opacity: 0 } }
@keyframes cf-sello { 0%,40% { transform: scale(2.4) rotate(-30deg); opacity: 0 } 55% { transform: scale(.9) rotate(-12deg); opacity: 1 } 65%,100% { transform: scale(1) rotate(-12deg); opacity: 1 } }
@keyframes cf-latido { 0%,100% { transform: scale(1) } 15% { transform: scale(1.18) } 30% { transform: scale(1) } 45% { transform: scale(1.12) } }
.cf * { transform-box: fill-box; transform-origin: center; }
`

const base = 'h-40 w-full text-phos'

export function IlusPedir() {
  return (
    <svg viewBox="0 0 240 160" className={base} fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <g className="cf">
        <rect x="40" y="20" width="160" height="110" rx="12" className="stroke-bone/40" />
        <path d="M40 42h160" className="stroke-bone/30" />
        <rect x="62" y="62" width="116" height="34" rx="17" className="fill-phos/15" />
        <path d="M100 79l10 10 22-20" strokeDasharray="40" style={{ animation: 'cf-check 2.6s ease-in-out infinite' }} />
        <path d="M170 104l18 40 6-16 16-6z" className="fill-ink" style={{ animation: 'cf-click 2.6s ease-in-out infinite' }} />
      </g>
    </svg>
  )
}

export function IlusRecogida() {
  return (
    <svg viewBox="0 0 240 160" className={base} fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M0 132h240" className="stroke-bone/25" strokeDasharray="6 8" />
      <g className="cf" style={{ animation: 'cf-ride 4.5s linear infinite' }}>
        <g style={{ animation: 'cf-spin 1s linear infinite' }}><circle cx="60" cy="116" r="15" /><path d="M60 101v30M45 116h30" className="stroke-phos/50" /></g>
        <g style={{ animation: 'cf-spin 1s linear infinite' }}><circle cx="140" cy="116" r="15" /><path d="M140 101v30M125 116h30" className="stroke-phos/50" /></g>
        <path d="M60 116h40l18-28h22M100 116 88 88h-10" />
        <rect x="92" y="58" width="44" height="30" rx="4" className="fill-phos/20" />
        <path d="M104 70h20" />
      </g>
    </svg>
  )
}

export function IlusDiagnostico() {
  return (
    <svg viewBox="0 0 240 160" className={base} fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <rect x="20" y="24" width="200" height="112" rx="14" className="stroke-bone/30" />
      <path d="M30 84h40l10-26 14 52 12-40 8 14h96" strokeDasharray="300" style={{ animation: 'cf-ecg 2.4s linear infinite' }} />
      <g className="cf" style={{ animation: 'cf-lupa 3s ease-in-out infinite' }}>
        <circle cx="70" cy="56" r="16" className="stroke-bone fill-phos/10" />
        <path d="M82 68l14 14" className="stroke-bone" />
      </g>
    </svg>
  )
}

export function IlusQuirofano() {
  return (
    <svg viewBox="0 0 240 160" className={base} fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <rect x="30" y="80" width="150" height="56" rx="6" className="stroke-bone/40 fill-phos/5" />
      <path d="M44 136v8M66 136v8M88 136v8M110 136v8M132 136v8M154 136v8" className="stroke-bone/40" />
      <rect x="70" y="92" width="70" height="20" rx="3" className="stroke-bone/30" strokeDasharray="5 5" />
      <g className="cf" style={{ animation: 'cf-chip 2.8s ease-in-out infinite' }}>
        <rect x="70" y="92" width="70" height="20" rx="3" className="fill-phos/30" />
        <path d="M78 102h12M96 102h12M114 102h12" />
      </g>
      <g className="cf" style={{ animation: 'cf-destornillador 1.4s ease-in-out infinite', transformOrigin: '200px 120px' }}>
        <path d="M200 30v60" className="stroke-bone" />
        <rect x="192" y="20" width="16" height="30" rx="5" className="fill-phos/30" />
      </g>
    </svg>
  )
}

export function IlusLinux() {
  return (
    <svg viewBox="0 0 240 160" className={base} fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <rect x="10" y="60" width="50" height="64" rx="6" className="stroke-bone/40" />
      <circle cx="35" cy="86" r="12" className="stroke-bone/40" />
      <rect x="160" y="40" width="72" height="56" rx="6" />
      <path d="M182 110h28M196 96v14" />
      {[0, 0.9, 1.8].map((d, i) => (
        <g key={i} className="cf" style={{ animation: `cf-vuela 2.7s ease-in-out ${d}s infinite` }}>
          <path d="M44 70h10l4 4h14v16H44z" className="fill-phos/30" />
        </g>
      ))}
    </svg>
  )
}

export function IlusVuelta() {
  return (
    <svg viewBox="0 0 240 160" className={base} fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <rect x="40" y="18" width="110" height="128" rx="6" className="fill-paper/90 stroke-paper" />
      <path d="M58 42h74M58 58h60M58 74h68M58 90h50" className="stroke-ink/40" />
      <g className="cf" style={{ animation: 'cf-sello 3s ease-out infinite' }}>
        <circle cx="118" cy="118" r="22" className="stroke-phos-dim fill-phos/30" strokeWidth="4" />
        <path d="M108 118l7 7 13-14" className="stroke-phos-dim" strokeWidth="4" />
      </g>
      <g className="cf" style={{ animation: 'cf-latido 1.6s ease-in-out infinite' }}>
        <path d="M196 62c-8-14-30-8-24 10 4 12 24 24 24 24s20-12 24-24c6-18-16-24-24-10z" className="fill-phos/30" />
      </g>
    </svg>
  )
}

export function EstilosIlustraciones() {
  return <style>{CSS}</style>
}
