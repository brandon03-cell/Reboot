"""
make_anim.py — escribe public/models/tower-anim.json: el desmontaje de la torre
como trayectorias con puntos de paso (nada de desplazamientos en linea recta).

Uso (Python normal o el de Blender, no necesita bpy):
    python blender/scripts/make_anim.py
    blender --background --factory-startup --python blender/scripts/make_anim.py

Formato:
    { "version": 1,
      "parts": { "<Nodo>": [ { "p": 0.10, "pos": [dx,dy,dz], "rot": [rx,ry,rz], "visible": true }, ... ] } }

  * p        progreso del scroll (0..1); las claves van ordenadas por p
  * pos/rot  DESPLAZAMIENTO respecto a la pose de reposo del nodo dentro de Tower,
             en ejes de three.js (Y arriba, frente +Z, cristal +X); rot = Euler XYZ en radianes
  * entre dos claves consecutivas se interpola con smoothstep: t*t*(3-2t)
  * visible  vale el de la ultima clave con p <= progreso

Las curvas se muestrean con muchas claves para que el suavizado por tramos no se note.
Comprobar siempre despues con check_anim.py.
"""
import json
import math
import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.join(os.path.dirname(os.path.dirname(HERE)), "public", "models")

# --- geometria de tower.py que hace falta aqui (ejes de three.js) -------------
XS = -0.075 + 0.0065 + 0.0016          # superficie de la placa
M2_Z_END = -0.0633                     # z del extremo del conector del M.2 (Blender Y = 0.0633)
PANEL_EDGE = (0.101, 0.015)            # arista inferior interior del cristal (x, y)
PANEL_OUT = 0.0095                     # lo que sobresale el panel (cristal + tornillos) desde esa arista


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return [x + (y - x) * t for x, y in zip(a, b)]


def mat(rot):
    """Matriz de un Euler XYZ de three.js: R = Rx * Ry * Rz."""
    (a, b, c) = rot
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    return [[cb * cc, -cb * sc, sb],
            [ca * sc + sa * sb * cc, ca * cc - sa * sb * sc, -sa * cb],
            [sa * sc - ca * sb * cc, sa * cc + ca * sb * sc, ca * cb]]


def apply(m, v):
    return [sum(m[i][j] * v[j] for j in range(3)) for i in range(3)]


def about(origin, pivot, rot, pivot_to=None):
    """Desplazamiento del origen del nodo al girar `rot` alrededor de `pivot` (que ademas puede moverse)."""
    d = [o - p for o, p in zip(origin, pivot)]
    r = apply(mat(rot), d)
    target = pivot_to or pivot
    return [target[i] + r[i] - origin[i] for i in range(3)]


def node_origins(path):
    with open(path, "rb") as fh:
        fh.read(12)
        length, _ = struct.unpack("<I4s", fh.read(8))
        gltf = json.loads(fh.read(length).decode("utf-8"))
    return {n["name"]: n.get("translation", [0, 0, 0]) for n in gltf["nodes"]}


class Track:
    def __init__(self, visible=True):
        self.keys = []
        self.visible = visible
        self.key(0.0, (0, 0, 0), (0, 0, 0))

    def key(self, p, pos, rot=(0, 0, 0), visible=None):
        if visible is not None:
            self.visible = visible
        k = {"p": round(p, 5), "pos": [round(v, 5) for v in pos], "rot": [round(v, 5) for v in rot],
             "visible": self.visible}
        if self.keys and abs(self.keys[-1]["p"] - k["p"]) < 1e-6:
            self.keys[-1] = k
        else:
            assert not self.keys or k["p"] > self.keys[-1]["p"], "claves desordenadas"
            self.keys.append(k)

    def phase(self, p0, p1, fn, n=12, ease=True):
        """Muestrea fn(s) -> (pos, rot), con s de 0 a 1, en n tramos entre p0 y p1."""
        for i in range(n + 1):
            u = i / n
            pos, rot = fn(smooth(u) if ease else u)
            self.key(p0 + (p1 - p0) * u, pos, rot)

    def last(self):
        return self.keys[-1]["pos"], self.keys[-1]["rot"]


def build(origins):
    T = {}

    # 1 · Tapa de cristal: sale 4 cm por +X y se tumba en el suelo, delante de la torre ------------
    O = origins["SidePanel"]
    ex, ey = PANEL_EDGE

    def panel(s, slide):
        th = s * math.pi / 2
        edge = [ex + 0.040 * slide - 0.023 * s, 0.015 + (0.0030 - 0.015) * s + PANEL_OUT * math.sin(th), O[2]]
        rot = (0, 0, -th)
        return about(O, [ex, ey, O[2]], rot, edge), rot

    t = T["SidePanel"] = Track()
    t.key(0.100, (0, 0, 0))
    t.phase(0.100, 0.128, lambda s: panel(0, s), 5)
    t.phase(0.128, 0.205, lambda s: panel(s, 1), 16)
    down = t.last()
    t.key(0.835, *down)
    t.phase(0.835, 0.885, lambda s: panel(1 - s, 1), 16)
    t.phase(0.885, 0.908, lambda s: panel(0, 1 - s), 5)

    # 2 · Grafica: sale recta de la ranura por +X y se queda de pie junto a la torre, ventiladores a la vista
    O = origins["GPU"]
    park = [0.200 - O[0], 0.080 - O[1], 0.0]

    def gpu_b(s):
        return lerp([0.200, 0, 0], park, s), (0, 0, s * math.pi / 2)

    t = T["GPU"] = Track()
    t.key(0.220, (0, 0, 0))
    t.phase(0.220, 0.270, lambda s: ([0.200 * s, 0, 0], (0, 0, 0)), 8)
    t.phase(0.270, 0.330, gpu_b, 14)
    t.key(0.775, *t.last())
    t.phase(0.775, 0.810, lambda s: gpu_b(1 - s), 14)
    t.phase(0.810, 0.838, lambda s: ([0.200 * (1 - s), 0, 0], (0, 0, 0)), 8)

    # 3 · Disipador: sale recto por +X, baja y se inclina para ensenar la base; despues vuelve -----
    def cooler_b(s):
        return [0.200, -0.100 * s, 0], (0, 0, -0.60 * s)

    t = T["CPUCooler"] = Track()
    t.key(0.360, (0, 0, 0))
    t.phase(0.360, 0.400, lambda s: ([0.200 * s, 0, 0], (0, 0, 0)), 8)
    t.phase(0.400, 0.430, cooler_b, 10)
    t.key(0.455, *t.last())
    t.phase(0.455, 0.478, lambda s: cooler_b(1 - s), 10)
    t.phase(0.478, 0.500, lambda s: ([0.200 * (1 - s), 0, 0], (0, 0, 0)), 8)

    t = T["ThermalPaste"] = Track(visible=False)
    t.key(0.425, (0, 0, 0), visible=True)

    # 4 · Disco viejo: desliza por las guias de la jaula (+X) y se aleja hacia la camara -----------
    t = T["OldDisk"] = Track()
    t.key(0.500, (0, 0, 0))
    t.phase(0.500, 0.545, lambda s: ([0.215 * s, 0, 0], (0, 0, 0)), 8)
    t.phase(0.545, 0.590, lambda s: ([0.215 + 0.30 * s * s, 0.020 * s, 0.030 * s], (0, 0.35 * s, 0)), 10, ease=False)
    t.key(0.591, *t.last(), visible=False)

    #     SSD nuevo: llega desde fuera, entra inclinado 25 grados en el conector y baja a su sitio
    O = origins["NewSSD"]
    alpha = math.radians(25)
    pivot = [XS + 0.0030, O[1], M2_Z_END]

    def ssd_pose(a, back):
        rot = (0, -a, 0)
        pos = about(O, pivot, rot)
        d = apply(mat(rot), [0, 0, -1])              # eje del modulo, del conector hacia fuera
        return [pos[i] + d[i] * back for i in range(3)], rot

    pre, pre_rot = ssd_pose(alpha, 0.016)
    far = [pre[0] + 0.50, pre[1] - 0.13, pre[2] + 0.06]
    mid = [pre[0] + 0.20, pre[1], pre[2]]

    def ssd_fly(s):
        a, b = lerp(far, mid, s), lerp(mid, pre, s)
        return lerp(a, b, s), pre_rot

    t = T["NewSSD"] = Track(visible=False)
    t.key(0.0, far, pre_rot)
    t.key(0.555, far, pre_rot, visible=True)
    t.phase(0.555, 0.600, ssd_fly, 12)
    t.phase(0.600, 0.614, lambda s: ssd_pose(alpha, 0.016 * (1 - s)), 5)
    t.phase(0.614, 0.630, lambda s: ssd_pose(alpha * (1 - s), 0), 8)

    #     tornillo del M.2: baja girando cuando el modulo ya esta plano
    t = T["M2Screw"] = Track(visible=False)
    t.key(0.0, (0.070, 0, 0), (4 * math.pi, 0, 0))
    t.key(0.618, (0.070, 0, 0), (4 * math.pi, 0, 0), visible=True)
    t.key(0.630, (0.045, 0, 0), (3 * math.pi, 0, 0))
    t.phase(0.630, 0.645, lambda s: ([0.045 * (1 - s), 0, 0], (3 * math.pi * (1 - s), 0, 0)), 5)

    # 5 · Memoria: sale recta de la ranura por +X (lado abierto), se separa y vuelve ---------------
    for name, p0, out, dy in (("RAM_1", 0.645, 0.225, 0.030), ("RAM_2", 0.652, 0.185, -0.020)):
        def ram_b(s, out=out, dy=dy):
            return [out, dy * s, 0], (0, 0.9 * s, 0)

        t = T[name] = Track()
        t.key(p0, (0, 0, 0))
        t.phase(p0, p0 + 0.035, lambda s, out=out: ([out * s, 0, 0], (0, 0, 0)), 8)
        t.phase(p0 + 0.035, p0 + 0.055, ram_b, 6)
        t.phase(p0 + 0.065, p0 + 0.082, lambda s: ram_b(1 - s), 6)
        t.phase(p0 + 0.082, p0 + 0.115, lambda s, out=out: ([out * (1 - s), 0, 0], (0, 0, 0)), 8)
    return T


def main():
    origins = node_origins(os.path.join(MODELS, "tower.glb"))
    tracks = build(origins)
    data = {"version": 1, "parts": {name: t.keys for name, t in tracks.items()}}
    out = os.path.join(MODELS, "tower-anim.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(data, fh, separators=(",", ":"))
    print("[reboot] %s  (%d piezas, %d claves, %.1f KB)" % (
        out, len(tracks), sum(len(t.keys) for t in tracks.values()), os.path.getsize(out) / 1024))


if __name__ == "__main__":
    main()
