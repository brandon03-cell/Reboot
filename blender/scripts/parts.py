"""
parts.py — constructores de componentes reutilizados por varios modelos
(RAM, NVMe, ventilador, bateria). Cada funcion devuelve una Part en
coordenadas "canonicas" locales; quien la usa la transforma a su sitio.
"""
import math

import bmesh
from mathutils import Matrix

from common import Part, frame

LIFT = 0.00025  # separacion de las calcomanias para evitar z-fighting


# ----------------------------------------------------------------------------
# RAM DDR4 — largo en X (centrado), alto en Z (contactos en z = 0), grosor en Y
# ----------------------------------------------------------------------------
def ram_stick(label="DDR4 8GB"):
    P = Part()
    L, H, t = 0.1333, 0.0312, 0.0012
    notch_x, notch_w = 0.0055, 0.0022
    # PCB: franja inferior partida por la muesca + cuerpo
    P.bx(-L / 2, notch_x - notch_w / 2, -t / 2, t / 2, 0, 0.004, "PCB")
    P.bx(notch_x + notch_w / 2, L / 2, -t / 2, t / 2, 0, 0.004, "PCB")
    P.bx(-L / 2, L / 2, -t / 2, t / 2, 0.004, H, "PCB")
    for side in (1, -1):
        y = side * t / 2
        # plano mirando hacia fuera de la cara (normal = +Y o -Y)
        M = lambda x, z, s=side, y=y: frame((x, y + s * LIFT, z), (-s, 0, 0), (0, 0, 1))
        # contactos dorados
        pitch = 0.0031
        x = -L / 2 + 0.003
        while x < L / 2 - 0.003:
            if abs(x - notch_x) > notch_w / 2 + 0.0012:
                P.plane(0.0021, 0.0033, "Gold", M(x, 0.00195))
            x += pitch
        # condensadores SMD junto a los contactos
        for k in range(14):
            cx = -0.058 + k * 0.0089
            P.box((cx, side * (t / 2 + 0.0002), 0.0058), (0.0022, 0.0004, 0.0011), "SMD")
        # disipador: chapa de aluminio anodizado con dos paneles en relieve
        P.box((0, side * 0.0021, 0.0205), (0.1315, 0.0018, 0.0260), "AnodBlack", bevel=0.0007)
        for sx in (-1, 1):
            P.box((sx * 0.034, side * 0.0031, 0.0195), (0.050, 0.0006, 0.0150), "HeatsinkGrey", bevel=0.00025)
    # lomo superior con una linea de luz discreta
    P.box((0, 0, 0.0335), (0.1315, 0.0060, 0.0030), "AnodBlack", bevel=0.0009)
    P.plane(0.090, 0.0010, "BrandGreen", frame((0, 0, 0.035 + LIFT), (1, 0, 0), (0, 1, 0)))
    # pegatina en la cara +Y
    ys = 0.0034 + LIFT
    P.plane(0.030, 0.0100, "LabelDark", frame((0, ys, 0.0195), (-1, 0, 0), (0, 0, 1)))
    P.text("REBOOT", 0.0042, "BrandGreen", frame((0, ys + LIFT, 0.0212), (-1, 0, 0), (0, 0, 1)))
    P.text(label, 0.0026, "LabelWhite", frame((0, ys + LIFT, 0.0170), (-1, 0, 0), (0, 0, 1)))
    return P


# ----------------------------------------------------------------------------
# NVMe M.2 2280 — largo en X (conector en -X), ancho en Y, componentes hacia +Z
# ----------------------------------------------------------------------------
def nvme_stick():
    P = Part()
    L, W, t = 0.080, 0.022, 0.0009
    x0, x1 = -L / 2, L / 2
    cz = t / 2
    # lengueta del conector (clave M: muesca desplazada)
    key_y = 0.0062
    P.bx(x0, x0 + 0.004, -W / 2, key_y - 0.0007, -cz, cz, "PCB")
    P.bx(x0, x0 + 0.004, key_y + 0.0007, W / 2, -cz, cz, "PCB")
    P.bx(x0 + 0.004, x1, -W / 2, W / 2, -cz, cz, "PCB")
    top = lambda x, y, lift=LIFT: frame((x, y, cz + lift), (1, 0, 0), (0, 1, 0))
    y = -W / 2 + 0.0012
    while y < W / 2 - 0.001:
        if abs(y - key_y) > 0.0013:
            P.plane(0.0028, 0.00055, "Gold", top(x0 + 0.0017, y))
        y += 0.00095
    # media luna del tornillo
    P.disc(0.0034, "Gold", top(x1, 0), r_in=0.0019, segs=12, arc=(math.pi / 2, 3 * math.pi / 2))
    # controlador, DRAM y dos NAND
    P.box((-0.0225, 0.0005, cz + 0.0006), (0.0115, 0.0115, 0.0012), "ChipBlack", bevel=0.0003)
    P.box((-0.0085, -0.0035, cz + 0.0005), (0.008, 0.0105, 0.001), "ChipBlack", bevel=0.0003)
    for cx in (0.0075, 0.026):
        P.box((cx, 0, cz + 0.00055), (0.0145, 0.0175, 0.0011), "ChipBlack", bevel=0.0003)
    for k in range(6):
        P.box((-0.031, -0.008 + k * 0.0032, cz + 0.0002), (0.0011, 0.0018, 0.0004), "SMD")
    for k in range(4):
        P.box((-0.012 + k * 0.0026, 0.0078, cz + 0.0002), (0.0011, 0.0018, 0.0004), "SMD")
    for k in range(5):
        P.trace([(-0.034, -0.006 + k * 0.0012), (-0.0295, -0.006 + k * 0.0012)], 0.0004,
                "PCBTrace", top(0, 0))
    # etiqueta sobre las NAND
    zl = cz + 0.0011 + LIFT
    P.plane(0.036, 0.0185, "LabelDark", frame((0.017, 0, zl), (1, 0, 0), (0, 1, 0)))
    P.plane(0.036, 0.0014, "BrandGreen", frame((0.017, -0.0078, zl + LIFT), (1, 0, 0), (0, 1, 0)))
    P.text("REBOOT", 0.0056, "BrandGreen", frame((0.017, 0.0034, zl + LIFT), (1, 0, 0), (0, 1, 0)))
    P.text("NVMe 500GB", 0.003, "LabelWhite", frame((0.017, -0.0031, zl + LIFT), (1, 0, 0), (0, 1, 0)))
    return P


# ----------------------------------------------------------------------------
# Ventilador — eje en Z local, cara de aspiracion (pegatina) hacia +Z
# ----------------------------------------------------------------------------
def fan_frame(size=0.12, depth=0.025):
    """Marco cuadrado redondeado con el hueco circular, nervios y estator."""
    P = Part()
    a = size / 2
    R = a * 0.945
    n = 72
    h = depth / 2
    tmp = bmesh.new()
    ob, ot, ib, it = [], [], [], []
    for i in range(n):
        th = 2 * math.pi * i / n
        c, s = math.cos(th), math.sin(th)
        ro = a / (abs(c) ** 10 + abs(s) ** 10) ** 0.1  # superelipse = cuadrado redondeado
        ob.append(tmp.verts.new((ro * c, ro * s, -h)))
        ot.append(tmp.verts.new((ro * c, ro * s, h)))
        ib.append(tmp.verts.new((R * c, R * s, -h)))
        it.append(tmp.verts.new((R * c, R * s, h)))
    for i in range(n):
        j = (i + 1) % n
        tmp.faces.new((ob[i], ob[j], ot[j], ot[i]))
        tmp.faces.new((ib[j], ib[i], it[i], it[j]))
        tmp.faces.new((ot[i], ot[j], it[j], it[i]))
        tmp.faces.new((ob[j], ob[i], ib[i], ib[j]))
    rim = [e for e in tmp.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-9
           and len(e.link_faces) == 2 and e.calc_face_angle(0.0) > 1.0]
    bmesh.ops.bevel(tmp, geom=rim, offset=0.0012, offset_type="OFFSET", segments=1,
                    profile=0.5, affect="EDGES")
    P.raw(tmp, "FanFrame")
    k = size / 0.12
    # nervios traseros + estator
    for i in range(4):
        ang = math.radians(45 + 90 * i + 12)
        M = Matrix.Rotation(ang, 4, "Z")
        mid = M @ Matrix.Translation((R / 2 + 0.006 * k, 0, -h + 0.0015)).translation
        P.box(mid, (R - 0.010 * k, 0.0045 * k, 0.0026), "FanFrame", bevel=0.0006, M=M)
    P.cyl((0, 0, -h + 0.0016), 0.0195 * k, 0.0032, "FanFrame", segs=32, bevel=0.0008)
    # agujeros de tornillo (discos oscuros) en ambas caras
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = sx * 0.0525 * k, sy * 0.0525 * k
            P.disc(0.0023 * k, "MeshDark", frame((px, py, h + LIFT), (1, 0, 0), (0, 1, 0)), segs=12)
            P.disc(0.0023 * k, "MeshDark", frame((px, py, -h - LIFT), (1, 0, 0), (0, -1, 0)), segs=12)
    return P


def fan_rotor(r_tip=0.0548, r_hub=0.0205, depth=0.019, blades=9, sticker=True):
    """Buje + aspas curvadas. El origen local (0,0,0) esta sobre el eje de giro."""
    P = Part()
    P.cyl((0, 0, 0.0005), r_hub, depth, "FanBlade", segs=40, bevel=0.0018, bsegs=2)
    if sticker:
        zf = 0.0005 + depth / 2 + LIFT
        P.disc(r_hub * 0.74, "LabelDark", frame((0, 0, zf), (1, 0, 0), (0, 1, 0)), segs=32)
        P.disc(r_hub * 0.60, "BrandGreen", frame((0, 0, zf + LIFT), (1, 0, 0), (0, 1, 0)),
               r_in=r_hub * 0.47, segs=32, arc=(math.radians(125), math.radians(415)))
        P.plane(r_hub * 0.13, r_hub * 0.5, "BrandGreen",
                frame((0, r_hub * 0.5, zf + LIFT), (1, 0, 0), (0, 1, 0)))
    tmp = bmesh.new()
    nr, nc = 7, 5
    r0 = r_hub * 0.93
    w0 = 2 * math.pi / blades * 1.02
    w1 = 2 * math.pi / blades * 0.80
    sweep = 0.55
    for k in range(blades):
        base = 2 * math.pi * k / blades
        grid = []
        for i in range(nr):
            t = i / (nr - 1)
            r = r0 + (r_tip - r0) * t
            w = (w0 + (w1 - w0) * t) * (1 - 0.30 * t ** 5)  # punta algo redondeada
            zh = depth * (0.78 - 0.30 * t)
            row = []
            for j in range(nc):
                s = -1 + 2 * j / (nc - 1)
                ang = base + sweep * t * t + s * w / 2
                z = s * zh / 2 + 0.0012 * (1 - s * s)
                row.append(tmp.verts.new((r * math.cos(ang), r * math.sin(ang), z)))
            grid.append(row)
        for i in range(nr - 1):
            for j in range(nc - 1):
                tmp.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    tmp.normal_update()
    bmesh.ops.solidify(tmp, geom=tmp.faces[:], thickness=0.0011)
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces[:])
    P.raw(tmp, "FanBlade")
    return P


# ----------------------------------------------------------------------------
# Bateria de portatil — ancho en X, fondo en Y (conector en -Y), grosor en Z
# ----------------------------------------------------------------------------
def battery_pack(w=0.200, d=0.0626, t=0.006):
    P = Part()
    P.rbox((0, 0, 0), (w, d, t), 0.0025, "PlasticBlack", bevel=0.0007, corner_segs=3)
    zt = t / 2
    top = lambda x, y, lift=LIFT: frame((x, y, zt + lift), (1, 0, 0), (0, 1, 0))
    # tres celdas tipo "pouch"
    cw = (w - 0.022) / 3
    for k in (-1, 0, 1):
        P.rbox((k * (cw + 0.003), 0.004, zt + 0.0002), (cw, d - 0.022, 0.0008), 0.003,
               "CellFoil", bevel=0.0003, corner_segs=3)
    # etiqueta
    xl = -(cw + 0.003)
    P.plane(cw - 0.006, d - 0.028, "LabelDark", top(xl, 0.004, 0.0006 + LIFT))
    zl = 0.0006 + 2 * LIFT
    P.text("REBOOT", 0.0082, "BrandGreen", top(xl, 0.0105, zl))
    P.text("Li-ion 11.4V 48Wh", 0.0036, "LabelWhite", top(xl, 0.001, zl))
    P.plane(cw - 0.006, 0.0016, "BrandGreen", top(xl, -0.0085, zl))
    # indicador de carga: 4 leds (3 encendidos)
    for k in range(4):
        P.disc(0.0017, "PowerGlow" if k < 3 else "LabelInk",
               top(cw + 0.003 - 0.0095 + k * 0.0063, -d / 2 + 0.0062, LIFT), segs=12)
    # conector con contactos dorados en el canto -Y
    P.bx(-0.022, 0.022, -d / 2 - 0.0012, -d / 2 + 0.004, -t / 2 + 0.0008, zt - 0.0008,
         "PlasticDark", bevel=0.0004)
    for k in range(8):
        P.bx(-0.0175 + k * 0.005 - 0.0012, -0.0175 + k * 0.005 + 0.0012,
             -d / 2 - 0.0012 - LIFT, -d / 2, -0.0012, 0.0012, "Gold")
    # pestillos en el canto trasero (+Y)
    for sx in (-1, 1):
        P.bx(sx * 0.07 - 0.008, sx * 0.07 + 0.008, d / 2 - 0.001, d / 2 + 0.0004,
             -0.0012, 0.0012, "PlasticDark", bevel=0.0003)
    P.plane(0.05, 0.0012, "BrandGreen", frame((0, d / 2 + LIFT, 0), (-1, 0, 0), (0, 0, 1)))
    return P
