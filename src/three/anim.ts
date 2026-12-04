// Utilidades para animar en función del progreso del scroll (0 → 1)
export const clamp01 = (v: number) => Math.min(1, Math.max(0, v))

/** Progreso local dentro del tramo [a, b] con suavizado (0 antes de a, 1 después de b). */
export function tramo(p: number, a: number, b: number) {
  const t = clamp01((p - a) / (b - a))
  return t * t * (3 - 2 * t)
}

/** Sube en [a,b] y baja en [c,d]: perfecto para "sacar la pieza y volver a meterla". */
export function idaVuelta(p: number, a: number, b: number, c: number, d: number) {
  return tramo(p, a, b) * (1 - tramo(p, c, d))
}

export const lerp = (a: number, b: number, t: number) => a + (b - a) * t

/** Interpola entre fotogramas clave [progreso, valor[]] */
export function keyframes(p: number, kf: [number, number[]][]) {
  if (p <= kf[0][0]) return kf[0][1]
  for (let i = 0; i < kf.length - 1; i++) {
    const [p0, v0] = kf[i]
    const [p1, v1] = kf[i + 1]
    if (p <= p1) {
      const t = tramo(p, p0, p1)
      return v0.map((v, j) => lerp(v, v1[j], t))
    }
  }
  return kf[kf.length - 1][1]
}

/** Clave de una pista de /models/tower-anim.json (desplazamientos respecto a la pose de reposo). */
export type ClaveAnim = { p: number; pos: number[]; rot: number[]; visible?: boolean }
export type PoseAnim = { pos: [number, number, number]; rot: [number, number, number]; visible: boolean }

/**
 * Pose de una pieza en el progreso p: entre dos claves consecutivas se interpola con
 * smoothstep t*t*(3-2t) (lo mismo que hace blender/scripts/check_anim.py).
 * `visible` es el de la última clave con p <= progreso. Escribe en `out` para no crear basura.
 */
export function interpolar(keys: ClaveAnim[], p: number, out: PoseAnim): PoseAnim {
  let a = keys[0]
  let b = a
  let t = 0
  if (p >= keys[keys.length - 1].p) {
    a = b = keys[keys.length - 1]
  } else if (p > a.p) {
    for (let i = 0; i < keys.length - 1; i++) {
      if (p < keys[i + 1].p) {
        a = keys[i]
        b = keys[i + 1]
        t = (p - a.p) / (b.p - a.p)
        t = t * t * (3 - 2 * t)
        break
      }
    }
  }
  for (let i = 0; i < 3; i++) {
    out.pos[i] = a.pos[i] + (b.pos[i] - a.pos[i]) * t
    out.rot[i] = a.rot[i] + (b.rot[i] - a.rot[i]) * t
  }
  out.visible = a.visible ?? true
  return out
}
