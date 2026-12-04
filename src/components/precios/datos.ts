import { OPCIONES, SINTOMAS } from '../../lib/precios'
import type { PiezaId } from './piezas'

// Qué le digo al cliente cuando marca cada síntoma
export const NOTAS_SINTOMA: Record<string, string> = {
  arranque: 'te recomiendo un SSD de 512 GB: casi siempre la culpa es del disco duro mecánico.',
  pestanas: 'te recomiendo 8 GB más de RAM; con poca memoria el navegador se lo come todo.',
  ruido: 'eso se arregla con la limpieza y la pasta térmica, que ya van en la renovación.',
  bateria: 'te recomiendo una batería nueva. Las de litio pierden capacidad con los años.',
  win10: 'Linux ya va incluido, así que el aviso desaparece y tienes actualizaciones durante años.',
  virus: 'la instalación es desde cero, así que no se viene nada raro del sistema viejo.',
}

// Dos síntomas en serio, para que no todo sea un chiste
const TEXTO_SINTOMA: Record<string, string> = {
  ruido: 'Hace mucho ruido',
  bateria: 'La batería no dura nada',
}

export const textoSintoma = (id: string) => TEXTO_SINTOMA[id] ?? SINTOMAS.find((s) => s.id === id)?.texto ?? id
export const nombreOpcion = (id: string) => OPCIONES.find((o) => o.id === id)?.nombre ?? id

/** Qué pieza 3D representa cada opción de la calculadora */
export const PIEZA_DE_OPCION: Record<string, PiezaId> = {
  ssd256: 'ssd',
  ssd512: 'ssd',
  ssd1tb: 'nvme',
  ram8: 'ram',
  ram16: 'ram',
  bateria: 'battery',
}

/** Al tocar una pieza en 3D, qué opción añadimos/quitamos */
export const OPCION_DE_PIEZA: Partial<Record<PiezaId, string>> = {
  ssd: 'ssd512',
  nvme: 'ssd1tb',
  ram: 'ram8',
  battery: 'bateria',
}

/** Incluidas siempre en la renovación base */
export const PIEZAS_INCLUIDAS: PiezaId[] = ['fan', 'thermalpaste']

export const tieneBateria = (tipo: string) => tipo === 'portatil' || tipo === 'mac'

/** Activa/desactiva una opción respetando los grupos excluyentes (disco y RAM). */
export function alternarOpcion(actuales: string[], id: string): string[] {
  if (actuales.includes(id)) return actuales.filter((x) => x !== id)
  const grupo = OPCIONES.find((o) => o.id === id)?.grupo
  const sinGrupo = grupo === 'disco' || grupo === 'ram' ? actuales.filter((x) => OPCIONES.find((o) => o.id === x)?.grupo !== grupo) : actuales
  return [...sinGrupo, id]
}

/** Añade una opción sólo si su grupo está libre (para las sugerencias de los síntomas). */
export function sugerir(actuales: string[], id: string): string[] {
  if (actuales.includes(id)) return actuales
  const grupo = OPCIONES.find((o) => o.id === id)?.grupo
  if ((grupo === 'disco' || grupo === 'ram') && actuales.some((x) => OPCIONES.find((o) => o.id === x)?.grupo === grupo)) return actuales
  return [...actuales, id]
}

export type EstadoPresupuesto = {
  tipo?: string
  sintomas?: string[]
  opciones?: string[]
  cp?: string
  metodo?: 'local' | 'mensajeria' | 'taller'
}
