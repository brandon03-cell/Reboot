"""
piezas.py — genera las piezas sueltas del escaparate:
    ssd.glb, nvme.glb, ram.glb, fan.glb, battery.glb, thermalpaste.glb

Uso (todas):
    blender --background --factory-startup --python piezas.py
Uso (solo algunas):
    blender --background --factory-startup --python piezas.py -- ssd ram

Cada pieza: nodo raiz con el nombre indicado, origen en su centro
geometrico y apoyada sobre y = 0 (three.js).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mathutils import Matrix, Vector  # noqa: E402

import parts  # noqa: E402
from common import (Part, axis_matrix, export_glb, frame, parent_to,  # noqa: E402
                    reset_scene, rest_on_ground)

LIFT = parts.LIFT


# ----------------------------------------------------------------------------
def make_ssd():
    """SSD SATA de 2,5 pulgadas, tumbado con la etiqueta hacia arriba."""
    P = Part()
    L, W, T = 0.100, 0.0698, 0.007
    P.rbox((0, 0, T / 2), (L, W, T), 0.003, "SSDShell", bevel=0.0008)
    top = lambda x, y, n=1: frame((x, y, T + n * LIFT), (1, 0, 0), (0, 1, 0))
    # etiqueta
    P.plane(0.080, 0.052, "LabelDark", top(0.004, 0))
    P.plane(0.080, 0.003, "BrandGreen", top(0.004, -0.0215, 2))
    P.text("REBOOT", 0.0135, "BrandGreen", top(0.004, 0.0095, 2))
    P.text("SSD 480 GB", 0.0062, "LabelWhite", top(0.004, -0.0035, 2))
    P.text("SATA III  -  0% POLVO", 0.0032, "LabelWhite", top(0.004, -0.0125, 2))
    # tornillos
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.disc(0.0017, "Steel", top(sx * 0.0455, sy * 0.0305), segs=12)
            P.plane(0.0022, 0.0005, "LabelInk", top(sx * 0.0455, sy * 0.0305, 2))
    # conector SATA (datos + alimentacion) en el canto -X
    xe = -L / 2
    P.bx(xe - 0.0004, xe + 0.006, -0.027, 0.016, 0.0009, 0.0052, "PlasticBlack", bevel=0.0003)
    face = lambda y, z: frame((xe - 0.0004 - LIFT, y, z), (0, -1, 0), (0, 0, 1))
    for k in range(15):
        P.plane(0.0009, 0.0016, "Gold", face(-0.0245 + k * 0.00127 * 1.35, 0.003))
    for k in range(7):
        P.plane(0.0009, 0.0016, "Gold", face(0.0045 + k * 0.00127 * 1.35, 0.003))
    rest_on_ground(P)
    return P.build("SSD")


def make_nvme():
    """NVMe M.2 2280 tumbado."""
    P = parts.nvme_stick()
    rest_on_ground(P)
    return P.build("NVMe")


def make_ram():
    """Modulo DDR4 tumbado con la pegatina hacia arriba."""
    P = parts.ram_stick()
    # pegatina hacia arriba y contactos hacia el frente
    P.transform(Matrix.Rotation(math.radians(180), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X"))
    rest_on_ground(P)
    return P.build("RAM")


def make_fan():
    """Ventilador de 120 mm de pie; FanBlades gira sobre su eje local Y (Z en three.js)."""
    F = parts.fan_frame()
    B = parts.fan_rotor()
    M = Matrix.Translation((0, 0, 0.060)) @ axis_matrix("-Y")
    F.transform(M)
    B.transform(M)
    fan = F.build("Fan")
    blades = B.build("FanBlades", origin=M @ Vector((0, 0, 0)))
    parent_to(blades, fan)
    return fan


def make_battery():
    """Bateria plana de portatil."""
    P = parts.battery_pack(t=0.007)
    rest_on_ground(P)
    return P.build("Battery")


def make_thermalpaste():
    """Jeringuilla de pasta termica, apoyada sobre las aletas y el capuchon."""
    P = Part()
    # pasta + cuerpo translucido
    P.cyl((0.002, 0, 0), 0.0047, 0.044, "ThermalGrey", axis="X", segs=20)
    P.tube((0, 0, 0), 0.0060, 0.0050, 0.050, "SyringeBody", axis="X", segs=32)
    P.cyl((0.028, 0, 0), 0.0060, 0.006, "SyringeBody", axis="X", segs=32, r2=0.0026)
    # punta y capuchon verde
    P.cyl((0.0335, 0, 0), 0.0024, 0.005, "SyringeWhite", axis="X", segs=20)
    P.cyl((0.0415, 0, 0), 0.0036, 0.012, "BrandGreen", axis="X", segs=20, r2=0.0024, bevel=0.0005)
    # tapon de goma, vastago, aletas y pulsador
    P.cyl((-0.0215, 0, 0), 0.0049, 0.004, "Rubber", axis="X", segs=20)
    P.cyl((-0.0385, 0, 0), 0.0027, 0.026, "SyringeWhite", axis="X", segs=16)
    P.rbox((-0.0262, 0, 0), (0.016, 0.031, 0.0024), 0.0078, "SyringeWhite", bevel=0.0005,
           M=axis_matrix("X"))
    P.cyl((-0.0525, 0, 0), 0.0074, 0.0022, "SyringeWhite", axis="X", segs=28, bevel=0.0006)
    # etiqueta envolvente con dos franjas verdes
    P.tube((0.004, 0, 0), 0.00612, 0.0060, 0.026, "LabelDark", axis="X", segs=32)
    for x in (-0.0105, 0.0185):
        P.tube((x, 0, 0), 0.0062, 0.0060, 0.0022, "BrandGreen", axis="X", segs=32)
    # texto curvado sobre el cilindro
    T = Part()
    T.text("REBOOT", 0.0052, "BrandGreen", Matrix.Translation((0.004, 0.0012, 0)))
    T.text("PASTA TERMICA", 0.0021, "LabelWhite", Matrix.Translation((0.004, -0.0032, 0)))
    r = 0.00612 + LIFT
    for v in T.bm.verts:
        a = v.co.y / r
        v.co.y, v.co.z = r * math.sin(a), r * math.cos(a)
    P.add(T, Matrix.Rotation(math.radians(38), 4, "X"))
    # inclinacion natural: descansa sobre las aletas y el capuchon
    P.transform(Matrix.Rotation(math.radians(4.4), 4, "Y"))
    rest_on_ground(P)
    return P.build("ThermalPaste")


BUILDERS = {
    "ssd": make_ssd,
    "nvme": make_nvme,
    "ram": make_ram,
    "fan": make_fan,
    "battery": make_battery,
    "thermalpaste": make_thermalpaste,
}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = [a for a in argv if a in BUILDERS] or list(BUILDERS)
    for name in names:
        reset_scene()
        root = BUILDERS[name]()
        export_glb(root, name + ".glb")


if __name__ == "__main__":
    main()
