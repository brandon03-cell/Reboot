"""
tienda_render.py — renderiza la tienda virtual (blender/tienda.blend) con Cycles.

    blender --background --factory-startup --python blender/scripts/tienda_render.py -- [opciones]

Opciones:
    --solo seq,final,pano     que renderizar (por defecto las tres cosas)
    --preview                 prueba rapida: media resolucion y pocas muestras, a blender/renders/tienda_tmp/preview
    --frames 1,60,144         solo esos frames de la secuencia (o un rango 40-60)
    --forzar                  vuelve a renderizar los frames que ya existen
    --calidad 78              calidad WebP de la secuencia
    --muestras N              muestras por pixel (por defecto 160 secuencia, 320 final, 256 panoramica)

Salida (contrato con la web):
    public/tienda/seq/f_0001.webp ... f_0144.webp, poster.webp, final_hd.webp, manifest.json
    public/tienda/pano/pano_8k.webp, pano_4k.webp, pano.json
Los PNG intermedios quedan en blender/renders/tienda_tmp (ignorado por git).
"""
import json
import math
import os
import subprocess
import sys
import time

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
BLENDER_DIR = os.path.dirname(AQUI)
PROYECTO = os.path.dirname(BLENDER_DIR)
BLEND = os.path.join(BLENDER_DIR, "tienda.blend")
TMP = os.path.join(BLENDER_DIR, "renders", "tienda_tmp")
RENDERS = os.path.join(BLENDER_DIR, "renders")
SEQ = os.path.join(PROYECTO, "public", "tienda", "seq")
PANO = os.path.join(PROYECTO, "public", "tienda", "pano")
ORDEN = ["t470", "e7470", "probook450", "mba2015", "aspire", "elitedesk800", "optiplex7050"]

PIL_CONVERTIR = r"""
import sys, json
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
trabajos = json.loads(sys.argv[1])
for t in trabajos:
    im = Image.open(t["src"]).convert("RGB")
    if t.get("size"):
        im = im.resize(tuple(t["size"]), Image.LANCZOS)
    if t["dst"].lower().endswith(".webp"):
        im.save(t["dst"], "WEBP", quality=t.get("q", 80), method=6)
    else:
        im.save(t["dst"], quality=t.get("q", 88))
"""

PIL_MARCAS = r"""
import sys, json
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
t = json.loads(sys.argv[1])
im = Image.open(t["src"]).convert("RGB")
if t.get("size"):
    im = im.resize(tuple(t["size"]), Image.LANCZOS)
d = ImageDraw.Draw(im)
W, H = im.size
r = max(6, W // 160)
try:
    f = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", max(12, W // 90))
except Exception:
    f = ImageFont.load_default()
for m in t["marcas"]:
    x, y = m["x"] * W, m["y"] * H
    d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 40, 200), width=max(2, r // 3))
    d.line([x - r * 2, y, x + r * 2, y], fill=(255, 40, 200), width=2)
    d.line([x, y - r * 2, x, y + r * 2], fill=(255, 40, 200), width=2)
    d.text((x + r + 4, y - r * 2), m["id"], font=f, fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0))
im.save(t["dst"], quality=90)
"""


def pil(codigo, datos):
    subprocess.check_call(["python", "-I", "-c", codigo, json.dumps(datos)])


def argumentos():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    op = {"solo": ["seq", "final", "pano"], "preview": False, "mini": False, "frames": None, "forzar": False, "calidad": 78,
          "muestras": None, "exposicion": None}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--solo":
            op["solo"] = argv[i + 1].split(",")
            i += 1
        elif a == "--preview":
            op["preview"] = True
        elif a == "--mini":
            op["mini"] = op["preview"] = True
        elif a == "--forzar":
            op["forzar"] = True
        elif a == "--frames":
            fr = []
            for trozo in argv[i + 1].split(","):
                if "-" in trozo:
                    a0, a1 = trozo.split("-")
                    fr += list(range(int(a0), int(a1) + 1))
                else:
                    fr.append(int(trozo))
            op["frames"] = fr
            i += 1
        elif a == "--calidad":
            op["calidad"] = int(argv[i + 1])
            i += 1
        elif a == "--muestras":
            op["muestras"] = int(argv[i + 1])
            i += 1
        elif a == "--exposicion":
            op["exposicion"] = float(argv[i + 1])
            i += 1
        i += 1
    return op


def gpu():
    """Cycles en la GPU: OptiX si existe, si no CUDA; si no hay GPU se queda en CPU."""
    esc = bpy.context.scene
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for tipo in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = tipo
            prefs.get_devices()
        except Exception:
            continue
        usados = []
        for d in prefs.devices:
            d.use = d.type == tipo
            if d.use:
                usados.append(d.name)
        if usados:
            esc.cycles.device = "GPU"
            for den in ("OPTIX", "OPENIMAGEDENOISE"):
                try:
                    esc.cycles.denoiser = den if tipo == "OPTIX" else "OPENIMAGEDENOISE"
                    break
                except Exception:
                    continue
            print("Cycles:", tipo, usados, "denoiser", esc.cycles.denoiser)
            return tipo
    esc.cycles.device = "CPU"
    print("Cycles: CPU")
    return "CPU"


def compositor(fuerza=0.16):
    """Resplandor suave (bloom) para el neon y las luces."""
    esc = bpy.context.scene
    try:
        ng = bpy.data.node_groups.new("ComposicionTienda", "CompositorNodeTree")
        ng.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl = ng.nodes.new("CompositorNodeRLayers")
        gl = ng.nodes.new("CompositorNodeGlare")
        out = ng.nodes.new("NodeGroupOutput")
        for tipo in ("Bloom", "Fog Glow"):
            try:
                gl.inputs["Type"].default_value = tipo
                break
            except Exception:
                continue
        gl.inputs["Threshold"].default_value = 3.0
        gl.inputs["Smoothness"].default_value = 0.4
        gl.inputs["Strength"].default_value = fuerza
        gl.inputs["Size"].default_value = 0.22
        gl.inputs["Saturation"].default_value = 1.0
        try:
            gl.inputs["Quality"].default_value = "High"
        except Exception:
            pass
        ng.links.new(rl.outputs["Image"], gl.inputs["Image"])
        ng.links.new(gl.outputs["Image"], out.inputs[0])
        esc.compositing_node_group = ng
        esc.render.use_compositing = True
        print("Compositor: glare", gl.inputs["Type"].default_value)
    except Exception as e:
        print("Compositor no disponible:", e)


def render_a(ruta, fmt="PNG"):
    esc = bpy.context.scene
    esc.render.image_settings.file_format = fmt
    if fmt == "PNG":
        esc.render.image_settings.color_mode = "RGB"
        esc.render.image_settings.color_depth = "8"
        esc.render.image_settings.compression = 15
    else:
        esc.render.image_settings.quality = 90
    esc.render.filepath = ruta
    t = time.time()
    bpy.ops.render.render(write_still=True)
    return time.time() - t


def hotspots_camara(cam):
    esc = bpy.context.scene
    out = []
    for ident in ORDEN:
        e = bpy.data.objects.get("HS_" + ident)
        if e is None:
            continue
        v = world_to_camera_view(esc, cam, e.matrix_world.translation)
        out.append({"id": ident, "x": round(v.x, 4), "y": round(1.0 - v.y, 4)})
    return out


def hotspots_pano(cam):
    """u, v normalizados (origen arriba a la izquierda) en la imagen equirectangular.
    El centro de la imagen (u = 0.5) es el eje -Z local de la camara; u crece hacia la derecha."""
    out = []
    inv = cam.matrix_world.inverted()
    for ident in ORDEN:
        e = bpy.data.objects.get("HS_" + ident)
        if e is None:
            continue
        d = (inv @ e.matrix_world.translation).normalized()
        lon = math.atan2(d.x, -d.z)
        lat = math.asin(max(-1.0, min(1.0, d.y)))
        out.append({"id": ident, "u": round(0.5 + lon / (2 * math.pi), 4), "v": round(0.5 - lat / math.pi, 4)})
    return out


def main():
    op = argumentos()
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    esc = bpy.context.scene
    gpu()
    compositor()
    if op["exposicion"] is not None:
        esc.view_settings.exposure = op["exposicion"]
    prev = op["preview"]
    cam = bpy.data.objects["CamRecorrido"]
    pano = bpy.data.objects["CamPano"]
    n = esc.frame_end
    os.makedirs(TMP, exist_ok=True)
    tiempos = {}

    # ------------------------------------------------------------ secuencia
    if "seq" in op["solo"]:
        esc.camera = cam
        esc.render.resolution_x, esc.render.resolution_y = ((400, 225) if op["mini"] else (800, 450)) if prev else (1600, 900)
        esc.cycles.samples = op["muestras"] or (40 if prev else 160)
        esc.cycles.adaptive_threshold = 0.05 if prev else 0.03
        carpeta = os.path.join(TMP, "preview" if prev else "seq")
        os.makedirs(carpeta, exist_ok=True)
        frames = op["frames"] or list(range(1, n + 1))
        t0 = time.time()
        for f in frames:
            dst = os.path.join(carpeta, f"f_{f:04d}.png")
            if os.path.exists(dst) and not op["forzar"] and not prev:
                continue
            esc.frame_set(f)
            dt = render_a(dst)
            print(f"FRAME {f} {dt:.1f}s")
        tiempos["seq"] = time.time() - t0
        if prev:
            pil(PIL_CONVERTIR, [{"src": os.path.join(carpeta, f"f_{f:04d}.png"),
                                 "dst": os.path.join(carpeta, f"f_{f:04d}.jpg"), "q": 88} for f in frames])
        elif all(os.path.exists(os.path.join(carpeta, f"f_{f:04d}.png")) for f in range(1, n + 1)):
            os.makedirs(SEQ, exist_ok=True)
            trabajos = [{"src": os.path.join(carpeta, f"f_{f:04d}.png"), "dst": os.path.join(SEQ, f"f_{f:04d}.webp"),
                         "q": op["calidad"]} for f in range(1, n + 1)]
            trabajos.append({"src": os.path.join(carpeta, "f_0001.png"), "dst": os.path.join(SEQ, "poster.webp"), "q": 84})
            pil(PIL_CONVERTIR, trabajos)
            total = sum(os.path.getsize(os.path.join(SEQ, f"f_{f:04d}.webp")) for f in range(1, n + 1))
            print(f"Secuencia WebP: {total / 1e6:.2f} MB")

    # ---------------------------------------------- frame final + hotspots
    if "final" in op["solo"]:
        esc.camera = cam
        esc.frame_set(n)
        bpy.context.view_layer.update()
        esc.render.resolution_x, esc.render.resolution_y = (1200, 675) if prev else (2400, 1350)
        esc.cycles.samples = op["muestras"] or (48 if prev else 320)
        esc.cycles.adaptive_threshold = 0.05 if prev else 0.015
        hs = hotspots_camara(cam)
        src = os.path.join(TMP, "final_preview.png" if prev else "final_hd.png")
        tiempos["final"] = render_a(src)
        dbg = os.path.join(TMP, "final_hotspots_preview.jpg") if prev else os.path.join(RENDERS, "tienda_final_hotspots_debug.png")
        pil(PIL_MARCAS, {"src": src, "dst": dbg, "marcas": [{"id": h["id"], "x": h["x"], "y": h["y"]} for h in hs]})
        if not prev:
            os.makedirs(SEQ, exist_ok=True)
            pil(PIL_CONVERTIR, [{"src": src, "dst": os.path.join(SEQ, "final_hd.webp"), "q": 86}])
            with open(os.path.join(SEQ, "manifest.json"), "w", encoding="utf8") as fjs:
                json.dump({"frames": n, "width": 1600, "height": 900, "pattern": "f_%04d.webp", "hotspots": hs}, fjs, indent=2)
        print("HOTSPOTS", json.dumps(hs))

    # ------------------------------------------------------------ panoramica
    if "pano" in op["solo"]:
        esc.camera = pano
        esc.frame_set(n)
        esc.render.resolution_x, esc.render.resolution_y = (2048, 1024) if prev else (8192, 4096)
        esc.cycles.samples = op["muestras"] or (40 if prev else 256)
        esc.cycles.adaptive_threshold = 0.05 if prev else 0.02
        hs = hotspots_pano(pano)
        src = os.path.join(TMP, "pano_preview.png" if prev else "pano_8k.png")
        tiempos["pano"] = render_a(src)
        dbg = os.path.join(TMP, "pano_hotspots_preview.jpg") if prev else os.path.join(RENDERS, "tienda_pano_hotspots_debug.jpg")
        pil(PIL_MARCAS, {"src": src, "dst": dbg, "size": [2048, 1024],
                         "marcas": [{"id": h["id"], "x": h["u"], "y": h["v"]} for h in hs]})
        if not prev:
            os.makedirs(PANO, exist_ok=True)
            pil(PIL_CONVERTIR, [{"src": src, "dst": os.path.join(PANO, "pano_8k.webp"), "q": 82},
                                {"src": src, "dst": os.path.join(PANO, "pano_4k.webp"), "q": 82, "size": [4096, 2048]}])
            with open(os.path.join(PANO, "pano.json"), "w", encoding="utf8") as fjs:
                json.dump({"hotspots": hs, "inicio": {"u": 0.47, "v": 0.55}}, fjs, indent=2)
        print("HOTSPOTS_PANO", json.dumps(hs))
    print("TIEMPOS", {k: round(v, 1) for k, v in tiempos.items()})


if __name__ == "__main__":
    main()
