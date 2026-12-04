"""
laptop.py — genera public/models/laptop.glb (portatil de 14", ~0,33 m de ancho).

Uso:
    blender --background --factory-startup --python laptop.py

Jerarquia exportada:
    Laptop
      LaptopBase > Keyboard
      LaptopLid  > Screen
      LaptopBattery

La tapa (LaptopLid) se modela CERRADA y su origen esta exactamente sobre el
eje de la bisagra. Se exporta abierta girandola sobre su X local:
    rotation.x =  0            -> cerrada
    rotation.x = -105 grados   -> abierta (valor exportado, -1.8326 rad)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
from mathutils import Matrix  # noqa: E402

import parts  # noqa: E402
from common import (Part, export_glb, frame, get_mat, make_root,  # noqa: E402
                    parent_to, reset_scene)

LIFT = parts.LIFT
OPEN_DEG = 105.0

# ---------------------------------------------------------------- medidas ---
BW, BD = 0.325, 0.225           # ancho (X) y fondo (Y) de la base
ZB0, ZD = 0.002, 0.016          # base: de las patas a la cubierta superior
WELL = 0.0012                   # profundidad del hueco del teclado
U = 0.0185                      # paso de tecla
KB_W = 15 * U
KB_BACK = 0.086                 # borde trasero del teclado
FROW = 0.0115                   # fondo de la fila de funcion
KB_FRONT = KB_BACK - FROW - 5 * U
ZL0, ZL1 = 0.017, 0.022         # tapa cerrada
HINGE = (0.0, 0.110, 0.0195)    # punto sobre el eje de la bisagra (eje = X)
SCR_W, SCR_H = 0.309, 0.193     # area visible de la pantalla (16:10)
SCR_Y0 = -BD / 2 + 0.008        # borde de la pantalla mas alejado de la bisagra


def up(x, y, z):                # calcomania mirando arriba, legible desde el frente
    return frame((x, y, z), (1, 0, 0), (0, 1, 0))


def down(x, y, z):              # cara interior de la tapa cerrada (mira abajo)
    return frame((x, y, z), (1, 0, 0), (0, -1, 0))


# ------------------------------------------------------------ LaptopBase ----
def build_base():
    P = Part()
    m = 0.0015
    hole = (-KB_W / 2 - m, KB_W / 2 + m, KB_FRONT - m, KB_BACK + m)
    P.frame(BW, BD, ZD - ZB0, hole, "LaptopShell", Matrix.Translation((0, 0, (ZB0 + ZD) / 2)),
            bevel=0.0012, r=0.009)
    # suelo del hueco del teclado
    P.bx(hole[0] - 0.0004, hole[1] + 0.0004, hole[2] - 0.0004, hole[3] + 0.0004,
         ZB0 + 0.001, ZD - WELL, "KeyWell")
    # trackpad
    P.rbox((0, -0.066, ZD + 0.00015), (0.112, 0.070, 0.0003), 0.004, "Trackpad", corner_segs=3)
    # rejilla de altavoces
    for row in range(3):
        for k in range(44):
            P.disc(0.0008, "KeyWell", up(-0.086 + k * 0.004, 0.0935 + row * 0.0035, ZD + LIFT), segs=6)
    # patas de goma
    for x in (-0.125, 0.125):
        for y in (-0.090, 0.090):
            P.rbox((x, y, ZB0 / 2 + 0.0002), (0.032, 0.008, ZB0 + 0.0004), 0.003, "Rubber", corner_segs=3)
    # puertos: izquierda (corriente, 2 USB, HDMI) y derecha (USB, audio, SD)
    xl, xr = -BW / 2, BW / 2
    zc = 0.0088
    P.cyl((xl - 0.0001, 0.086, zc), 0.0030, 0.003, "MeshDark", axis="X", segs=14)
    for y in (0.064, 0.044):
        P.bx(xl - 0.0003, xl + 0.003, y - 0.0064, y + 0.0064, zc - 0.0027, zc + 0.0027, "MeshDark", 0.0003)
        P.plane(0.0105, 0.0016, "BrandGreen", frame((xl - 0.0003 - LIFT, y, zc + 0.0005), (0, -1, 0), (0, 0, 1)))
    P.bx(xl - 0.0003, xl + 0.003, 0.014, 0.029, zc - 0.0024, zc + 0.0024, "MeshDark", 0.0003)
    P.bx(xr - 0.003, xr + 0.0003, 0.058, 0.0708, zc - 0.0027, zc + 0.0027, "MeshDark", 0.0003)
    P.plane(0.0105, 0.0016, "BrandGreen", frame((xr + 0.0003 + LIFT, 0.0644, zc + 0.0005), (0, 1, 0), (0, 0, 1)))
    P.cyl((xr + 0.0001, 0.040, zc), 0.0019, 0.003, "MeshDark", axis="X", segs=12)
    P.bx(xr - 0.003, xr + 0.0003, -0.004, 0.021, zc - 0.0011, zc + 0.0011, "MeshDark", 0.0002)
    # leds del canto frontal
    yf = -BD / 2 - LIFT
    P.disc(0.0011, "PowerGlow", frame((-0.128, yf, zc), (1, 0, 0), (0, 0, 1)), segs=10)
    for x in (-0.122, -0.116):
        P.disc(0.0011, "MeshDark", frame((x, yf, zc), (1, 0, 0), (0, 0, 1)), segs=10)
    # pegatina del reposamunecas
    zs = ZD + LIFT
    P.plane(0.026, 0.015, "BrandGreen", up(0.118, -0.084, zs))
    P.text("LINUX", 0.0058, "LabelInk", up(0.118, -0.0823, zs + LIFT))
    P.text("INSIDE", 0.0031, "LabelInk", up(0.118, -0.0882, zs + LIFT))
    return P.build("LaptopBase")


# -------------------------------------------------------------- Keyboard ----
def build_keyboard():
    P = Part()
    gap, kh = 0.0022, 0.0010
    z0 = ZD - WELL
    x_left = -KB_W / 2

    def key(x, y_back, w, d, mat="KeyCap"):
        """Tecla cuya esquina trasera-izquierda esta en (x, y_back)."""
        P.box((x + w / 2, y_back - d / 2, z0 + kh / 2), (w - gap, d - gap, kh), mat, bevel=0.00035)

    # fila de funcion (la ultima es la tecla de encendido, en verde)
    for k in range(15):
        key(x_left + k * U, KB_BACK, U, FROW, "BrandGreen" if k == 14 else "KeyCap")
    rows = [
        [1] * 13 + [2],
        [1.5] + [1] * 12 + [1.5],
        [1.75] + [1] * 11 + [2.25],
        [1.25] + [1] * 11 + [2.75],            # distribucion ISO (teclado espanol)
        [1.25, 1, 1, 1.25, 5.25, 1.25, 1],     # + cruceta de flechas
    ]
    for r, widths in enumerate(rows):
        y = KB_BACK - FROW - r * U
        x = x_left
        for w in widths:
            key(x, y, w * U, U)
            x += w * U
        if r == 4:   # flechas: izquierda y derecha a media altura, arriba/abajo partidas
            key(x, y - U / 2, U, U / 2)
            key(x + U, y, U, U / 2)
            key(x + U, y - U / 2, U, U / 2)
            key(x + 2 * U, y - U / 2, U, U / 2)
    return P.build("Keyboard")


# ------------------------------------------------------------- LaptopLid ----
def build_lid():
    P = Part()
    P.rbox((0, 0, (ZL0 + ZL1) / 2), (BW, BD, ZL1 - ZL0), 0.009, "LaptopShell", bevel=0.0012)
    # marco negro de la pantalla
    P.rbox((0, -0.00125, 0.016825), (0.321, 0.2185, 0.00045), 0.007, "Bezel", corner_segs=4)
    zb = 0.0166 - LIFT
    P.disc(0.0019, "MeshDark", down(0, -0.1076, zb), segs=14)
    P.disc(0.0008, "Trackpad", down(0, -0.1076, zb - LIFT), segs=10)
    P.text("REBOOT", 0.0058, "BrandGreen", down(0, SCR_Y0 + SCR_H + 0.0098, zb))
    # barra de la bisagra
    P.cyl(HINGE, 0.0028, 0.250, "Hinge", axis="X", segs=16)
    # logo de encendido en el dorso
    zt = ZL1 + LIFT
    logo = frame((0, -0.004, zt), (-1, 0, 0), (0, -1, 0))
    P.disc(0.0135, "BrandGreen", logo, r_in=0.0108, segs=40, arc=(math.radians(125), math.radians(415)))
    P.plane(0.0027, 0.0115, "BrandGreen", logo @ Matrix.Translation((0, 0.0095, 0)))
    return P.build("LaptopLid", origin=HINGE)


def build_screen():
    """Quad de la pantalla con UV 0..1 (U = izquierda->derecha, V = abajo->arriba)."""
    x0, x1 = -SCR_W / 2, SCR_W / 2
    y0, y1 = SCR_Y0, SCR_Y0 + SCR_H          # y1 = lado de la bisagra = borde inferior
    z = 0.0164                                # 0,2 mm por delante del marco
    cx, cy = 0.0, (y0 + y1) / 2
    verts = [(x0 - cx, y0 - cy, 0), (x0 - cx, y1 - cy, 0), (x1 - cx, y1 - cy, 0), (x1 - cx, y0 - cy, 0)]
    uvs = [(0, 1), (0, 0), (1, 0), (1, 1)]
    me = bpy.data.meshes.new("ScreenGeo")
    me.from_pydata(verts, [], [(0, 1, 2, 3)])   # normal -Z con la tapa cerrada
    layer = me.uv_layers.new(name="UVMap")
    for loop in me.loops:
        layer.data[loop.index].uv = uvs[loop.vertex_index]
    me.materials.append(get_mat("ScreenMat"))
    ob = bpy.data.objects.new("Screen", me)
    ob.location = (cx, cy, z)
    bpy.context.scene.collection.objects.link(ob)
    return ob


# --------------------------------------------------------- LaptopBattery ----
def build_battery():
    P = parts.battery_pack(w=0.200, d=0.0626, t=0.006)
    # dentro de la base, asomando 0,3 mm por la trasera (se extrae hacia +Y / -Z en three.js)
    P.transform(Matrix.Translation((0, BD / 2 + 0.0003 - 0.0313, 0.0065)))
    return P.build("LaptopBattery")


# ----------------------------------------------------------------------------
def main():
    reset_scene()
    root = make_root("Laptop")
    base = build_base()
    lid = build_lid()
    parent_to(base, root)
    parent_to(build_keyboard(), base)
    parent_to(lid, root)
    parent_to(build_screen(), lid)
    parent_to(build_battery(), root)
    # abrir la tapa: giro negativo sobre X local (el origen ya esta en la bisagra)
    lid.rotation_euler = (math.radians(-OPEN_DEG), 0, 0)
    export_glb(root, "laptop.glb")


if __name__ == "__main__":
    main()
