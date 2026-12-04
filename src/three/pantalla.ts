// Dibuja en un <canvas> lo que se ve en la pantalla del portátil según el progreso del arranque (0 → 1).
const W = 1024
const H = 640
const VERDE = '#3dff7a'

function logo(ctx: CanvasRenderingContext2D, cx: number, cy: number, r: number, a: number) {
  ctx.save()
  ctx.globalAlpha = a
  ctx.lineWidth = r * 0.34
  ctx.strokeStyle = VERDE
  ctx.shadowColor = VERDE
  ctx.shadowBlur = 30
  // arco del símbolo de encendido: hueco arriba, de arriba-izquierda a arriba-derecha pasando por abajo
  const fin = -Math.PI / 4
  ctx.beginPath()
  ctx.arc(cx, cy, r, fin + 0.18, Math.PI * 1.25, false)
  ctx.stroke()
  // punta de flecha (reciclaje) en el extremo derecho, apuntando hacia arriba-izquierda
  const ex = cx + Math.cos(fin) * r
  const ey = cy + Math.sin(fin) * r
  const dx = Math.sin(fin), dy = -Math.cos(fin) // dirección de avance
  const nx = Math.cos(fin), ny = Math.sin(fin) // normal hacia fuera
  ctx.fillStyle = VERDE
  ctx.beginPath()
  ctx.moveTo(ex + dx * r * 0.55, ey + dy * r * 0.55)
  ctx.lineTo(ex + nx * r * 0.38 - dx * r * 0.12, ey + ny * r * 0.38 - dy * r * 0.12)
  ctx.lineTo(ex - nx * r * 0.38 - dx * r * 0.12, ey - ny * r * 0.38 - dy * r * 0.12)
  ctx.closePath()
  ctx.fill()
  ctx.strokeStyle = '#e9f7ee'
  ctx.shadowBlur = 0
  ctx.lineCap = 'round'
  ctx.beginPath()
  ctx.moveTo(cx, cy - r * 1.25)
  ctx.lineTo(cx, cy - r * 0.05)
  ctx.stroke()
  ctx.restore()
}

function ventana(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, titulo: string, a: number) {
  ctx.save()
  ctx.globalAlpha = a
  ctx.fillStyle = 'rgba(16,26,20,0.92)'
  ctx.strokeStyle = 'rgba(61,255,122,0.35)'
  ctx.lineWidth = 2
  ctx.beginPath()
  ctx.roundRect(x, y, w, h, 14)
  ctx.fill()
  ctx.stroke()
  ctx.fillStyle = 'rgba(255,255,255,0.06)'
  ctx.beginPath()
  ctx.roundRect(x, y, w, 40, [14, 14, 0, 0])
  ctx.fill()
  ;['#ff5a4f', '#ffb547', VERDE].forEach((c, i) => {
    ctx.fillStyle = c
    ctx.beginPath()
    ctx.arc(x + 22 + i * 22, y + 20, 7, 0, Math.PI * 2)
    ctx.fill()
  })
  ctx.fillStyle = '#e9f7ee'
  ctx.font = '600 18px "JetBrains Mono", monospace'
  ctx.fillText(titulo, x + 96, y + 26)
  ctx.restore()
}

const CARPETAS = ['Fotos de la comunión', 'Recetas de la abuela', 'Facturas (ay)', 'Vacaciones 2014', 'Trabajo de fin de grado']

export function dibujarPantalla(ctx: CanvasRenderingContext2D, p: number, t: number) {
  ctx.fillStyle = '#020403'
  ctx.fillRect(0, 0, W, H)
  if (p < 0.05) return

  if (p < 0.3) {
    // Logo de arranque
    const a = Math.min(1, (p - 0.05) / 0.08)
    logo(ctx, W / 2, H / 2 - 30, 70, a)
    ctx.fillStyle = `rgba(233,247,238,${a})`
    ctx.font = '700 30px "Archivo", sans-serif'
    ctx.textAlign = 'center'
    ctx.fillText('Reboot Linux', W / 2, H / 2 + 110)
    // barra de carga
    const prog = Math.min(1, Math.max(0, (p - 0.12) / 0.17))
    ctx.fillStyle = 'rgba(255,255,255,0.12)'
    ctx.fillRect(W / 2 - 160, H / 2 + 140, 320, 6)
    ctx.fillStyle = VERDE
    ctx.fillRect(W / 2 - 160, H / 2 + 140, 320 * prog, 6)
    ctx.textAlign = 'left'
    return
  }

  // Escritorio
  const g = ctx.createLinearGradient(0, 0, W, H)
  g.addColorStop(0, '#04140a')
  g.addColorStop(0.6, '#0b2a17')
  g.addColorStop(1, '#03100a')
  ctx.fillStyle = g
  ctx.fillRect(0, 0, W, H)
  logo(ctx, W * 0.74, H * 0.56, 120, 0.06)

  // barra superior
  ctx.fillStyle = 'rgba(0,0,0,0.45)'
  ctx.fillRect(0, 0, W, 38)
  ctx.fillStyle = '#e9f7ee'
  ctx.font = '600 18px "JetBrains Mono", monospace'
  ctx.fillText('Actividades', 18, 25)
  const hora = new Date()
  const hh = `${String(hora.getHours()).padStart(2, '0')}:${String(hora.getMinutes()).padStart(2, '0')}`
  ctx.textAlign = 'center'
  ctx.fillText(hh, W / 2, 25)
  ctx.textAlign = 'right'
  ctx.fillText('🔋 100 %', W - 18, 25)
  ctx.textAlign = 'left'

  // carpetas que van apareciendo (el "trasplante digital")
  const pc = Math.max(0, (p - 0.35) / 0.3)
  CARPETAS.forEach((nombre, i) => {
    const a = Math.min(1, Math.max(0, pc * CARPETAS.length - i))
    if (a <= 0) return
    const x = 40
    const y = 70 + i * 104 - (1 - a) * 20
    ctx.save()
    ctx.globalAlpha = a
    ctx.fillStyle = VERDE
    ctx.beginPath()
    ctx.roundRect(x + 14, y, 30, 12, 3)
    ctx.roundRect(x + 14, y + 8, 64, 46, 6)
    ctx.fill()
    ctx.fillStyle = '#e9f7ee'
    ctx.font = '500 15px "Atkinson Hyperlegible Next", sans-serif'
    ctx.fillText(nombre, x, y + 76)
    ctx.restore()
  })

  // ventana de bienvenida
  const pv = Math.min(1, Math.max(0, (p - 0.62) / 0.15))
  if (pv > 0) {
    const y = 150 + (1 - pv) * 40
    ventana(ctx, 330, y, 600, 330, 'bienvenida.txt', pv)
    ctx.save()
    ctx.globalAlpha = pv
    ctx.fillStyle = VERDE
    ctx.font = '400 40px "VT323", monospace'
    ctx.fillText('> Hola de nuevo :)', 360, y + 100)
    ctx.fillStyle = '#e9f7ee'
    ctx.font = '500 24px "Atkinson Hyperlegible Next", sans-serif'
    const lineas = ['Tus fotos y documentos están donde', 'los dejaste. Arranco en 14 segundos', 'y no te voy a pedir que me actualices', 'cada martes. Prometido.']
    lineas.forEach((l, i) => ctx.fillText(l, 360, y + 160 + i * 36))
    if (Math.sin(t * 6) > 0) ctx.fillRect(360 + ctx.measureText(lineas[3]).width + 6, y + 268, 12, 26)
    ctx.restore()
  }

  // dock inferior
  ctx.fillStyle = 'rgba(255,255,255,0.08)'
  ctx.beginPath()
  ctx.roundRect(W / 2 - 170, H - 64, 340, 50, 18)
  ctx.fill()
  ;['#3dff7a', '#e9f7ee', '#ffb547', '#7ab8ff', '#ff5a4f'].forEach((c, i) => {
    ctx.fillStyle = c
    ctx.beginPath()
    ctx.roundRect(W / 2 - 150 + i * 64, H - 55, 34, 34, 9)
    ctx.fill()
  })
}

export const PANTALLA_W = W
export const PANTALLA_H = H
