"""
preview.py — renderiza un PNG de previsualizacion a partir de un GLB ya
exportado (asi se comprueba lo que realmente vera la web).

Uso:
    blender --background --factory-startup --python preview.py -- <modelo> <salida.png> [opciones]

    <modelo>   nombre en public/models sin extension (tower, laptop, ssd...)
Opciones:
    --explode        separa las piezas de la torre (vista explosionada)
    --closed         portatil con la tapa cerrada (rotacion X = 0)
    --uv             pinta la pantalla con sus UV (rojo = U, verde = V)
    --dir x,y,z      direccion desde la que mira la camara (ejes de Blender)
    --zoom f         acerca la camara
    --res n          resolucion en pixeles (por defecto 900)
    --hide A,B       oculta nodos por nombre
    --focus A,B      encuadra solo esos nodos (primer plano)
    --nofloor        sin suelo (para mirar desde abajo)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

from common import MODELS_DIR, render_to, reset_scene, setup_preview  # noqa: E402

# desplazamientos de la vista explosionada, en ejes de Blender (x, y, z)
# (en three.js: x, z, -y)
EXPLODE = {
    "SidePanel": (0.34, 0.0, 0.0),
    "CPUCooler": (0.20, 0.0, 0.0),
    "RAM_1": (0.22, 0.0, 0.0),
    "RAM_2": (0.18, 0.0, 0.0),
    "GPU": (0.20, 0.0, -0.06),
    "NewSSD": (0.12, 0.0, 0.0),
    "M2Screw": (0.16, 0.0, 0.0),
    "OldDisk": (0.22, 0.0, 0.0),
}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    model, out = argv[0], argv[1]
    opts = argv[2:]

    def opt(name, default=None):
        return opts[opts.index(name) + 1] if name in opts else default

    reset_scene()
    bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS_DIR, model + ".glb"))
    objs = list(bpy.context.scene.objects)

    for name in (opt("--hide", "") or "").split(","):
        ob = bpy.data.objects.get(name)
        if ob:
            for o in [ob] + list(ob.children_recursive):
                o.hide_render = True
                objs.remove(o)

    if "--explode" in opts:
        for name, off in EXPLODE.items():
            ob = bpy.data.objects.get(name)
            if ob:
                ob.location = ob.location + Vector(off)
        # las piezas que cuelgan de la placa no deben moverse dos veces: son hermanas, no hijas

    if "--closed" in opts:
        lid = bpy.data.objects.get("LaptopLid")
        lid.rotation_mode = "XYZ"
        lid.rotation_euler = (0, 0, 0)

    if "--uv" in opts:
        mat = bpy.data.materials.get("ScreenMat")
        nt = mat.node_tree
        out_node = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        em = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(tc.outputs["UV"], em.inputs["Color"])
        nt.links.new(em.outputs[0], out_node.inputs["Surface"])

    direction = tuple(float(v) for v in opt("--dir", "1,-1.25,0.7").split(","))
    focus = [bpy.data.objects[n] for n in (opt("--focus", "") or "").split(",") if n in bpy.data.objects]
    setup_preview(objs, direction=direction, res=int(opt("--res", "900")),
                  zoom=float(opt("--zoom", "1.0")), focus=focus or None,
                  floor="--nofloor" not in opts)
    render_to(out)


if __name__ == "__main__":
    main()
