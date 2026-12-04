"""
common.py — utilidades compartidas por los generadores de modelos de Reboot.

Contiene:
  * rutas del proyecto,
  * la paleta de materiales PBR (colores planos, sin texturas),
  * la clase Part: un "constructor de piezas" que acumula primitivas con
    biseles en una sola malla y la convierte en un objeto de Blender,
  * helpers de jerarquia, exportacion a GLB y render de previsualizacion.

Convencion de ejes (Blender, Z arriba)  ->  glTF / three.js (Y arriba):
    Blender (x, y, z)  ==  three.js (x, z, -y)
    frente del modelo = -Y en Blender = +Z en three.js
"""
import math
import os
import warnings

import bmesh
import bpy
from mathutils import Matrix, Vector

# ----------------------------------------------------------------------------
# Rutas
# ----------------------------------------------------------------------------
SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
BLENDER_DIR = os.path.dirname(SCRIPTS_DIR)
PROJECT_DIR = os.path.dirname(BLENDER_DIR)
MODELS_DIR = os.path.join(PROJECT_DIR, "public", "models")
RENDERS_DIR = os.path.join(BLENDER_DIR, "renders")

GREEN = "#39FF6A"  # verde fosforo de la marca

# ----------------------------------------------------------------------------
# Paleta: nombre -> (hex sRGB, metalico, rugosidad, fuerza de emision, alfa)
# ----------------------------------------------------------------------------
PALETTE = {
    # torre
    "CaseMetal":     ("#151618", 0.55, 0.52, 0.0, 1.0),
    "CaseInner":     ("#101113", 0.50, 0.60, 0.0, 1.0),
    "MeshDark":      ("#08090a", 0.30, 0.70, 0.0, 1.0),
    "Glass":         ("#0a0f0d", 0.00, 0.04, 0.0, 0.30),
    "PSUShell":      ("#1b1c1f", 0.70, 0.48, 0.0, 1.0),
    "Steel":         ("#9aa0a6", 1.00, 0.35, 0.0, 1.0),
    "Aluminium":     ("#c3c7cc", 1.00, 0.32, 0.0, 1.0),
    "HeatsinkGrey":  ("#4b5058", 1.00, 0.40, 0.0, 1.0),
    "Copper":        ("#c47a45", 1.00, 0.30, 0.0, 1.0),
    "Gold":          ("#e0b040", 1.00, 0.28, 0.0, 1.0),
    "Rubber":        ("#070707", 0.00, 0.90, 0.0, 1.0),
    "PlasticBlack":  ("#0d0e10", 0.00, 0.50, 0.0, 1.0),
    "PlasticDark":   ("#24272c", 0.00, 0.50, 0.0, 1.0),
    "ConnectorCream": ("#d9d3c1", 0.00, 0.60, 0.0, 1.0),
    # electronica
    "PCB":           ("#0a0e0c", 0.15, 0.36, 0.0, 1.0),
    "PCBTrace":      ("#1a2a22", 0.35, 0.32, 0.0, 1.0),
    "ChipBlack":     ("#15161a", 0.00, 0.45, 0.0, 1.0),
    "SMD":           ("#b9a27c", 0.20, 0.50, 0.0, 1.0),
    "CapBody":       ("#14182a", 0.20, 0.45, 0.0, 1.0),
    # ventiladores
    "FanFrame":      ("#141518", 0.00, 0.45, 0.0, 1.0),
    "FanBlade":      ("#2b2f35", 0.00, 0.35, 0.0, 1.0),
    # marca
    "PowerGlow":     (GREEN, 0.00, 0.40, 2.5, 1.0),
    "BrandGreen":    (GREEN, 0.00, 0.45, 0.6, 1.0),
    # discos / etiquetas
    "DustyMetal":    ("#6f6c63", 0.55, 0.62, 0.0, 1.0),
    "DiskCast":      ("#3a3a38", 0.60, 0.70, 0.0, 1.0),
    "Dust":          ("#a39e93", 0.00, 1.00, 0.0, 0.26),
    "LabelOld":      ("#9a927a", 0.00, 0.85, 0.0, 1.0),
    "LabelWhite":    ("#e4e7e4", 0.00, 0.60, 0.0, 1.0),
    "LabelDark":     ("#0a0d0b", 0.00, 0.50, 0.0, 1.0),
    "LabelInk":      ("#16181a", 0.00, 0.70, 0.0, 1.0),
    "SSDShell":      ("#2a2d33", 0.90, 0.38, 0.0, 1.0),
    # portatil
    "LaptopShell":   ("#4a4e55", 0.85, 0.40, 0.0, 1.0),
    "KeyWell":       ("#0c0d0f", 0.00, 0.70, 0.0, 1.0),
    "KeyCap":        ("#1c1e22", 0.00, 0.50, 0.0, 1.0),
    "Trackpad":      ("#31353b", 0.60, 0.25, 0.0, 1.0),
    "Bezel":         ("#060607", 0.00, 0.40, 0.0, 1.0),
    "ScreenMat":     ("#020304", 0.00, 0.12, 0.0, 1.0),
    "Hinge":         ("#17181b", 0.70, 0.45, 0.0, 1.0),
    # bateria / pasta termica
    "CellFoil":      ("#50555d", 0.90, 0.45, 0.0, 1.0),
    "SyringeBody":   ("#dfe6ea", 0.00, 0.15, 0.0, 0.38),
    "ThermalGrey":   ("#9da3a8", 0.40, 0.55, 0.0, 1.0),
    "SyringeWhite":  ("#e9ecee", 0.00, 0.45, 0.0, 1.0),
    # realismo (torre v2)
    "GlassFrit":     ("#040404", 0.00, 0.30, 0.0, 1.0),
    "Sleeve":        ("#0b0b0c", 0.00, 0.88, 0.0, 1.0),
    "Nickel":        ("#b4b8bc", 1.00, 0.24, 0.0, 1.0),
    "AnodBlack":     ("#17181b", 0.90, 0.40, 0.0, 1.0),
    "SlotGrey":      ("#2b2d31", 0.00, 0.55, 0.0, 1.0),
    "ChokeGrey":     ("#3b3d42", 0.40, 0.60, 0.0, 1.0),
    "MeshMetal":     ("#202226", 0.70, 0.50, 0.0, 1.0),
    "LogoGrey":      ("#4a4e54", 0.30, 0.50, 0.0, 1.0),
    "LabelSilver":   ("#b9bdc2", 0.70, 0.38, 0.0, 1.0),
    "USBBlue":       ("#1d4fae", 0.00, 0.45, 0.0, 1.0),
    "PasteGrey":     ("#b9bcbf", 0.30, 0.60, 0.0, 1.0),
    "TrayPlastic":   ("#1a1b1e", 0.00, 0.62, 0.0, 1.0),
}


def hex_to_linear(h):
    """Convierte '#rrggbb' (sRGB) a una tupla RGBA lineal para Blender."""
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


def get_mat(name):
    """Devuelve (creandolo si hace falta) el material de la paleta."""
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    hexcol, metallic, rough, emit, alpha = PALETTE[name]
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            mat.use_nodes = True
    # el nodo se busca por tipo, nunca por nombre (los nombres se traducen)
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            mat.use_nodes = True
        bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    col = hex_to_linear(hexcol)
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    if emit > 0:
        bsdf.inputs["Emission Color"].default_value = col
        bsdf.inputs["Emission Strength"].default_value = emit
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        for attr, value in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
            try:
                setattr(mat, attr, value)
            except (AttributeError, TypeError):
                pass
    mat.diffuse_color = (col[0], col[1], col[2], alpha)  # solo para el viewport
    return mat


# ----------------------------------------------------------------------------
# Matrices de ayuda
# ----------------------------------------------------------------------------
def axis_matrix(axis):
    """Rotacion que lleva el eje local +Z al eje del mundo indicado."""
    r = math.radians
    table = {
        "Z": Matrix.Identity(4),
        "-Z": Matrix.Rotation(r(180), 4, "X"),
        "X": Matrix.Rotation(r(90), 4, "Y"),
        "-X": Matrix.Rotation(r(-90), 4, "Y"),
        "Y": Matrix.Rotation(r(-90), 4, "X"),
        "-Y": Matrix.Rotation(r(90), 4, "X"),
    }
    return table[axis]


def frame(origin, x_dir, y_dir):
    """Matriz que coloca el plano local XY con los ejes dados (Z = X x Y)."""
    x = Vector(x_dir).normalized()
    y = Vector(y_dir).normalized()
    z = x.cross(y)
    m = Matrix.Identity(4)
    for i in range(3):
        m[i][0], m[i][1], m[i][2], m[i][3] = x[i], y[i], z[i], origin[i]
    return m


# ----------------------------------------------------------------------------
# Part: constructor de piezas
# ----------------------------------------------------------------------------
class Part:
    """Acumula primitivas (cada una con su material) en una unica malla."""

    def __init__(self):
        self.bm = bmesh.new()
        self.mats = []

    # -- interno -------------------------------------------------------------
    def _mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def _merge(self, tmp, mat, M=None):
        idx = self._mi(mat)
        for f in tmp.faces:
            f.material_index = idx
        if M is not None:
            tmp.transform(M)
        me = bpy.data.meshes.new("_tmp")
        tmp.to_mesh(me)
        tmp.free()
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)

    # -- cajas ---------------------------------------------------------------
    def box(self, c, s, mat, bevel=0.0, segs=1, M=None):
        """Caja centrada en c de tamano s; M = rotacion opcional (4x4)."""
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        bmesh.ops.scale(tmp, vec=Vector(s), verts=tmp.verts[:])
        if bevel > 0:
            b = min(bevel, min(s) * 0.45)
            bmesh.ops.bevel(tmp, geom=tmp.edges[:], offset=b, offset_type="OFFSET",
                            segments=segs, profile=0.5, affect="EDGES")
        T = Matrix.Translation(Vector(c))
        self._merge(tmp, mat, T @ M if M is not None else T)

    def bx(self, x0, x1, y0, y1, z0, z1, mat, bevel=0.0, segs=1):
        """Caja definida por sus limites min/max."""
        self.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
                 (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), mat, bevel, segs)

    def rbox(self, c, s, r, mat, bevel=0.0, segs=2, corner_segs=5, M=None):
        """Prisma de planta rectangular con esquinas redondeadas (eje local Z)."""
        tmp = bmesh.new()
        outline = _rounded_rect(s[0], s[1], r, corner_segs)
        h = s[2] / 2
        bot = [tmp.verts.new((x, y, -h)) for x, y in outline]
        top = [tmp.verts.new((x, y, h)) for x, y in outline]
        n = len(outline)
        tmp.faces.new(top)
        tmp.faces.new(list(reversed(bot)))
        for i in range(n):
            j = (i + 1) % n
            tmp.faces.new((bot[i], bot[j], top[j], top[i]))
        if bevel > 0:
            rim = [e for e in tmp.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-9]
            bmesh.ops.bevel(tmp, geom=rim, offset=min(bevel, h * 0.9), offset_type="OFFSET",
                            segments=segs, profile=0.5, affect="EDGES")
        T = Matrix.Translation(Vector(c))
        self._merge(tmp, mat, T @ M if M is not None else T)

    def frame(self, sx, sy, t, hole, mat, M, bevel=0.0, r=0.0, corner_segs=5, rim_only=False):
        """Marco: placa (plano local XY, grosor t) con un hueco rectangular.

        hole = (hx0, hx1, hy0, hy1) en coordenadas locales. Si r > 0 el
        contorno exterior lleva esquinas redondeadas. rim_only bisela solo
        el canto exterior superior/inferior.
        """
        tmp = bmesh.new()
        hx0, hx1, hy0, hy1 = hole
        inner = [(hx1, hy1), (hx0, hy1), (hx0, hy0), (hx1, hy0)]  # misma vuelta que el exterior
        if r > 0:
            outer = _rounded_rect(sx, sy, r, corner_segs)
            per = corner_segs + 1
        else:
            outer = [(sx / 2, sy / 2), (-sx / 2, sy / 2), (-sx / 2, -sy / 2), (sx / 2, -sy / 2)]
            per = 1
        h = t / 2
        ob = [tmp.verts.new((x, y, -h)) for x, y in outer]
        ot = [tmp.verts.new((x, y, h)) for x, y in outer]
        ib = [tmp.verts.new((x, y, -h)) for x, y in inner]
        it = [tmp.verts.new((x, y, h)) for x, y in inner]
        n = len(outer)
        for k in range(4):
            k2 = (k + 1) % 4
            # abanico de la esquina k
            for i in range(per - 1):
                a, b = k * per + i, k * per + i + 1
                tmp.faces.new((it[k], ot[a], ot[b]))
                tmp.faces.new((ib[k], ob[b], ob[a]))
            a, b = k * per + per - 1, (k2 * per) % n
            tmp.faces.new((it[k], ot[a], ot[b], it[k2]))
            tmp.faces.new((ib[k], ib[k2], ob[b], ob[a]))
            tmp.faces.new((ib[k2], ib[k], it[k], it[k2]))  # pared interior
        for i in range(n):
            j = (i + 1) % n
            tmp.faces.new((ob[i], ob[j], ot[j], ot[i]))  # pared exterior
        if bevel > 0:
            if rim_only or r > 0:
                outer_set = set(ob) | set(ot)
                edges = [e for e in tmp.edges
                         if e.verts[0] in outer_set and e.verts[1] in outer_set
                         and abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-9]
                segs = 2
            else:
                edges = [e for e in tmp.edges if len(e.link_faces) == 2
                         and e.calc_face_angle(0.0) > 0.5]
                segs = 1
            bmesh.ops.bevel(tmp, geom=edges, offset=min(bevel, t * 0.45), offset_type="OFFSET",
                            segments=segs, profile=0.5, affect="EDGES")
        self._merge(tmp, mat, M)

    # -- cilindros -----------------------------------------------------------
    def cyl(self, c, r, depth, mat, axis="Z", segs=32, bevel=0.0, r2=None, bsegs=1, M=None):
        """Cilindro (o cono truncado si r2) centrado en c con el eje indicado."""
        tmp = bmesh.new()
        bmesh.ops.create_cone(tmp, cap_ends=True, cap_tris=False, segments=segs,
                              radius1=r, radius2=r if r2 is None else r2, depth=depth)
        if bevel > 0:
            rim = [e for e in tmp.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-9]
            bmesh.ops.bevel(tmp, geom=rim, offset=bevel, offset_type="OFFSET",
                            segments=bsegs, profile=0.5, affect="EDGES")
        R = M if M is not None else axis_matrix(axis)
        self._merge(tmp, mat, Matrix.Translation(Vector(c)) @ R)

    def tube(self, c, r_out, r_in, depth, mat, axis="Z", segs=32, M=None):
        """Anillo macizo (tubo) centrado en c."""
        tmp = bmesh.new()
        h = depth / 2
        ob, ot, ib, it = [], [], [], []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            ob.append(tmp.verts.new((r_out * ca, r_out * sa, -h)))
            ot.append(tmp.verts.new((r_out * ca, r_out * sa, h)))
            ib.append(tmp.verts.new((r_in * ca, r_in * sa, -h)))
            it.append(tmp.verts.new((r_in * ca, r_in * sa, h)))
        for i in range(segs):
            j = (i + 1) % segs
            tmp.faces.new((ob[i], ob[j], ot[j], ot[i]))
            tmp.faces.new((ib[j], ib[i], it[i], it[j]))
            tmp.faces.new((ot[i], ot[j], it[j], it[i]))
            tmp.faces.new((ob[j], ob[i], ib[i], ib[j]))
        R = M if M is not None else axis_matrix(axis)
        self._merge(tmp, mat, Matrix.Translation(Vector(c)) @ R)

    # -- elementos planos (calcomanias) --------------------------------------
    def plane(self, sx, sy, mat, M):
        """Rectangulo plano en el XY local (normal +Z local)."""
        tmp = bmesh.new()
        v = [tmp.verts.new(p) for p in ((-sx / 2, -sy / 2, 0), (sx / 2, -sy / 2, 0),
                                        (sx / 2, sy / 2, 0), (-sx / 2, sy / 2, 0))]
        tmp.faces.new(v)
        self._merge(tmp, mat, M)

    def disc(self, r, mat, M, r_in=0.0, segs=24, arc=None):
        """Disco o corona plana (opcionalmente un arco) en el XY local."""
        tmp = bmesh.new()
        a0, a1 = arc if arc else (0.0, 2 * math.pi)
        closed = arc is None
        steps = segs if closed else segs + 1
        outer = [tmp.verts.new((r * math.cos(a0 + (a1 - a0) * i / segs),
                                r * math.sin(a0 + (a1 - a0) * i / segs), 0)) for i in range(steps)]
        if r_in <= 0:
            tmp.faces.new(outer)
        else:
            inner = [tmp.verts.new((r_in * math.cos(a0 + (a1 - a0) * i / segs),
                                    r_in * math.sin(a0 + (a1 - a0) * i / segs), 0)) for i in range(steps)]
            for i in range(segs):
                j = (i + 1) % steps
                tmp.faces.new((outer[i], outer[j], inner[j], inner[i]))
        self._merge(tmp, mat, M)

    def trace(self, pts, w, mat, M):
        """Pista de PCB: cinta plana de ancho w siguiendo una polilinea 2D local."""
        tmp = bmesh.new()
        for (px, py), (qx, qy) in zip(pts[:-1], pts[1:]):
            d = Vector((qx - px, qy - py, 0))
            if d.length < 1e-9:
                continue
            d.normalize()
            nrm = Vector((-d.y, d.x, 0)) * (w / 2)
            p = Vector((px, py, 0)) - d * (w / 2)
            q = Vector((qx, qy, 0)) + d * (w / 2)
            tmp.faces.new([tmp.verts.new(v) for v in (p - nrm, q - nrm, q + nrm, p + nrm)])
        self._merge(tmp, mat, M)

    def text(self, body, size, mat, M, align="CENTER"):
        """Texto plano (fuente por defecto de Blender) en el XY local."""
        cu = bpy.data.curves.new("_txt", "FONT")
        cu.body = body
        cu.size = size
        cu.align_x = align
        cu.align_y = "CENTER"
        cu.resolution_u = 2  # pocas caras: son etiquetas pequenas
        ob = bpy.data.objects.new("_txt", cu)
        bpy.context.scene.collection.objects.link(ob)
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        tmp = bmesh.new()
        tmp.from_mesh(me)
        bmesh.ops.remove_doubles(tmp, verts=tmp.verts[:], dist=1e-6)
        bpy.data.meshes.remove(me)
        bpy.data.objects.remove(ob)
        bpy.data.curves.remove(cu)
        self._merge(tmp, mat, M)

    def blob(self, c, s, mat, subdiv=1, jitter=0.0, rng=None):
        """Bolita irregular de baja resolucion (pelusas de polvo)."""
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=subdiv, radius=1.0)
        if jitter and rng:
            for v in tmp.verts:
                v.co *= 1.0 + rng.uniform(-jitter, jitter)
        bmesh.ops.scale(tmp, vec=Vector(s), verts=tmp.verts[:])
        self._merge(tmp, mat, Matrix.Translation(Vector(c)))

    def raw(self, tmp, mat, M=None):
        """Anade un bmesh construido a mano."""
        self._merge(tmp, mat, M)

    # -- combinacion ---------------------------------------------------------
    def add(self, other, M=None):
        """Fusiona otra Part (opcionalmente transformada) dentro de esta."""
        remap = [self._mi(m) for m in other.mats]
        for f in other.bm.faces:
            f.material_index = remap[f.material_index]
        if M is not None:
            other.bm.transform(M)
        me = bpy.data.meshes.new("_tmp")
        other.bm.to_mesh(me)
        other.bm.free()
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)

    def transform(self, M):
        self.bm.transform(M)

    def bounds(self):
        xs = [v.co for v in self.bm.verts]
        lo = Vector((min(v.x for v in xs), min(v.y for v in xs), min(v.z for v in xs)))
        hi = Vector((max(v.x for v in xs), max(v.y for v in xs), max(v.z for v in xs)))
        return lo, hi

    # -- objeto final --------------------------------------------------------
    def build(self, name, origin=None, sharp_deg=50.0):
        """Crea el objeto. El origen queda en el centro geometrico (o en `origin`)."""
        bm = self.bm
        bm.normal_update()
        limit = math.radians(sharp_deg)
        for f in bm.faces:
            f.smooth = True
        for e in bm.edges:
            if len(e.link_faces) == 2:
                e.smooth = e.calc_face_angle(0.0) < limit
        lo, hi = self.bounds()
        org = Vector(origin) if origin is not None else (lo + hi) / 2
        bm.transform(Matrix.Translation(-org))
        me = bpy.data.meshes.new(name + "Geo")  # nombre distinto al del nodo (three.js)
        bm.to_mesh(me)
        bm.free()
        for m in self.mats:
            me.materials.append(get_mat(m))
        ob = bpy.data.objects.new(name, me)
        ob.location = org
        bpy.context.scene.collection.objects.link(ob)
        # normales ponderadas por area: caras planas limpias + biseles suaves
        mod = ob.modifiers.new("WN", "WEIGHTED_NORMAL")
        mod.keep_sharp = True
        mod.weight = 60
        with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
            bpy.ops.object.modifier_apply(modifier=mod.name)
        return ob


def _rounded_rect(sx, sy, r, corner_segs):
    """Contorno antihorario de un rectangulo redondeado; 4 arcos de corner_segs+1 puntos."""
    pts = []
    cx, cy = sx / 2 - r, sy / 2 - r
    for k, (ox, oy) in enumerate(((cx, cy), (-cx, cy), (-cx, -cy), (cx, -cy))):
        for i in range(corner_segs + 1):
            a = math.pi / 2 * (k + i / corner_segs)
            pts.append((ox + r * math.cos(a), oy + r * math.sin(a)))
    return pts

# ----------------------------------------------------------------------------
# Extras de Part: barridos (cables, tubos), placas con huecos y rejillas
# ----------------------------------------------------------------------------
def fillet(points, r, n=5):
    """Redondea las esquinas de una polilinea 3D (curvas de Bezier cuadraticas)."""
    pts = [Vector(p) for p in points]
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        d1, d2 = a - b, c - b
        rr = min(r, d1.length * 0.49, d2.length * 0.49)
        p1 = b + d1.normalized() * rr
        p2 = b + d2.normalized() * rr
        for k in range(n + 1):
            t = k / n
            out.append((1 - t) ** 2 * p1 + 2 * t * (1 - t) * b + t * t * p2)
    out.append(pts[-1])
    return out


def _sweep(self, points, profile, mat, up=(0, 0, 1), caps=True):
    """Barre un perfil 2D cerrado a lo largo de una polilinea (transporte paralelo)."""
    pts = [Vector(p) for p in points]
    n = len(pts)
    tmp = bmesh.new()
    nrm = Vector(up)
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        nrm = nrm - t * nrm.dot(t)
        if nrm.length < 1e-6:
            nrm = t.orthogonal()
        nrm.normalize()
        b = t.cross(nrm)
        rings.append([tmp.verts.new(p + nrm * u + b * v) for u, v in profile])
    m = len(profile)
    for i in range(n - 1):
        for j in range(m):
            k = (j + 1) % m
            tmp.faces.new((rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]))
    if caps:
        tmp.faces.new(rings[0])
        tmp.faces.new(list(reversed(rings[-1])))
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces[:])
    self._merge(tmp, mat)


def _cable(self, points, r, mat, segs=8, up=(0, 0, 1)):
    """Cable/tubo de seccion circular a lo largo de una polilinea."""
    prof = [(r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs))
            for i in range(segs)]
    _sweep(self, points, prof, mat, up)


def _ribbon(self, points, w, t, mat, up=(0, 0, 1)):
    """Cable plano (tipo SATA): seccion rectangular con cantos redondeados, w a lo largo de `up`."""
    a, b, c = w / 2, t / 2, t * 0.3
    prof = [(a - c, -b), (a, -b + c), (a, b - c), (a - c, b),
            (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b)]
    _sweep(self, points, prof, mat, up)


def _plate(self, x0, x1, y0, y1, t, holes, mat, M):
    """Placa en el XY local (grosor t centrado en z local = 0) con huecos rectangulares."""
    xs = sorted({x0, x1} | {v for h in holes for v in h[:2] if x0 < v < x1})
    ys = sorted({y0, y1} | {v for h in holes for v in h[2:] if y0 < v < y1})

    def solid(cx, cy):
        return not any(h[0] < cx < h[1] and h[2] < cy < h[3] for h in holes)

    for j in range(len(ys) - 1):
        run = None
        for i in range(len(xs) - 1):
            ok = solid((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2)
            if ok and run is None:
                run = xs[i]
            if run is not None and (not ok or i == len(xs) - 2):
                end = xs[i + 1] if ok else xs[i]
                tmp = bmesh.new()
                bmesh.ops.create_cube(tmp, size=1.0)
                bmesh.ops.scale(tmp, vec=Vector((end - run, ys[j + 1] - ys[j], t)), verts=tmp.verts[:])
                self._merge(tmp, mat, M @ Matrix.Translation(((run + end) / 2, (ys[j] + ys[j + 1]) / 2, 0)))
                run = None


def _grid(self, sx, sy, pitch, w, mat, M, diag=False):
    """Malla fina: tiras planas cruzadas en el XY local (un solo bmesh)."""
    tmp = bmesh.new()

    def quad(pts):
        tmp.faces.new([tmp.verts.new((x, y, 0)) for x, y in pts])

    nx = max(1, int(round(sx / pitch)))
    ny = max(1, int(round(sy / pitch)))
    for i in range(nx + 1):
        x = -sx / 2 + i * sx / nx
        quad([(x - w / 2, -sy / 2), (x + w / 2, -sy / 2), (x + w / 2, sy / 2), (x - w / 2, sy / 2)])
    for j in range(ny + 1):
        y = -sy / 2 + j * sy / ny
        quad([(-sx / 2, y - w / 2), (sx / 2, y - w / 2), (sx / 2, y + w / 2), (-sx / 2, y + w / 2)])
    self._merge(tmp, mat, M)


def _splat(self, r, mat, M, rng, n=9, jitter=0.45):
    """Mancha plana irregular (polvo): poligono con el radio alterado."""
    tmp = bmesh.new()
    vs = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r * (1 + rng.uniform(-jitter, jitter))
        vs.append(tmp.verts.new((rr * math.cos(a), rr * math.sin(a) * rng.uniform(0.5, 1.0), 0)))
    tmp.faces.new(vs)
    self._merge(tmp, mat, M)


Part.sweep = _sweep
Part.cable = _cable
Part.ribbon = _ribbon
Part.plate = _plate
Part.grid = _grid
Part.splat = _splat



# ----------------------------------------------------------------------------
# Escena, jerarquia y exportacion
# ----------------------------------------------------------------------------
def reset_scene():
    """Deja Blender con una escena vacia (los scripts son idempotentes)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_root(name):
    """Empty raiz en el origen del mundo."""
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_size = 0.05
    bpy.context.scene.collection.objects.link(ob)
    return ob


def parent_to(child, parent):
    """Emparenta manteniendo la posicion en el mundo (sin matriz inversa oculta)."""
    bpy.context.view_layer.update()
    world = child.matrix_world.copy()
    child.parent = parent
    child.matrix_parent_inverse = Matrix.Identity(4)
    child.matrix_basis = parent.matrix_world.inverted() @ world
    bpy.context.view_layer.update()


def rest_on_ground(part):
    """Centra una Part en X/Y y apoya su punto mas bajo en z = 0."""
    lo, hi = part.bounds()
    part.transform(Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))


def descendants(ob):
    out = [ob]
    for ch in ob.children:
        out.extend(descendants(ch))
    return out


def export_glb(root, filename):
    """Exporta la jerarquia de `root` a public/models/<filename> (Y arriba)."""
    os.makedirs(MODELS_DIR, exist_ok=True)
    path = os.path.join(MODELS_DIR, filename)
    bpy.context.view_layer.update()
    for ob in bpy.context.scene.objects:
        ob.select_set(False)
    for ob in descendants(root):
        ob.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=True,
        export_apply=True, export_yup=True, export_animations=False,
        export_cameras=False, export_lights=False, export_extras=False,
    )
    tris = sum(len(o.data.loop_triangles) if o.type == "MESH" and not o.data.calc_loop_triangles() else 0
               for o in descendants(root))
    print("[reboot] exportado %s  (%.1f KB, %d triangulos)" % (path, os.path.getsize(path) / 1024, tris))
    return path


# ----------------------------------------------------------------------------
# Render de previsualizacion
# ----------------------------------------------------------------------------
def world_bounds(objects):
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for ob in objects:
        if ob.type != "MESH":
            continue
        for corner in ob.bound_box:
            p = ob.matrix_world @ Vector(corner)
            lo = Vector((min(lo.x, p.x), min(lo.y, p.y), min(lo.z, p.z)))
            hi = Vector((max(hi.x, p.x), max(hi.y, p.y), max(hi.z, p.z)))
    return lo, hi


def setup_preview(objects, direction=(1.0, -1.25, 0.7), res=900, floor=True, zoom=1.0, focus=None):
    """Camara 3/4, luces y fondo oscuro encuadrando `objects`."""
    scene = bpy.context.scene
    try:
        scene.render.engine = "BLENDER_EEVEE"
    except TypeError:
        try:
            scene.render.engine = "BLENDER_EEVEE_NEXT"
        except TypeError:
            pass
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.film_transparent = False
    try:
        scene.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    try:
        scene.eevee.taa_render_samples = 48
    except AttributeError:
        pass

    # fondo
    world = bpy.data.worlds.new("PreviewWorld")
    if world.node_tree is None:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            world.use_nodes = True
    # fondo oscuro para la camara, gris claro para iluminar y reflejarse en los metales
    nt = world.node_tree
    bg = next((n for n in nt.nodes if n.type == "BACKGROUND"), None)
    out = next((n for n in nt.nodes if n.type == "OUTPUT_WORLD"), None)
    if bg and out:
        bg.inputs[0].default_value = hex_to_linear("#14181b")
        bg.inputs[1].default_value = 1.0
        amb = nt.nodes.new("ShaderNodeBackground")
        amb.inputs[0].default_value = (0.55, 0.60, 0.62, 1.0)
        amb.inputs[1].default_value = 0.9
        lp = nt.nodes.new("ShaderNodeLightPath")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
        nt.links.new(amb.outputs[0], mix.inputs[1])
        nt.links.new(bg.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    scene.world = world

    bpy.context.view_layer.update()
    lo, hi = world_bounds(objects)
    flo, fhi = world_bounds(focus) if focus else (lo, hi)   # encuadre opcional sobre unas piezas
    center = (flo + fhi) / 2
    radius = (fhi - flo).length / 2

    if floor:
        fm = bpy.data.materials.new("PreviewFloor")
        if fm.node_tree is None:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                fm.use_nodes = True
        b = next(n for n in fm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = hex_to_linear("#101315")
        b.inputs["Roughness"].default_value = 1.0
        b.inputs["Specular IOR Level"].default_value = 0.0
        me = bpy.data.meshes.new("PreviewFloor")
        s = radius * 30
        me.from_pydata([(-s, -s, lo.z - 0.0002), (s, -s, lo.z - 0.0002),
                        (s, s, lo.z - 0.0002), (-s, s, lo.z - 0.0002)], [], [(0, 1, 2, 3)])
        fo = bpy.data.objects.new("PreviewFloor", me)
        me.materials.append(fm)
        scene.collection.objects.link(fo)

    # camara
    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 70
    cam_data.clip_start = radius * 0.05
    cam_data.clip_end = radius * 100
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    scene.collection.objects.link(cam)
    d = Vector(direction).normalized()
    fov = 2 * math.atan(cam_data.sensor_width / 2 / cam_data.lens)
    dist = radius / math.sin(fov / 2) * 1.02 / zoom
    cam.location = center + d * dist
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    # luces: principal, relleno y contra verde de marca
    def sun(name, direction, energy, color=(1, 1, 1), angle=25):
        ld = bpy.data.lights.new(name, "SUN")
        ld.energy = energy
        ld.color = color
        ld.angle = math.radians(angle)
        lo_ = bpy.data.objects.new(name, ld)
        lo_.rotation_euler = (-Vector(direction).normalized()).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(lo_)

    right = d.cross(Vector((0, 0, 1))).normalized()
    sun("Key", d + right * 0.9 + Vector((0, 0, 0.9)), 4.5)
    sun("Fill", d - right * 1.2 + Vector((0, 0, 0.25)), 1.6, (0.85, 0.92, 1.0), 60)
    sun("Rim", -d * 1.2 + Vector((0, 0, 0.5)) - right * 0.5, 2.2, (0.55, 1.0, 0.68), 30)
    sun("Top", Vector((0, 0, 1)), 0.5, (1, 1, 1), 80)


def render_to(filename):
    os.makedirs(RENDERS_DIR, exist_ok=True)
    path = os.path.join(RENDERS_DIR, filename)
    bpy.context.scene.render.filepath = path
    bpy.context.scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print("[reboot] render %s" % path)
    return path
