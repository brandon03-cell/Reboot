// Ejemplos de equipos que suelen pasar por el taller (catálogo ilustrativo, no es stock real).
// Precios con IVA incluido. Todos llevan SSD, Linux instalado y 1 año de garantía.

export type Reacondicionado = {
  id: string
  apodo?: string
  modelo: string
  anio: number
  tipo: 'portatil' | 'sobremesa'
  cpu: string
  ram: string
  disco: string
  pantalla?: string
  sistema: string
  precio: number
  frase: string
  estado: string // detalle real del estado del equipo
  vendido?: boolean
}

export const REACONDICIONADOS: Reacondicionado[] = [
  {
    id: 't470',
    apodo: 'El Tanque',
    modelo: 'Lenovo ThinkPad T470',
    anio: 2017,
    tipo: 'portatil',
    cpu: 'Intel Core i5-7300U',
    ram: '8 GB',
    disco: 'SSD 256 GB',
    pantalla: '14" Full HD',
    sistema: 'Linux Mint',
    precio: 210,
    frase: 'Tiene muy buen teclado y es de los que aguantan golpes.',
    estado: 'Batería al 81 %. Un arañazo pequeño en la tapa.',
  },
  {
    id: 'e7470',
    modelo: 'Dell Latitude E7470',
    anio: 2016,
    tipo: 'portatil',
    cpu: 'Intel Core i5-6300U',
    ram: '8 GB',
    disco: 'SSD 240 GB',
    pantalla: '14" Full HD',
    sistema: 'Linux Mint',
    precio: 185,
    frase: 'Viene de una oficina y está muy poco usado.',
    estado: 'Batería nueva. Le falta la pegatina de Intel.',
  },
  {
    id: 'probook450',
    modelo: 'HP ProBook 450 G5',
    anio: 2018,
    tipo: 'portatil',
    cpu: 'Intel Core i7-8550U',
    ram: '16 GB',
    disco: 'SSD 512 GB',
    pantalla: '15,6" Full HD',
    sistema: 'Zorin OS',
    precio: 265,
    frase: 'Pantalla grande y teclado numérico. Va sobrado para clase o para trabajar.',
    estado: 'Teclado cambiado. Las bisagras van firmes.',
  },
  {
    id: 'mba2015',
    modelo: 'MacBook Air 13" (2015, Intel)',
    anio: 2015,
    tipo: 'portatil',
    cpu: 'Intel Core i5-5250U',
    ram: '8 GB',
    disco: 'SSD 128 GB',
    pantalla: '13,3"',
    sistema: 'Linux Mint',
    precio: 190,
    frase: 'Apple dejó de actualizarlo. Con Linux sigue recibiendo actualizaciones.',
    estado: 'Batería al 74 %. Una esquina un poco abollada.',
    vendido: true,
  },
  {
    id: 'aspire',
    modelo: 'Acer Aspire E5-571',
    anio: 2015,
    tipo: 'portatil',
    cpu: 'Intel Core i3-5005U',
    ram: '4 GB',
    disco: 'SSD 240 GB',
    pantalla: '15,6" HD',
    sistema: 'Linux Lite',
    precio: 95,
    frase: 'Para correo, internet y videollamadas. Para más no le pidas.',
    estado: 'Batería floja: dura una hora y poco. Mejor enchufado.',
  },
  {
    id: 'elitedesk800',
    apodo: 'El Táper',
    modelo: 'HP EliteDesk 800 G2 Mini',
    anio: 2016,
    tipo: 'sobremesa',
    cpu: 'Intel Core i5-6500T',
    ram: '8 GB',
    disco: 'SSD 256 GB',
    sistema: 'Linux Mint',
    precio: 140,
    frase: 'Es pequeño, cabe detrás de la tele y casi no hace ruido.',
    estado: 'Sin teclado ni ratón. Se puede colgar detrás del monitor.',
  },
  {
    id: 'optiplex7050',
    modelo: 'Dell OptiPlex 7050 SFF',
    anio: 2017,
    tipo: 'sobremesa',
    cpu: 'Intel Core i5-7500',
    ram: '16 GB',
    disco: 'SSD 512 GB',
    sistema: 'Linux Mint',
    precio: 165,
    frase: 'Tiene sitio dentro para ampliarlo si algún día hace falta.',
    estado: 'La caja tiene marcas de uso en un lateral.',
  },
]
