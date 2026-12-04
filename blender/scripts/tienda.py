"""
tienda.py — construye desde cero la tienda virtual de Reboot y guarda blender/tienda.blend.

    blender --background --factory-startup --python blender/scripts/tienda.py

Antes hay que tener los recursos:  python blender/scripts/tienda_assets.py
(las texturas propias de blender/assets/gen las genera este script llamando a
tienda_texturas.py con el Python del sistema si no existen).

Ejes de Blender: X = ancho (derecha vista desde la calle), Y = fondo (la calle esta
en Y < 0, la fachada en Y = 0, el taller al fondo), Z = arriba. Metros, escala real.
"""
import math
import os
import random
import subprocess
import sys
import warnings

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
BLENDER_DIR = os.path.dirname(AQUI)
PROYECTO = os.path.dirname(BLENDER_DIR)
ASSETS = os.path.join(BLENDER_DIR, "assets")
GEN = os.path.join(ASSETS, "gen")
MODELOS_WEB = os.path.join(PROYECTO, "public", "models")
SALIDA = os.path.join(BLENDER_DIR, "tienda.blend")

rnd = random.Random(7)
R = math.radians

# ------------------------------------------------------------------ medidas --
XW = 2.6            # media anchura interior
YD = 5.6            # fondo de la tienda
H = 3.0             # altura libre
YT = 7.7            # fondo del taller
XT = 0.5            # el taller ocupa X de -XW a XT
PUERTA = (-2.3, -1.35)      # hueco de la puerta en la fachada
VENT = (-1.05, 2.3)         # hueco del escaparate
VENT_Z = (0.5, 2.55)
ISLA_X = (-0.33, 0.63)
ISLA_Y = (1.5, 4.0)
ISLA_Z = 0.80
CONS_X = (2.05, XW)
CONS_Y = (0.75, 3.8)
CONS_Z = 0.90
FRAMES = 144

GREEN = (0.047, 1.0, 0.195)


# ================================================================= utilidades
def srgb(h):
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


def coleccion(nombre):
    c = bpy.data.collections.get(nombre)
    if c is None:
        c = bpy.data.collections.new(nombre)
        bpy.context.scene.collection.children.link(c)
    return c


COL = None


def usar(nombre):
    global COL
    COL = coleccion(nombre)


def enlazar(o):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    COL.objects.link(o)
    return o


def nuevo_material(nombre):
    m = bpy.data.materials.new(nombre)
    if m.node_tree is None:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (400, 0)
    return m, nt, out


def entrada(n, ident):
    return next(i for i in n.inputs if i.identifier == ident)


def salida(n, ident):
    return next(o for o in n.outputs if o.identifier == ident)


MATS = {}


def plano(nombre, color, metal=0.0, rough=0.5, var=0.06, bump=0.0, escala_ruido=18.0, coat=0.0, **extra):
    """Material liso con una ligera variacion de rugosidad para que no parezca plastico de CGI."""
    if nombre in MATS:
        return MATS[nombre]
    m, nt, out = nuevo_material(nombre)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = srgb(color) if isinstance(color, str) else color
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    for k, v in extra.items():
        b.inputs[k].default_value = v
    if var > 0 or bump > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = escala_ruido
        nz.inputs["Detail"].default_value = 6.0
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        if var > 0:
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["From Min"].default_value = 0.3
            mr.inputs["From Max"].default_value = 0.7
            mr.inputs["To Min"].default_value = max(0.02, rough - var)
            mr.inputs["To Max"].default_value = min(1.0, rough + var)
            nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
            nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
        if bump > 0:
            nz2 = nt.nodes.new("ShaderNodeTexNoise")
            nz2.inputs["Scale"].default_value = escala_ruido * 14
            nz2.inputs["Detail"].default_value = 3.0
            nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = bump
            bp.inputs["Distance"].default_value = 0.002
            nt.links.new(nz2.outputs["Fac"], bp.inputs["Height"])
            nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    MATS[nombre] = m
    return m


def imagen(ruta, datos=False):
    img = bpy.data.images.load(ruta, check_existing=True)
    if datos:
        img.colorspace_settings.name = "Non-Color"
    return img


def pbr(nombre, tex, tam=1.0, rot=0.0, tinte=None, sat=1.0, val=1.0, rmin=0.0, rmax=1.0, bump=0.25,
        macro=0.08, metal=0.0, coat=0.0, aplanar=None):
    """Material con texturas de Poly Haven proyectadas en caja sobre coordenadas de objeto
    (no hacen falta UV; 'tam' = metros que cubre una repeticion)."""
    if nombre in MATS:
        return MATS[nombre]
    carpeta = os.path.join(ASSETS, "textures", tex)
    m, nt, out = nuevo_material(nombre)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.08
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0 / tam,) * 3
    mp.inputs["Rotation"].default_value = (0, 0, rot)
    mp.inputs["Location"].default_value = (rnd.random(), rnd.random(), rnd.random())
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    def tex_nodo(archivo, datos):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = imagen(os.path.join(carpeta, archivo), datos)
        n.projection = "BOX"
        n.projection_blend = 0.15
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
        return n

    dif = tex_nodo("Diffuse.jpg", False)
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = sat
    hsv.inputs["Value"].default_value = val
    nt.links.new(dif.outputs["Color"], hsv.inputs["Color"])
    col = hsv.outputs["Color"]
    if tinte is not None:
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        entrada(mx, "Factor_Float").default_value = 1.0
        entrada(mx, "B_Color").default_value = srgb(tinte) if isinstance(tinte, str) else tinte
        nt.links.new(col, entrada(mx, "A_Color"))
        col = salida(mx, "Result_Color")
    if aplanar is not None:
        mxa = nt.nodes.new("ShaderNodeMix")
        mxa.data_type = "RGBA"
        entrada(mxa, "Factor_Float").default_value = aplanar[1]
        entrada(mxa, "B_Color").default_value = srgb(aplanar[0])
        nt.links.new(col, entrada(mxa, "A_Color"))
        col = salida(mxa, "Result_Color")
    if macro > 0:
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 0.9
        nz.inputs["Detail"].default_value = 4.0
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.3
        mr.inputs["From Max"].default_value = 0.7
        mr.inputs["To Min"].default_value = 1.0 - macro
        mr.inputs["To Max"].default_value = 1.0 + macro * 0.4
        nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
        mx2 = nt.nodes.new("ShaderNodeMix")
        mx2.data_type = "RGBA"
        mx2.blend_type = "MULTIPLY"
        entrada(mx2, "Factor_Float").default_value = 1.0
        nt.links.new(col, entrada(mx2, "A_Color"))
        nt.links.new(mr.outputs["Result"], entrada(mx2, "B_Color"))
        col = salida(mx2, "Result_Color")
    nt.links.new(col, b.inputs["Base Color"])
    rg = tex_nodo("Rough.jpg", True)
    mr2 = nt.nodes.new("ShaderNodeMapRange")
    mr2.inputs["To Min"].default_value = rmin
    mr2.inputs["To Max"].default_value = rmax
    nt.links.new(rg.outputs["Color"], mr2.inputs["Value"])
    nt.links.new(mr2.outputs["Result"], b.inputs["Roughness"])
    if bump > 0:
        dp = tex_nodo("Displacement.jpg", True)
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.01
        nt.links.new(dp.outputs["Color"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    MATS[nombre] = m
    return m


def mat_imagen(nombre, ruta, emision=0.0, rough=0.6, coat=0.0, alfa=False, color_alfa=None, brillo=1.0):
    """Material con una imagen por UV (pantallas, etiquetas, carteles)."""
    if nombre in MATS:
        return MATS[nombre]
    m, nt, out = nuevo_material(nombre)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = imagen(ruta)
    t.extension = "EXTEND"
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.04
    if emision > 0:
        b.inputs["Base Color"].default_value = (0.004, 0.004, 0.004, 1)
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emision
    else:
        if brillo != 1.0:
            hsv = nt.nodes.new("ShaderNodeHueSaturation")
            hsv.inputs["Value"].default_value = brillo
            nt.links.new(t.outputs["Color"], hsv.inputs["Color"])
            nt.links.new(hsv.outputs["Color"], b.inputs["Base Color"])
        else:
            nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if alfa:
        nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    MATS[nombre] = m
    return m


def mat_vidrio(nombre="Vidrio", color=(1, 1, 1, 1), rough=0.0):
    """Vidrio arquitectonico: refleja y refracta, pero deja pasar la luz en los rayos de sombra."""
    if nombre in MATS:
        return MATS[nombre]
    m, nt, out = nuevo_material(nombre)
    g = nt.nodes.new("ShaderNodeBsdfGlass")
    g.inputs["Color"].default_value = color
    g.inputs["Roughness"].default_value = rough
    g.inputs["IOR"].default_value = 1.5
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.93, 0.95, 0.94, 1)
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mt = nt.nodes.new("ShaderNodeMath")
    mt.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Shadow Ray"], mt.inputs[0])
    nt.links.new(lp.outputs["Is Diffuse Ray"], mt.inputs[1])
    nt.links.new(mt.outputs[0], mx.inputs["Fac"])
    nt.links.new(g.outputs["BSDF"], mx.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    MATS[nombre] = m
    return m


def mat_emision(nombre, color, fuerza):
    if nombre in MATS:
        return MATS[nombre]
    m, nt, out = nuevo_material(nombre)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = color if len(color) == 4 else (*color, 1)
    e.inputs["Strength"].default_value = fuerza
    nt.links.new(e.outputs["Emission"], out.inputs["Surface"])
    MATS[nombre] = m
    return m


# ------------------------------------------------------------------ mallas ---
def _terminar(bm, nombre, mat, loc=(0, 0, 0), rot=(0, 0, 0), suave=True):
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    if suave:
        for p in me.polygons:
            p.use_smooth = True
        try:
            me.set_sharp_from_angle(angle=R(40))
        except Exception:
            pass
    o = bpy.data.objects.new(nombre, me)
    if mat is not None:
        me.materials.append(mat)
    o.location = loc
    o.rotation_euler = rot
    return enlazar(o)


def caja(nombre, x, y, z, mat, bisel=0.002, segs=2):
    """Caja por limites (x0,x1),(y0,y1),(z0,z1) con todas las aristas biseladas."""
    sx, sy, sz = x[1] - x[0], y[1] - y[0], z[1] - z[0]
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    b = min(bisel, 0.3 * min(sx, sy, sz))
    if b > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=segs, profile=0.5, affect="EDGES")
    return _terminar(bm, nombre, mat, ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2))


def caja_c(nombre, centro, tam, mat, bisel=0.002, rot=(0, 0, 0), segs=2):
    o = caja(nombre, (-tam[0] / 2, tam[0] / 2), (-tam[1] / 2, tam[1] / 2), (-tam[2] / 2, tam[2] / 2), mat, bisel, segs)
    o.location = centro
    o.rotation_euler = rot
    return o


def rcaja(nombre, tam, mat, r=0.006, bisel=0.0015, segs=6):
    """Caja de esquinas verticales redondeadas (carcasas). Origen en el centro de la base."""
    sx, sy, sz = tam
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, sz / 2), verts=bm.verts)
    vert = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > sz * 0.5]
    bmesh.ops.bevel(bm, geom=vert, offset=min(r, 0.45 * min(sx, sy)), segments=segs, profile=0.5, affect="EDGES")
    if bisel > 0:
        borde = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6
                 and (abs(e.verts[0].co.z) < 1e-6 or abs(e.verts[0].co.z - sz) < 1e-6)
                 and len(e.link_faces) == 2
                 and abs(e.link_faces[0].normal.z - e.link_faces[1].normal.z) > 0.5]
        bmesh.ops.bevel(bm, geom=borde, offset=min(bisel, sz * 0.3), segments=2, profile=0.5, affect="EDGES")
    return _terminar(bm, nombre, mat)


def cilindro(nombre, r, alto, mat, loc=(0, 0, 0), rot=(0, 0, 0), segs=32, r2=None, bisel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r,
                          radius2=r if r2 is None else r2, depth=alto)
    if bisel > 0:
        bordes = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-7]
        bmesh.ops.bevel(bm, geom=bordes, offset=bisel, segments=2, profile=0.5, affect="EDGES")
    return _terminar(bm, nombre, mat, loc, rot)


def lamina(nombre, ancho, alto, mat, loc=(0, 0, 0), rot=(0, 0, 0), grosor=0.0):
    """Rectangulo vertical en el plano XZ mirando a -Y, con UV 0..1. Origen en el centro."""
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in ((-ancho / 2, 0, -alto / 2), (ancho / 2, 0, -alto / 2),
                                    (ancho / 2, 0, alto / 2), (-ancho / 2, 0, alto / 2))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new("UVMap")
    for lp, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uv].uv = c
    bm.normal_update()
    o = _terminar(bm, nombre, mat, loc, rot, suave=False)
    if grosor > 0:
        md = o.modifiers.new("Grosor", "SOLIDIFY")
        md.thickness = grosor
        md.offset = -1
    return o


def vacio(nombre, loc=(0, 0, 0)):
    e = bpy.data.objects.new(nombre, None)
    e.empty_display_size = 0.05
    e.location = loc
    return enlazar(e)


def agrupar(objs, nombre, loc=(0, 0, 0), rotz=0.0, escala=1.0):
    """Cuelga de un vacio los objetos sin padre y coloca el conjunto."""
    raiz = vacio(nombre)
    for o in objs:
        if o.parent is None and o is not raiz:
            o.parent = raiz
    raiz.location = loc
    raiz.rotation_euler = (0, 0, rotz)
    raiz.scale = (escala,) * 3
    return raiz


def hijos_rec(o):
    out = [o]
    for c in o.children:
        out.extend(hijos_rec(c))
    return out


def caja_mundo(objs):
    bpy.context.view_layer.update()
    mn = Vector((1e9,) * 3)
    mx = Vector((-1e9,) * 3)
    for o in objs:
        if o.type != "MESH":
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
    return mn, mx


# ------------------------------------------------------------- importacion ---
def importar(ruta):
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=ruta)
    nuevos = [o for o in bpy.data.objects if o not in antes]
    for o in nuevos:
        enlazar(o)
    return nuevos


PH = {}


def ph(nombre, loc=(0, 0, 0), rotz=0.0, escala=1.0, rot=None):
    """Modelo de Poly Haven. El primero se importa; los siguientes comparten malla."""
    if nombre not in PH:
        objs = importar(os.path.join(ASSETS, "models", nombre, nombre + ".gltf"))
        PH[nombre] = objs
    else:
        mapa = {}
        for o in PH[nombre]:
            c = o.copy()
            mapa[o] = c
            enlazar(c)
        for o, c in mapa.items():
            c.parent = mapa.get(o.parent)
        objs = list(mapa.values())
    raiz = agrupar(objs, nombre + "_grp", loc, rotz, escala)
    if rot is not None:
        raiz.rotation_euler = rot
    return raiz


CANON = {}


def canon(mat):
    base = mat.name.split(".")[0]
    if base not in CANON:
        CANON[base] = mat
        b = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b and base == "BrandGreen":
            b.inputs["Emission Strength"].default_value = 0.0
        if b and base == "PowerGlow":
            b.inputs["Emission Strength"].default_value = 1.2
    return CANON[base]


def glb_web(nombre, loc=(0, 0, 0), rot=(0, 0, 0), quitar=()):
    """Modelo propio de public/models (torre, piezas). Unifica los materiales repetidos."""
    objs = importar(os.path.join(MODELOS_WEB, nombre + ".glb"))
    vivos = []
    for o in objs:
        if o.name.split(".")[0] in quitar:
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        vivos.append(o)
        if o.type == "MESH":
            for s in o.material_slots:
                if s.material:
                    s.material = canon(s.material)
    for o in vivos:
        if o.rotation_mode == "QUATERNION" and o.parent is None:
            o.rotation_mode = "XYZ"
    g = agrupar(vivos, nombre + "_grp", loc)
    g.rotation_euler = rot
    return g


# -------------------------------------------------------------------- luces --
def apuntar(o, destino):
    d = Vector(destino) - Vector(o.location)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


LUZ = 0.33           # factor global de potencia de las luces (exposicion de la escena)
CALIDO = (1.0, 0.80, 0.60)
MUY_CALIDO = (1.0, 0.70, 0.45)
NEUTRO = (1.0, 0.92, 0.82)


def foco(nombre, loc, destino, vatios, angulo=50, mezcla=0.5, color=CALIDO, radio=0.03):
    l = bpy.data.lights.new(nombre, "SPOT")
    l.energy = vatios * LUZ
    l.spot_size = R(angulo)
    l.spot_blend = mezcla
    l.color = color
    l.shadow_soft_size = radio
    o = bpy.data.objects.new(nombre, l)
    o.location = loc
    enlazar(o)
    apuntar(o, destino)
    return o


def luz_area(nombre, loc, destino, tam, vatios, color=NEUTRO, spread=None):
    l = bpy.data.lights.new(nombre, "AREA")
    l.shape = "RECTANGLE"
    l.size, l.size_y = tam
    l.energy = vatios * LUZ
    l.color = color
    if spread is not None:
        l.spread = R(spread)
    o = bpy.data.objects.new(nombre, l)
    o.location = loc
    enlazar(o)
    apuntar(o, destino)
    return o


def luz_punto(nombre, loc, vatios, color=CALIDO, radio=0.05):
    l = bpy.data.lights.new(nombre, "POINT")
    l.energy = vatios * LUZ
    l.color = color
    l.shadow_soft_size = radio
    o = bpy.data.objects.new(nombre, l)
    o.location = loc
    return enlazar(o)


# ================================================================ materiales
def materiales():
    M = {}
    M["suelo"] = pbr("SueloHormigon", "concrete_floor_02", tam=3.2, sat=0.3, val=1.0, tinte="#d6d2c8",
                     rmin=0.10, rmax=0.38, bump=0.05, macro=0.10, coat=0.25, aplanar=("#8a8781", 0.5))
    M["pared"] = pbr("ParedGreige", "painted_plaster_wall", tam=2.2, sat=0.5, val=1.25, tinte="#f1ebe0",
                     rmin=0.55, rmax=0.9, bump=0.12, macro=0.03)
    M["pared_oscura"] = pbr("ParedOscura", "painted_plaster_wall", tam=2.2, sat=0.3, val=1.0, tinte="#27332d",
                            rmin=0.5, rmax=0.85, bump=0.12, macro=0.05)
    M["techo"] = pbr("Techo", "white_plaster_02", tam=2.5, sat=0.3, val=1.0, rmin=0.7, rmax=0.95,
                     bump=0.08, macro=0.02, aplanar=("#efece5", 0.85))
    M["roble"] = pbr("Roble", "oak_veneer_01", tam=1.4, rot=R(90), sat=0.92, val=0.95, rmin=0.28, rmax=0.55,
                     bump=0.05, macro=0.06)
    M["roble_x"] = pbr("RobleX", "oak_veneer_01", tam=1.4, rot=0.0, sat=0.92, val=0.95, rmin=0.28, rmax=0.55,
                       bump=0.05, macro=0.06)
    M["roble_v"] = pbr("RobleVertical", "oak_veneer_01", tam=1.2, rot=0.0, sat=0.9, val=0.9, rmin=0.3, rmax=0.6,
                       bump=0.05, macro=0.08)
    M["contrachapado"] = pbr("Contrachapado", "plywood", tam=1.3, sat=0.85, val=1.0, rmin=0.4, rmax=0.75, bump=0.06)
    M["ladrillo"] = pbr("Ladrillo", "brick_wall_10", tam=1.7, sat=0.9, val=0.9, rmin=0.6, rmax=1.0, bump=0.9, macro=0.1)
    M["acera"] = pbr("Acera", "concrete_pavement", tam=2.4, sat=0.7, val=0.75, rmin=0.45, rmax=0.9, bump=0.5, macro=0.1)
    M["calzada"] = pbr("Calzada", "cobblestone_pavement", tam=2.2, sat=0.8, val=0.7, rmin=0.3, rmax=0.8, bump=1.0,
                       macro=0.1)
    M["acero"] = plano("AceroNegro", "#101113", metal=0.85, rough=0.42, var=0.10)
    M["negro_mate"] = plano("NegroMate", "#0c0d0e", rough=0.55, var=0.08)
    M["madera_negra"] = plano("EscaparateNegro", "#111614", rough=0.36, var=0.05, bump=0.015, escala_ruido=5.0)
    M["blanco"] = plano("BlancoMate", "#e9e6df", rough=0.6)
    M["zocalo"] = plano("Zocalo", "#16191a", rough=0.45, var=0.08)
    M["plast_negro"] = plano("PlasticoNegro", "#141517", rough=0.42, var=0.08)
    M["plast_gris"] = plano("PlasticoGris", "#2a2c30", rough=0.5, var=0.06)
    M["goma"] = plano("Goma", "#080808", rough=0.9, var=0.0)
    M["cromo"] = plano("AceroPulido", "#c9ccd0", metal=1.0, rough=0.22, var=0.06)
    M["papel"] = plano("PapelBlanco", "#efece4", rough=0.8, var=0.0)
    M["carton"] = plano("CartonKraft", "#b08a5c", rough=0.85, var=0.05, bump=0.2, escala_ruido=30)
    M["caja_blanca"] = plano("CajaBlanca", "#e4e2dc", rough=0.55, var=0.05)
    M["caja_negra"] = plano("CajaNegra", "#17191a", rough=0.5, var=0.05)
    M["verde_mate"] = plano("VerdeMarca", "#2fd568", rough=0.5, var=0.04)
    M["felpudo"] = plano("Felpudo", "#3d3226", rough=1.0, var=0.0, bump=1.0, escala_ruido=40)
    M["piedra"] = plano("EncimeraNegra", "#1a1c1d", rough=0.28, var=0.10, coat=0.3)
    M["vidrio"] = mat_vidrio()
    M["neon"] = mat_emision("Neon", (0.16, 1.0, 0.30, 1), 9.0)
    M["led_blanco"] = mat_emision("LedCalido", (1.0, 0.82, 0.62, 1), 12.0)
    M["led_verde"] = mat_emision("LedVerde", (0.1, 1.0, 0.3, 1), 2.0)
    M["acrilico"] = plano("Acrilico", "#ffffff", rough=0.03, var=0.0, **{"Transmission Weight": 1.0, "IOR": 1.49})
    M["usb_azul"] = plano("USBAzul", "#1d4fae", rough=0.4, var=0.0)
    M["rojo"] = plano("RojoPunto", "#c8161d", rough=0.55, var=0.0)
    return M


def mat_pantalla(nombre_img, fuerza=1.0):
    return mat_imagen("Pantalla_" + nombre_img, os.path.join(GEN, nombre_img + ".png"), emision=fuerza, rough=0.22)


# ================================================================== aparatos
VARIANTES = {
    # escala (x, y, z) del portatil generico de 14" y materiales de la carcasa
    "t470":      dict(escala=(1.03, 1.03, 1.22), shell=("#1b1c1e", 0.0, 0.62), keys="#141516", pad=("#202123", 0.0, 0.5),
                      bezel="#0a0a0b", punto=True),
    "e7470":     dict(escala=(1.02, 1.0, 1.08), shell=("#2c2e32", 0.35, 0.5), keys="#151618", pad=("#26282b", 0.2, 0.4),
                      bezel="#0a0a0b"),
    "probook450": dict(escala=(1.16, 1.17, 1.12), shell=("#b4b7bb", 0.9, 0.38), keys="#1b1c1f", pad=("#a6a9ad", 0.9, 0.3),
                       bezel="#0b0b0c"),
    "aspire":    dict(escala=(1.17, 1.15, 1.55), shell=("#35312e", 0.0, 0.48), keys="#121213", pad=("#2d2a28", 0.0, 0.4),
                      bezel="#0c0c0d"),
    "mba2015":   dict(escala=(1.0, 1.01, 0.82), shell=("#cfd1d4", 1.0, 0.30), keys="#101112", pad=("#c2c4c7", 1.0, 0.2),
                      bezel="#c6c8cb", bezel_metal=1.0),
}


def portatil(ident, variante, loc, yaw, pantalla=None, abierto=105.0):
    """Portatil a partir de public/models/laptop.glb, reescalado y repintado segun la variante.
    El frente del modelo mira a -Y; 'yaw' gira alrededor de Z."""
    v = VARIANTES[variante]
    objs = importar(os.path.join(MODELOS_WEB, "laptop.glb"))
    por = {o.name.split(".")[0]: o for o in objs}
    raiz = por["Laptop"]
    sx, sy, sz = v["escala"]
    for o in objs:
        if o.type == "MESH":
            for vt in o.data.vertices:
                vt.co = Vector((vt.co.x * sx, vt.co.y * sy, vt.co.z * sz))
        if o is not raiz:
            o.location = Vector((o.location.x * sx, o.location.y * sy, o.location.z * sz))
    sh = plano("Carcasa_" + variante, v["shell"][0], metal=v["shell"][1], rough=v["shell"][2], var=0.05,
               bump=0.03 if v["shell"][1] < 0.5 else 0.0, escala_ruido=40)
    reemplazo = {
        "LaptopShell": sh,
        "KeyCap": plano("Teclas_" + variante, v["keys"], rough=0.5, var=0.05),
        "Trackpad": plano("Trackpad_" + variante, v["pad"][0], metal=v["pad"][1], rough=v["pad"][2], var=0.03),
        "Bezel": plano("Marco_" + variante, v["bezel"], metal=v.get("bezel_metal", 0.0), rough=0.4, var=0.03),
    }
    for o in objs:
        if o.type != "MESH":
            continue
        for s in o.material_slots:
            base = s.material.name.split(".")[0]
            if base in reemplazo:
                s.material = reemplazo[base]
            elif base == "ScreenMat":
                s.material = mat_pantalla(pantalla) if pantalla else plano("PantallaApagada", "#050607", rough=0.15, var=0.0)
            else:
                s.material = canon(s.material)
    tapa = por["LaptopLid"]
    a0 = tapa.rotation_quaternion.to_euler().x
    tapa.rotation_mode = "XYZ"
    tapa.rotation_euler = (a0 * abierto / 105.0, 0, 0)
    if v.get("punto"):
        p = cilindro("PuntoRojo", 0.0034, 0.0022, MATS["RojoPunto"], loc=(-0.005 * sx, 0.019 * sy, 0.0163 * sz), segs=16,
                     bisel=0.0006)
        p.parent = raiz
        for i in range(3):
            b = caja_c("BotonPad", ((-0.039 + i * 0.039) * sx, -0.0245 * sy, 0.0161 * sz), (0.036, 0.008, 0.0012),
                       reemplazo["KeyCap"], 0.0004)
            b.parent = raiz
            if i != 1:
                r = caja_c("RayaRoja", ((-0.039 + i * 0.039) * sx, -0.0212 * sy, 0.0166 * sz), (0.03, 0.0008, 0.0004),
                           MATS["RojoPunto"], 0.0)
                r.parent = raiz
    raiz.location = loc
    raiz.rotation_mode = "XYZ"
    raiz.rotation_euler = (0, 0, yaw)
    return raiz


def monitor(nombre, pantalla, M):
    """Monitor generico de 21,5". Frente hacia -Y, apoyado en z = 0."""
    piezas = []
    cuerpo = rcaja(nombre + "_cuerpo", (0.512, 0.03, 0.31), M["plast_negro"], r=0.004, bisel=0.002)
    cuerpo.location = (0, 0, 0.105)
    piezas.append(cuerpo)
    tras = rcaja(nombre + "_tras", (0.30, 0.03, 0.2), M["plast_negro"], r=0.01, bisel=0.008)
    tras.location = (0, 0.025, 0.155)
    piezas.append(tras)
    piezas.append(lamina(nombre + "_panel", 0.478, 0.269, mat_pantalla(pantalla, 0.95), loc=(0, -0.0153, 0.270)))
    piezas.append(caja_c(nombre + "_cuello", (0, 0.035, 0.11), (0.06, 0.022, 0.2), M["plast_negro"], 0.004))
    base = rcaja(nombre + "_base", (0.24, 0.18, 0.012), M["plast_negro"], r=0.02, bisel=0.003)
    base.location = (0, 0.02, 0)
    piezas.append(base)
    piezas.append(caja_c(nombre + "_led", (0.225, -0.0152, 0.112), (0.006, 0.001, 0.002), M["led_verde"], 0.0))
    return agrupar(piezas, nombre)


def teclado(nombre, M):
    piezas = [rcaja(nombre + "_base", (0.44, 0.135, 0.012), M["plast_negro"], r=0.008, bisel=0.002)]
    bm = bmesh.new()
    for fila in range(6):
        x = -0.207
        n = 0
        while x < 0.2:
            w = 0.0165 if not (fila == 5 and n == 3) else 0.1
            if fila == 5 and x + w > 0.207:
                break
            res = bmesh.ops.create_cube(bm, size=1.0)
            vs = res["verts"]
            bmesh.ops.scale(bm, vec=(w, 0.0165, 0.006), verts=vs)
            for vt in vs:
                if vt.co.z > 0:
                    vt.co.x *= 0.86
                    vt.co.y *= 0.86
            bmesh.ops.translate(bm, vec=(x + w / 2, 0.05 - fila * 0.0195, 0.015), verts=vs)
            x += w + 0.003
            n += 1
    piezas.append(_terminar(bm, nombre + "_teclas", M["plast_gris"], suave=False))
    return agrupar(piezas, nombre)


def raton(nombre, M):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1.0)
    bmesh.ops.scale(bm, vec=(0.03, 0.052, 0.034), verts=bm.verts)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, -0.012),
                           plane_no=(0, 0, -1), clear_outer=True)
    bmesh.ops.translate(bm, vec=(0, 0, 0.012), verts=bm.verts)
    o = _terminar(bm, nombre, M["plast_negro"])
    return o


def puertos_frontales(prefijo, M, x0, z, ancho_usb=0.013, n=2, y=0.0):
    out = []
    for i in range(n):
        out.append(caja_c(f"{prefijo}_usb{i}", (x0 + i * 0.019, y, z), (ancho_usb, 0.002, 0.0055), M["goma"], 0.0003))
        out.append(caja_c(f"{prefijo}_usbl{i}", (x0 + i * 0.019, y - 0.0003, z + 0.0008), (0.011, 0.002, 0.0018),
                          M["usb_azul"], 0.0))
    return out


def rejilla(prefijo, M, x0, x1, z0, z1, y, paso=0.0052, r=0.0019):
    """Rejilla de agujeros al tresbolillo (una sola malla)."""
    bm = bmesh.new()
    fila = 0
    z = z0
    while z <= z1 + 1e-6:
        x = x0 + (paso / 2 if fila % 2 else 0)
        while x <= x1 + 1e-6:
            res = bmesh.ops.create_circle(bm, cap_ends=True, segments=6, radius=r)
            bmesh.ops.rotate(bm, verts=res["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(R(90), 3, "X"))
            bmesh.ops.translate(bm, verts=res["verts"], vec=(x, y, z))
            x += paso
        z += paso * 0.866
        fila += 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _terminar(bm, prefijo + "_rejilla", M["goma"], suave=False)


def mini_pc(nombre, M):
    """Mini PC de 1 litro (177 x 175 x 34 mm). Frente hacia -Y, tumbado en z = 0."""
    negro = plano("MiniPCNegro", "#17181a", metal=0.3, rough=0.42, var=0.07)
    p = [rcaja(nombre + "_cuerpo", (0.177, 0.175, 0.034), negro, r=0.005, bisel=0.0012)]
    yf = -0.0876
    p.append(caja_c(nombre + "_frente", (0, yf + 0.0002, 0.017), (0.171, 0.001, 0.029), M["plast_negro"], 0.0003))
    p.append(rejilla(nombre, M, -0.078, -0.012, 0.007, 0.027, yf - 0.0004))
    p += puertos_frontales(nombre, M, 0.006, 0.012, y=yf - 0.0003)
    p.append(caja_c(nombre + "_usbc", (0.047, yf - 0.0003, 0.012), (0.008, 0.002, 0.003), M["goma"], 0.0008))
    for i in range(2):
        p.append(cilindro(f"{nombre}_jack{i}", 0.0025, 0.002, M["goma"], loc=(0.008 + i * 0.012, yf - 0.0003, 0.023),
                          rot=(R(90), 0, 0), segs=12))
    p.append(cilindro(nombre + "_boton", 0.0055, 0.002, M["cromo"], loc=(0.07, yf - 0.0006, 0.017), rot=(R(90), 0, 0),
                      segs=20, bisel=0.0004))
    p.append(cilindro(nombre + "_led", 0.0018, 0.0022, M["led_blanco"], loc=(0.07, yf - 0.0008, 0.017), rot=(R(90), 0, 0),
                      segs=10))
    p.append(caja_c(nombre + "_linea", (0, 0, 0.0341), (0.172, 0.0012, 0.0003), M["goma"], 0.0))
    p.append(caja_c(nombre + "_pegatina", (0.055, 0.05, 0.0342), (0.036, 0.018, 0.0003), M["verde_mate"], 0.0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(cilindro(f"{nombre}_pata", 0.007, 0.002, M["goma"], loc=(sx * 0.07, sy * 0.07, -0.0005), segs=12))
    return agrupar(p, nombre)


def sff_pc(nombre, M):
    """Sobremesa SFF (93 x 292 x 290 mm) de pie. Frente hacia -Y, apoyado en z = 0."""
    negro = plano("SFFNegro", "#1a1b1d", metal=0.25, rough=0.45, var=0.09)
    p = [rcaja(nombre + "_cuerpo", (0.093, 0.292, 0.290), negro, r=0.004, bisel=0.0015)]
    yf = -0.1462
    p.append(caja_c(nombre + "_frente", (0, yf + 0.0003, 0.145), (0.087, 0.0012, 0.282), M["plast_negro"], 0.0003))
    p.append(rejilla(nombre, M, -0.036, 0.036, 0.012, 0.175, yf - 0.0005, paso=0.0062, r=0.0024))
    p.append(caja_c(nombre + "_optica", (0, yf - 0.0004, 0.262), (0.013, 0.0015, 0.045), M["plast_gris"], 0.0005))
    p.append(caja_c(nombre + "_ranura", (0.0, yf - 0.0008, 0.262), (0.0015, 0.001, 0.04), M["goma"], 0.0))
    for i in range(2):
        p.append(caja_c(f"{nombre}_usb{i}", (-0.02 + i * 0.04, yf - 0.0004, 0.205), (0.0055, 0.002, 0.013), M["goma"], 0.0003))
        p.append(caja_c(f"{nombre}_usbl{i}", (-0.0192 + i * 0.04, yf - 0.0007, 0.205), (0.0018, 0.002, 0.011), M["usb_azul"], 0.0))
    p.append(cilindro(nombre + "_jack", 0.0025, 0.002, M["goma"], loc=(0, yf - 0.0004, 0.199), rot=(R(90), 0, 0), segs=12))
    p.append(cilindro(nombre + "_boton", 0.007, 0.0025, M["cromo"], loc=(0.0, yf - 0.0008, 0.225), rot=(R(90), 0, 0),
                      segs=20, bisel=0.0005))
    p.append(cilindro(nombre + "_led", 0.0022, 0.0028, M["led_blanco"], loc=(0.0, yf - 0.001, 0.225), rot=(R(90), 0, 0),
                      segs=10))
    p.append(caja_c(nombre + "_junta", (0.0468, 0.0, 0.145), (0.0004, 0.286, 0.0012), M["goma"], 0.0))
    p.append(caja_c(nombre + "_pegatina", (0.0468, -0.09, 0.25), (0.0004, 0.04, 0.02), M["verde_mate"], 0.0))
    for sy in (-1, 1):
        p.append(caja_c(f"{nombre}_pata", (0, sy * 0.11, -0.001), (0.085, 0.02, 0.004), M["goma"], 0.001))
    return agrupar(p, nombre)


def etiqueta(nombre, img, loc, yaw, ancho=0.21, alto=0.148, inclinacion=16):
    """Tarjeta de precio plegada en tienda de campana (A5 apaisado). La cara impresa mira a -Y antes del giro."""
    mat = mat_imagen("Etiqueta_" + img, os.path.join(GEN, img + ".png"), rough=0.7)
    t = math.tan(R(inclinacion))
    bm = bmesh.new()
    w = ancho / 2
    d = alto * math.sin(R(inclinacion))
    h = alto * math.cos(R(inclinacion))
    a, b = bm.verts.new((-w, -d, 0)), bm.verts.new((w, -d, 0))
    c, e = bm.verts.new((w, 0, h)), bm.verts.new((-w, 0, h))
    f, g = bm.verts.new((w, d, 0)), bm.verts.new((-w, d, 0))
    f1 = bm.faces.new((a, b, c, e))
    f2 = bm.faces.new((e, c, f, g))
    uv = bm.loops.layers.uv.new("UVMap")
    for lp, co in zip(f1.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uv].uv = co
    for lp in f2.loops:
        lp[uv].uv = (0.006, 0.006)
    bm.normal_update()
    o = _terminar(bm, nombre, mat, loc, (0, 0, yaw), suave=False)
    md = o.modifiers.new("Grosor", "SOLIDIFY")
    md.thickness = 0.0006
    md.offset = -1
    _ = t
    return o


def cuadro(nombre, img, ancho, alto, loc, rotz, M, brillo=1.0):
    """Lamina enmarcada. Mira a -Y antes del giro; 'loc' es el centro, pegado a la pared por detras."""
    mat = mat_imagen("Cartel_" + img, os.path.join(GEN, img + ".png"), rough=0.35, coat=1.0, brillo=brillo)
    p = [lamina(nombre + "_lamina", ancho, alto, mat, loc=(0, -0.012, 0))]
    g = 0.018
    p.append(caja_c(nombre + "_fondo", (0, -0.004, 0), (ancho + 0.01, 0.008, alto + 0.01), M["negro_mate"], 0.0))
    for sx in (-1, 1):
        p.append(caja_c(nombre + "_marco", (sx * (ancho / 2 + g / 2), -0.011, 0), (g, 0.022, alto + 2 * g), M["negro_mate"], 0.0015))
    for sz in (-1, 1):
        p.append(caja_c(nombre + "_marco", (0, -0.011, sz * (alto / 2 + g / 2)), (ancho, 0.022, g), M["negro_mate"], 0.0015))
    return agrupar(p, nombre, loc, rotz)


def caja_producto(nombre, tam, M, color="caja_blanca", franja=True):
    """Caja de producto con franja verde. Origen en el centro de la base."""
    w, d, h = tam
    p = [caja_c(nombre, (0, 0, h / 2), tam, M[color], 0.0015)]
    if franja:
        p.append(caja_c(nombre + "_franja", (0, -d / 2 - 0.0002, h * 0.5), (w * 0.999, 0.0006, h * 0.22), M["verde_mate"], 0.0))
    return agrupar(p, nombre + "_grp")


def rollo_cable(nombre, M, r=0.07):
    bm = bmesh.new()
    for i in range(4):
        res = bmesh.ops.create_circle(bm, segments=40, radius=r - (i % 2) * 0.008)
        bmesh.ops.translate(bm, verts=res["verts"], vec=(0, 0, 0.005 + i * 0.0085))
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nombre, me)
    enlazar(o)
    md = o.modifiers.new("Piel", "SKIN")
    for v in me.skin_vertices[0].data:
        v.radius = (0.0042, 0.0042)
    sub = o.modifiers.new("Sub", "SUBSURF")
    sub.levels = sub.render_levels = 1
    me.materials.append(M["goma"])
    for p_ in me.polygons:
        p_.use_smooth = True
    _ = md
    return o


HOTSPOTS = {}


def hotspot(ident, raices):
    objs = []
    for r in raices:
        objs += hijos_rec(r)
    mn, mx = caja_mundo(objs)
    usar("Hotspots")
    e = vacio("HS_" + ident, (mn + mx) / 2)
    e["producto"] = ident
    HOTSPOTS[ident] = e
    return e


# ============================================================== arquitectura
def construir_local(M):
    usar("Arquitectura")
    caja("Suelo", (-XW - 0.15, XW + 0.15), (-0.25, YT + 0.15), (-0.12, 0), M["suelo"], 0.0)
    caja("Techo", (-XW - 0.15, XW + 0.15), (-0.05, YT + 0.15), (H, H + 0.15), M["techo"], 0.0)
    caja("ParedIzq", (-XW - 0.15, -XW), (-0.05, YT + 0.15), (0, H), M["pared"], 0.0)
    caja("ParedDer", (XW, XW + 0.15), (-0.05, YD + 0.1), (0, H), M["pared"], 0.0)
    # pared del fondo: parte maciza oscura (derecha) y murete + dintel del acristalamiento (izquierda)
    caja("FondoOscuro", (XT, XW), (YD, YD + 0.1), (0, H), M["pared_oscura"], 0.0)
    caja("Murete", (-XW, -0.48), (YD, YD + 0.1), (0, 0.9), M["pared"], 0.002)
    caja("MureteTapa", (-XW, -0.48), (YD - 0.02, YD + 0.12), (0.9, 0.93), M["roble_x"], 0.003)
    caja("Dintel", (-XW, XT), (YD, YD + 0.1), (2.5, H), M["pared"], 0.0)
    # taller
    caja("TallerFondo", (-XW - 0.15, XT + 0.15), (YT, YT + 0.15), (0, H), M["pared"], 0.0)
    caja("TallerDer", (XT, XT + 0.15), (YD + 0.1, YT), (0, H), M["pared"], 0.0)
    # acristalamiento tipo taller: perfiles de acero negro y vidrio
    g = 0.035
    for x in (-XW + g / 2, -1.9, -1.2, -0.5):
        caja("PerfilV", (x - g / 2, x + g / 2), (YD + 0.03, YD + 0.07), (0.93, 2.5), M["acero"], 0.003)
    for z in (0.93 + g / 2, 1.95, 2.5 - g / 2):
        caja("PerfilH", (-XW, -0.5), (YD + 0.03, YD + 0.07), (z - g / 2, z + g / 2), M["acero"], 0.003)
    caja("VidrioTaller", (-XW, -0.5), (YD + 0.047, YD + 0.053), (0.93, 2.5), M["vidrio"], 0.0)
    # marco del paso al taller
    for x in (-0.46, XT - 0.02):
        caja("MarcoPaso", (x - 0.02, x + 0.02), (YD - 0.01, YD + 0.11), (0, 2.5), M["acero"], 0.003)
    caja("MarcoPasoSup", (-0.48, XT), (YD - 0.01, YD + 0.11), (2.46, 2.5), M["acero"], 0.003)
    # zocalos
    z = (0, 0.08)
    caja("ZocaloIzq", (-XW, -XW + 0.012), (0.0, YD), z, M["zocalo"], 0.002)
    caja("ZocaloDer", (XW - 0.012, XW), (0.0, YD), z, M["zocalo"], 0.002)
    caja("ZocaloFondo", (XT, XW), (YD - 0.012, YD), z, M["zocalo"], 0.002)
    caja("ZocaloMurete", (-XW, -0.48), (YD - 0.012, YD), z, M["zocalo"], 0.002)


def construir_fachada(M):
    usar("Fachada")
    y0, y1 = -0.25, 0.0
    neg = M["madera_negra"]
    # machones y partes ciegas del escaparate
    caja("MachonIzq", (-XW - 0.15, PUERTA[0]), (y0, y1), (0, 2.75), neg, 0.004)
    caja("MachonCentro", (PUERTA[1], VENT[0]), (y0, y1), (0, 2.75), neg, 0.004)
    caja("MachonDer", (VENT[1], XW + 0.15), (y0, y1), (0, 2.75), neg, 0.004)
    caja("Zocalo", (VENT[0], VENT[1]), (y0, y1), (0, VENT_Z[0]), neg, 0.004)
    caja("Dintel", (PUERTA[0], VENT[1]), (y0, y1), (VENT_Z[1], 2.75), neg, 0.004)
    # paneles resaltados del zocalo
    n = 3
    aw = (VENT[1] - VENT[0]) / n
    for i in range(n):
        cx = VENT[0] + aw * (i + 0.5)
        for (sx, sz, w, h) in ((0, -1, aw - 0.16, 0.02), (0, 1, aw - 0.16, 0.02), (-1, 0, 0.02, 0.32), (1, 0, 0.02, 0.32)):
            caja_c("Moldura", (cx + sx * (aw / 2 - 0.09), y0 - 0.006, 0.26 + sz * 0.15), (w, 0.012, h), neg, 0.003)
    caja("Alfeizar", (VENT[0] - 0.03, VENT[1] + 0.03), (y0 - 0.05, y1 + 0.02), (VENT_Z[0] - 0.03, VENT_Z[0]), neg, 0.006)
    # rotulo
    caja("Rotulo", (-XW - 0.15, XW + 0.15), (y0 - 0.05, y1), (2.75, 3.42), neg, 0.004)
    caja("Cornisa", (-XW - 0.2, XW + 0.2), (y0 - 0.14, y1), (3.42, 3.5), neg, 0.008)
    caja("CornisaInf", (-XW - 0.17, XW + 0.17), (y0 - 0.08, y1), (2.72, 2.76), neg, 0.006)
    rot = mat_imagen("RotuloPintado", os.path.join(GEN, "fascia.png"), rough=0.42)
    lamina("RotuloTexto", 5.2, 0.66, rot, loc=(0, y0 - 0.0515, 3.09))
    # vidrios del escaparate con montantes finos
    caja("VidrioEscaparate", (VENT[0], VENT[1]), (-0.135, -0.125), VENT_Z, M["vidrio"], 0.0)
    for x in (VENT[0] + (VENT[1] - VENT[0]) / 3, VENT[0] + 2 * (VENT[1] - VENT[0]) / 3):
        caja("Montante", (x - 0.018, x + 0.018), (-0.16, -0.10), VENT_Z, neg, 0.003)
    for (a, b) in ((VENT[0], VENT[0] + 0.03), (VENT[1] - 0.03, VENT[1])):
        caja("MarcoVent", (a, b), (-0.16, -0.10), VENT_Z, neg, 0.003)
    caja("MarcoVentSup", (VENT[0], VENT[1]), (-0.16, -0.10), (VENT_Z[1] - 0.03, VENT_Z[1]), neg, 0.003)
    caja("MarcoVentInf", (VENT[0], VENT[1]), (-0.16, -0.10), (VENT_Z[0], VENT_Z[0] + 0.03), neg, 0.003)
    # puerta: montante superior fijo con vidrio y hoja abierta hacia dentro
    caja("PuertaTravesano", (PUERTA[0], PUERTA[1]), (-0.17, -0.09), (2.2, 2.25), neg, 0.003)
    caja("VidrioMontante", (PUERTA[0], PUERTA[1]), (-0.135, -0.125), (2.25, 2.55), M["vidrio"], 0.0)
    caja("Umbral", (PUERTA[0], PUERTA[1]), (y0, y1 + 0.02), (-0.004, 0.006), M["cromo"], 0.002)
    usar("Puerta")
    aw = PUERTA[1] - PUERTA[0] - 0.02
    hoja = []
    for (cx, w) in ((0.03, 0.06), (aw - 0.03, 0.06)):
        hoja.append(caja("HojaV", (cx - w / 2, cx + w / 2), (-0.022, 0.022), (0.01, 2.19), neg, 0.003))
    for (cz, h) in ((0.12, 0.22), (2.14, 0.10), (1.02, 0.06)):
        hoja.append(caja("HojaH", (0.06, aw - 0.06), (-0.022, 0.022), (cz - h / 2, cz + h / 2), neg, 0.003))
    hoja.append(caja("HojaVidrio", (0.06, aw - 0.06), (-0.004, 0.004), (0.23, 2.09), M["vidrio"], 0.0))
    for sy in (-1, 1):
        hoja.append(cilindro("Tirador", 0.012, 0.5, M["cromo"], loc=(aw - 0.03, sy * 0.06, 1.1), segs=20, bisel=0.002))
        for dz in (-0.2, 0.2):
            hoja.append(cilindro("TiradorPie", 0.007, 0.04, M["cromo"], loc=(aw - 0.03, sy * 0.04, 1.1 + dz),
                                 rot=(R(90), 0, 0), segs=12))
    hoja.append(lamina("CartelAbierto", 0.26, 0.15, mat_imagen("CartelAbierto", os.path.join(GEN, "card_abierto.png"), rough=0.6),
                       loc=(aw / 2, -0.007, 1.45)))
    hoja.append(lamina("CartelAbiertoDorso", 0.26, 0.15, MATS["CartelAbierto"], loc=(aw / 2, 0.007, 1.45), rot=(0, 0, R(180))))
    agrupar(hoja, "HojaPuerta", (PUERTA[0] + 0.01, -0.13, 0), R(97))
    usar("Fachada")
    caja("Felpudo", (PUERTA[0] + 0.08, PUERTA[1] - 0.08), (0.12, 0.72), (0, 0.012), M["felpudo"], 0.004)
    # edificio de ladrillo alrededor
    lad = M["ladrillo"]
    caja("LadrilloIzq", (-11, -XW - 0.15), (-0.2, 0.0), (0, 8.5), lad, 0.0)
    caja("LadrilloDer", (XW + 0.15, 11), (-0.2, 0.0), (0, 8.5), lad, 0.0)
    caja("LadrilloSup", (-XW - 0.15, XW + 0.15), (-0.2, 0.0), (3.5, 8.5), lad, 0.0)
    piedra = plano("PiedraClara", "#8a8478", rough=0.8, var=0.08, bump=0.3, escala_ruido=10)
    for cx in (-1.45, 1.45):
        caja("VentanaAlta", (cx - 0.6, cx + 0.6), (-0.215, -0.19), (4.5, 6.3), plano("VidrioOscuro", "#06080a", rough=0.05, var=0.0), 0.0)
        caja("AlfeizarAlto", (cx - 0.72, cx + 0.72), (-0.3, -0.19), (4.38, 4.5), piedra, 0.006)
        caja("DintelAlto", (cx - 0.72, cx + 0.72), (-0.24, -0.19), (6.3, 6.5), piedra, 0.006)
        for dx in (-0.6, 0.0, 0.6):
            caja("MarcoAlto", (cx + dx - 0.03, cx + dx + 0.03), (-0.235, -0.2), (4.5, 6.3), M["blanco"], 0.003)
        caja("MarcoAltoH", (cx - 0.6, cx + 0.6), (-0.235, -0.2), (5.37, 5.43), M["blanco"], 0.003)
    caja("ZocaloPiedra", (-11, -XW - 0.15), (-0.23, 0.0), (0, 0.5), piedra, 0.006)
    caja("ZocaloPiedraD", (XW + 0.15, 11), (-0.23, 0.0), (0, 0.5), piedra, 0.006)
    cilindro("Bajante", 0.045, 8.0, plano("Zinc", "#4a4d50", metal=0.9, rough=0.45, var=0.1), loc=(-3.15, -0.27, 4.0), segs=20)
    # apliques sobre el rotulo
    for i, cx in enumerate((-1.75, 0.0, 1.75)):
        cilindro("ApliqueBrazo", 0.011, 0.42, M["acero"], loc=(cx, -0.5, 3.72), rot=(R(90), 0, 0), segs=12)
        cilindro("ApliqueBase", 0.04, 0.02, M["acero"], loc=(cx, -0.31, 3.72), rot=(R(90), 0, 0), segs=20)
        cilindro("AplicaPantalla", 0.02, 0.14, M["acero"], loc=(cx, -0.71, 3.66), segs=24, r2=0.085)
        cilindro("AplicaBombilla", 0.03, 0.01, M["led_blanco"], loc=(cx, -0.71, 3.64), segs=16)
        foco(f"LuzRotulo{i}", (cx, -0.71, 3.58), (cx, -0.3, 2.6), 120, angulo=95, mezcla=0.8, color=CALIDO, radio=0.04)
    # calle
    usar("Calle")
    caja("Acera", (-14, 14), (-3.0, -0.25), (-0.15, 0.0), M["acera"], 0.0)
    caja("Bordillo", (-14, 14), (-3.18, -3.0), (-0.3, 0.0), plano("Bordillo", "#8d8b85", rough=0.75, var=0.1, bump=0.3, escala_ruido=8), 0.012)
    caja("Calzada", (-30, 30), (-30, -3.18), (-0.3, -0.13), M["calzada"], 0.0)
    caja("Terreno", (-30, 30), (-0.2, 30), (-0.4, -0.13), M["acera"], 0.0)
    # pizarra de calle
    piz = ph("standing_chalkboard_01", (-0.55, -1.0, 0), R(-14), 0.72)
    tiza = mat_imagen("Tiza", os.path.join(GEN, "pizarra.png"), rough=0.95, alfa=True)
    t = lamina("PizarraTexto", 0.60, 0.87, tiza, loc=(0.012, -0.215, 0.80), rot=(R(-14.2), 0, 0))
    t.parent = piz
    p = ph("potted_plant_01", (2.42, -0.62, 0), R(40), 0.95)
    _ = p


# ================================================================== interior
def patas_marco(nombre, x, y, z, M, tubo=0.035):
    """Marco en U invertida de tubo cuadrado negro. x=(x0,x1) y=centro, z=altura."""
    out = []
    for xx in (x[0] + tubo / 2, x[1] - tubo / 2):
        out.append(caja(nombre + "_pata", (xx - tubo / 2, xx + tubo / 2), (y - tubo / 2, y + tubo / 2), (0, z), M["acero"], 0.003))
    out.append(caja(nombre + "_trav", (x[0], x[1]), (y - tubo / 2, y + tubo / 2), (z - tubo, z), M["acero"], 0.003))
    out.append(caja(nombre + "_trav2", (x[0] + tubo, x[1] - tubo), (y - tubo / 2, y + tubo / 2), (0.16, 0.16 + tubo * 0.7), M["acero"], 0.003))
    return out


def construir_isla(M):
    usar("Isla")
    caja("IslaTablero", ISLA_X, ISLA_Y, (ISLA_Z - 0.04, ISLA_Z), M["roble"], 0.004, 3)
    for y in (ISLA_Y[0] + 0.18, ISLA_Y[1] - 0.18):
        patas_marco("Isla", (ISLA_X[0] + 0.05, ISLA_X[1] - 0.05), y, ISLA_Z - 0.04, M)
    for x in (ISLA_X[0] + 0.07, ISLA_X[1] - 0.07):
        caja("IslaLarguero", (x - 0.015, x + 0.015), (ISLA_Y[0] + 0.18, ISLA_Y[1] - 0.18), (ISLA_Z - 0.075, ISLA_Z - 0.04), M["acero"], 0.003)
    caja("IslaBalda", (ISLA_X[0] + 0.07, ISLA_X[1] - 0.07), (ISLA_Y[0] + 0.2, ISLA_Y[1] - 0.2), (0.185, 0.21), M["roble"], 0.003)
    # cosas en la balda baja
    usar("Atrezo")
    x = (ISLA_X[0] + ISLA_X[1]) / 2
    for i, (y, tam, col) in enumerate(((1.95, (0.34, 0.26, 0.07), "caja_blanca"), (1.97, (0.30, 0.24, 0.06), "caja_negra"),
                                       (2.45, (0.42, 0.30, 0.09), "carton"), (3.5, (0.36, 0.27, 0.07), "caja_blanca"),
                                       (3.52, (0.33, 0.25, 0.07), "caja_blanca"))):
        c = caja_producto(f"CajaIsla{i}", tam, M, col, franja=col != "carton")
        z = 0.21 + (0.07 if i in (1, 4) else 0.0)
        c.location = (x + rnd.uniform(-0.05, 0.05), y, z)
        c.rotation_euler = (0, 0, R(-90 + rnd.uniform(-6, 6)))
    ph("potted_plant_04", (x + 0.1, 3.0, 0.21), R(30), 1.3)
    # portatiles: miran al pasillo de la entrada (-X), algo girados hacia la puerta
    usar("Productos")
    xs = 0.30
    orden = (("mba2015", 1.80), ("t470", 2.40), ("e7470", 3.00), ("probook450", 3.60))
    for i, (ident, y) in enumerate(orden):
        yaw = R(-90 + 16 + rnd.uniform(-3, 3))
        lp = portatil(ident, ident, (xs + rnd.uniform(-0.01, 0.01), y, ISLA_Z), yaw, "screen_" + ident,
                      abierto=105 + rnd.uniform(-4, 6))
        et = etiqueta("Etiqueta_" + ident, "tag_" + ident, (0.0, y + 0.31, ISLA_Z), R(-90 + 36))
        hotspot(ident, [lp])
        usar("Productos")
        _ = et


def construir_consola(M):
    usar("Consola")
    caja("ConsolaTablero", CONS_X, CONS_Y, (CONS_Z - 0.04, CONS_Z), M["roble"], 0.004, 3)
    for y in (CONS_Y[0] + 0.15, (CONS_Y[0] + CONS_Y[1]) / 2, CONS_Y[1] - 0.15):
        patas_marco("Consola", (CONS_X[0] + 0.03, CONS_X[1] - 0.02), y, CONS_Z - 0.04, M, tubo=0.03)
    caja("ConsolaBalda", (CONS_X[0] + 0.05, CONS_X[1] - 0.02), (CONS_Y[0] + 0.15, CONS_Y[1] - 0.15), (0.175, 0.2), M["roble"], 0.003)
    usar("Atrezo")
    for i, (y, tam, col) in enumerate(((1.1, (0.40, 0.30, 0.22), "carton"), (1.6, (0.34, 0.26, 0.07), "caja_blanca"),
                                       (1.62, (0.33, 0.25, 0.07), "caja_negra"), (1.61, (0.30, 0.24, 0.06), "caja_blanca"),
                                       (2.9, (0.45, 0.32, 0.26), "carton"), (3.4, (0.36, 0.27, 0.08), "caja_blanca"))):
        c = caja_producto(f"CajaConsola{i}", tam, M, col, franja=col != "carton")
        z = 0.2 + {2: 0.07, 3: 0.14}.get(i, 0.0)
        c.location = (2.33, y, z)
        c.rotation_euler = (0, 0, R(-90 + rnd.uniform(-5, 5)))
    ph("potted_plant_02", (2.2, 2.25, 0.2), R(200), 0.55)
    usar("Productos")
    # Aspire (portatil barato de 15,6")
    lp = portatil("aspire", "aspire", (2.29, 1.22, CONS_Z), R(-90 + 14), "screen_aspire", abierto=108)
    etiqueta("Etiqueta_aspire", "tag_aspire", (2.17, 1.62, CONS_Z), R(-90 + 26))
    hotspot("aspire", [lp])
    # EliteDesk Mini "El Taper": sobre una cuna de roble inclinada, con su monitor y teclado
    usar("Productos")
    mon = monitor("MonitorMini", "screen_elitedesk800", M)
    mon.location = (2.44, 2.10, CONS_Z)
    mon.rotation_euler = (0, 0, R(-90 + 8))
    # cuna: prisma triangular de roble
    bm = bmesh.new()
    a, b_, hh = 0.23, 0.21, 0.115
    pts = [(-a / 2, -b_ / 2, 0), (a / 2, -b_ / 2, 0), (a / 2, b_ / 2, 0), (-a / 2, b_ / 2, 0), (a / 2, b_ / 2, hh), (-a / 2, b_ / 2, hh)]
    vs = [bm.verts.new(p) for p in pts]
    for f in ((0, 3, 2, 1), (0, 1, 4, 5), (2, 3, 5, 4), (1, 2, 4), (0, 5, 3)):
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.003, segments=2, profile=0.5, affect="EDGES")
    cuna = _terminar(bm, "CunaRoble", M["roble_x"])
    ang = math.atan2(hh, b_)
    mini = mini_pc("MiniPC", M)
    mini.rotation_euler = (ang, 0, 0)
    mini.location = (0, -0.012 * math.cos(ang) + 0.004 * math.sin(ang), hh / 2 + 0.004 * math.cos(ang) + 0.012 * math.sin(ang) + 0.0005)
    tope = caja_c("CunaTope", (0, -b_ / 2 + 0.006, 0.014), (a, 0.012, 0.028), M["roble_x"], 0.002)
    grupo = agrupar([cuna, mini, tope], "MiniPCExpositor", (2.21, 2.60, CONS_Z), R(-90 + 22))
    etiqueta("Etiqueta_elitedesk800", "tag_elitedesk800", (2.15, 2.86, CONS_Z), R(-90 + 26))
    hotspot("elitedesk800", [mini])
    usar("Productos")
    _ = grupo
    # OptiPlex SFF de pie, con monitor, teclado y raton
    sff = sff_pc("SFF", M)
    sff.location = (2.30, 3.62, CONS_Z)
    sff.rotation_euler = (0, 0, R(-90 + 20))
    mon2 = monitor("MonitorSFF", "screen_optiplex7050", M)
    mon2.location = (2.44, 3.24, CONS_Z)
    mon2.rotation_euler = (0, 0, R(-90 + 10))
    tk = teclado("TecladoSFF", M)
    tk.location = (2.24, 3.20, CONS_Z)
    tk.rotation_euler = (0, 0, R(-90 + 10))
    etiqueta("Etiqueta_optiplex7050", "tag_optiplex7050", (2.12, 3.50, CONS_Z), R(-90 + 28))
    hotspot("optiplex7050", [sff])
    usar("Productos")
    tk2 = teclado("TecladoMini", M)
    tk2.location = (2.19, 2.10, CONS_Z)
    tk2.rotation_euler = (0, 0, R(-90 + 8))
    rt = raton("RatonMini", M)
    rt.location = (2.2, 1.80, CONS_Z)
    rt.rotation_euler = (0, 0, R(-90 - 20))
    # carteles en la pared
    usar("Decoracion")
    cuadro("CuadroFrase", "poster_frase", 0.50, 0.707, (XW, 1.2, 1.92), R(-90), M)
    cuadro("CuadroLinux", "poster_linux", 0.50, 0.707, (XW, 2.12, 1.92), R(-90), M)
    cuadro("CuadroLogo", "poster_logo", 0.50, 0.50, (XW, 3.0, 2.02), R(-90), M)


def construir_mostrador(M):
    usar("Mostrador")
    x0, x1, y0, y1, h = 0.95, 2.35, 4.42, 4.98, 1.0
    caja("MostradorCuerpo", (x0, x1), (y0 + 0.03, y1), (0.06, h), M["negro_mate"], 0.003)
    caja("MostradorZocalo", (x0 + 0.03, x1 - 0.03), (y0 + 0.07, y1 - 0.03), (0, 0.06), M["zocalo"], 0.002)
    # frente de lamas de roble
    n = int((x1 - x0) / 0.05)
    for i in range(n):
        cx = x0 + 0.025 + i * (x1 - x0 - 0.05) / (n - 1)
        o = caja_c("Lama", (cx, y0 + 0.015, 0.06 + (h - 0.06) / 2), (0.036, 0.03, h - 0.06), M["roble_v"], 0.004)
        o.rotation_euler = (0, 0, R(rnd.uniform(-0.6, 0.6)))
    caja("MostradorEncimera", (x0 - 0.04, x1 + 0.04), (y0 - 0.05, y1 + 0.04), (h, h + 0.035), M["piedra"], 0.005, 3)
    z = h + 0.035
    usar("Atrezo")
    # impresora de tiques
    imp = [rcaja("Impresora", (0.145, 0.195, 0.13), M["plast_negro"], r=0.012, bisel=0.004)]
    imp.append(caja_c("ImpresoraRanura", (0, -0.03, 0.1305), (0.09, 0.006, 0.001), M["goma"], 0.0))
    bm = bmesh.new()
    pts = [(0, -0.03, 0.13), (0, -0.035, 0.17), (0, -0.05, 0.205), (0, -0.08, 0.225), (0, -0.115, 0.222)]
    prev = None
    for p in pts:
        a, b_ = bm.verts.new((-0.04, p[1], p[2])), bm.verts.new((0.04, p[1], p[2]))
        if prev:
            bm.faces.new((prev[0], prev[1], b_, a))
        prev = (a, b_)
    papel = _terminar(bm, "Tique", M["papel"])
    sm = papel.modifiers.new("Sub", "SUBSURF")
    sm.levels = sm.render_levels = 2
    so = papel.modifiers.new("Grosor", "SOLIDIFY")
    so.thickness = 0.0002
    imp.append(papel)
    imp.append(caja_c("ImpresoraLed", (0.05, -0.098, 0.1), (0.008, 0.001, 0.003), M["led_verde"], 0.0))
    agrupar(imp, "ImpresoraTiques", (1.98, 4.72, z), R(8))
    # tableta TPV en su pie (mira al dependiente)
    tpv = [rcaja("TPVBase", (0.16, 0.16, 0.012), M["cromo"], r=0.02, bisel=0.002)]
    tpv.append(caja_c("TPVCuello", (0, 0.01, 0.07), (0.04, 0.015, 0.14), M["cromo"], 0.003, rot=(R(-20), 0, 0)))
    tpv.append(caja_c("TPVTableta", (0, -0.012, 0.16), (0.26, 0.009, 0.18), M["plast_negro"], 0.003, rot=(R(-20), 0, 0)))
    agrupar(tpv, "TPV", (1.55, 4.74, z), R(180))
    # datafono (mira al cliente)
    dat = [rcaja("Datafono", (0.075, 0.16, 0.03), M["plast_gris"], r=0.01, bisel=0.004)]
    dat.append(caja_c("DatafonoPantalla", (0, 0.04, 0.0303), (0.055, 0.045, 0.0006), M["led_verde"], 0.0))
    dat.append(rejilla("DatafonoTeclas", M, -0.022, 0.022, -0.06, 0.0, 0.0, paso=0.0145, r=0.005))
    dat[-1].rotation_euler = (R(-90), 0, 0)
    dat[-1].location = (0, 0, 0.0305)
    g = agrupar(dat, "DatafonoGrp", (1.28, 4.56, z + 0.012), R(-12))
    g.rotation_euler = (R(12), 0, R(-12))
    ph("potted_plant_04", (2.22, 4.62, z), R(120), 1.0)
    cup = ph("stationery_supplies", (1.12, 4.84, z + 0.074), R(40), 1.0)
    _ = cup
    ph("metal_stool_01", (1.6, 5.28, 0), R(15), 0.9)


def construir_estanterias(M):
    usar("Estanterias")
    niveles = (0.133, 0.639, 1.145, 1.651)       # alturas de las baldas del modelo (x0,1)
    ys = (1.78, 2.89, 4.00)
    for i, y in enumerate(ys):
        ph("steel_frame_shelves_01", (-XW + 0.262, y, 0), R(90), 0.1)
    usar("Atrezo")
    xf = -XW + 0.262 + 0.2      # borde delantero de la balda
    xc = -XW + 0.262

    def pon(o, y, z, dx=0.0, yaw=90.0):
        o.location = (xc + dx, y, z)
        o.rotation_euler = (0, 0, R(yaw + rnd.uniform(-5, 5)))
        return o

    cartel_n = [0]

    def cartelito(img, y, z):
        cartel_n[0] += 1
        etiqueta(f"Cartelito{cartel_n[0]}", img, (xf - 0.03, y, z), R(90 + rnd.uniform(-6, 6)), ancho=0.15, alto=0.07, inclinacion=20)

    def pila_portatiles(y, z, n, dx=0.0):
        vs = list(VARIANTES)
        for k in range(n):
            v = vs[(k + int(y * 10)) % len(vs)]
            sz = VARIANTES[v]["escala"][2]
            lp = portatil(f"stock{k}", v, (xc + dx + rnd.uniform(-0.01, 0.01), y + rnd.uniform(-0.012, 0.012), z), R(90 + rnd.uniform(-5, 5)), None, abierto=0.0)
            z += 0.0225 * sz + 0.0005
            _ = lp

    def cajas(y, z, lista, dx=0.02):
        for (dy, tam, col, apil) in lista:
            c = caja_producto("CajaStock", tam, M, col, franja=col != "carton")
            c.location = (xc + dx + rnd.uniform(-0.02, 0.02), y + dy, z + apil)
            c.rotation_euler = (0, 0, R(90 + rnd.uniform(-5, 5)))

    def pieza(nombre, y, z, dx=0.1, rot=(0, 0, 0), dz=0.0):
        return glb_web(nombre, (xc + dx, y, z + dz), rot)

    # --- modulo 1 (el mas cercano a la puerta)
    y = ys[0]
    pila_portatiles(y - 0.3, niveles[2], 3)
    pila_portatiles(y + 0.22, niveles[2], 2)
    ph("potted_plant_04", (xc + 0.05, y - 0.02, niveles[3]), R(10), 1.25)
    cajas(y + 0.3, niveles[3], [(0, (0.3, 0.22, 0.2), "caja_blanca", 0), (0.0, (0.28, 0.2, 0.06), "caja_negra", 0.2)])
    cajas(y - 0.33, niveles[3], [(0, (0.22, 0.3, 0.26), "carton", 0)])
    cajas(y, niveles[1], [(-0.32, (0.34, 0.26, 0.07), "caja_blanca", 0), (-0.32, (0.34, 0.26, 0.07), "caja_blanca", 0.07),
                           (-0.32, (0.32, 0.25, 0.07), "caja_negra", 0.14), (0.08, (0.34, 0.26, 0.07), "caja_blanca", 0),
                           (0.08, (0.33, 0.26, 0.07), "caja_blanca", 0.07)])
    tk = teclado("TecladoStock1", M)
    tk.location = (xc + 0.05, y + 0.38, niveles[1] + 0.2)
    tk.rotation_euler = (R(78), 0, R(180))
    cb = ph("cardboard_box_01", (xc, y - 0.2, niveles[0]), R(95), 0.85)
    cb2 = ph("cardboard_box_01", (xc, y + 0.28, niveles[0]), R(-80), 0.75)
    _ = (cb, cb2)
    # --- modulo 2: piezas sueltas con sus cartelitos
    y = ys[1]
    for k in range(4):
        pieza("ssd", y - 0.42 + k * 0.012, niveles[2], dx=0.08 - k * 0.0, rot=(R(72), 0, R(90)), dz=0.036)
    for k in range(3):
        c = caja_producto("CajaSSD", (0.12, 0.03, 0.09), M, "caja_negra")
        c.location = (xc + 0.06, y - 0.30 + k * 0.032, niveles[2])
        c.rotation_euler = (0, 0, R(180 + rnd.uniform(-3, 3)))
    cartelito("label_ssd", y - 0.34, niveles[2])
    for k in range(5):
        pieza("ram", y - 0.02 + k * 0.03, niveles[2], dx=0.06 + rnd.uniform(-0.01, 0.01), rot=(0, 0, R(rnd.uniform(-8, 8))), dz=0.0)
    cartelito("label_ram", y + 0.03, niveles[2])
    pieza("fan", y + 0.36, niveles[2], dx=0.02, rot=(0, 0, R(60)))
    pieza("fan", y + 0.40, niveles[2], dx=0.1, rot=(R(-78), 0, R(105)), dz=0.062)
    cartelito("label_fan", y + 0.38, niveles[2])
    cajas(y, niveles[3], [(-0.33, (0.3, 0.3, 0.3), "carton", 0), (0.02, (0.26, 0.2, 0.12), "caja_blanca", 0),
                           (0.02, (0.25, 0.2, 0.12), "caja_blanca", 0.12), (0.34, (0.24, 0.3, 0.22), "caja_negra", 0)])
    for k in range(3):
        rc = rollo_cable(f"Rollo{k}", M, r=0.065 + 0.01 * (k % 2))
        rc.location = (xc + 0.05 + rnd.uniform(-0.03, 0.03), y - 0.36 + k * 0.17, niveles[1])
    cartelito("label_cables", y - 0.2, niveles[1])
    pila_portatiles(y + 0.3, niveles[1], 4)
    cajas(y, niveles[0], [(-0.28, (0.42, 0.3, 0.3), "carton", 0), (0.25, (0.4, 0.32, 0.24), "carton", 0)])
    # --- modulo 3
    y = ys[2]
    ph("potted_plant_02", (xc + 0.02, y + 0.2, niveles[3]), R(-60), 0.5)
    cajas(y - 0.28, niveles[3], [(0, (0.3, 0.24, 0.16), "caja_blanca", 0), (0.0, (0.28, 0.22, 0.1), "caja_blanca", 0.16)])
    pieza("battery", y - 0.38, niveles[2], dx=0.02, rot=(0, 0, R(90)))
    pieza("battery", y - 0.38, niveles[2], dx=0.02, rot=(0, 0, R(84)), dz=0.0085)
    pieza("thermalpaste", y - 0.2, niveles[2], dx=0.1, rot=(0, 0, R(20)))
    pieza("nvme", y - 0.2, niveles[2], dx=0.0, rot=(0, 0, R(75)))
    mon = monitor("MonitorStock", "screen_taller", M)
    mon.location = (xc + 0.05, y + 0.2, niveles[2])
    mon.rotation_euler = (0, 0, R(90 - 8))
    mon.scale = (0.86, 0.86, 0.86)
    cajas(y, niveles[1], [(-0.3, (0.34, 0.26, 0.07), "caja_negra", 0), (-0.3, (0.34, 0.26, 0.07), "caja_blanca", 0.07),
                           (0.25, (0.3, 0.4, 0.28), "carton", 0)])
    ph("cardboard_box_01", (xc, y + 0.05, niveles[0]), R(88), 0.9)


def construir_escaparate(M):
    usar("Escaparate")
    # tarima de roble tras el cristal
    caja("TarimaEscaparate", (VENT[0] + 0.05, VENT[1] - 0.05), (0.03, 0.55), (0, 0.46), M["roble_x"], 0.004, 3)
    caja("TarimaZocalo", (VENT[0] + 0.07, VENT[1] - 0.07), (0.05, 0.53), (0, 0.05), M["zocalo"], 0.0)
    z = 0.46
    usar("Atrezo")
    cl = ph("classic_laptop", (-0.35, 0.33, z), R(12), 0.62)
    for o in hijos_rec(cl):
        if o.type == "MESH":
            for s in o.material_slots:
                if s.material and "screen" in s.material.name:
                    b = next(n for n in s.material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                    b.inputs["Emission Color"].default_value = (0.05, 0.5, 0.12, 1)
                    b.inputs["Emission Strength"].default_value = 0.4
    etiqueta("TarjetaClasico", "card_clasico", (0.1, 0.16, z), R(-10), ancho=0.2, alto=0.115)
    ph("potted_plant_02", (0.75, 0.3, z), R(70), 0.6)
    lp = portatil("escaparate", "e7470", (1.5, 0.32, z), R(-8), "screen_taller", abierto=110)
    _ = lp
    for i, (dx, tam, col) in enumerate(((2.02, (0.3, 0.22, 0.2), "caja_blanca"), (2.0, (0.26, 0.2, 0.1), "caja_negra"))):
        c = caja_producto(f"CajaEsc{i}", tam, M, col)
        c.location = (dx, 0.3, z + (0.2 if i else 0))
        c.rotation_euler = (0, 0, R(180 + rnd.uniform(-10, 10)))
    ph("potted_plant_04", (-0.85, 0.28, z), R(0), 1.2)
    # planta grande en el rincon del fondo y sillon junto al escaparate no caben: planta sola
    ph("potted_plant_01", (-2.2, 5.05, 0), R(120), 1.05)


def construir_taller(M):
    usar("Taller")
    y0, y1, zt = YD + 0.16, YD + 0.86, 0.90
    caja("BancoTablero", (-XW + 0.05, -0.62), (y0, y1), (zt - 0.04, zt), M["contrachapado"], 0.003)
    for x in (-XW + 0.2, -1.55, -0.78):
        for yy in (y0 + 0.06, y1 - 0.06):
            caja("BancoPata", (x - 0.02, x + 0.02), (yy - 0.02, yy + 0.02), (0, zt - 0.04), M["acero"], 0.003)
    caja("BancoBalda", (-XW + 0.1, -0.7), (y0 + 0.05, y1 - 0.05), (0.28, 0.3), M["contrachapado"], 0.003)
    # torre abierta, con el interior hacia la tienda
    glb_web("tower", (-1.95, y0 + 0.30, zt), (0, 0, R(-90)), quitar=("SidePanel",))
    # flexo
    lamp = ph("desk_lamp_arm_01", (-1.42, y1 - 0.1, zt), R(200), 1.0)
    for o in hijos_rec(lamp):
        if o.type == "MESH":
            for s in o.material_slots:
                if s.material and s.material.name.endswith("_light"):
                    b = next(n for n in s.material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                    b.inputs["Emission Color"].default_value = (1.0, 0.75, 0.5, 1)
                    b.inputs["Emission Strength"].default_value = 5.0
    foco("LuzFlexo", (-1.5, y0 + 0.42, zt + 0.62), (-1.75, y0 + 0.2, zt), 60, angulo=110, mezcla=0.7, color=MUY_CALIDO, radio=0.04)
    # portatil en reparacion y herramientas
    portatil("banco", "t470", (-0.98, y0 + 0.36, zt), R(14), "screen_taller", abierto=112)
    ph("circuit_board", (-1.38, y0 + 0.2, zt + 0.006), R(20), 0.6)
    ph("retro_multimeter", (-2.42, y0 + 0.52, zt), R(160), 0.8)
    ph("screwdrivers_02", (-1.62, y0 + 0.13, zt + 0.014), R(70), 1.0)
    ph("pliers", (-1.18, y0 + 0.1, zt + 0.009), 0, 1.0, rot=(R(90), 0, R(40)))
    ph("screwdriver", (-0.75, y0 + 0.14, zt + 0.013), 0, 1.0, rot=(R(90), 0, R(-70)))
    ph("measuring_tape_01", (-2.3, y0 + 0.14, zt), R(-30), 1.0)
    ph("lubricant_spray", (-2.28, y0 + 0.36, zt), R(200), 1.0)
    glb_web("thermalpaste", (-1.25, y0 + 0.3, zt), (0, 0, R(35)))
    glb_web("ram", (-1.52, y0 + 0.36, zt), (0, 0, R(-20)))
    glb_web("ssd", (-0.72, y0 + 0.5, zt), (0, 0, R(15)))
    glb_web("fan", (-2.3, y0 + 0.14, zt - 0.6), (0, 0, R(15)))
    # fondo del taller: tablero con herramientas, estanteria y carro
    caja("TableroHerramientas", (-2.45, -0.95), (YT - 0.02, YT), (1.15, 2.25), M["contrachapado"], 0.003)
    for i in range(5):
        ph("screwdriver", (-2.25 + i * 0.11, YT - 0.035, 1.95), 0, 1.0, rot=(0, 0, R(rnd.uniform(0, 360))))
    for i in range(3):
        ph("pliers", (-1.6 + i * 0.16, YT - 0.03, 1.95), 0, 1.0, rot=(0, 0, 0))
    ph("wall_clock", (-0.25, YT - 0.002, 2.2), 0, 1.0)
    ph("steel_frame_shelves_01", (XT - 0.265, 6.9, 0), R(-90), 0.1)
    for k, zz in enumerate((0.133, 0.639, 1.145, 1.651)):
        ph("cardboard_box_01", (XT - 0.27, 6.72 + (k % 2) * 0.3, zz), R(90 + k * 37), 0.78)
        c = caja_producto(f"CajaTaller{k}", (0.3, 0.24, 0.16), M, "caja_blanca" if k % 2 else "caja_negra")
        c.location = (XT - 0.27, 7.2 - (k % 2) * 0.55, zz)
        c.rotation_euler = (0, 0, R(-90))
    ph("metal_tool_chest", (-2.1, YT - 0.32, 0.5), R(0), 0.9)
    caja("MuebleBajo", (-2.5, -1.7), (YT - 0.55, YT - 0.02), (0, 0.5), M["negro_mate"], 0.004)
    ph("metal_stool_01", (-1.3, YD + 1.3, 0), R(50), 0.82)
    # luces del taller
    caja("Fluorescente", (-1.75, -0.55), (6.62, 6.72), (H - 0.06, H - 0.005), M["blanco"], 0.004)
    caja("FluorescenteTubo", (-1.72, -0.58), (6.64, 6.70), (H - 0.068, H - 0.06), mat_emision("TuboFluor", (1.0, 0.93, 0.84, 1), 4.0), 0.0)
    luz_area("LuzTaller", (-1.15, 6.67, H - 0.09), (-1.15, 6.67, 0), (1.1, 0.12), 150, color=(1.0, 0.92, 0.82))


def construir_neon(M):
    usar("Neon")
    xh = 0.205                   # altura de la x

    def arco(cx, cy, r, a0, a1, n=28):
        return [(cx + r * math.cos(R(a0 + (a1 - a0) * i / n)), cy + r * math.sin(R(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

    letras = {
        "r": ([[(0, 1.0), (0, 0)], [(0, 0.58)] + arco(0.42, 0.58, 0.42, 180, 42, 18)], 0.98),
        "e": ([[(0.02, 0.5), (0.98, 0.5)] + arco(0.5, 0.5, 0.5, 0, 318, 40)], 1.3),
        "b": ([[(0, 1.6), (0, 0)], arco(0.5, 0.5, 0.5, 180, -180, 44)], 1.3),
        "o": ([arco(0.5, 0.5, 0.5, 90, 450, 44)], 1.3),
        "t": ([[(0.3, 1.42), (0.3, 0.3)] + arco(0.6, 0.3, 0.3, 180, 285, 14), [(0, 1.0), (0.7, 1.0)]], 0.98),
        "_": ([[(0, -0.08), (0.95, -0.08)]], 0.95),
    }
    ancho = sum(letras[c][1] for c in "reboot_") - 0.05
    cu = bpy.data.curves.new("NeonCurva", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.0085
    cu.bevel_resolution = 5
    cu.use_fill_caps = True
    cx0 = -ancho / 2
    for c in "reboot_":
        trazos, av = letras[c]
        for tr in trazos:
            sp = cu.splines.new("POLY")
            sp.points.add(len(tr) - 1)
            for p, (px, pz) in zip(sp.points, tr):
                p.co = ((cx0 + px) * xh, 0, pz * xh, 1)
        cx0 += av
    o = bpy.data.objects.new("NeonReboot", cu)
    cu.materials.append(M["neon"])
    enlazar(o)
    cx, zb = 1.56, 2.05
    o.location = (cx, YD - 0.045, zb)
    w = ancho * xh
    # pinzas de sujecion a la pared y cable
    for i in range(9):
        px = cx - w / 2 + 0.03 + i * (w - 0.06) / 8
        cilindro("NeonPinza", 0.004, 0.04, M["cromo"], loc=(px, YD - 0.022, zb - 0.018), rot=(R(90), 0, 0), segs=10)
    caja("NeonCable", (cx + w / 2 + 0.02, cx + w / 2 + 0.028), (YD - 0.008, YD), (0.9, zb - 0.02), M["goma"], 0.002)
    caja("NeonTransformador", (cx + w / 2 - 0.03, cx + w / 2 + 0.09), (YD - 0.03, YD), (0.84, 0.9), M["plast_negro"], 0.004)
    # una luz de area invisible refuerza el bano verde sobre la pared y el mostrador
    la = luz_area("LuzNeon", (cx, YD - 0.12, zb + 0.15), (cx, 0, 1.4), (w, 0.3), 26, color=(0.12, 1.0, 0.28), spread=170)
    la.visible_camera = False
    try:
        la.visible_glossy = False
        la.visible_transmission = False
    except Exception:
        pass


def construir_luces(M):
    usar("Luces")
    # carriles con focos
    def carril(x, y0, y1):
        caja("Carril", (x - 0.017, x + 0.017), (y0, y1), (H - 0.03, H), M["negro_mate"], 0.002)

    n = [0]

    def cabeza(x, y, destino, vatios, angulo=52):
        n[0] += 1
        pos = Vector((x, y, H - 0.13))
        d = (Vector(destino) - pos).normalized()
        q = d.to_track_quat("-Z", "Y").to_euler()
        cilindro("FocoVastago", 0.008, 0.07, M["negro_mate"], loc=(x, y, H - 0.065), segs=10)
        c = cilindro("FocoCuerpo", 0.036, 0.12, M["negro_mate"], loc=pos, rot=q, segs=24, bisel=0.003)
        boca = pos + d * 0.0605
        cilindro("FocoLente", 0.03, 0.002, M["led_blanco"], loc=boca, rot=q, segs=20)
        foco(f"Foco{n[0]}", pos + d * 0.075, destino, vatios, angulo=angulo, mezcla=0.55, color=CALIDO, radio=0.03)
        _ = c

    xa, xb = -1.2, 1.25
    carril(xa, 0.7, 5.2)
    carril(xb, 0.7, 5.2)
    # estanterias
    for y in (1.6, 2.7, 3.8):
        cabeza(xa, y, (-2.35, y + 0.15, 1.2), 300, 58)
    # isla (desde los dos carriles)
    for y in (1.9, 2.6, 3.3, 3.95):
        cabeza(xa, y + 0.25, (0.15, y, ISLA_Z), 210, 46)
    for y in (2.1, 3.3):
        cabeza(xb, y - 0.3, (0.3, y, ISLA_Z), 170, 46)
    # consola y carteles
    for y in (1.2, 2.2, 3.3):
        cabeza(xb, y - 0.1, (2.35, y, 1.1), 260, 60)
    # mostrador y pared del neon
    cabeza(xb, 4.2, (1.6, 4.7, 1.0), 220, 55)
    cabeza(xa, 4.75, (-2.2, 5.1, 0.8), 160, 50)
    cabeza(xa, 1.0, (-1.8, 0.4, 0.0), 140, 60)
    # escaparate
    caja("CarrilEscaparate", (-0.9, 2.2), (0.33, 0.364), (H - 0.03, H), M["negro_mate"], 0.002)
    for x in (-0.4, 0.75, 1.75):
        cabeza(x, 0.35, (x, 0.3, 0.5), 170, 50)
    # lamparas colgantes sobre la isla
    for y in (2.0, 2.75, 3.5):
        l = ph("modern_ceiling_lamp_01", (0.15, y, H - 1.173 * 0.62), R(rnd.uniform(0, 360)), 0.62)
        _ = l
    g = bpy.data.materials.get("modern_ceiling_globe")
    if g:
        b = next(n_ for n_ in g.node_tree.nodes if n_.type == "BSDF_PRINCIPLED")
        b.inputs["Emission Color"].default_value = (1.0, 0.72, 0.46, 1)
        b.inputs["Emission Strength"].default_value = 3.2
    # relleno suave general (rebote del techo)
    luz_area("Relleno", (0, 2.8, H - 0.02), (0, 2.8, 0), (3.5, 4.0), 200, color=(1.0, 0.86, 0.70))
    banio = luz_area("BanoTecho", (0, 2.8, 2.2), (0, 2.8, 3.0), (4.4, 4.8), 420, color=(1.0, 0.88, 0.74))
    banio.visible_camera = False
    try:
        banio.visible_glossy = False
        banio.visible_transmission = False
    except Exception:
        pass


# ==================================================================== camara
def hermite(claves, t):
    """Interpolacion cubica (Catmull-Rom no uniforme, tangente nula en los extremos)."""
    n = len(claves)
    if t <= claves[0][0]:
        return claves[0][1].copy()
    if t >= claves[-1][0]:
        return claves[-1][1].copy()
    i = max(k for k in range(n - 1) if claves[k][0] <= t)
    t0, p0 = claves[i]
    t1, p1 = claves[i + 1]

    def tang(k):
        if k == 0 or k == n - 1:
            return Vector((0, 0, 0)) if len(claves[k][1]) == 3 else claves[k][1] * 0
        return (claves[k + 1][1] - claves[k - 1][1]) / (claves[k + 1][0] - claves[k - 1][0])

    m0, m1 = tang(i) * (t1 - t0), tang(i + 1) * (t1 - t0)
    s = (t - t0) / (t1 - t0)
    return ((2 * s ** 3 - 3 * s ** 2 + 1) * p0 + (s ** 3 - 2 * s ** 2 + s) * m0
            + (-2 * s ** 3 + 3 * s ** 2) * p1 + (s ** 3 - s ** 2) * m1)


RECORRIDO = [
    # frame, posicion, punto al que mira, diafragma
    (1,   (0.35, -6.4, 1.55),  (0.2, 0.0, 1.85),   5.6),
    (26,  (-0.75, -3.7, 1.55), (-0.5, 1.5, 1.55),  4.0),
    (46,  (-1.80, -1.2, 1.55), (-1.55, 3.4, 1.35), 2.8),
    (57,  (-1.80, 0.30, 1.55), (-1.9, 3.9, 1.30),  2.0),
    (66,  (-1.50, 1.25, 1.53), (-2.2, 3.9, 1.28),  1.8),
    (78,  (-1.20, 2.30, 1.50), (-2.3, 4.2, 1.25),  1.8),
    (97,  (-1.25, 3.65, 1.48), (-1.6, 6.1, 1.10),  1.8),
    (118, (-1.50, 2.75, 1.62), (1.3, 5.5, 1.60),   2.8),
    (144, (-1.97, 0.72, 1.80), (0.90, 3.05, 1.22), 16.0),
]
PANO_POS = (-1.2, 2.75, 1.6)
LENTE = 23.0


def construir_camaras():
    usar("Camaras")
    esc = bpy.context.scene
    cam = bpy.data.cameras.new("CamRecorrido")
    cam.lens = LENTE
    cam.sensor_width = 36.0
    cam.clip_start = 0.03
    cam.clip_end = 300
    cam.dof.use_dof = True
    cam.dof.aperture_blades = 7
    o = bpy.data.objects.new("CamRecorrido", cam)
    enlazar(o)
    pos = [(f, Vector(p)) for f, p, t, a in RECORRIDO]
    tgt = [(f, Vector(t)) for f, p, t, a in RECORRIDO]
    ap = [(f, Vector((math.log(a), 0, 0))) for f, p, t, a in RECORRIDO]
    o.rotation_mode = "QUATERNION"
    previo = None
    for f in range(1, FRAMES + 1):
        p = hermite(pos, f)
        t = hermite(tgt, f)
        q = (t - p).to_track_quat("-Z", "Y")
        if previo is not None and q.dot(previo) < 0:
            q.negate()
        previo = q.copy()
        o.location = p
        o.rotation_quaternion = q
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_quaternion", frame=f)
        cam.dof.focus_distance = (t - p).length
        cam.dof.aperture_fstop = math.exp(hermite(ap, f).x)
        cam.dof.keyframe_insert("focus_distance", frame=f)
        cam.dof.keyframe_insert("aperture_fstop", frame=f)
        # comprobacion: al cruzar la fachada hay que pasar por el hueco de la puerta
        if -0.35 < p.y < 0.15 and not (PUERTA[0] + 0.2 < p.x < PUERTA[1] - 0.2):
            print("AVISO: la camara roza el marco de la puerta en el frame", f, tuple(p))
    esc.camera = o
    esc.frame_start, esc.frame_end = 1, FRAMES
    # camara 360
    pc = bpy.data.cameras.new("CamPano")
    pc.type = "PANO"
    pc.panorama_type = "EQUIRECTANGULAR"
    pc.clip_start = 0.03
    po = bpy.data.objects.new("CamPano", pc)
    enlazar(po)
    po.location = PANO_POS
    po.rotation_euler = (R(90), 0, R(-90))     # mira a +X: el centro de la imagen (u = 0.5) es +X
    return o, po


# ===================================================================== mundo
def construir_mundo():
    esc = bpy.context.scene
    w = bpy.data.worlds.new("Atardecer")
    if w.node_tree is None:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(os.path.join(ASSETS, "hdri", "cobblestone_street_night_4k.hdr"), check_existing=True)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.name = "GiroHDRI"
    mp.inputs["Rotation"].default_value = (0, 0, R(100))
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    tinte = nt.nodes.new("ShaderNodeMix")          # hora azul: se enfria el HDRI nocturno
    tinte.data_type = "RGBA"
    tinte.blend_type = "MULTIPLY"
    entrada(tinte, "Factor_Float").default_value = 1.0
    entrada(tinte, "B_Color").default_value = (0.55, 0.72, 1.0, 1)
    nt.links.new(env.outputs["Color"], entrada(tinte, "A_Color"))
    nt.links.new(salida(tinte, "Result_Color"), bg.inputs["Color"])
    bg.name = "FondoHDRI"
    bg.inputs["Strength"].default_value = 0.9
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    esc.world = w


def ajustes_render():
    esc = bpy.context.scene
    esc.render.engine = "CYCLES"
    c = esc.cycles
    c.samples = 256
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.02
    c.use_denoising = True
    c.max_bounces = 10
    c.diffuse_bounces = 4
    c.glossy_bounces = 6
    c.transmission_bounces = 10
    c.transparent_max_bounces = 24
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.sample_clamp_indirect = 6.0
    c.sample_clamp_direct = 0.0
    c.blur_glossy = 1.0
    esc.render.resolution_x, esc.render.resolution_y = 1600, 900
    esc.render.resolution_percentage = 100
    esc.render.use_persistent_data = True
    esc.render.film_transparent = False
    for vt in ("AgX", "Filmic"):
        try:
            esc.view_settings.view_transform = vt
            break
        except Exception:
            pass
    for look in ("AgX - Medium High Contrast", "Medium High Contrast", "AgX - Base Contrast"):
        try:
            esc.view_settings.look = look
            break
        except Exception:
            pass
    esc.view_settings.exposure = 0.0
    esc.unit_settings.system = "METRIC"


# ====================================================================== main
def main():
    faltan = not os.path.isdir(GEN) or len([f for f in os.listdir(GEN) if f.endswith(".png")]) < 20
    if faltan:
        subprocess.check_call(["python", "-I", os.path.join(AQUI, "tienda_texturas.py")])
    if not os.path.isdir(os.path.join(ASSETS, "models", "potted_plant_01")):
        raise SystemExit("Faltan los recursos: ejecuta antes  python blender/scripts/tienda_assets.py")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for a in ("io_scene_gltf2",):
        try:
            bpy.ops.preferences.addon_enable(module=a)
        except Exception:
            pass
    M = materiales()
    construir_local(M)
    construir_fachada(M)
    construir_isla(M)
    construir_consola(M)
    construir_mostrador(M)
    construir_estanterias(M)
    construir_escaparate(M)
    construir_taller(M)
    construir_neon(M)
    construir_luces(M)
    construir_camaras()
    construir_mundo()
    ajustes_render()
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.view_layer.update()
    print("Hotspots:", {k: tuple(round(c, 3) for c in v.location) for k, v in HOTSPOTS.items()})
    print("Objetos:", len(bpy.data.objects), " Mallas:", len(bpy.data.meshes), " Materiales:", len(bpy.data.materials))
    bpy.ops.wm.save_as_mainfile(filepath=SALIDA, compress=True)
    print("Guardado", SALIDA)


if __name__ == "__main__":
    main()
