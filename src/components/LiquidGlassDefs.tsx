// Filtro SVG que deforma lo que hay detrás del cristal (efecto "liquid glass").
// Solo lo usan los navegadores que soportan backdrop-filter con url() (Chrome/Edge); el resto ve un cristal esmerilado normal.
export function LiquidGlassDefs() {
  return (
    <svg width="0" height="0" style={{ position: 'absolute' }} aria-hidden="true">
      <filter id="liquid-glass" x="0%" y="0%" width="100%" height="100%" colorInterpolationFilters="sRGB">
        <feTurbulence type="fractalNoise" baseFrequency="0.008 0.012" numOctaves="2" seed="7" result="ruido" />
        <feGaussianBlur in="ruido" stdDeviation="2" result="suave" />
        <feDisplacementMap in="SourceGraphic" in2="suave" scale="38" xChannelSelector="R" yChannelSelector="G" />
      </filter>
    </svg>
  )
}
