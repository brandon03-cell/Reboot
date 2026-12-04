"""
tower.py — genera public/models/tower.glb (semitorre ATX realista de ~0,45 m).

Uso:
    blender --background --factory-startup --python tower.py

Jerarquia exportada (nombres = contrato con la web):
    Tower
      Case, SidePanel, FrontPanel > PowerButton, Motherboard, Cables,
      CPUCooler > CoolerFan, ThermalPaste, RAM_1, RAM_2, GPU, PSU,
      OldDisk, NewSSD, M2Screw, CaseFan > CaseFanBlades,
      FrontFan1, FrontFan2

Medidas reales: placa ATX 305 x 244 mm, DIMM de 133 mm, grafica de doble
ranura de 268 mm, disco de 3,5" (147 x 101,6 x 26,1 mm), M.2 2280,
ventiladores de 120 mm y fuente ATX de 150 x 86 x 140 mm.

Todas las piezas moviles guardan >= 0,3 mm de holgura con sus vecinas y se
extraen en linea recta hacia +X (el lado del cristal), como en un PC real.

Ejes de Blender usados aqui: +X = lado del panel de cristal, -Y = frente,
+Z = arriba. En three.js: +X igual, frente = +Z, arriba = +Y.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mathutils import Matrix, Vector  # noqa: E402

import parts  # noqa: E402
from common import (Part, axis_matrix, export_glb, fillet, frame, make_root,  # noqa: E402
                    parent_to, reset_scene)

LIFT = parts.LIFT
rad = math.radians

# ---------------------------------------------------------------- medidas ---
W, D, H = 0.210, 0.450, 0.450
FEET = 0.015                    # altura de las patas
X0, X1 = -W / 2, W / 2
YF, YB = -D / 2, D / 2          # frente / trasera
Z0, Z1 = FEET, H
T = 0.002                       # grosor de chapa
G = 0.0003                      # holgura minima entre piezas
FP = 0.018                      # grosor del panel frontal
GL = 0.004                      # grosor del cristal
XG = X1 - GL                    # cara interior del cristal
YC = YF + FP                    # cara frontal del chasis
XT = -0.075                     # bandeja de la placa (detras queda el hueco de cables)

# placa base ATX (305 x 244 mm) sobre separadores de 6,5 mm
MBX0 = XT + 0.0065
XS = MBX0 + 0.0016              # superficie de la placa (componentes hacia +X)
MY0, MY1 = -0.024, 0.220
MZ0, MZ1 = 0.120, 0.425
CPU_Y, CPU_Z = 0.125, 0.350
RAM_Z = 0.345
RAM_SLOTS_Y = (0.058, 0.0485, 0.039, 0.0295)
PCIE_Z = 0.268
PITCH = 0.02032                 # paso entre ranuras de expansion
M2_Z = PCIE_Z - PITCH           # la ranura M.2 queda debajo de la grafica
M2_Y0 = 0.0633                  # extremo del conector del M.2
MB_HOLES = [(y, z) for y in (0.2135, 0.081, -0.0175) for z in (0.4148, 0.2270, 0.1275)]
FAN_REAR = (0.038, 0.2095, 0.350)   # centro del ventilador trasero
FAN_FRONT_X, FAN_FRONT_Y = 0.013, -0.1920
FAN_FRONT_Z = (0.310, 0.185)
SHROUD_Z = 0.112                # techo de la cubierta de la fuente

# disco de 3,5" en su bandeja (largo en X: sale por el lado del cristal)
HD_X0, HD_X1 = -0.058, 0.089
HD_Y0, HD_Y1 = -0.1930, -0.0914
HD_Z0, HD_Z1 = 0.0340, 0.0601


# marcos para calcomanias segun hacia donde miran
def XF(x, y, z):   # mira a +X; x local = +Y, y local = +Z
    return frame((x, y, z), (0, 1, 0), (0, 0, 1))


def FF(x, y, z):   # mira al frente (-Y)
    return frame((x, y, z), (1, 0, 0), (0, 0, 1))


def RF(x, y, z):   # mira atras (+Y)
    return frame((x, y, z), (-1, 0, 0), (0, 0, 1))


def TF(x, y, z):   # mira arriba, texto legible desde el lado +X
    return frame((x, y, z), (0, 1, 0), (-1, 0, 0))


def DF(x, y, z):   # mira abajo
    return frame((x, y, z), (1, 0, 0), (0, -1, 0))


# ------------------------------------------------------------------ Case ----
def build_case():
    P = Part()
    CM, CI = "CaseMetal", "CaseInner"
    xe = XG - G                                                   # hasta donde llega la chapa por +X
    P.bx(X0, X0 + T, YC, YB, Z0, Z1, CM, 0.0008)                  # panel lateral derecho (chapa)
    P.bx(X0 + T, xe, YC, YB, Z0, Z0 + T, CM)                      # suelo

    # techo con abertura y filtro antipolvo magnetico
    tx0, tx1, ty0, ty1 = -0.062, 0.082, -0.165, 0.175
    P.plate(X0 + T, xe, YC, YB, T, [(tx0, tx1, ty0, ty1)], CM, Matrix.Translation((0, 0, Z1 - T / 2)))
    fc = ((tx0 + tx1) / 2, (ty0 + ty1) / 2)
    P.frame(tx1 - tx0 + 0.012, ty1 - ty0 + 0.012, 0.0008,
            (-(tx1 - tx0) / 2, (tx1 - tx0) / 2, -(ty1 - ty0) / 2, (ty1 - ty0) / 2), "Rubber",
            Matrix.Translation((fc[0], fc[1], Z1 + 0.0004)), r=0.004, bevel=0.0003)
    P.grid(tx1 - tx0, ty1 - ty0, 0.0034, 0.0011, "MeshMetal", Matrix.Translation((fc[0], fc[1], Z1 + 0.0005)))

    # trasera: huecos del ventilador, la chapa de E/S, las ranuras y la fuente
    fx, _, fz = FAN_REAR
    rear = frame((0, YB - T / 2, 0), (1, 0, 0), (0, 0, 1))
    P.plate(X0 + T, xe, Z0 + T, Z1 - T, T,
            [(fx - 0.058, fx + 0.058, fz - 0.058, fz + 0.058), (-0.0665, -0.0235, 0.280, 0.420),
             (-0.0665, 0.058, 0.1245, 0.276), (-0.0695, 0.0795, 0.0195, 0.1035)], CM, rear)
    for ro in (0.058, 0.0465, 0.035, 0.0235):
        P.tube((fx, YB - T / 2, fz), ro, ro - 0.0022, T * 0.8, CM, axis="Y", segs=40)
    P.cyl((fx, YB - T / 2, fz), 0.012, T * 0.8, CM, axis="Y", segs=24)
    for ang in (45, 135):
        P.box((fx, YB - T / 2, fz), (0.160, T * 0.8, 0.0026), CM, M=Matrix.Rotation(rad(ang), 4, "Y"))
    for sx in (-1, 1):
        for sz in (-1, 1):
            P.cyl((fx + sx * 0.0525, YB + 0.0006, fz + sz * 0.0525), 0.0035, 0.0012, "Steel", axis="Y",
                  segs=10, bevel=0.0004)
    # chapa de E/S con sus puertos
    yio = YB - 0.0012
    P.plane(0.0430, 0.140, "LabelSilver", RF(-0.045, yio, 0.350))
    yp = yio + LIFT
    for z, hgt, mat in ((0.405, 0.016, "MeshDark"), (0.383, 0.014, "USBBlue"), (0.365, 0.014, "USBBlue"),
                        (0.343, 0.018, "MeshDark"), (0.322, 0.014, "MeshDark")):
        P.plane(0.014 if hgt < 0.016 else 0.017, hgt, mat, RF(-0.048, yp, z))
    for k, col in enumerate(("BrandGreen", "USBBlue", "LabelOld")):
        P.disc(0.0034, "MeshDark", RF(-0.036 - k * 0.0095, yp, 0.296), segs=12)
        P.disc(0.0034, col, RF(-0.036 - k * 0.0095, yp + LIFT, 0.296), r_in=0.0024, segs=12)
    # tapas de las ranuras de expansion libres (la grafica ocupa las dos de arriba)
    for k in range(5):
        zt = 0.2265 - k * PITCH
        P.bx(-0.066, 0.0575, YB - T - 0.0018, YB - T - 0.0008, zt - 0.0184, zt, "CaseInner", 0.0003)
        for j in range(8):
            P.plane(0.0105, 0.0085, "MeshDark", RF(-0.052 + j * 0.0138, YB - T - 0.0008 + LIFT, zt - 0.0092))

    # frontal interior con la abertura de los ventiladores
    P.plate(X0 + T, xe, Z0 + T, Z1 - T, T, [(-0.050, 0.076, 0.120, 0.375)], CM,
            frame((0, YC + T / 2, 0), (1, 0, 0), (0, 0, 1)))
    for zc in FAN_FRONT_Z:
        F = parts.fan_frame()
        P.add(F, Matrix.Translation((FAN_FRONT_X, FAN_FRONT_Y, zc)) @ axis_matrix("Y"))

    # bandeja de la placa: hueco para los cables del disco y pasacables de goma
    P.plate(YC + T, YB - T, Z0 + T, Z1 - T, T, [(-0.200, -0.084, 0.020, 0.100)], CM,
            frame((XT - T / 2, 0, 0), (0, 1, 0), (0, 0, 1)))
    for y, z, sy, sz in ((-0.051, 0.331, 0.022, 0.080), (-0.051, 0.170, 0.022, 0.070),
                         (0.170, 0.4365, 0.050, 0.016)):
        P.rbox((XT + 0.0004, y, z), (sz, sy, 0.0008), 0.007, "Rubber", M=axis_matrix("X"))
        if sz > sy:
            P.plane(0.0012, sz - 0.016, "MeshDark", XF(XT + 0.0008 + LIFT, y, z))
        else:
            P.plane(sy - 0.016, 0.0012, "MeshDark", XF(XT + 0.0008 + LIFT, y, z))

    # marco de la abertura lateral
    P.bx(xe - 0.002, xe, YC, YC + 0.010, Z0 + T, Z1 - T, CM, 0.0004)
    P.bx(xe - 0.002, xe, YC + 0.010, YB, Z0 + T, Z0 + 0.010, CM, 0.0004)
    P.bx(xe - 0.002, xe, YC + 0.010, YB, Z1 - 0.010, Z1 - T, CM, 0.0004)

    # cubierta de la fuente con ventana
    sx1 = 0.0985
    P.bx(XT, sx1, -0.030, YB - T, SHROUD_Z - T, SHROUD_Z, CM, 0.0005)
    P.plate(-0.030, YB - T, Z0 + T, SHROUD_Z - T, T, [(0.100, 0.204, 0.036, 0.088)], CM,
            frame((sx1 - T / 2, 0, 0), (0, 1, 0), (0, 0, 1)))
    P.bx(XT, sx1, -0.030, -0.028, Z0 + T, SHROUD_Z - T, CM)
    P.text("REBOOT", 0.0105, "LogoGrey", XF(sx1 + LIFT, 0.030, 0.064))
    for y in (0.030, 0.125):
        P.rbox((-0.058, y, SHROUD_Z + 0.0004), (0.016, 0.045, 0.0008), 0.006, "Rubber")
        P.plane(0.0012, 0.030, "MeshDark", frame((-0.058, y, SHROUD_Z + 0.0008 + LIFT), (1, 0, 0), (0, 1, 0)))

    # jaula del disco: dos paredes con guias, abierta por +X y por arriba
    cy0, cy1 = -0.1960, -0.0885
    for y0, y1, s in ((cy0 - 0.0015, cy0, 1), (cy1, cy1 + 0.0015, -1)):
        P.bx(-0.073, 0.090, y0, y1, Z0 + T, 0.100, CI, 0.0004)
        ya = y1 if s > 0 else y0
        for z in (0.0295, 0.0660):
            P.bx(-0.073, 0.088, min(ya, ya + s * 0.0035), max(ya, ya + s * 0.0035), z, z + 0.0023, CI, 0.0003)
        for x in (-0.040, 0.010, 0.060):
            for z in (0.050, 0.086):
                P.disc(0.0030, "MeshDark",
                       frame((x, ya + s * LIFT, z), (1, 0, 0), (0, 0, 1) if s < 0 else (0, 0, -1)), segs=10)
    P.bx(-0.073, -0.061, cy0 - 0.0015, cy1 + 0.0015, 0.098, 0.100, CI, 0.0004)
    P.bx(0.078, 0.090, cy0 - 0.0015, cy1 + 0.0015, 0.098, 0.100, CI, 0.0004)

    # patas: aro metalico + goma
    for x in (-0.078, 0.078):
        for y in (-0.180, 0.180):
            P.cyl((x, y, 0.0095), 0.017, 0.011, "AnodBlack", segs=28, bevel=0.0015)
            P.cyl((x, y, 0.0022), 0.0145, 0.0044, "Rubber", segs=28, bevel=0.0012)

    # separadores hexagonales de la placa base
    for y, z in MB_HOLES:
        P.cyl(((XT + MBX0 - G) / 2, y, z), 0.0032, MBX0 - G - XT, "Gold", axis="X", segs=6)

    # trasera: tornillos de la fuente
    for x in (-0.066, 0.076):
        for z in (0.024, 0.099):
            P.cyl((x, YB + 0.0005, z), 0.0032, 0.0010, "Steel", axis="Y", segs=10, bevel=0.0003)
    return P.build("Case")


def build_front_fan(name, zc):
    M = Matrix.Translation((FAN_FRONT_X, FAN_FRONT_Y, zc)) @ axis_matrix("Y")
    R = parts.fan_rotor(sticker=False)
    R.transform(M)
    return R.build(name, origin=M @ Vector((0, 0, 0)))


# ------------------------------------------------------------- SidePanel ----
def build_side_panel():
    P = Part()
    cy, cz = (YC + YB) / 2, (Z0 + Z1) / 2
    sy, sz, bw = YB - YC, Z1 - Z0, 0.016
    P.box(((XG + X1) / 2, cy, cz), (GL, sy, sz), "Glass", bevel=0.0012, segs=2)
    # serigrafia negra del borde (se ve por las dos caras)
    P.frame(sy - 0.003, sz - 0.003, 0.0003, (-sy / 2 + bw, sy / 2 - bw, -sz / 2 + bw, sz / 2 - bw),
            "GlassFrit", XF(X1 + 0.0002, cy, cz), r=0.002)
    # tornillos moleteados en las cuatro esquinas
    for y in (YC + bw / 2, YB - bw / 2):
        for z in (Z0 + bw / 2, Z1 - bw / 2):
            P.cyl((X1 + 0.0030, y, z), 0.0058, 0.0050, "Steel", axis="X", segs=20, bevel=0.0008)
            P.cyl((X1 + 0.0008, y, z), 0.0070, 0.0012, "Rubber", axis="X", segs=20)
            P.plane(0.0070, 0.0010, "MeshDark", XF(X1 + 0.0055 + LIFT, y, z))
    return P.build("SidePanel")


# ------------------------------------------------------------ FrontPanel ----
def build_front_panel():
    P = Part()
    cz = (Z0 + Z1) / 2
    yb = YC - G
    vz0, vz1, vx = 0.040, 0.352, 0.082
    fd = 0.0060                                   # fondo de la moldura
    P.frame(W, Z1 - Z0, fd, (-vx, vx, vz0 - cz, vz1 - cz), "CaseMetal",
            FF(0, YF + fd / 2, cz), bevel=0.0020, r=0.004)
    P.bx(X0, X1, YF + fd, yb, Z0, Z1, "CaseMetal", 0.0008)
    P.plane(2 * vx, vz1 - vz0, "MeshDark", FF(0, YF + fd - LIFT, (vz0 + vz1) / 2))
    # malla metalica fina
    P.grid(2 * vx, vz1 - vz0, 0.0037, 0.0013, "MeshMetal", FF(0, YF + 0.0018, (vz0 + vz1) / 2))
    # puertos frontales
    zp, yf = 0.372, YF - LIFT
    for x in (-0.040, -0.020):
        P.bx(x - 0.0068, x + 0.0068, YF - 0.0004, YF + 0.002, zp - 0.003, zp + 0.003, "Steel", 0.0004)
        P.plane(0.0118, 0.0044, "MeshDark", FF(x, YF - 0.0004 - LIFT, zp))
        P.plane(0.0105, 0.0017, "USBBlue", FF(x, YF - 0.0004 - 2 * LIFT, zp + 0.0006))
    P.rbox((0.022, YF - 0.0002, zp), (0.0092, 0.0034, 0.0006), 0.0015, "Steel", M=axis_matrix("-Y"), corner_segs=3)
    P.plane(0.0070, 0.0014, "MeshDark", FF(0.022, YF - 0.0005 - LIFT, zp))
    for x in (0.038, 0.050):
        P.disc(0.0034, "Steel", FF(x, yf, zp), r_in=0.0019, segs=16)
        P.disc(0.0019, "MeshDark", FF(x, yf, zp), segs=12)
    P.disc(0.0011, "PowerGlow", FF(0.064, yf, zp), segs=10)
    P.text("REBOOT", 0.0085, "LogoGrey", FF(0, yf, 0.0275))
    return P.build("FrontPanel")


def build_power_button():
    P = Part()
    zc = 0.408
    P.tube((0, YF - 0.0002, zc), 0.0128, 0.0108, 0.0016, "PowerGlow", axis="-Y", segs=40)
    P.cyl((0, YF - 0.0006, zc), 0.0103, 0.0030, "AnodBlack", axis="-Y", segs=40, bevel=0.0008)
    yi = YF - 0.0021 - LIFT
    P.disc(0.0044, "PowerGlow", FF(0, yi, zc), r_in=0.0035, segs=28, arc=(rad(125), rad(415)))
    P.plane(0.0009, 0.0040, "PowerGlow", FF(0, yi, zc + 0.0031))
    return P.build("PowerButton")


# ----------------------------------------------------------- Motherboard ----
def build_motherboard():
    P = Part()
    P.bx(MBX0, XS, MY0, MY1, MZ0, MZ1, "PCB", 0.0003)

    def B(y0, y1, z0, z1, h, mat, bev=0.0005, segs=1):
        P.bx(XS, XS + h, y0, y1, z0, z1, mat, bev, segs)

    dec = XF(XS + LIFT, 0, 0)          # plano de calcomanias: (u, v) = (Y, Z) del mundo
    cy, cz = CPU_Y, CPU_Z

    # zocalo LGA: base, marco de acero, palanca y el procesador
    B(cy - 0.0235, cy + 0.0235, cz - 0.0235, cz + 0.0235, 0.0030, "SlotGrey")
    P.frame(0.044, 0.044, 0.0012, (-0.0165, 0.0165, -0.0165, 0.0165), "Steel", XF(XS + 0.0036, cy, cz),
            bevel=0.0003)
    P.bx(XS + 0.0030, XS + 0.0075, cy - 0.0155, cy + 0.0155, cz - 0.0155, cz + 0.0155, "Nickel", 0.0008, 2)
    P.cyl((XS + 0.0048, cy - 0.0245, cz - 0.004), 0.0006, 0.042, "Steel", axis="Z", segs=6)
    P.text("REBOOT CORE", 0.0030, "LogoGrey", XF(XS + 0.0075 + LIFT, cy, cz + 0.004))
    P.text("3.6 GHz", 0.0024, "LogoGrey", XF(XS + 0.0075 + LIFT, cy, cz - 0.003))

    # disipadores de las fases (VRM) con aletas
    B(0.092, 0.158, 0.398, 0.416, 0.008, "HeatsinkGrey", 0.0008)
    for k in range(6):
        z = 0.3986 + k * 0.0030
        B(0.093, 0.157, z, z + 0.0016, 0.024, "HeatsinkGrey", 0.0004)
    B(0.160, 0.180, 0.315, 0.385, 0.008, "HeatsinkGrey", 0.0008)
    for k in range(6):
        y = 0.1606 + k * 0.0034
        B(y, y + 0.0018, 0.316, 0.384, 0.024, "HeatsinkGrey", 0.0004)
    # bobinas y condensadores de las fases
    for k in range(6):
        B(0.096 + k * 0.0105, 0.104 + k * 0.0105, 0.3810, 0.3890, 0.0060, "ChokeGrey", 0.0008)
        B(0.1505, 0.1585, 0.318 + k * 0.0105, 0.326 + k * 0.0105, 0.0060, "ChokeGrey", 0.0008)
    caps = [(0.090, 0.326 + 0.0095 * k) for k in range(5)] + [(0.100 + 0.0095 * k, 0.3165) for k in range(4)]
    caps += [(0.200 - 0.0095 * k, 0.136) for k in range(3)] + [(0.206, 0.148 + 0.0095 * k) for k in range(2)]
    for i, (y, z) in enumerate(caps):
        gold = i >= 9
        P.cyl((XS + 0.0040, y, z), 0.0032, 0.008, "Gold" if gold else "CapBody", axis="X", segs=12, bevel=0.0005)
        if not gold:
            P.disc(0.0024, "Aluminium", XF(XS + 0.008 + LIFT, y, z), segs=12)

    # cubierta de la zona de E/S trasera
    B(0.183, 0.2195, 0.283, 0.410, 0.038, "AnodBlack", 0.003, 2)
    P.bx(XS + 0.038, XS + 0.0384, 0.1885, 0.1895, 0.292, 0.401, "BrandGreen")
    P.text("REBOOT", 0.0052, "LogoGrey", frame((XS + 0.038 + LIFT, 0.203, 0.346), (0, 0, 1), (0, -1, 0)))

    # ranuras de RAM: base, dos paredes y pestillos en los extremos
    zc = RAM_Z
    for ys in RAM_SLOTS_Y:
        B(ys - 0.0033, ys + 0.0033, zc - 0.0715, zc + 0.0715, 0.0020, "PlasticBlack", 0)
        B(ys - 0.0033, ys - 0.0010, zc - 0.0715, zc + 0.0715, 0.0065, "PlasticBlack", 0.0003)
        B(ys + 0.0010, ys + 0.0033, zc - 0.0715, zc + 0.0715, 0.0065, "PlasticBlack", 0.0003)
        for s in (-1, 1):
            z0, z1 = sorted((zc + s * 0.0672, zc + s * 0.0745))
            B(ys - 0.0033, ys + 0.0033, z0, z1, 0.0115, "SlotGrey", 0.0007)

    # ranuras PCIe (la principal va reforzada en acero)
    def pcie(zs, y0, y1, mat="PlasticBlack"):
        B(y0, y1, zs - 0.0037, zs + 0.0037, 0.003, "PlasticBlack", 0)
        B(y0, y1, zs - 0.0037, zs - 0.0013, 0.011, mat, 0.0003)
        B(y0, y1, zs + 0.0013, zs + 0.0037, 0.011, mat, 0.0003)
        B(y0 - 0.005, y0 - 0.0004, zs - 0.0037, zs + 0.0037, 0.0115, "SlotGrey", 0.0006)

    pcie(PCIE_Z, 0.100, 0.192, "Steel")
    pcie(PCIE_Z - 2 * PITCH, 0.165, 0.192)
    pcie(PCIE_Z - 3 * PITCH, 0.100, 0.192)
    pcie(PCIE_Z - 4 * PITCH, 0.165, 0.192)
    pcie(PCIE_Z - 6 * PITCH, 0.125, 0.192)

    # ranura M.2: conector (fondo + labio inferior + labio superior) y separador roscado
    B(M2_Y0 - 0.0078, M2_Y0 - 0.0008, M2_Z - 0.0118, M2_Z + 0.0118, 0.0052, "PlasticBlack", 0.0004)
    B(M2_Y0 - 0.0008, M2_Y0 + 0.0022, M2_Z - 0.0118, M2_Z + 0.0118, 0.0026, "PlasticBlack", 0)
    P.bx(XS + 0.0048, XS + 0.0054, M2_Y0 - 0.0008, M2_Y0 + 0.0007, M2_Z - 0.0118, M2_Z + 0.0118, "PlasticBlack")
    P.cyl((XS + 0.00135, M2_Y0 + 0.080, M2_Z), 0.0027, 0.0027, "Gold", axis="X", segs=6)
    P.trace([(M2_Y0 + 0.004, M2_Z - 0.0122), (M2_Y0 + 0.083, M2_Z - 0.0122)], 0.0004, "LabelWhite", dec)
    P.trace([(M2_Y0 + 0.004, M2_Z + 0.0122), (M2_Y0 + 0.083, M2_Z + 0.0122)], 0.0004, "LabelWhite", dec)
    P.text("M2_1", 0.0022, "LabelWhite", XF(XS + LIFT, M2_Y0 + 0.094, M2_Z))

    # disipador del chipset
    B(0.000, 0.060, 0.140, 0.200, 0.008, "HeatsinkGrey", 0.002, 2)
    P.bx(XS + 0.008, XS + 0.0086, 0.006, 0.054, 0.146, 0.176, "AnodBlack", 0.0002)
    xt = XS + 0.008 + LIFT
    P.plane(0.048, 0.0009, "BrandGreen", XF(xt, 0.030, 0.1835))
    P.text("REBOOT", 0.0050, "LogoGrey", XF(XS + 0.0086 + LIFT, 0.030, 0.161))

    # conectores: SATA, ATX 24 pines, EPS 8 pines, USB 3 y cabeceras
    B(-0.024, -0.010, 0.150, 0.190, 0.014, "PlasticBlack", 0.0006)
    for z in (0.1595, 0.1805):
        for x in (0.0040, 0.0105):
            P.plane(0.014, 0.0030, "MeshDark", frame((XS + x, -0.024 - LIFT, z), (0, 0, 1), (1, 0, 0)))
    B(-0.0225, -0.0135, 0.305, 0.357, 0.010, "PlasticBlack")
    B(0.162, 0.181, 0.413, 0.423, 0.010, "PlasticBlack")
    B(-0.022, -0.012, 0.262, 0.284, 0.009, "PlasticBlack")
    for y0, n in ((0.020, 9), (0.052, 5), (0.076, 5)):
        B(y0, y0 + n * 0.00254 + 0.001, 0.1225, 0.1280, 0.0025, "PlasticBlack", 0)
        for k in range(n):
            for z in (0.1240, 0.1265):
                P.bx(XS + 0.0025, XS + 0.0085, y0 + 0.001 + k * 0.00254, y0 + 0.0016 + k * 0.00254,
                     z - 0.0003, z + 0.0003, "Gold")
    for y, z in ((0.070, 0.4170), (0.004, 0.4170), (0.150, 0.1225)):
        B(y, y + 0.0105, z, z + 0.0050, 0.0075, "ConnectorCream", 0.0004)

    # pila, chips y componentes SMD
    P.cyl((XS + 0.0018, 0.078, 0.2215), 0.010, 0.0036, "Nickel", axis="X", segs=28, bevel=0.0006)
    P.tube((XS + 0.0012, 0.078, 0.2215), 0.0115, 0.0102, 0.0024, "PlasticBlack", axis="X", segs=28)
    for y0, z0, sy, sz in ((0.172, 0.150, 0.012, 0.012), (0.128, 0.226, 0.007, 0.007), (0.010, 0.218, 0.010, 0.010),
                           (-0.018, 0.375, 0.008, 0.006), (0.070, 0.150, 0.006, 0.008), (0.140, 0.300, 0.006, 0.006),
                           (-0.016, 0.226, 0.014, 0.014), (0.070, 0.292, 0.005, 0.004)):
        B(y0, y0 + sy, z0, z0 + sz, 0.0013, "ChipBlack", 0.0003)
    rng = random.Random(7)
    for _ in range(120):
        y, z = rng.uniform(-0.020, 0.214), rng.uniform(0.124, 0.421)
        if (0.022 < y < 0.066 and 0.268 < z) or (0.095 < y < 0.196 and 0.139 < z < 0.275) \
                or (0.085 < y and 0.300 < z) or (-0.004 < y < 0.064 and 0.136 < z < 0.204) \
                or (y < -0.006 and (0.146 < z < 0.194 or 0.258 < z < 0.361)) or (0.060 < y < 0.150 and 0.205 < z < 0.262) \
                or z < 0.131:
            continue
        if rng.random() < 0.5:
            B(y, y + 0.0020, z, z + 0.0010, 0.0006, "SMD", 0)
        else:
            B(y, y + 0.0010, z, z + 0.0020, 0.0006, "SMD" if rng.random() < 0.6 else "ChipBlack", 0)

    # tornillos de montaje
    for y, z in MB_HOLES:
        if y > 0.18 and z > 0.28:
            continue                                   # queda bajo la cubierta de E/S
        P.disc(0.0040, "LabelSilver", XF(XS + LIFT, y, z), r_in=0.0020, segs=14)
        P.cyl((XS + 0.0008, y, z), 0.0030, 0.0016, "Steel", axis="X", segs=12, bevel=0.0005)

    # pistas (discretas, como en una placa negra real) y serigrafia
    w = 0.00045
    for k in range(26):                                   # CPU -> RAM
        z = 0.322 + k * 0.0022
        dz = 0.004 if k % 2 else -0.004
        P.trace([(0.100, z), (0.086, z), (0.080, z + dz * 0.5), (0.0625, z + dz * 0.5)], w, "PCBTrace", dec)
    for k in range(16):                                   # CPU -> PCIe
        y = 0.108 + k * 0.002
        P.trace([(y, 0.3255), (y, 0.300 - k * 0.0006), (y + 0.008, 0.292 - k * 0.0006), (y + 0.008, 0.2725)],
                w, "PCBTrace", dec)
    for k in range(12):                                   # chipset -> ranuras
        z = 0.146 + k * 0.0042
        P.trace([(0.0605, z), (0.072, z), (0.078, z + 0.004), (0.094, z + 0.004)], w, "PCBTrace", dec)
    for k in range(8):                                    # 24 pines -> VRM
        o = k * 0.0016
        P.trace([(-0.012, 0.362 + o), (-0.004 - o, 0.371 + 2 * o), (-0.004 - o, 0.404 + o),
                 (0.006 - o, 0.419), (0.020, 0.419)], w, "PCBTrace", dec)
    P.text("REBOOT  B-ATX", 0.0042, "LabelWhite", frame((XS + LIFT, 0.074, 0.300), (0, 0, 1), (0, -1, 0)))
    P.text("DIMM_A1  DIMM_A2  DIMM_B1  DIMM_B2", 0.0018, "LabelWhite", XF(XS + LIFT, 0.042, 0.2655))
    P.text("PCIEX16_1", 0.0020, "LabelWhite", XF(XS + LIFT, 0.082, PCIE_Z))
    P.text("SATA6G", 0.0020, "LabelWhite", XF(XS + LIFT, -0.002, 0.1455))
    return P.build("Motherboard")


# ----------------------------------------------------------- ThermalPaste ---
def build_thermal_paste():
    """Pasta termica nueva sobre el procesador (la web la muestra al quitar el disipador)."""
    P = Part()
    P.rbox((XS + 0.00785, CPU_Y, CPU_Z), (0.024, 0.024, 0.0003), 0.008, "PasteGrey", M=axis_matrix("X"),
           corner_segs=4)
    return P.build("ThermalPaste")


# ------------------------------------------------------- CPUCooler + fan ----
COOLER_FAN_M = Matrix.Translation((XS + 0.0925, 0.0855, CPU_Z)) @ axis_matrix("-Y")


def build_cooler():
    """Disipador de torre: base de cobre, 4 tubos en U, 48 aletas y ventilador de 120 mm."""
    P = Part()
    cy, cz = CPU_Y, CPU_Z
    xtop = XS + 0.1505
    P.bx(XS + 0.0082, XS + 0.0200, cy - 0.021, cy + 0.021, cz - 0.021, cz + 0.021, "Copper", 0.0012, 2)
    for i, dy in enumerate((-0.015, -0.005, 0.005, 0.015)):
        zr = 0.026 if i % 2 == 0 else 0.040
        path = fillet([(xtop + 0.004, cy + dy, cz - zr), (XS + 0.014, cy + dy, cz - zr),
                       (XS + 0.014, cy + dy, cz + zr), (xtop + 0.004, cy + dy, cz + zr)], 0.014, 5)
        P.cable(path, 0.0030, "Copper", segs=10, up=(0, 1, 0))
        for s in (-1, 1):
            P.cyl((xtop + 0.0052, cy + dy, cz + s * zr), 0.0038, 0.0050, "Nickel", axis="X", segs=14,
                  bevel=0.0012, bsegs=2)
    x = XS + 0.036
    while x < xtop - 0.001:
        P.bx(x, x + 0.0005, cy - 0.0255, cy + 0.0255, cz - 0.062, cz + 0.062, "Aluminium")
        x += 0.0024
    P.bx(xtop, xtop + 0.0026, cy - 0.0258, cy + 0.0258, cz - 0.0623, cz + 0.0623, "AnodBlack", 0.0007)
    P.text("REBOOT", 0.0075, "LogoGrey", XF(xtop + 0.0026 + LIFT, cy, cz))
    # travesano de montaje con tornillos de muelle
    P.bx(XS + 0.0200, XS + 0.0225, cy - 0.005, cy + 0.005, cz - 0.047, cz + 0.047, "Steel", 0.0006)
    for s in (-1, 1):
        P.cyl((XS + 0.0135, cy, cz + s * 0.043), 0.0020, 0.024, "Steel", axis="X", segs=10)
        P.cyl((XS + 0.0265, cy, cz + s * 0.043), 0.0040, 0.0045, "Steel", axis="X", segs=14, bevel=0.0008)
    F = parts.fan_frame()
    P.add(F, COOLER_FAN_M)
    # clips de alambre del ventilador
    for s in (-1, 1):
        zc_ = cz + s * 0.0615
        P.cable(fillet([(XS + 0.050, 0.0735, zc_ + s * 0.001), (XS + 0.050, 0.110, zc_ + s * 0.0015),
                        (XS + 0.135, 0.110, zc_ + s * 0.0015), (XS + 0.135, 0.0735, zc_ + s * 0.001)], 0.004, 3),
                0.0006, "Steel", segs=5, up=(0, 0, 1))
    return P.build("CPUCooler")


def build_cooler_fan():
    R = parts.fan_rotor()
    R.transform(COOLER_FAN_M)
    return R.build("CoolerFan", origin=COOLER_FAN_M @ Vector((0, 0, 0)))


# ------------------------------------------------------------------- RAM ----
def build_ram(name, slot_y):
    P = parts.ram_stick()
    # largo del modulo en vertical (Z), contactos hacia la placa, pegatina al frente
    P.transform(frame((XS + 0.0025, slot_y, RAM_Z), (0, 0, 1), (0, -1, 0)))
    return P.build(name)


# ------------------------------------------------------------------- GPU ----
def build_gpu():
    """Grafica de doble ranura (268 mm): PCB, placa trasera, aletas, carcasa y dos ventiladores."""
    P = Part()
    pz = PCIE_Z
    gx0, gx1 = XS + 0.014, XS + 0.120
    gy0, gy1 = -0.048, 0.2205
    zb = 0.2345                                   # cara inferior de la carcasa
    # PCB + peine de contactos
    P.bx(XS + 0.012, XS + 0.112, gy0 + 0.006, gy1, pz - 0.0008, pz + 0.0008, "PCB")
    P.bx(XS + 0.0045, XS + 0.012, 0.105, 0.190, pz - 0.0008, pz + 0.0008, "PCB")
    xm = XS + 0.0075
    P.plane(0.0052, 0.082, "Gold", frame((xm, 0.1475, pz + 0.0008 + LIFT), (1, 0, 0), (0, 1, 0)))
    P.plane(0.0052, 0.082, "Gold", frame((xm, 0.1475, pz - 0.0008 - LIFT), (1, 0, 0), (0, -1, 0)))
    # placa trasera de aluminio (queda arriba)
    zt = pz + 0.0044
    P.bx(XS + 0.013, gx1, gy0, gy1, pz + 0.0022, zt, "AnodBlack", 0.0009, 2)
    P.text("REBOOT", 0.0090, "LogoGrey", TF(0.030, 0.150, zt + LIFT))
    for k in range(9):
        P.plane(0.050, 0.0022, "MeshDark", frame((-0.012, -0.030 + k * 0.0052, zt + LIFT), (1, 0, 0), (0, 1, 0)))
    for x in (gx0 + 0.006, gx1 - 0.008):
        for y in (gy0 + 0.010, 0.085, gy1 - 0.012):
            P.cyl((x, y, zt + 0.0003), 0.0022, 0.0008, "Steel", segs=10, bevel=0.0003)
    # aletas del disipador
    y = gy0 + 0.009
    while y < gy1 - 0.008:
        P.bx(gx0 + 0.003, gx1 - 0.004, y, y + 0.0006, zb + 0.004, pz - 0.0010, "Aluminium")
        y += 0.0032
    for dx in (0.030, 0.060, 0.090):                # tubos de calor a lo largo de las aletas
        P.cyl((gx0 + dx, (gy0 + gy1) / 2, pz - 0.0045), 0.0028, gy1 - gy0 - 0.020, "Copper", axis="Y", segs=8)
    # carcasa: base, frontal y faldon lateral
    P.bx(gx0, gx1, gy0, gy1 - 0.004, zb, zb + 0.004, "PlasticBlack", 0.0015, 2)
    P.bx(gx0, gx1, gy0, gy0 + 0.007, zb, pz + 0.0022, "PlasticBlack", 0.0015, 2)
    P.bx(gx1 - 0.003, gx1, gy0, gy1 - 0.004, zb, zb + 0.0175, "PlasticBlack", 0.0012, 2)
    P.bx(gx1 - 0.0005, gx1 + 0.0004, 0.045, 0.165, zb + 0.0125, zb + 0.0140, "LogoGrey")
    P.text("REBOOT", 0.0058, "BrandGreen", XF(gx1 + LIFT, 0.105, zb + 0.0068))
    # dos ventiladores bajo la carcasa
    xc = (gx0 + gx1) / 2
    for yc in (0.022, 0.150):
        P.tube((xc, yc, zb - 0.0030), 0.0480, 0.0450, 0.0064, "PlasticBlack", segs=40)
        P.disc(0.0450, "MeshDark", DF(xc, yc, zb - LIFT), segs=32)
        R = parts.fan_rotor(r_tip=0.0435, r_hub=0.0150, depth=0.0052, blades=9)
        P.add(R, Matrix.Translation((xc, yc, zb - 0.0032)) @ axis_matrix("-Z"))
    for yc, sy in ((0.086, 0.030), (-0.040, 0.010), (0.207, 0.014)):       # molduras entre ventiladores
        P.bx(gx0 + 0.010, gx1 - 0.010, yc - sy / 2, yc + sy / 2, zb - 0.0030, zb, "SlotGrey", 0.0012)
    # chapa trasera con sus salidas de video
    by0, by1 = 0.2212, 0.2222
    P.bx(XS + 0.002, XS + 0.1215, by0, by1, 0.2295, 0.2725, "Steel", 0.0003)
    yd = by1 + LIFT
    for k in range(3):
        P.plane(0.0165, 0.0050, "MeshDark", RF(XS + 0.030 + k * 0.022, yd, 0.2625))
    P.plane(0.0150, 0.0055, "MeshDark", RF(XS + 0.098, yd, 0.2625))
    for k in range(11):
        P.plane(0.0052, 0.0115, "MeshDark", RF(XS + 0.020 + k * 0.0088, yd, 0.2400))
    P.disc(0.0028, "MeshDark", RF(XS + 0.1160, yd, 0.266), r_in=0.0014, segs=10)
    return P.build("GPU")


# ------------------------------------------------------------------- PSU ----
def build_psu():
    P = Part()
    x0, x1, y0, y1, z0, z1 = -0.070, 0.080, 0.082, 0.2222, 0.0185, 0.1045
    P.bx(x0, x1, y0, y1, z0, z1, "PSUShell", 0.0015, 2)
    # etiqueta lateral (se ve por la ventana de la cubierta)
    yc, zc = 0.152, 0.062
    P.plane(0.100, 0.048, "LabelDark", XF(x1 + LIFT, yc, zc))
    xl = x1 + 2 * LIFT
    P.text("REBOOT", 0.0120, "LabelWhite", XF(xl, yc - 0.012, zc + 0.008))
    P.text("550 W", 0.0105, "BrandGreen", XF(xl, yc + 0.031, zc + 0.008))
    P.text("80 PLUS BRONZE  -  ATX 2.52  -  100-240 V", 0.0034, "LabelSilver", XF(xl, yc, zc - 0.006))
    P.plane(0.092, 0.0008, "LabelSilver", XF(xl, yc, zc - 0.0125))
    P.text("+12V 45A   +5V 20A   +3.3V 20A", 0.0028, "LabelSilver", XF(xl, yc, zc - 0.0170))
    # trasera: rejilla, toma de corriente e interruptor
    yr = y1 + LIFT
    P.plane(0.104, 0.074, "MeshDark", RF(0.022, yr, 0.0615))
    P.grid(0.104, 0.074, 0.0052, 0.0012, "PSUShell", RF(0.022, yr + LIFT, 0.0615))
    P.bx(-0.062, -0.034, y1 - 0.002, y1 + 0.0006, 0.060, 0.084, "PlasticBlack", 0.0006)
    P.plane(0.022, 0.018, "MeshDark", RF(-0.048, y1 + 0.0006 + LIFT, 0.072))
    for dx in (-0.006, 0, 0.006):
        P.plane(0.0018, 0.0060, "Steel", RF(-0.048 + dx, y1 + 0.0006 + 2 * LIFT, 0.072 + (0.003 if dx == 0 else -0.002)))
    P.bx(-0.058, -0.038, y1 - 0.002, y1 + 0.0012, 0.032, 0.046, "PlasticBlack", 0.0008)
    P.plane(0.0016, 0.0070, "LabelWhite", RF(-0.052, y1 + 0.0012 + LIFT, 0.039))
    P.disc(0.0030, "LabelWhite", RF(-0.044, y1 + 0.0012 + LIFT, 0.039), r_in=0.0022, segs=14)
    return P.build("PSU")


# --------------------------------------------------------------- OldDisk ----
def build_old_disk():
    """Disco duro de 3,5" en su bandeja de plastico; sale deslizando hacia +X."""
    P = Part()
    x0, x1, y0, y1, z0, z1 = HD_X0, HD_X1, HD_Y0, HD_Y1, HD_Z0, HD_Z1
    xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
    P.bx(x0, x1, y0, y1, z0, z1 - 0.0030, "DiskCast", 0.0012, 2)
    # tapa estampada: marco + zona elevada sobre los platos
    P.rbox((xc, yc, z1 - 0.0016), (x1 - x0 - 0.0016, y1 - y0 - 0.0016, 0.0032), 0.004, "DustyMetal", bevel=0.0008)
    P.cyl((xc + 0.018, yc, z1 + 0.0002), 0.0465, 0.0010, "DustyMetal", segs=40, bevel=0.0005)
    zt = z1 + 0.0007 + LIFT
    # etiqueta envejecida (legible desde el lado del cristal)
    P.plane(0.070, 0.076, "LabelOld", frame((xc + 0.022, yc, zt), (1, 0, 0), (0, 1, 0)))
    ztt = zt + LIFT
    P.text("HDD 500 GB", 0.0085, "LabelInk", TF(xc + 0.002, yc, ztt))
    P.text("7200 rpm  -  SATA  -  2011", 0.0036, "LabelInk", TF(xc + 0.014, yc, ztt))
    P.text("LENTO PERO HONRADO", 0.0034, "LabelInk", TF(xc + 0.024, yc, ztt))
    P.plane(0.0010, 0.066, "LabelInk", frame((xc + 0.0305, yc, ztt), (1, 0, 0), (0, 1, 0)))
    for k in range(14):
        P.plane(0.0060, 0.0011 if k % 3 else 0.0020, "LabelInk",
                frame((xc + 0.044, yc - 0.022 + k * 0.0034, ztt), (1, 0, 0), (0, 1, 0)))
    # tornillos de la tapa
    for x in (x0 + 0.006, xc - 0.020, x1 - 0.006):
        for y in (y0 + 0.006, y1 - 0.006):
            P.cyl((x, y, z1 + 0.0002), 0.0023, 0.0008, "Steel", segs=10, bevel=0.0003)
    # conectores SATA en el canto trasero (-X)
    P.bx(x0 - 0.0004, x0 + 0.003, -0.152, -0.108, z0 + 0.0020, z0 + 0.0075, "PlasticBlack", 0.0003)
    # bandeja: fondo, dos guias y tirador
    ty0, ty1, tz = -0.1953, -0.0892, 0.0325
    P.bx(x0, x1 + 0.003, ty0, ty1, tz, z0 - 0.0002, "TrayPlastic", 0.0004)
    for a, b in ((ty0, ty0 + 0.0016), (ty1 - 0.0016, ty1)):
        P.bx(x0, x1 + 0.003, a, b, tz, 0.0470, "TrayPlastic", 0.0005)
        ys = a if a == ty0 else b
        for x in (x0 + 0.028, x0 + 0.070, x0 + 0.130):
            P.disc(0.0022, "Steel", frame((x, ys, 0.0405), (1, 0, 0), (0, 0, 1) if a != ty0 else (0, 0, -1)), segs=10)
    P.bx(x1 + 0.0006, x1 + 0.0065, ty0, ty1, tz, 0.0580, "TrayPlastic", 0.0012, 2)
    P.bx(x1 + 0.0060, x1 + 0.0068, yc - 0.022, yc + 0.022, 0.0400, 0.0520, "SlotGrey", 0.0003)
    # polvo: velos planos semitransparentes, sobre todo en bordes y esquinas
    rng = random.Random(11)
    for i in range(46):
        if i < 34:
            side = rng.choice("xXyY")
            x = rng.uniform(x0 + 0.006, x1 - 0.006)
            y = rng.uniform(y0 + 0.005, y1 - 0.005)
            if side == "x":
                x = rng.uniform(x0 + 0.004, x0 + 0.016)
            elif side == "X":
                x = rng.uniform(x1 - 0.016, x1 - 0.004)
            elif side == "y":
                y = rng.uniform(y0 + 0.004, y0 + 0.014)
            else:
                y = rng.uniform(y1 - 0.014, y1 - 0.004)
            r = rng.uniform(0.003, 0.007)
        else:
            x = rng.uniform(x0 + 0.03, x1 - 0.03)
            y = rng.uniform(y0 + 0.03, y1 - 0.03)
            r = rng.uniform(0.006, 0.012)
        m = r * 1.5 + 0.001                           # que no sobresalga del disco
        x = min(max(x, x0 + m), x1 - m)
        y = min(max(y, y0 + m), y1 - m)
        P.splat(r, "Dust", frame((x, y, zt + (2 + i % 3) * LIFT), (1, 0, 0), (0, 1, 0))
                @ Matrix.Rotation(rng.uniform(0, 6.28), 4, "Z"), rng)
    return P.build("OldDisk")


# ---------------------------------------------------------------- NewSSD ----
M2_X = XS + 0.0030 + 0.00045    # centro del PCB del M.2


def build_new_ssd():
    P = parts.nvme_stick()
    # conector hacia el frente (-Y), etiqueta mirando a +X y legible desde ese lado
    P.transform(XF(M2_X, M2_Y0 + 0.040, M2_Z))
    return P.build("NewSSD")


def build_m2_screw():
    P = Part()
    y = M2_Y0 + 0.080
    P.cyl((XS + 0.0050, y, M2_Z), 0.0030, 0.0016, "Steel", axis="X", segs=14, bevel=0.0005)
    P.plane(0.0034, 0.0007, "MeshDark", XF(XS + 0.0058 + LIFT, y, M2_Z))
    P.plane(0.0007, 0.0034, "MeshDark", XF(XS + 0.0058 + LIFT, y, M2_Z))
    return P.build("M2Screw")


# --------------------------------------------------------------- CaseFan ----
CASE_FAN_M = Matrix.Translation(FAN_REAR) @ axis_matrix("-Y")


def build_case_fan():
    F = parts.fan_frame()
    F.transform(CASE_FAN_M)
    return F.build("CaseFan")


def build_case_fan_blades():
    R = parts.fan_rotor()
    R.transform(CASE_FAN_M)
    return R.build("CaseFanBlades", origin=CASE_FAN_M @ Vector((0, 0, 0)))


# ---------------------------------------------------------------- Cables ----
def build_cables():
    """Cables enfundados fijos: ATX de 24 pines, EPS de 8, y datos + corriente SATA del disco."""
    P = Part()
    S = "Sleeve"
    xg = XT + 0.0011                               # donde entran en el pasacables
    # ATX 24 pines: clavija + dos filas de 12 cables que hacen una U hasta el pasacables
    P.bx(XS + 0.0103, XS + 0.0240, -0.0235, -0.0125, 0.3040, 0.3580, "PlasticBlack", 0.0006)
    P.bx(XS + 0.0125, XS + 0.0215, -0.0125, -0.0112, 0.3260, 0.3360, "PlasticBlack", 0.0003)
    for row, (y, xp, yg) in enumerate(((-0.0155, XS + 0.047, -0.0565), (-0.0205, XS + 0.0385, -0.0495))):
        for k in range(12):
            z = 0.3079 + k * 0.0042
            zg = 0.3310 + (k - 5.5) * 0.0046
            path = fillet([(XS + 0.0238, y, z), (xp, y, z), (xp, yg, zg), (xg, yg, zg)], 0.013, 5)
            P.cable(path, 0.0017, S, segs=8, up=(0, 0, 1))
    # EPS 8 pines: sube por encima del borde de la placa
    P.bx(XS + 0.0103, XS + 0.0220, 0.1615, 0.1815, 0.4125, 0.4235, "PlasticBlack", 0.0006)
    for row, (z, xp, zg) in enumerate(((0.4155, XS + 0.0375, 0.4395), (0.4205, XS + 0.0300, 0.4335))):
        for k in range(4):
            y = 0.1645 + k * 0.0047
            path = fillet([(XS + 0.0218, y, z), (xp, y, z), (xp, y, zg), (xg, y, zg)], 0.007, 4)
            P.cable(path, 0.0016, S, segs=8, up=(0, 1, 0))
    # SATA de datos en la placa: clavija plana + cinta hasta el pasacables
    zs = 0.1595
    P.bx(XS + 0.0020, XS + 0.0062, -0.0375, -0.0244, zs - 0.0075, zs + 0.0075, "PlasticBlack", 0.0005)
    P.ribbon(fillet([(XS + 0.0041, -0.0372, zs), (XS + 0.0041, -0.0530, zs), (xg, -0.0530, zs)], 0.007, 5),
             0.0085, 0.0018, S, up=(0, 0, 1))
    # SATA en el disco: clavijas que se quedan en la jaula cuando el disco sale
    xd = HD_X0 - 0.0004 - G
    zc = HD_Z0 + 0.0048
    P.bx(xd - 0.0120, xd, -0.1235, -0.1085, zc - 0.0030, zc + 0.0030, "PlasticBlack", 0.0005)
    P.ribbon(fillet([(xd - 0.0118, -0.116, zc), (-0.0900, -0.116, zc), (-0.0900, -0.116, 0.098)], 0.008, 5),
             0.0085, 0.0018, S, up=(0, 1, 0))
    P.bx(xd - 0.0120, xd, -0.1515, -0.1275, zc - 0.0030, zc + 0.0030, "PlasticBlack", 0.0005)
    for k in range(5):
        y = -0.1487 + k * 0.0046
        P.cable(fillet([(xd - 0.0118, y, zc), (-0.0880 - k * 0.0012, y, zc),
                        (-0.0880 - k * 0.0012, -0.070, zc)], 0.007, 4), 0.0013, S, segs=6, up=(0, 0, 1))
    return P.build("Cables")


# ----------------------------------------------------------------------------
def main():
    reset_scene()
    root = make_root("Tower")
    front = build_front_panel()
    cooler = build_cooler()
    case_fan = build_case_fan()
    top_level = [
        build_case(), build_side_panel(), front, build_motherboard(), build_cables(), cooler,
        build_thermal_paste(), build_ram("RAM_1", RAM_SLOTS_Y[1]), build_ram("RAM_2", RAM_SLOTS_Y[3]),
        build_gpu(), build_psu(), build_old_disk(), build_new_ssd(), build_m2_screw(), case_fan,
        build_front_fan("FrontFan1", FAN_FRONT_Z[0]), build_front_fan("FrontFan2", FAN_FRONT_Z[1]),
    ]
    for ob in top_level:
        parent_to(ob, root)
    parent_to(build_power_button(), front)
    parent_to(build_cooler_fan(), cooler)
    parent_to(build_case_fan_blades(), case_fan)
    export_glb(root, "tower.glb")


if __name__ == "__main__":
    main()
