"""
check_anim.py — comprueba que la animacion de la torre no atraviesa nada.

Carga public/models/tower.glb + tower-anim.json, recorre el progreso p de 0 a 1 en
N pasos con LA MISMA interpolacion que la web (smoothstep por tramos), coloca cada
pieza y prueba todos los pares de piezas con mathutils.bvhtree.BVHTree.overlap
(triangulo contra triangulo). Las piezas ocultas (visible = false) no cuentan.

Uso:
    blender --background --factory-startup --python check_anim.py
    blender --background --factory-startup --python check_anim.py -- --steps 800 --verbose

Tambien avisa si una pieza baja del suelo (y < 0) o se aleja demasiado de la torre.
Sale con codigo 1 si hay solapes nuevos (los contactos que ya existen en reposo,
con todo visible, se listan aparte como "contactos en reposo").
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

from common import MODELS_DIR, reset_scene  # noqa: E402

# caja "razonable" alrededor de la torre (ejes three.js) para las piezas en movimiento
FRAME = {"x": (-0.20, 0.80), "y": (0.0, 0.62), "z": (-0.36, 0.36)}


def smooth(t):
    return t * t * (3 - 2 * t)


def sample(keys, p):
    """Igual que interpolar() de src/three/anim.ts."""
    if p <= keys[0]["p"]:
        return keys[0]["pos"], keys[0]["rot"], keys[0].get("visible", True)
    for a, b in zip(keys[:-1], keys[1:]):
        if p < b["p"]:
            t = smooth((p - a["p"]) / (b["p"] - a["p"]))
            return ([x + (y - x) * t for x, y in zip(a["pos"], b["pos"])],
                    [x + (y - x) * t for x, y in zip(a["rot"], b["rot"])], a.get("visible", True))
    k = keys[-1]
    return k["pos"], k["rot"], k.get("visible", True)


def euler_xyz(rot):
    """Matriz de un Euler XYZ de three.js: Rx * Ry * Rz."""
    return (Matrix.Rotation(rot[0], 3, "X") @ Matrix.Rotation(rot[1], 3, "Y") @ Matrix.Rotation(rot[2], 3, "Z"))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    steps = int(argv[argv.index("--steps") + 1]) if "--steps" in argv else 600
    verbose = "--verbose" in argv

    reset_scene()
    bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS_DIR, "tower.glb"))
    bpy.context.view_layer.update()
    with open(os.path.join(MODELS_DIR, "tower-anim.json"), encoding="utf-8") as fh:
        anim = json.load(fh)["parts"]

    root = bpy.data.objects["Tower"]
    dg = bpy.context.evaluated_depsgraph_get()
    parts = {}
    for ob in root.children:
        w = ob.matrix_world.translation
        origin = Vector((w.x, w.z, -w.y))                   # Blender -> three.js
        verts, tris = [], []
        for o in [ob] + list(ob.children_recursive):
            if o.type != "MESH":
                continue
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            me.calc_loop_triangles()
            base = len(verts)
            for v in me.vertices:
                c = o.matrix_world @ v.co
                verts.append(Vector((c.x, c.z, -c.y)) - origin)
            tris.extend([tuple(base + i for i in t.vertices) for t in me.loop_triangles])
            ev.to_mesh_clear()
        parts[ob.name] = {"origin": origin, "verts": verts, "tris": tris, "state": None, "bvh": None,
                          "lo": None, "hi": None}
    missing = [n for n in anim if n not in parts]
    if missing:
        print("!! nodos de la animacion que no existen en el GLB: %s" % missing)
        sys.exit(1)
    names = sorted(parts)
    print("[check] %d piezas, %d triangulos, %d pasos" % (
        len(names), sum(len(p["tris"]) for p in parts.values()), steps))

    def place(name, pos, rot):
        P = parts[name]
        state = (tuple(round(v, 7) for v in pos), tuple(round(v, 7) for v in rot))
        if P["state"] == state:
            return False
        R = euler_xyz(rot)
        off = P["origin"] + Vector(pos)
        vs = [R @ v + off for v in P["verts"]]
        P["bvh"] = BVHTree.FromPolygons(vs, P["tris"], epsilon=0.0)
        P["lo"] = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        P["hi"] = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        P["state"] = state
        return True

    def overlap(a, b):
        A, B = parts[a], parts[b]
        if any(A["lo"][i] > B["hi"][i] or B["lo"][i] > A["hi"][i] for i in range(3)):
            return 0
        return len(A["bvh"].overlap(B["bvh"]))

    # 1) reposo: todo en su sitio y visible
    rest = {}
    for n in names:
        place(n, (0, 0, 0), (0, 0, 0))
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            c = overlap(a, b)
            if c:
                rest[(a, b)] = c
    print("[check] contactos en reposo (todas las piezas visibles): %d" % len(rest))
    for (a, b), c in rest.items():
        print("    %s <-> %s  (%d pares de triangulos)" % (a, b, c))

    # 2) animacion
    cache = {}
    hits = {}            # par -> [n pasos, p inicial, p final, max triangulos]
    floor = {}
    far = {}
    extent = {}
    for s in range(steps + 1):
        p = s / steps
        moved, vis = set(), {}
        for n in names:
            if n in anim:
                pos, rot, v = sample(anim[n], p)
            else:
                pos, rot, v = (0, 0, 0), (0, 0, 0), True
            vis[n] = v
            if place(n, pos, rot):
                moved.add(n)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                if a in moved or b in moved or (a, b) not in cache:
                    cache[(a, b)] = overlap(a, b)
                c = cache[(a, b)]
                if c and vis[a] and vis[b] and (a, b) not in rest:
                    h = hits.setdefault((a, b), [0, p, p, 0])
                    h[0] += 1
                    h[2] = p
                    h[3] = max(h[3], c)
        for n in anim:
            if not vis[n]:
                continue
            P = parts[n]
            if P["lo"].y < -1e-4:
                floor[n] = min(floor.get(n, 0), P["lo"].y)
            e = extent.setdefault(n, [P["lo"].copy(), P["hi"].copy()])
            for i in range(3):
                e[0][i] = min(e[0][i], P["lo"][i])
                e[1][i] = max(e[1][i], P["hi"][i])
            for i, ax in enumerate("xyz"):
                if P["lo"][i] < FRAME[ax][0] or P["hi"][i] > FRAME[ax][1]:
                    far.setdefault(n, set()).add(ax)

    print("[check] solapes NUEVOS durante la animacion: %d pares" % len(hits))
    for (a, b), (n, p0, p1, c) in sorted(hits.items(), key=lambda kv: kv[1][1]):
        print("    %s <-> %s : %d pasos, p = %.4f .. %.4f, hasta %d pares de triangulos" % (a, b, n, p0, p1, c))
    print("[check] piezas bajo el suelo (y < 0): %s" % (
        ", ".join("%s (%.4f)" % kv for kv in floor.items()) or "ninguna"))
    print("[check] piezas fuera de la caja razonable: %s" % (
        ", ".join("%s (%s)" % (n, "".join(sorted(a))) for n, a in far.items()) or "ninguna"))
    if verbose:
        for n, (lo, hi) in extent.items():
            print("    %-12s x %.3f..%.3f  y %.3f..%.3f  z %.3f..%.3f" % (n, lo.x, hi.x, lo.y, hi.y, lo.z, hi.z))
    ok = not hits and not floor
    print("[check] RESULTADO: %s (%d pasos muestreados)" % ("OK, 0 solapes nuevos" if ok else "HAY PROBLEMAS", steps + 1))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
