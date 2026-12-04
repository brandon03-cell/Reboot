import cps from '../data/codigos-postales.json'
import provincias from '../data/provincias.json'
import type { MetodoRecogida } from './precios'

// Códigos postales: GeoNames (CC-BY 4.0). Distancia en línea recta desde el taller de La Rinconada.
export const RADIO_LOCAL_KM = 15

type CP = { cp: string; municipio: string; lat: number; lon: number; km: number }
const TABLA = new Map((cps as CP[]).map((c) => [c.cp, c]))
const PROV = provincias as Record<string, string>

export type ResultadoCP =
  | { valido: false; motivo: string }
  | {
      valido: true
      cp: string
      provincia: string
      municipio?: string
      km?: number
      metodo: Exclude<MetodoRecogida, 'taller'> | 'consultar'
      mensaje: string
    }

const NO_PENINSULA: Record<string, string> = {
  '07': 'Illes Balears',
  '35': 'Las Palmas',
  '38': 'Santa Cruz de Tenerife',
  '51': 'Ceuta',
  '52': 'Melilla',
}

export function analizarCP(entrada: string): ResultadoCP {
  const cp = entrada.replace(/\D/g, '')
  if (cp.length !== 5) return { valido: false, motivo: 'Un código postal tiene 5 números (por ejemplo, 41309).' }
  const pref = cp.slice(0, 2)
  const provincia = PROV[pref]
  if (!provincia) return { valido: false, motivo: 'Ese código postal no existe en España. Revisa los números.' }

  if (NO_PENINSULA[pref]) {
    return {
      valido: true, cp, provincia, metodo: 'consultar',
      mensaje: `En ${provincia} el envío tiene otras condiciones${pref === '35' || pref === '38' || pref === '51' || pref === '52' ? ' (aduanas incluidas)' : ''}. Mándame la solicitud y te digo el precio exacto antes de nada.`,
    }
  }

  const dato = TABLA.get(cp)
  if (dato && dato.km <= RADIO_LOCAL_KM) {
    return {
      valido: true, cp, provincia, municipio: dato.municipio, km: dato.km, metodo: 'local',
      mensaje: `${dato.municipio} está a unos ${dato.km.toLocaleString('es-ES')} km del taller. Pasa a recogerlo el repartidor en bici de carga.`,
    }
  }
  return {
    valido: true, cp, provincia, municipio: dato?.municipio, km: dato?.km, metodo: 'mensajeria',
    mensaje: dato
      ? `${dato.municipio} está a ${dato.km.toLocaleString('es-ES')} km: así que te mando una caja acolchada y va por mensajería.`
      : `Desde ${provincia} va por mensajería: te mando una caja acolchada y el mensajero se encarga del resto.`,
  }
}
