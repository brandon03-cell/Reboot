// Datos que genera Blender (blender/scripts/tienda_render.py) para colocar los botones encima de los renders.

export type ManifestSecuencia = {
  frames: number
  width: number
  height: number
  pattern: string // p. ej. "f_%04d.webp"
  hotspots: { id: string; x: number; y: number }[] // posición en el último fotograma (0..1, origen arriba a la izquierda)
}

export type ManifestPano = {
  hotspots: { id: string; u: number; v: number }[] // posición en la imagen equirectangular (0..1, origen arriba a la izquierda)
  inicio: { u: number; v: number }
}

/** Carga un JSON de /public; si no existe todavía (el servidor devuelve index.html) devuelve null. */
export async function cargarJson<T>(url: string): Promise<T | null> {
  try {
    const r = await fetch(url)
    if (!r.ok || !(r.headers.get('content-type') ?? '').includes('json')) return null
    return (await r.json()) as T
  } catch {
    return null
  }
}

export const rutaFrame = (pattern: string, n: number) =>
  pattern.replace(/%0(\d)d/, (_, d) => String(n).padStart(Number(d), '0'))
