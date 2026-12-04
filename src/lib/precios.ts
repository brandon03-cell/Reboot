// Catálogo de precios de Reboot. Es la ÚNICA fuente de precios de la web
// (calculadora, página de precios, recogida...). Si cambias algo aquí, cámbialo también en el plan de empresa.
// Todos los precios al público llevan el IVA incluido (21 %), como exige la normativa de consumo.

export const IVA = 0.21

export type Opcion = {
  id: string
  nombre: string
  detalle: string
  precio: number // € con IVA incluido
  grupo: 'base' | 'disco' | 'ram' | 'bateria' | 'extra'
}

export const SERVICIO_BASE: Opcion = {
  id: 'renovacion',
  nombre: 'Renovación Reboot',
  detalle: 'Limpieza por dentro, pasta térmica nueva, Linux instalado y configurado, tus fotos y archivos pasados, pruebas y 6 meses de garantía.',
  precio: 79,
  grupo: 'base',
}

export const OPCIONES: Opcion[] = [
  { id: 'ssd256', nombre: 'SSD 256 GB', detalle: 'Para quien usa el PC para internet, correo y fotos.', precio: 35, grupo: 'disco' },
  { id: 'ssd512', nombre: 'SSD 512 GB', detalle: 'El que más pongo. Cabe todo y sobra.', precio: 49, grupo: 'disco' },
  { id: 'ssd1tb', nombre: 'SSD 1 TB', detalle: 'Si guardas muchas fotos o vídeos.', precio: 79, grupo: 'disco' },
  { id: 'ram8', nombre: '+8 GB de RAM', detalle: 'Para que no se cuelgue con varias cosas abiertas.', precio: 29, grupo: 'ram' },
  { id: 'ram16', nombre: '+16 GB de RAM', detalle: 'Para estudiar, trabajar o editar sin esperar.', precio: 55, grupo: 'ram' },
  { id: 'bateria', nombre: 'Batería nueva', detalle: 'Para portátiles. Es un precio medio; el exacto depende del modelo y te lo digo antes.', precio: 59, grupo: 'bateria' },
  { id: 'borrado', nombre: 'Certificado de borrado', detalle: 'Borro tu disco viejo de forma segura y te doy un certificado firmado.', precio: 0, grupo: 'extra' },
  { id: 'express', nombre: 'Modo exprés', detalle: 'Pasa delante de los demás: listo en 48 h desde que llega al taller.', precio: 19, grupo: 'extra' },
]

export type MetodoRecogida = 'local' | 'mensajeria' | 'taller'

export const RECOGIDA: Record<MetodoRecogida, { nombre: string; precio: number; detalle: string }> = {
  local: {
    nombre: 'Recogida local en bici de carga',
    precio: 9,
    detalle: 'Hasta 15 km de La Rinconada. Lo recoge y lo devuelve una empresa de reparto local en bici de carga o furgoneta eléctrica.',
  },
  mensajeria: {
    nombre: 'Mensajería a toda la península',
    precio: 19,
    detalle: 'Te mando una caja acolchada, el mensajero se la lleva y vuelve igual. Ida y vuelta incluidas.',
  },
  taller: {
    nombre: 'Lo traigo yo al taller',
    precio: 0,
    detalle: 'Con cita previa en La Rinconada. Hay café.',
  },
}

export const CUOTA_MANTENIMIENTO = {
  nombre: 'Siempre Encendido',
  precio: 6, // €/mes IVA incl.
  incluye: [
    'Revisión anual con limpieza (recogida local incluida)',
    'Me puedes llamar o escribir por WhatsApp cuando tengas dudas',
    'Reviso en remoto las actualizaciones y las copias de seguridad',
    '10 % de descuento en piezas',
  ],
}

export type Sintoma = { id: string; texto: string; sugiere: string[] }

export const SINTOMAS: Sintoma[] = [
  { id: 'arranque', texto: 'Tarda en encender más que yo un lunes', sugiere: ['ssd512'] },
  { id: 'pestanas', texto: 'Con tres pestañas abiertas se queda pensando', sugiere: ['ram8'] },
  { id: 'ruido', texto: 'Hace mucho ruido', sugiere: [] },
  { id: 'bateria', texto: 'La batería no dura nada', sugiere: ['bateria'] },
  { id: 'win10', texto: 'Me dice que Windows 10 ya no tiene soporte', sugiere: [] },
  { id: 'virus', texto: 'Salen ventanitas raras que yo no he abierto', sugiere: [] },
]

export const TIPOS_EQUIPO = [
  { id: 'portatil', nombre: 'Portátil' },
  { id: 'torre', nombre: 'Torre de sobremesa' },
  { id: 'aio', nombre: 'Todo en uno' },
  { id: 'mac', nombre: 'Mac con Intel' },
] as const

export const eur = (n: number) =>
  n.toLocaleString('es-ES', { style: 'currency', currency: 'EUR', minimumFractionDigits: n % 1 ? 2 : 0 })

export const sinIva = (conIva: number) => Math.round((conIva / (1 + IVA)) * 100) / 100

export function calcularTotal(ids: string[], metodo: MetodoRecogida | null) {
  const lineas = [SERVICIO_BASE, ...OPCIONES.filter((o) => ids.includes(o.id))].map((o) => ({ nombre: o.nombre, precio: o.precio }))
  if (metodo) lineas.push({ nombre: RECOGIDA[metodo].nombre, precio: RECOGIDA[metodo].precio })
  const total = lineas.reduce((s, l) => s + l.precio, 0)
  const base = sinIva(total)
  return { lineas, total, base, iva: Math.round((total - base) * 100) / 100 }
}
