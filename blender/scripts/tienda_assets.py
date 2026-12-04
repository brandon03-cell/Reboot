"""
tienda_assets.py — descarga los recursos CC0 de Poly Haven (y tres fuentes OFL)
que usa la tienda virtual. Se ejecuta con el Python del sistema, no con Blender:

    python blender/scripts/tienda_assets.py

Todo va a blender/assets/ (carpeta ignorada por git: pesa mucho y se puede
volver a bajar). Lo que ya existe no se descarga otra vez.
"""
import json
import os
import sys
import urllib.parse
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(AQUI), "assets")
API = "https://api.polyhaven.com"
UA = {"User-Agent": "tienda-assets-script/1.0"}

# id -> resolucion
HDRIS = {"cobblestone_street_night": "4k"}
TEXTURAS = {
    "oak_veneer_01": "2k",          # mesas, mostrador
    "plywood": "2k",                # banco de trabajo, baldas
    "concrete_floor_02": "2k",      # suelo de hormigon pulido
    "painted_plaster_wall": "2k",   # paredes
    "white_plaster_02": "2k",       # techo
    "brick_wall_10": "2k",          # fachada
    "concrete_pavement": "2k",      # acera
    "cobblestone_pavement": "2k",   # calzada
}
MODELOS = {
    "potted_plant_01": "2k", "potted_plant_02": "2k", "potted_plant_04": "2k",
    "steel_frame_shelves_01": "2k", "cardboard_box_01": "1k",
    "desk_lamp_arm_01": "1k", "modern_ceiling_lamp_01": "1k",
    "metal_stool_01": "1k", "screwdrivers_02": "1k", "pliers": "1k",
    "screwdriver": "1k", "retro_multimeter": "1k", "circuit_board": "1k",
    "standing_chalkboard_01": "1k", "wall_clock": "1k", "metal_tool_chest": "1k",
    "lubricant_spray": "1k", "classic_laptop": "1k", "stationery_supplies": "1k",
    "measuring_tape_01": "1k",
}
FUENTES = {
    "Archivo.ttf": "https://github.com/google/fonts/raw/main/ofl/archivo/Archivo%5Bwdth%2Cwght%5D.ttf",
    "JetBrainsMono.ttf": "https://github.com/google/fonts/raw/main/ofl/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf",
    "Caveat.ttf": "https://github.com/google/fonts/raw/main/ofl/caveat/Caveat%5Bwght%5D.ttf",
}
MAPAS_TEX = ("Diffuse", "Rough", "Displacement", "nor_gl")


def pedir(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def bajar(url, destino):
    if os.path.exists(destino) and os.path.getsize(destino) > 0:
        return False
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    datos = pedir(url)
    with open(destino + ".part", "wb") as f:
        f.write(datos)
    os.replace(destino + ".part", destino)
    print("  +", os.path.relpath(destino, ASSETS), f"({len(datos) // 1024} KB)")
    return True


def archivos(asset):
    return json.loads(pedir(f"{API}/files/{asset}").decode("utf8"))


def main():
    for nombre, url in FUENTES.items():
        try:
            bajar(url, os.path.join(ASSETS, "fonts", nombre))
        except Exception as e:  # las fuentes son opcionales (hay alternativa del sistema)
            print("  ! fuente", nombre, e)
    for a, res in HDRIS.items():
        print("hdri", a)
        f = archivos(a)["hdri"][res]["hdr"]
        bajar(f["url"], os.path.join(ASSETS, "hdri", f"{a}_{res}.hdr"))
    for a, res in TEXTURAS.items():
        print("textura", a)
        fs = archivos(a)
        for mapa in MAPAS_TEX:
            if mapa not in fs:
                continue
            f = fs[mapa][res]["jpg"]
            bajar(f["url"], os.path.join(ASSETS, "textures", a, f"{mapa}.jpg"))
    for a, res in MODELOS.items():
        print("modelo", a)
        g = archivos(a)["gltf"][res]["gltf"]
        base = os.path.join(ASSETS, "models", a)
        bajar(g["url"], os.path.join(base, a + ".gltf"))
        for rel, inc in g.get("include", {}).items():
            rel = urllib.parse.unquote(rel)
            if ".." in rel or os.path.isabs(rel):
                continue
            bajar(inc["url"], os.path.join(base, *rel.split("/")))
    print("Listo:", ASSETS)


if __name__ == "__main__":
    sys.exit(main())
