import { useRef, type ReactNode, type ElementType } from 'react'
import { useGSAP } from '@gsap/react'
import { gsap, ScrollTrigger } from '../lib/scroll'
import { useMovimiento } from '../hooks/useGafas'

gsap.registerPlugin(useGSAP, ScrollTrigger)

/** Aparece suavemente cuando entra en pantalla (sin retrasos escalonados: cada bloque a lo suyo). */
export function Reveal({ children, className = '', delay: _delay = 0, as: Tag = 'div', y = 16 }: { children: ReactNode; className?: string; delay?: number; as?: ElementType; y?: number }) {
  const ref = useRef<HTMLElement>(null)
  const mov = useMovimiento()
  useGSAP(() => {
    if (!mov || !ref.current) return
    gsap.from(ref.current, {
      y, opacity: 0, duration: 0.5, ease: 'power2.out',
      scrollTrigger: { trigger: ref.current, start: 'top 88%', once: true },
    })
  }, { dependencies: [mov] })
  return <Tag ref={ref} className={className}>{children}</Tag>
}

/** Texto que se va "encendiendo" palabra a palabra al hacer scroll (estilo keynote de Apple). */
export function ScrollWords({ text, className = '' }: { text: string; className?: string }) {
  const ref = useRef<HTMLParagraphElement>(null)
  const mov = useMovimiento()
  useGSAP(() => {
    if (!ref.current) return
    const palabras = ref.current.querySelectorAll('span')
    if (!mov) { gsap.set(palabras, { opacity: 1 }); return }
    gsap.fromTo(palabras, { opacity: 0.12 }, {
      opacity: 1, stagger: 0.08, ease: 'none',
      scrollTrigger: { trigger: ref.current, start: 'top 80%', end: 'bottom 45%', scrub: true },
    })
  }, { dependencies: [mov] })
  return (
    <p ref={ref} className={className}>
      {text.split(' ').map((w, i) => (
        <span key={i} className={w.startsWith('*') ? 'text-phos' : ''}>{w.replace(/\*/g, '')} </span>
      ))}
    </p>
  )
}

/** Titular que entra letra a letra desde abajo, con máscara. */
export function SplitTitle({ text, className = '', as: Tag = 'h1', delay = 0, animar = false }: { text: string; className?: string; as?: ElementType; delay?: number; animar?: boolean }) {
  const ref = useRef<HTMLElement>(null)
  const mov = useMovimiento()
  useGSAP(() => {
    if (!animar || !mov || !ref.current) return
    gsap.from(ref.current.querySelectorAll('.ch'), {
      yPercent: 110, rotate: 6, duration: 1.1, ease: 'expo.out', stagger: 0.022, delay,
      scrollTrigger: { trigger: ref.current, start: 'top 90%', once: true },
    })
  }, { dependencies: [mov, animar] })
  if (!animar)
    return (
      <Tag className={className}>
        {text.split('|').map((l, i) => <span key={i} className="block">{l}</span>)}
      </Tag>
    )
  return (
    <Tag ref={ref} className={className} aria-label={text.replace(/\|/g, ' ')}>
      {text.split('|').map((linea, li) => (
        <span key={li} className="block overflow-hidden pb-[0.08em]" aria-hidden="true">
          {linea.split(' ').map((palabra, wi) => (
            <span key={wi} className="inline-block whitespace-nowrap">
              {[...palabra].map((c, ci) => <span key={ci} className="ch inline-block">{c}</span>)}
              {wi < linea.split(' ').length - 1 && <span className="inline-block">&nbsp;</span>}
            </span>
          ))}
        </span>
      ))}
    </Tag>
  )
}

/** Cabecera de las páginas interiores: más pequeña que la portada, sin efectos. */
export function PageHero({ eyebrow, title, intro, children }: { eyebrow: string; title: string; intro?: ReactNode; children?: ReactNode }) {
  return (
    <section className="relative px-5 pb-12 pt-32 md:pt-36">
      <div className="relative mx-auto max-w-6xl">
        <p className="eyebrow mb-4">{eyebrow}</p>
        <h1 className="display max-w-4xl text-[clamp(2.2rem,4.8vw,3.9rem)]">
          {title.split('|').map((l, i) => <span key={i} className="block">{l}</span>)}
        </h1>
        {intro && <div className="mt-6 max-w-2xl text-lg text-bone/80 md:text-xl">{intro}</div>}
        {children}
      </div>
    </section>
  )
}

/** Contador que sube cuando aparece en pantalla. */
export function Counter({ to, suffix = '', className = '', decimals = 0 }: { to: number; suffix?: string; className?: string; decimals?: number }) {
  const ref = useRef<HTMLSpanElement>(null)
  useGSAP(() => {
    if (!ref.current) return
    const o = { v: 0 }
    gsap.to(o, {
      v: to, duration: 2, ease: 'expo.out',
      scrollTrigger: { trigger: ref.current, start: 'top 90%', once: true },
      onUpdate: () => { if (ref.current) ref.current.textContent = o.v.toLocaleString('es-ES', { maximumFractionDigits: decimals, minimumFractionDigits: decimals }) + suffix },
    })
  })
  return <span ref={ref} className={className}>0{suffix}</span>
}
