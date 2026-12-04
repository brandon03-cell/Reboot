# Modelos 3D de Reboot

Todos los `.glb` de `public/models/` se generan con scripts de Python para Blender 5.2
(sin texturas: solo geometria y materiales PBR de color plano). No hace falta abrir Blender.

## Regenerar (PowerShell, desde la raiz del proyecto)

```powershell
$B = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
& $B --background --factory-startup --python blender\scripts\tower.py       # tower.glb
& $B --background --factory-startup --python blender\scripts\make_anim.py   # tower-anim.json (tambien vale: python blender\scripts\make_anim.py)
& $B --background --factory-startup --python blender\scripts\check_anim.py  # comprueba que nada se atraviesa
& $B --background --factory-startup --python blender\scripts\laptop.py      # laptop.glb
& $B --background --factory-startup --python blender\scripts\piezas.py      # las 6 piezas sueltas
& $B --background --factory-startup --python blender\scripts\piezas.py -- ssd ram   # solo algunas (ssd nvme ram fan battery thermalpaste)
& $B --background --factory-startup --python blender\scripts\verify.py      # comprueba nombres y jerarquia
& $B --background --factory-startup --python blender\scripts\verify.py -- --markdown   # tablas de este README
& $B --background --factory-startup --python blender\scripts\preview.py -- tower tower.png             # render en blender\renders
& $B --background --factory-startup --python blender\scripts\preview.py -- tower tower_exploded.png --explode
```

**Orden obligatorio si tocas la torre:** `tower.py` -> `make_anim.py` -> `check_anim.py`. La animacion lee del GLB el
origen de cada nodo, asi que hay que regenerarla despues del modelo y volver a comprobarla.

| Script | Para que sirve |
|---|---|
| `common.py` | Paleta de materiales, clase `Part` (primitivas con bisel, barridos para cables, placas con huecos, mallas), exportacion y render |
| `parts.py` | Componentes compartidos: RAM, NVMe, ventilador, bateria |
| `tower.py`, `laptop.py`, `piezas.py` | Un generador por modelo; parten siempre de una escena vacia |
| `make_anim.py` | Trayectorias del desmontaje de la torre -> `public/models/tower-anim.json` |
| `check_anim.py` | Recoloca las piezas en 600 pasos del scroll y busca cruces de triangulos entre todas las parejas |
| `preview.py` | Render PNG a partir del GLB exportado (`--explode`, `--closed`, `--uv`, `--focus`, `--hide`...) |
| `verify.py` | Reimporta cada GLB y valida el contrato de nombres |

Para cambiar un color basta con tocar `PALETTE` en `common.py`; las medidas estan al principio de cada generador.
Los GLB van sin compresion (ni Draco ni meshopt) y sin texturas.

## Convenciones

- Metros, escala real, **Y arriba** (glTF / three.js). Frente del modelo = **+Z**; el panel de cristal de la torre esta en **+X**.
- Cada nodo tiene su origen en su centro geometrico, salvo los pivotes: `LaptopLid` (eje de la bisagra) y los rotores de ventilador (sobre el eje de giro).
- Ningun nodo lleva escala. El unico con rotacion es `LaptopLid` (ver abajo).
- Los nodos con varios materiales llegan a three.js como un `Group` con ese nombre y una malla hija por material
  (`CaseGeo_1`, `CaseGeo_2`...). `getObjectByName("Case")` devuelve el grupo, que es lo que hay que mover.
- Materiales utiles por nombre: `PowerGlow` (aro del boton, emisivo x2.5), `BrandGreen` (verde de marca, emisivo x0.6),
  `Glass` (alpha 0.22, `BLEND`), `ScreenMat` (pantalla).

### Portatil: tapa y pantalla

- `LaptopLid` esta modelada cerrada y su origen esta justo en el eje de la bisagra: `(0, 0.0195, -0.110)`.
- Gira sobre su **X local**: `rotation.x = 0` → **cerrada**; `rotation.x = -1.8326` rad (−105°) → **abierta** (valor exportado).
- `Screen` es un quad 16:10 (0.309 × 0.193 m) 0,2 mm por delante del marco, con UV 0..1: U de izquierda a derecha y V de abajo
  (bisagra) a arriba. Para un `CanvasTexture` usa `texture.flipY = false` y `colorSpace = SRGBColorSpace`
  (un canvas de 1600 × 1000 encaja exacto).
- `LaptopBattery` va dentro de la base y asoma 0,3 mm por la trasera: se extrae hacia **−Z**.

### Ventiladores

`CoolerFan`, `CaseFanBlades`, `FrontFan1`, `FrontFan2` y `FanBlades` giran sobre su **Z local** (`rotation.z += ...`).

### Torre: medidas y montaje

Semitorre ATX de 210 x 450 x 450 mm con medidas reales: placa ATX de 305 x 244 mm sobre separadores, DIMM de 133 mm con
disipador, grafica de doble ranura de 268 mm, disco de 3,5 pulgadas (147 x 101,6 x 26,1 mm) en bandeja, M.2 2280 (debajo
de la grafica), ventiladores de 120 mm y fuente ATX de 150 x 86 x 140 mm bajo su cubierta.

- Todas las piezas moviles guardan al menos 0,3 mm con sus vecinas: en reposo `check_anim.py` da **0 contactos**.
- Todo se extrae en linea recta hacia **+X** (el lado del cristal), como en un PC real: RAM, grafica, disipador y la
  bandeja del disco. El M.2 entra inclinado 25 grados en su conector y luego baja.
- Nodos nuevos respecto a la primera version: `Cables` (fijo: ATX 24 pines, EPS, SATA; las clavijas SATA se quedan en la
  jaula cuando sale el disco), `ThermalPaste` (pasta nueva sobre la CPU, oculta hasta que se quita el disipador),
  `M2Screw` (tornillo del M.2) y `FrontFan1` / `FrontFan2` (rotores de los ventiladores frontales).

### Animacion de la torre: `public/models/tower-anim.json`

```json
{ "version": 1,
  "parts": { "GPU": [ { "p": 0.22, "pos": [0, 0, 0], "rot": [0, 0, 0], "visible": true }, ... ] } }
```

- `p`: progreso del scroll (0..1). Las claves de cada pieza van ordenadas por `p`.
- `pos` / `rot`: **desplazamiento** respecto a la pose de reposo del nodo dentro de `Tower`, en ejes de three.js
  (metros; Euler XYZ en radianes). En la web: `position = base + pos`, `rotation = base + rot`.
- Entre dos claves consecutivas se interpola con smoothstep, exactamente `t*t*(3-2*t)`. Antes de la primera clave vale la
  primera y despues de la ultima, la ultima.
- `visible`: vale el de la ultima clave con `p` <= progreso.
- La web lo lee con `interpolar()` de `src/three/anim.ts`; `check_anim.py` usa la misma formula.
- Las curvas (giros alrededor de un pivote, arcos) se muestrean con muchas claves seguidas para que el suavizado por
  tramos no se note. Se editan en `make_anim.py`, nunca a mano en el JSON.

| Paso (p) | Que se mueve |
|---|---|
| 1 · 0.10-0.22 | `SidePanel` sale 4 cm por +X y se tumba en el suelo delante de la torre (gira sobre su arista inferior) |
| 2 · 0.22-0.36 | `GPU` sale recta de la ranura (+X 20 cm), baja y se queda de pie con los ventiladores a la vista; polvo |
| 3 · 0.36-0.50 | `CPUCooler` sale recto (+X 20 cm), baja 10 cm y se inclina; aparece `ThermalPaste`; el disipador vuelve |
| 4 · 0.50-0.64 | `OldDisk` desliza por las guias (+X) y se va; `NewSSD` llega, entra inclinado y baja; `M2Screw` lo atornilla |
| 5 · 0.64-0.77 | `RAM_1` y `RAM_2` salen rectas por +X, giran para ensenar la etiqueta y vuelven a su ranura |
| 6 · 0.77-0.92 | `GPU` vuelve a la ranura (0.775-0.838) y despues `SidePanel` se levanta y se cierra (0.835-0.908) |

### Comprobar la animacion: `check_anim.py`

```powershell
& $B --background --factory-startup --python blender\scripts\check_anim.py                       # 600 pasos
& $B --background --factory-startup --python blender\scripts\check_anim.py -- --steps 1000 --verbose
```

Importa `tower.glb`, agrupa cada hijo de `Tower` con sus descendientes, lo coloca en cada paso con la misma interpolacion
que la web y prueba todas las parejas con `mathutils.bvhtree.BVHTree.overlap`. Informa de los contactos en reposo, de los
solapes nuevos (pareja, tramo de `p` y numero de triangulos), de piezas bajo el suelo (y < 0) y de piezas que se alejan
de la torre. Las piezas ocultas no cuentan. Sale con codigo 1 si hay algun solape nuevo.
Ultimo resultado: **0 contactos en reposo, 0 solapes en 1001 pasos**.
Limite conocido: solo detecta triangulos que se cruzan, no una pieza metida por completo dentro de otra.

## Nodos de cada GLB

Posiciones en el mundo, ejes de three.js, metros. "Origen" = posicion del pivote del nodo; "Centro" y "Tamano" = caja envolvente.
### `tower.glb` — 1760 KB

| Nodo | Padre | Origen (x, y, z) | Centro (x, y, z) | Tamano (x, y, z) |
|---|---|---|---|---|
| `Cables` | `Tower` | -0.0561, 0.2385, -0.0150 | -0.0561, 0.2384, -0.0150 | 0.0757, 0.4053, 0.3330 |
| `Case` | `Tower` | -0.0021, 0.2254, -0.0096 | -0.0021, 0.2254, -0.0096 | 0.2057, 0.4508, 0.4332 |
| `CaseFanBlades` | `CaseFan` | 0.0380, 0.3500, -0.2095 | 0.0380, 0.3498, -0.2088 | 0.1095, 0.1091, 0.0195 |
| `CaseFan` | `Tower` | 0.0380, 0.3500, -0.2095 | 0.0380, 0.3500, -0.2095 | 0.1200, 0.1200, 0.0255 |
| `CoolerFan` | `CPUCooler` | 0.0256, 0.3500, -0.0855 | 0.0256, 0.3498, -0.0848 | 0.1095, 0.1091, 0.0195 |
| `CPUCooler` | `Tower` | 0.0129, 0.3501, -0.1118 | 0.0130, 0.3501, -0.1118 | 0.1567, 0.1271, 0.0781 |
| `FrontFan1` | `Tower` | 0.0130, 0.3100, 0.1920 | 0.0130, 0.3102, 0.1915 | 0.1095, 0.1091, 0.0190 |
| `FrontFan2` | `Tower` | 0.0130, 0.1850, 0.1920 | 0.0130, 0.1852, 0.1915 | 0.1095, 0.1091, 0.0190 |
| `PowerButton` | `FrontPanel` | 0.0000, 0.4080, 0.2257 | 0.0000, 0.4080, 0.2257 | 0.0256, 0.0256, 0.0032 |
| `FrontPanel` | `Tower` | 0.0000, 0.2325, 0.2166 | 0.0000, 0.2325, 0.2166 | 0.2100, 0.4350, 0.0186 |
| `GPU` | `Tower` | -0.0051, 0.2504, -0.0872 | -0.0051, 0.2504, -0.0872 | 0.1195, 0.0454, 0.2704 |
| `M2Screw` | `Tower` | -0.0618, 0.2477, -0.1433 | -0.0618, 0.2477, -0.1433 | 0.0019, 0.0058, 0.0060 |
| `Motherboard` | `Tower` | -0.0485, 0.2725, -0.0979 | -0.0485, 0.2725, -0.0979 | 0.0400, 0.3050, 0.2442 |
| `NewSSD` | `Tower` | -0.0627, 0.2477, -0.1033 | -0.0627, 0.2477, -0.1033 | 0.0025, 0.0220, 0.0800 |
| `OldDisk` | `Tower` | 0.0187, 0.0473, 0.1423 | 0.0187, 0.0473, 0.1423 | 0.1542, 0.0296, 0.1061 |
| `PSU` | `Tower` | 0.0052, 0.0615, -0.1528 | 0.0052, 0.0615, -0.1528 | 0.1505, 0.0860, 0.1416 |
| `RAM_1` | `Tower` | -0.0468, 0.3450, -0.0483 | -0.0468, 0.3450, -0.0483 | 0.0353, 0.1333, 0.0073 |
| `RAM_2` | `Tower` | -0.0468, 0.3450, -0.0293 | -0.0468, 0.3450, -0.0293 | 0.0353, 0.1333, 0.0073 |
| `SidePanel` | `Tower` | 0.1059, 0.2325, -0.0090 | 0.1059, 0.2325, -0.0090 | 0.0097, 0.4350, 0.4320 |
| `ThermalPaste` | `Tower` | -0.0591, 0.3500, -0.1250 | -0.0591, 0.3500, -0.1250 | 0.0003, 0.0240, 0.0240 |
| `Tower` | — | 0.0000, 0.0000, -0.0000 | (vacio) | (vacio) |

Materiales: `PlasticBlack`, `Sleeve`, `CaseMetal`, `Rubber`, `MeshMetal`, `Steel`, `LabelSilver`, `MeshDark`, `USBBlue`, `BrandGreen`, `LabelOld`, `CaseInner`, `FanFrame`, `LogoGrey`, `AnodBlack`, `Gold`, `FanBlade`, `LabelDark`, `Copper`, `Nickel`, `Aluminium`, `PowerGlow`, `PCB`, `SlotGrey`, `HeatsinkGrey`, `ChokeGrey`, `CapBody`, `LabelWhite`, `ConnectorCream`, `ChipBlack`, `SMD`, `PCBTrace`, `DiskCast`, `DustyMetal`, `LabelInk`, `TrayPlastic`, `Dust`, `PSUShell`, `Glass`, `GlassFrit`, `PasteGrey`

Contrato OK (21 nodos).
23:19:35 | INFO: Data are loaded, start creating Blender stuff
23:19:35 | INFO: Blender create Mesh node LaptopBaseGeo
23:19:35 | INFO: Blender create Mesh node KeyboardGeo
23:19:35 | INFO: Blender create Mesh node LaptopBatteryGeo
23:19:35 | INFO: Blender create Mesh node LaptopLidGeo
23:19:35 | INFO: Blender create Mesh node ScreenGeo
23:19:35 | INFO: glTF import finished in 0.02s

### `laptop.glb` — 209 KB

| Nodo | Padre | Origen (x, y, z) | Centro (x, y, z) | Tamano (x, y, z) |
|---|---|---|---|---|
| `Keyboard` | `LaptopBase` | 0.0000, 0.0153, -0.0340 | 0.0000, 0.0153, -0.0340 | 0.2753, 0.0010, 0.1018 |
| `LaptopBase` | `Laptop` | 0.0000, 0.0082, 0.0001 | 0.0000, 0.0082, 0.0001 | 0.3282, 0.0165, 0.2253 |
| `LaptopBattery` | `Laptop` | 0.0000, 0.0071, -0.0810 | 0.0000, 0.0071, -0.0810 | 0.2000, 0.0071, 0.0644 |
| `Screen` | `LaptopLid` | 0.0000, 0.1343, -0.1375 | 0.0000, 0.1343, -0.1375 | 0.3090, 0.1864, 0.0500 |
| `LaptopLid` | `Laptop` | 0.0000, 0.0195, -0.1100 | 0.0000, 0.1257, -0.1381 | 0.3250, 0.2192, 0.0643 |
| `Laptop` | — | 0.0000, 0.0000, -0.0000 | (vacio) | (vacio) |

LaptopLid: cuaternion glTF = [-0.79335, 0, 0, 0.60876] -> rotation.x = -105.00 grados (-1.8326 rad); cerrada = 0
Screen: UV = [(0.0, 0.0), (0.0, 1.0), (1.0, 0.0), (1.0, 1.0)]

Materiales: `KeyCap`, `BrandGreen`, `LaptopShell`, `KeyWell`, `Trackpad`, `Rubber`, `MeshDark`, `PowerGlow`, `LabelInk`, `PlasticBlack`, `CellFoil`, `LabelDark`, `LabelWhite`, `PlasticDark`, `Gold`, `ScreenMat`, `Bezel`, `Hinge`

Contrato OK (6 nodos).
23:19:35 | INFO: Data are loaded, start creating Blender stuff
23:19:35 | INFO: Blender create Mesh node SSDGeo
23:19:35 | INFO: glTF import finished in 0.00s

### `ssd.glb` — 38 KB

| Nodo | Padre | Origen (x, y, z) | Centro (x, y, z) | Tamano (x, y, z) |
|---|---|---|---|---|
| `SSD` | — | 0.0000, 0.0037, -0.0000 | 0.0000, 0.0037, -0.0000 | 0.1006, 0.0075, 0.0698 |

Materiales: `SSDShell`, `LabelDark`, `BrandGreen`, `LabelWhite`, `Steel`, `LabelInk`, `PlasticBlack`, `Gold`

Contrato OK (1 nodos).
23:19:35 | INFO: Data are loaded, start creating Blender stuff
23:19:35 | INFO: Blender create Mesh node NVMeGeo
23:19:35 | INFO: glTF import finished in 0.00s

### `nvme.glb` — 36 KB

| Nodo | Padre | Origen (x, y, z) | Centro (x, y, z) | Tamano (x, y, z) |
|---|---|---|---|---|
| `NVMe` | — | 0.0000, 0.0012, -0.0000 | 0.0000, 0.0012, -0.0000 | 0.0800, 0.0025, 0.0220 |

Materiales: `PCB`, `Gold`, `ChipBlack`, `SMD`, `PCBTrace`, `LabelDark`, `BrandGreen`, `LabelWhite`

Contrato OK (1 nodos).
23:19:35 | INFO: Data are loaded, start creating Blender stuff
23:19:35 | INFO: Blender create Mesh node RAMGeo
23:19:35 | INFO: glTF import finished in 0.00s

### `ram.glb` — 61 KB

| Nodo | Padre | Origen (x, y, z) | Centro (x, y, z) | Tamano (x, y, z) |
|---|---|---|---|---|
| `RAM` | — | 0.0000, 0.0037, -0.0000 | 0.0000, 0.0037, -0.0000 | 0.1333, 0.0073, 0.0353 |

Materiales: `PCB`, `Gold`, `SMD`, `AnodBlack`, `HeatsinkGrey`, `BrandGreen`, `LabelDark`, `LabelWhite`

Contrato OK (1 nodos).
23:19:35 | INFO: Data are loaded, start creating Blender stuff
23:19:35 | INFO: Blender create Mesh node FanGeo
23:19:35 | INFO: Blender create Mesh node FanBladesGeo
23:19:35 | INFO: glTF import finished in 0.01s

### `fan.glb` — 75 KB

| Nodo | Padre | Origen (x, y, z) | Centro (x, y, z) | Tamano (x, y, z) |
|---|---|---|---|---|
| `FanBlades` | `Fan` | 0.0000, 0.0600, -0.0000 | -0.0000, 0.0598, 0.0007 | 0.1095, 0.1091, 0.0195 |
| `Fan` | — | 0.0000, 0.0600, -0.0000 | 0.0000, 0.0600, -0.0000 | 0.1200, 0.1200, 0.0255 |

Materiales: `FanBlade`, `LabelDark`, `BrandGreen`, `FanFrame`, `MeshDark`

Contrato OK (2 nodos).
23:19:35 | INFO: Data are loaded, start creating Blender stuff
23:19:35 | INFO: Blender create Mesh node BatteryGeo
23:19:36 | INFO: glTF import finished in 0.00s

### `battery.glb` — 47 KB

| Nodo | Padre | Origen (x, y, z) | Centro (x, y, z) | Tamano (x, y, z) |
|---|---|---|---|---|
| `Battery` | — | 0.0000, 0.0041, -0.0000 | 0.0000, 0.0041, -0.0000 | 0.2000, 0.0081, 0.0644 |

Materiales: `PlasticBlack`, `CellFoil`, `LabelDark`, `BrandGreen`, `LabelWhite`, `PowerGlow`, `LabelInk`, `PlasticDark`, `Gold`

Contrato OK (1 nodos).
23:19:36 | INFO: Data are loaded, start creating Blender stuff
23:19:36 | INFO: Blender create Mesh node ThermalPasteGeo
23:19:36 | INFO: glTF import finished in 0.01s

### `thermalpaste.glb` — 84 KB

| Nodo | Padre | Origen (x, y, z) | Centro (x, y, z) | Tamano (x, y, z) |
|---|---|---|---|---|
| `ThermalPaste` | — | 0.0000, 0.0097, -0.0000 | 0.0000, 0.0097, -0.0000 | 0.1015, 0.0193, 0.0310 |

Materiales: `ThermalGrey`, `SyringeBody`, `SyringeWhite`, `BrandGreen`, `Rubber`, `LabelDark`, `LabelWhite`

Contrato OK (1 nodos).

Blender 5.2.3 LTS (hash e13b728c6880 built 2026-10-22 01:37:16)

## Renders de comprobacion

En `blender/renders/`: `tower.png`, `tower_open.png`, `tower_exploded.png`, `tower_back.png`, `tower_motherboard.png`,
`laptop.png`, `laptop_closed.png`, `laptop_back.png`, `laptop_keyboard.png`,
`laptop_uv.png` (rojo = U, verde = V) y uno por pieza suelta.

## Tienda virtual (`public/tienda/`)

Una tienda imaginaria de Reboot (el negocio real es un taller en casa) modelada y renderizada con Cycles: fachada de
ladrillo al anochecer, escaparate negro, mesas de roble, suelo de hormigon pulido, estanterias de acero, neon `reboot_`,
mostrador con impresora de tiques y un taller acristalado al fondo. Los siete equipos del catalogo
(`src/data/reacondicionados.ts`) estan expuestos con su etiqueta de precio; el MacBook Air lleva el sello de VENDIDO.
No hay logos de marcas reales: los aparatos son genericos y los carteles, pantallas y etiquetas son dibujos propios.

### Regenerar (PowerShell, desde la raiz del proyecto)

```powershell
$B = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
python blender\scripts\tienda_assets.py        # 1. baja los recursos CC0 a blender\assets (166 MB, solo la primera vez)
python -I blender\scripts\tienda_texturas.py   # 2. pantallas, etiquetas, carteles y rotulo (PIL) -> blender\assets\gen
& $B --background --factory-startup --python blender\scripts\tienda.py          # 3. construye blender\tienda.blend
& $B --background --factory-startup --python blender\scripts\tienda_render.py   # 4. renderiza todo
```

Opciones de `tienda_render.py` (van despues de `--`):

| Opcion | Para que sirve |
|---|---|
| `--solo seq,final,pano` | Renderiza solo una parte (secuencia, frame final en HD, panoramica) |
| `--preview` | Prueba rapida a media resolucion y pocas muestras en `blender\renders\tienda_tmp\` (no toca `public/`) |
| `--mini` | Como `--preview` pero a 400 x 225, para repasar el recorrido entero |
| `--frames 1,60,140-144` | Solo esos frames de la secuencia |
| `--forzar` | Vuelve a renderizar los frames que ya existen (hace falta si ha cambiado la escena) |
| `--calidad 78` / `--muestras N` / `--exposicion EV` | Calidad WebP de la secuencia, muestras por pixel y exposicion |

| Script | Para que sirve |
|---|---|
| `tienda_assets.py` | Descarga de Poly Haven (API publica) y de Google Fonts. Python del sistema |
| `tienda_texturas.py` | Imagenes propias con PIL: escritorios Linux, etiquetas, carteles, rotulo, pizarra. Python del sistema |
| `tienda.py` | Escena completa desde cero (idempotente): arquitectura, muebles, aparatos, luces, camaras y animacion |
| `tienda_render.py` | Cycles en GPU (OptiX, o CUDA si no hay), denoise, bloom, WebP y los JSON de puntos calientes |

`blender/assets/`, `blender/renders/tienda_tmp/` y los `.blend1` no se suben a git. Los precios y nombres de las
etiquetas estan copiados a mano en `EQUIPOS` de `tienda_texturas.py`: si cambia el catalogo hay que tocarlos ahi.

### Escena

- Ejes de Blender: X = ancho, Y = fondo (la calle esta en Y < 0 y la fachada en Y = 0), Z = arriba. Metros, escala real.
- Local de 5,2 x 5,6 m y 3 m de alto; taller de 3,1 x 2 m detras del acristalamiento. Las medidas estan al principio de `tienda.py`.
- Los portatiles salen de `public/models/laptop.glb` reescalado y repintado (`VARIANTES`): 14" negro con punto rojo,
  14" grafito, 15,6" plateado, 15,6" de plastico y 13" de aluminio. El mini PC, el SFF, los monitores y los teclados se
  modelan en el propio script. La torre abierta del banco es `tower.glb` sin el panel lateral.
- Cada producto tiene un vacio `HS_<id>` en el centro de su caja envolvente; de ahi salen los puntos calientes.
- Luz: HDRI nocturno enfriado (hora azul) para la calle, focos de carril y globos calidos dentro, tubo de neon emisivo.
  Vista AgX con el look "Medium High Contrast". El bloom se anade en el compositor (nodo Glare).

### Salidas (contrato con la web)

- `public/tienda/seq/f_0001.webp` ... `f_0144.webp` (1600 x 900): recorrido para el scroll. Empieza en la calle, entra por
  la puerta, pasa junto a las estanterias y el taller y termina en una vista general con los 7 equipos. La camara
  (`CamRecorrido`, 23 mm) tiene una clave por frame; el desenfoque es mayor a mitad del recorrido y el ultimo frame va a f/16.
- `poster.webp` (= frame 1), `final_hd.webp` (ultimo frame a 2400 x 1350) y `manifest.json` con los puntos calientes del
  ultimo frame: `x`, `y` normalizados con origen arriba a la izquierda (`world_to_camera_view`, con la Y invertida).
- `public/tienda/pano/pano_8k.webp` (8192 x 4096), `pano_4k.webp` y `pano.json`. Panoramica equirectangular desde
  (-1,2, 2,75, 1,6) m, en el pasillo entre las estanterias y la mesa central.
  **Convencion:** el centro de la imagen (`u = 0.5`) es la direccion **+X** de Blender (hacia la mesa central y la pared
  de los carteles); `u` crece hacia la derecha (giro horario visto desde arriba), de modo que `u = 0.25` mira al fondo
  (+Y, neon y taller), `u = 0.75` a la calle (-Y) y `u = 0` / `1` a las estanterias (-X). `v = 0` es el cenit y `v = 1` el suelo.
  `inicio` es donde debe empezar mirando el visor.
- Comprobacion visual de los puntos: `tienda_render.py` genera `blender/renders/tienda_final_hotspots_debug.png` y `tienda_pano_hotspots_debug.jpg` (no se suben al repo).

### Creditos de los recursos

Todo lo descargado de [Poly Haven](https://polyhaven.com) es **CC0** (dominio publico):

- HDRI: `cobblestone_street_night` (4k).
- Texturas (2k): `oak_veneer_01`, `plywood`, `concrete_floor_02`, `painted_plaster_wall`, `white_plaster_02`,
  `brick_wall_10`, `concrete_pavement`, `cobblestone_pavement`.
- Modelos: `potted_plant_01`, `potted_plant_02`, `potted_plant_04`, `steel_frame_shelves_01`, `cardboard_box_01`,
  `desk_lamp_arm_01`, `modern_ceiling_lamp_01`, `metal_stool_01`, `screwdrivers_02`, `screwdriver`, `pliers`,
  `retro_multimeter`, `circuit_board`, `standing_chalkboard_01`, `wall_clock`, `metal_tool_chest`, `lubricant_spray`,
  `classic_laptop`, `stationery_supplies`, `measuring_tape_01`.

Fuentes con licencia **SIL Open Font License 1.1** (Google Fonts), usadas solo para dibujar las texturas:
Archivo, JetBrains Mono y Caveat.

### Tiempos y ajustes del ultimo render (RTX 5070 Ti, OptiX)

| Parte | Resolucion | Muestras (adaptativo) | Tiempo | Peso |
|---|---|---|---|---|
| Secuencia, 144 frames | 1600 x 900 | 160, umbral 0,03 | 13 min 8 s (unos 5,5 s por frame) | 10,0 MB en WebP q78 |
| Frame final HD | 2400 x 1350 | 320, umbral 0,015 | 29 s | 242 KB |
| Panoramica | 8192 x 4096 | 256, umbral 0,02 | 3 min 27 s | 1,25 MB (8k) y 445 KB (4k), WebP q82 |

Construir la escena (`tienda.py`) tarda unos 20 s. Trayectorias de luz: 10 rebotes (4 difusos, 6 especulares,
10 de transmision), sin causticas, luz indirecta limitada a 6 para evitar puntos calientes, denoise de OptiX.
