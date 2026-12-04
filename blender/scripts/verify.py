"""
verify.py — reimporta cada GLB en una escena limpia y comprueba el contrato:
nombres de nodos, jerarquia, centro y tamano de cada pieza y tamano del archivo.

Uso:
    blender --background --factory-startup --python verify.py
    blender --background --factory-startup --python verify.py -- --markdown   (tablas para el README)

Las posiciones se imprimen en ejes de three.js / glTF (Y arriba, metros).
"""
import json
import math
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

from common import MODELS_DIR, reset_scene  # noqa: E402

# jerarquia que espera la web: archivo -> {nodo: padre}
CONTRACT = {
    "tower": {
        "Tower": None, "Case": "Tower", "SidePanel": "Tower", "FrontPanel": "Tower",
        "PowerButton": "FrontPanel", "Motherboard": "Tower", "CPUCooler": "Tower",
        "CoolerFan": "CPUCooler", "RAM_1": "Tower", "RAM_2": "Tower", "GPU": "Tower",
        "PSU": "Tower", "OldDisk": "Tower", "NewSSD": "Tower", "CaseFan": "Tower",
        "CaseFanBlades": "CaseFan", "Cables": "Tower", "ThermalPaste": "Tower", "M2Screw": "Tower",
        "FrontFan1": "Tower", "FrontFan2": "Tower",
    },
    "laptop": {
        "Laptop": None, "LaptopBase": "Laptop", "Keyboard": "LaptopBase", "LaptopLid": "Laptop",
        "Screen": "LaptopLid", "LaptopBattery": "Laptop",
    },
    "ssd": {"SSD": None},
    "nvme": {"NVMe": None},
    "ram": {"RAM": None},
    "fan": {"Fan": None, "FanBlades": "Fan"},
    "battery": {"Battery": None},
    "thermalpaste": {"ThermalPaste": None},
}
REQUIRED_MATERIALS = {"tower": ["PowerGlow"], "laptop": ["ScreenMat"]}


def read_gltf_json(path):
    """Lee el bloque JSON de un .glb (sin pasar por Blender)."""
    with open(path, "rb") as fh:
        fh.read(12)
        length, _ = struct.unpack("<I4s", fh.read(8))
        return json.loads(fh.read(length).decode("utf-8"))


def to_three(v):
    """Blender (x, y, z) -> three.js (x, z, -y)."""
    return (v.x, v.z, -v.y)


def bounds(ob):
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def main():
    markdown = "--markdown" in sys.argv
    all_ok = True
    for name, contract in CONTRACT.items():
        path = os.path.join(MODELS_DIR, name + ".glb")
        gltf = read_gltf_json(path)
        nodes = gltf["nodes"]
        parent_of = {}
        for i, nd in enumerate(nodes):
            for ch in nd.get("children", []):
                parent_of[ch] = i
        found = {nd["name"]: (nodes[parent_of[i]]["name"] if i in parent_of else None)
                 for i, nd in enumerate(nodes)}
        mats = [m["name"] for m in gltf.get("materials", [])]

        reset_scene()
        bpy.ops.import_scene.gltf(filepath=path)
        bpy.context.view_layer.update()

        size_kb = os.path.getsize(path) / 1024
        print("\n### `%s.glb` — %.0f KB\n" % (name, size_kb) if markdown
              else "\n=== %s.glb  (%.1f KB) ===" % (name, size_kb))
        if markdown:
            print("| Nodo | Padre | Origen (x, y, z) | Centro (x, y, z) | Tamano (x, y, z) |")
            print("|---|---|---|---|---|")
        for node_name, parent in found.items():
            ob = bpy.data.objects.get(node_name)
            org = to_three(ob.matrix_world.translation)
            if ob.type == "MESH":
                lo, hi = bounds(ob)
                c = to_three((lo + hi) / 2)
                s = hi - lo
                size = (s.x, s.z, s.y)
                ctxt = "%.4f, %.4f, %.4f" % c
                stxt = "%.4f, %.4f, %.4f" % size
            else:
                ctxt = stxt = "(vacio)"
            otxt = "%.4f, %.4f, %.4f" % org
            if markdown:
                print("| `%s` | %s | %s | %s | %s |" % (node_name, "`%s`" % parent if parent else "—",
                                                       otxt, ctxt, stxt))
            else:
                print("  %-14s padre=%-11s origen=(%s) centro=(%s) tam=(%s)"
                      % (node_name, parent, otxt, ctxt, stxt))

        # comprobacion del contrato
        problems = []
        for node_name, parent in contract.items():
            if node_name not in found:
                problems.append("falta el nodo %s" % node_name)
            elif found[node_name] != parent:
                problems.append("%s cuelga de %s y deberia colgar de %s" % (node_name, found[node_name], parent))
        for extra in set(found) - set(contract):
            problems.append("nodo inesperado %s" % extra)
        for m in REQUIRED_MATERIALS.get(name, []):
            if m not in mats:
                problems.append("falta el material %s" % m)
        if name == "laptop":
            lid = next(nd for nd in nodes if nd["name"] == "LaptopLid")
            q = lid.get("rotation", [0, 0, 0, 1])
            ang = math.degrees(2 * math.atan2(q[0], q[3]))
            print(("\n" if markdown else "  ") + "LaptopLid: cuaternion glTF = %s -> rotation.x = %.2f grados (%.4f rad); cerrada = 0"
                  % ([round(v, 5) for v in q], ang, math.radians(ang)))
            if abs(q[1]) > 1e-5 or abs(q[2]) > 1e-5:
                problems.append("la tapa no gira solo sobre X")
            scr = bpy.data.objects["Screen"].data
            uvs = [tuple(round(c, 3) for c in d.uv) for d in scr.uv_layers[0].data]
            print(("" if markdown else "  ") + "Screen: UV = %s" % sorted(set(uvs)))
        print(("\nMateriales: " if markdown else "  materiales: ") + ", ".join("`%s`" % m for m in mats))
        if problems:
            all_ok = False
            print("  !! CONTRATO ROTO: " + "; ".join(problems))
        else:
            print(("\n" if markdown else "  ") + "Contrato OK (%d nodos)." % len(found))
    print("\n[reboot] verificacion %s" % ("CORRECTA" if all_ok else "CON ERRORES"))


if __name__ == "__main__":
    main()
