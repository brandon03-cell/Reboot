type Props = { className?: string; size?: number; wordmark?: boolean; animated?: boolean }

// Símbolo de encendido cuya circunferencia termina en una flecha de reciclaje.
export function LogoMark({ size = 36, animated = false, className = '' }: { size?: number; animated?: boolean; className?: string }) {
  return (
    <svg viewBox="0 0 64 64" width={size} height={size} className={className} aria-hidden="true">
      <path
        d="M42.3 19.7A16 16 0 1 1 17.1 26.1"
        fill="none"
        stroke="var(--color-phos)"
        strokeWidth="5.5"
        strokeLinecap="round"
        pathLength={100}
        style={animated ? { strokeDasharray: 100, strokeDashoffset: 100, animation: 'logo-draw 1.1s var(--ease-out-expo) .2s forwards' } : undefined}
      />
      <path d="M11.1 24.4 20.4 14.5 22.8 28.6z" fill="var(--color-phos)" stroke="var(--color-phos)" strokeWidth="1.6" strokeLinejoin="round" style={animated ? { opacity: 0, animation: 'logo-pop .4s ease-out 1.05s forwards' } : undefined} />
      <path d="M32 10.5v19" stroke="currentColor" strokeWidth="5.5" strokeLinecap="round" />
      <style>{`@keyframes logo-draw{to{stroke-dashoffset:0}}@keyframes logo-pop{to{opacity:1}}`}</style>
    </svg>
  )
}

export function Logo({ className = '', size = 34, wordmark = true, animated = false }: Props) {
  return (
    <span className={`inline-flex items-center gap-2.5 ${className}`}>
      <LogoMark size={size} animated={animated} />
      {wordmark && (
        <span className="font-display text-[1.35em] font-extrabold tracking-[-0.04em]" style={{ fontVariationSettings: '"wdth" 118' }}>
          reboot<span className="text-phos caret-soft">_</span>
        </span>
      )}
    </span>
  )
}
