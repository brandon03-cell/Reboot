# Reboot · web

Web de **Reboot**, el servicio que le da una segunda vida a ordenadores lentos con Linux y recogida a domicilio. Es un proyecto de clase de IPE (Itinerario Personal para la Empleabilidad).

- Web publicada: https://reboot-eight-eta.vercel.app
- Plan de empresa (12 apartados): [docs/Plan de empresa Reboot.pdf](docs/Plan%20de%20empresa%20Reboot.pdf)

Tecnologías: React 19 + Vite + TypeScript, Tailwind CSS 4, GSAP (ScrollTrigger) + Lenis para el scroll, Motion (Framer Motion) para las transiciones, Three.js con React Three Fiber, drei y postprocesado para las escenas 3D, modelos hechos en Blender (`blender/`) y Supabase como backend.

## Arrancar en tu ordenador

```bash
npm install
npm run dev        # abre http://localhost:5173
npm run build      # versión final en dist/
```

Sin configurar nada, la web funciona en **modo demo** (etiqueta naranja abajo a la izquierda): los pedidos se guardan en el navegador y el seguimiento avanza solo, una fase cada 40 segundos. El código `RB-DEMO` siempre funciona en "Seguimiento".

## Conectar Supabase (base de datos real)

1. Crea una cuenta gratis en https://supabase.com y un proyecto nuevo (elige una región de Europa).
2. En el proyecto: **SQL Editor → New query**, pega el contenido de `supabase/schema.sql` y pulsa **Run**.
3. En **Project Settings → API** copia la *Project URL* y la clave *anon public*.
4. Copia `.env.example` como `.env.local` y pega los dos valores.
5. Reinicia `npm run dev`. La etiqueta "MODO DEMO" desaparece.

### Mover un pedido de fase

En Supabase, **Table Editor → pedidos**, cambia la columna `estado` del pedido (solicitado → recogido → diagnostico → quirofano → instalando → trasplante → pruebas → enviado → entregado). Cada cambio se guarda en `pedido_eventos` y el cliente lo ve en la página de seguimiento.

La seguridad está hecha con RLS: desde la web nadie puede leer las tablas; solo se pueden crear pedidos (función `crear_pedido`) y consultar uno concreto con su código **y** su email (función `seguimiento`).

## Desplegar en Vercel

1. Sube la carpeta a un repositorio de GitHub.
2. En Vercel: **Add New → Project**, importa el repositorio (detecta Vite solo).
3. En **Environment Variables** añade `VITE_SUPABASE_URL` y `VITE_SUPABASE_ANON_KEY`.
4. Deploy. `vercel.json` ya hace que las rutas (/precios, /recogida...) funcionen al recargar.

## Estructura

```
src/
  pages/        una página por ruta
  components/   menú, pie, efectos (Fx), pantalla de arranque, comprobador de CP...
  three/        escenas 3D (torre que se desmonta, portátil que arranca, piezas)
  lib/          precios (ÚNICA fuente de precios), códigos postales, Supabase
  data/         códigos postales de Sevilla (GeoNames, CC BY 4.0) y provincias
public/models/  modelos .glb exportados desde Blender
blender/        scripts de Python para regenerar los modelos
supabase/       esquema de la base de datos
docs/           plan de empresa en PDF
```

La escena de la tienda (`blender/tienda.blend`, unos 60 MB) es el interior de una tienda imaginada. De ella salen el recorrido y la vista 360 de `public/tienda/`.

El nombre, la edad y los datos de contacto que salen en la web son inventados.
