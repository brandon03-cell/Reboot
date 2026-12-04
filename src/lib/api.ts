import { createClient, type SupabaseClient } from '@supabase/supabase-js'

// Si no hay variables de entorno, la web funciona en "modo demo" guardando todo en el navegador.
const url = import.meta.env.VITE_SUPABASE_URL as string | undefined
const key = import.meta.env.VITE_SUPABASE_ANON_KEY as string | undefined
export const supabase: SupabaseClient | null = url && key ? createClient(url, key) : null
export const MODO_DEMO = !supabase

export const ESTADOS = [
  { id: 'solicitado', titulo: 'Solicitado', chiste: 'He recibido tu petición. Tu PC todavía no lo sabe.' },
  { id: 'recogido', titulo: 'Recogido', chiste: 'Va camino del taller.' },
  { id: 'diagnostico', titulo: 'En boxes', chiste: 'Le estoy tomando la tensión: temperaturas, disco, memoria.' },
  { id: 'quirofano', titulo: 'Quirófano', chiste: 'Limpieza, pasta térmica y piezas nuevas. Pulso estable.' },
  { id: 'instalando', titulo: 'Instalando Linux', chiste: 'Instalando Linux y dejándolo a tu gusto.' },
  { id: 'trasplante', titulo: 'Trasplante digital', chiste: 'Pasando tus fotos, documentos y marcadores.' },
  { id: 'pruebas', titulo: 'Pruebas', chiste: 'Lo dejo trabajando unas horas para que no dé sorpresas.' },
  { id: 'enviado', titulo: 'De vuelta', chiste: 'Va de vuelta a casa.' },
  { id: 'entregado', titulo: '¡Resucitado!', chiste: 'Entregado y funcionando. A por otros cuantos años.' },
] as const

export type EstadoId = (typeof ESTADOS)[number]['id']

export type NuevoPedido = {
  nombre: string
  email: string
  telefono: string
  direccion: string
  cp: string
  municipio?: string
  metodo: string
  fecha_preferida?: string
  franja?: string
  tipo_equipo: string
  marca_modelo?: string
  sintomas: string[]
  opciones: string[]
  presupuesto_estimado: number
  notas?: string
}

export type Seguimiento = {
  codigo: string
  nombre: string
  estado: EstadoId
  metodo: string
  tipo_equipo: string
  marca_modelo?: string
  created_at: string
  eventos: { estado: EstadoId; nota?: string | null; fecha: string }[]
  demo?: boolean
}

const LS_KEY = 'reboot-pedidos-demo'
const leerDemo = (): Record<string, NuevoPedido & { codigo: string; created_at: string }> =>
  JSON.parse(localStorage.getItem(LS_KEY) || '{}')

function codigoAleatorio() {
  const a = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
  return 'RB-' + Array.from({ length: 5 }, () => a[Math.floor(Math.random() * a.length)]).join('')
}

export async function crearPedido(p: NuevoPedido): Promise<string> {
  if (supabase) {
    const { data, error } = await supabase.rpc('crear_pedido', { datos: p })
    if (error) throw new Error(error.message)
    return data as string
  }
  await new Promise((r) => setTimeout(r, 900))
  const codigo = codigoAleatorio()
  const todos = leerDemo()
  todos[codigo] = { ...p, codigo, created_at: new Date().toISOString() }
  localStorage.setItem(LS_KEY, JSON.stringify(todos))
  return codigo
}

// En modo demo el pedido "avanza" solo: una fase cada 40 segundos, para poder enseñarlo en clase.
function simular(codigo: string, base: { nombre: string; metodo: string; tipo_equipo: string; marca_modelo?: string }, inicio: Date, pasoMs: number): Seguimiento {
  const fases = Math.min(ESTADOS.length, 1 + Math.floor((Date.now() - inicio.getTime()) / pasoMs))
  const eventos = ESTADOS.slice(0, fases).map((e, i) => ({ estado: e.id, fecha: new Date(inicio.getTime() + i * pasoMs).toISOString() }))
  return { codigo, nombre: base.nombre.split(' ')[0], estado: eventos[eventos.length - 1].estado, metodo: base.metodo, tipo_equipo: base.tipo_equipo, marca_modelo: base.marca_modelo, created_at: inicio.toISOString(), eventos, demo: true }
}

export async function consultarPedido(codigo: string, email: string): Promise<Seguimiento | null> {
  const c = codigo.trim().toUpperCase()
  if (c === 'RB-DEMO') {
    // Pedido de ejemplo: un portátil que lleva 4 días en el taller
    const inicio = new Date(Date.now() - 4 * 86400000)
    return simular('RB-DEMO', { nombre: 'Encarni', metodo: 'local', tipo_equipo: 'portatil', marca_modelo: 'Toshiba Satellite de 2013' }, inicio, 0.62 * 86400000)
  }
  if (supabase) {
    const { data, error } = await supabase.rpc('seguimiento', { p_codigo: c, p_email: email })
    if (error) throw new Error(error.message)
    return (data as Seguimiento) ?? null
  }
  await new Promise((r) => setTimeout(r, 600))
  const p = leerDemo()[c]
  if (!p || p.email.toLowerCase() !== email.trim().toLowerCase()) return null
  return simular(c, p, new Date(p.created_at), 40000)
}

export async function enviarMensaje(m: { nombre: string; email: string; tipo: string; mensaje: string }) {
  if (supabase) {
    const { error } = await supabase.from('mensajes').insert(m)
    if (error) throw new Error(error.message)
    return
  }
  await new Promise((r) => setTimeout(r, 700))
}
