"""
tienda_texturas.py — genera con PIL las imagenes propias de la tienda virtual:
escritorios Linux de las pantallas, etiquetas de precio, carteles, rotulo de la
fachada, pizarra y carteles pequenos. Todo es arte original (sin logos reales).

    python -I blender/scripts/tienda_texturas.py

Salida: blender/assets/gen/*.png  (tienda.py lo lanza solo si falta algo).
Los datos de los equipos estan copiados de src/data/reacondicionados.ts.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(AQUI), "assets")
GEN = os.path.join(ASSETS, "gen")
FONTS = os.path.join(ASSETS, "fonts")
WIN = r"C:\Windows\Fonts"

GREEN = (61, 255, 122)
INK = (22, 26, 24)
CREAM = (243, 236, 220)

# id, apodo, modelo, cpu, ram, disco, sistema, precio, vendido
EQUIPOS = [
    ("t470", "El Tanque", "Lenovo ThinkPad T470", "Intel Core i5-7300U", "8 GB", "SSD 256 GB", "Linux Mint", 210, False),
    ("e7470", None, "Dell Latitude E7470", "Intel Core i5-6300U", "8 GB", "SSD 240 GB", "Linux Mint", 185, False),
    ("probook450", None, "HP ProBook 450 G5", "Intel Core i7-8550U", "16 GB", "SSD 512 GB", "Zorin OS", 265, False),
    ("mba2015", None, 'MacBook Air 13" (2015)', "Intel Core i5-5250U", "8 GB", "SSD 128 GB", "Linux Mint", 190, True),
    ("aspire", None, "Acer Aspire E5-571", "Intel Core i3-5005U", "4 GB", "SSD 240 GB", "Linux Lite", 95, False),
    ("elitedesk800", "El Táper", "HP EliteDesk 800 G2 Mini", "Intel Core i5-6500T", "8 GB", "SSD 256 GB", "Linux Mint", 140, False),
    ("optiplex7050", None, "Dell OptiPlex 7050 SFF", "Intel Core i5-7500", "16 GB", "SSD 512 GB", "Linux Mint", 165, False),
]
ACENTOS = {"Linux Mint": (61, 255, 122), "Zorin OS": (70, 190, 255), "Linux Lite": (255, 200, 70)}


# ------------------------------------------------------------------ fuentes --
def fuente(nombre, tam, **ejes):
    """Fuente variable de assets/fonts con los ejes pedidos; si falta, una del sistema."""
    ruta = os.path.join(FONTS, nombre + ".ttf")
    try:
        f = ImageFont.truetype(ruta, tam)
        if ejes:
            orden = []
            for a in f.get_variation_axes():
                n = a["name"]
                n = n.decode() if isinstance(n, bytes) else n
                clave = {"Weight": "wght", "Width": "wdth"}.get(n, n)
                orden.append(min(max(ejes.get(clave, a["default"]), a["minimum"]), a["maximum"]))
            f.set_variation_by_axes(orden)
        return f
    except Exception:
        alt = {"Archivo": "arialbd.ttf", "JetBrainsMono": "consolab.ttf", "Caveat": "segoeprb.ttf"}[nombre]
        return ImageFont.truetype(os.path.join(WIN, alt), tam)


def archivo(t, w=800, wd=110):
    return fuente("Archivo", t, wght=w, wdth=wd)


def mono(t, w=500):
    return fuente("JetBrainsMono", t, wght=w)


def mano(t, w=650):
    return fuente("Caveat", t, wght=w)


# -------------------------------------------------------------------- utiles --
def logo(img, cx, cy, tam, trazo=(240, 240, 235), verde=GREEN):
    """Simbolo de encendido cuyo circulo acaba en flecha (mismo dibujo que Logo.tsx)."""
    ss = 4
    s = tam / 64.0 * ss
    capa = Image.new("RGBA", (int(tam * ss), int(tam * ss)), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    w = int(round(5.5 * s))
    d.arc([16 * s, 16 * s, 48 * s, 48 * s], -48, 225, fill=verde + (255,), width=w)
    d.polygon([(38.2 * s, 13.4 * s), (49.6 * s, 15.6 * s), (41.4 * s, 26.2 * s)], fill=verde + (255,))
    d.line([(32 * s, 10.5 * s), (32 * s, 29.5 * s)], fill=trazo + (255,), width=w)
    for y in (10.5, 29.5):
        d.ellipse([32 * s - w / 2, y * s - w / 2, 32 * s + w / 2, y * s + w / 2], fill=trazo + (255,))
    capa = capa.resize((int(tam), int(tam)), Image.LANCZOS)
    img.paste(capa, (int(cx - tam / 2), int(cy - tam / 2)), capa)


def marca(d, img, x, y, alto, color=(240, 240, 235), verde=GREEN, con_logo=True):
    """'reboot_' con el simbolo delante. (x, y) = esquina superior izquierda. Devuelve el ancho."""
    f = archivo(int(alto), 850, 118)
    x0 = x
    if con_logo:
        logo(img, x + alto * 0.62, y + alto * 0.62, alto * 1.35, trazo=color, verde=verde)
        x += alto * 1.32
    d.text((x, y), "reboot", font=f, fill=color)
    w = d.textlength("reboot", font=f)
    d.text((x + w, y), "_", font=f, fill=verde)
    return x + w + d.textlength("_", font=f) - x0


def ruido_papel(img, fuerza=7, semilla=1):
    rnd = random.Random(semilla)
    w, h = img.size
    n = Image.effect_noise((w // 2, h // 2), fuerza * 4).resize((w, h), Image.BILINEAR).convert("L")
    base = img.convert("RGB")
    oscuro = Image.new("RGB", (w, h), (0, 0, 0))
    claro = Image.new("RGB", (w, h), (255, 255, 255))
    m1 = n.point(lambda v: max(0, 128 - v) * fuerza // 24)
    m2 = n.point(lambda v: max(0, v - 128) * fuerza // 24)
    base = Image.composite(oscuro, base, m1)
    base = Image.composite(claro, base, m2)
    rnd.random()
    return base


def degradado(w, h, c0, c1, vertical=True):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    n = h if vertical else w
    for i in range(n):
        t = i / max(1, n - 1)
        c = tuple(int(c0[k] + (c1[k] - c0[k]) * t) for k in range(3))
        if vertical:
            d.line([(0, i), (w, i)], fill=c)
        else:
            d.line([(i, 0), (i, h)], fill=c)
    return img


def mezcla(a, b, t):
    return tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3))


# ---------------------------------------------------------------- pantallas --
def carpeta(d, x, y, s, color):
    d.rounded_rectangle([x, y + s * 0.18, x + s, y + s * 0.82], radius=s * 0.08, fill=mezcla(color, (0, 0, 0), 0.25))
    d.rounded_rectangle([x, y + s * 0.10, x + s * 0.45, y + s * 0.3], radius=s * 0.06, fill=mezcla(color, (0, 0, 0), 0.25))
    d.rounded_rectangle([x, y + s * 0.27, x + s, y + s * 0.82], radius=s * 0.08, fill=color)


def escritorio(w, h, eq, semilla):
    ident, apodo, modelo, cpu, ram, disco, sistema, precio, vendido = eq
    ac = ACENTOS[sistema]
    rnd = random.Random(semilla)
    k = h / 1000.0
    fondo0 = mezcla((8, 12, 11), ac, 0.05)
    fondo1 = mezcla((14, 24, 20), ac, 0.16)
    img = degradado(w, h, fondo0, fondo1)
    # fondo de pantalla: arcos grandes difuminados
    capa = Image.new("RGB", (w, h), (0, 0, 0))
    dc = ImageDraw.Draw(capa)
    for i in range(7):
        cx, cy = w * (0.62 + 0.1 * rnd.random()), h * (0.95 + 0.25 * rnd.random())
        r = h * (0.35 + i * 0.16)
        col = mezcla((0, 0, 0), ac, 0.10 + 0.05 * rnd.random())
        dc.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=int(26 * k))
    capa = capa.filter(ImageFilter.GaussianBlur(5 * k))
    img = Image.blend(img, Image.composite(capa, img, capa.convert("L").point(lambda v: min(255, v * 4))), 0.75)
    d = ImageDraw.Draw(img)
    logo(img, w * 0.84, h * 0.30, 250 * k, trazo=mezcla(fondo1, (255, 255, 255), 0.16), verde=mezcla(fondo1, ac, 0.45))
    d = ImageDraw.Draw(img)
    # iconos del escritorio
    f_ic = archivo(int(19 * k), 500, 100)
    for i, (nom, col) in enumerate((("Equipo", (120, 170, 220)), ("Carpeta personal", mezcla(ac, (255, 255, 255), 0.15)),
                                    ("Documentos", (235, 190, 90)), ("Papelera", (150, 160, 158)))):
        x, y = 44 * k, (44 + i * 128) * k
        carpeta(d, x + 14 * k, y, 62 * k, col)
        tw = d.textlength(nom, font=f_ic)
        d.text((x + 45 * k - tw / 2, y + 68 * k), nom, font=f_ic, fill=(235, 238, 236))
    # ventana del gestor de archivos (detras)
    x0, y0, x1, y1 = [int(v * k) for v in (250, 120, 990, 640)]
    x0 += int((w - 1600 * k) * 0.25)
    x1 += int((w - 1600 * k) * 0.25)
    d.rounded_rectangle([x0 + 8, y0 + 12, x1 + 8, y1 + 12], radius=int(12 * k), fill=(4, 6, 6))
    d.rounded_rectangle([x0, y0, x1, y1], radius=int(12 * k), fill=(38, 42, 41))
    d.rounded_rectangle([x0, y0, x1, y0 + int(44 * k)], radius=int(12 * k), fill=(28, 31, 30))
    d.rectangle([x0, y0 + int(30 * k), x1, y0 + int(44 * k)], fill=(28, 31, 30))
    d.text((x0 + 18 * k, y0 + 10 * k), "Carpeta personal", font=archivo(int(20 * k), 600, 100), fill=(225, 228, 226))
    for i, c in enumerate(((237, 106, 94), (245, 191, 79), ac)):
        d.ellipse([x1 - (34 + i * 28) * k, y0 + 13 * k, x1 - (16 + i * 28) * k, y0 + 31 * k], fill=c)
    d.rectangle([x0, y0 + int(44 * k), x0 + int(170 * k), y1 - int(12 * k)], fill=(32, 36, 35))
    f_s = archivo(int(18 * k), 450, 100)
    for i, nom in enumerate(("Inicio", "Escritorio", "Documentos", "Descargas", "Música", "Imágenes", "Vídeos")):
        yy = y0 + (64 + i * 38) * k
        if i == 0:
            d.rounded_rectangle([x0 + 8 * k, yy - 6 * k, x0 + 162 * k, yy + 26 * k], radius=6 * k, fill=mezcla((32, 36, 35), ac, 0.35))
        d.text((x0 + 22 * k, yy), nom, font=f_s, fill=(215, 220, 217))
    noms = ("Documentos", "Descargas", "Fotos", "Música", "Vídeos", "Apuntes", "Facturas", "Recetas")
    for i, nom in enumerate(noms):
        cx = x0 + (230 + (i % 4) * 138) * k
        cy = y0 + (80 + (i // 4) * 150) * k
        carpeta(d, cx, cy, 76 * k, mezcla(ac, (255, 255, 255), 0.1) if i % 3 else (235, 190, 90))
        tw = d.textlength(nom, font=f_s)
        d.text((cx + 38 * k - tw / 2, cy + 84 * k), nom, font=f_s, fill=(220, 224, 222))
    # terminal (delante) con la ficha del equipo
    tx0, ty0, tx1, ty1 = [int(v * k) for v in (620, 330, 1500, 860)]
    tx0 += int(w - 1600 * k)
    tx1 += int(w - 1600 * k)
    d.rounded_rectangle([tx0 + 10, ty0 + 16, tx1 + 10, ty1 + 16], radius=int(12 * k), fill=(3, 5, 5))
    d.rounded_rectangle([tx0, ty0, tx1, ty1], radius=int(12 * k), fill=(13, 17, 16))
    d.rounded_rectangle([tx0, ty0, tx1, ty0 + int(44 * k)], radius=int(12 * k), fill=(30, 34, 33))
    d.rectangle([tx0, ty0 + int(30 * k), tx1, ty0 + int(44 * k)], fill=(30, 34, 33))
    d.text((tx0 + 18 * k, ty0 + 10 * k), "Terminal", font=archivo(int(20 * k), 600, 100), fill=(225, 228, 226))
    for i, c in enumerate(((237, 106, 94), (245, 191, 79), ac)):
        d.ellipse([tx1 - (34 + i * 28) * k, ty0 + 13 * k, tx1 - (16 + i * 28) * k, ty0 + 31 * k], fill=c)
    fm = mono(int(25 * k), 500)
    fmb = mono(int(25 * k), 800)
    usuario = "reboot@" + ident
    d.text((tx0 + 26 * k, ty0 + 62 * k), usuario, font=fmb, fill=ac)
    d.text((tx0 + 26 * k + d.textlength(usuario, font=fmb), ty0 + 62 * k), ":~$ ficha", font=fm, fill=(230, 233, 231))
    logo(img, tx0 + 150 * k, ty0 + 260 * k, 250 * k, trazo=(235, 238, 236), verde=ac)
    d = ImageDraw.Draw(img)
    lineas = [("Equipo", apodo or modelo.split(" ", 1)[1]), ("SO", sistema), ("CPU", cpu.replace("Intel Core ", "")),
              ("RAM", ram), ("Disco", disco), ("Garantía", "1 año"), ("Estado", "vendido :)" if vendido else "listo para irse a casa")]
    for i, (a, b) in enumerate(lineas):
        yy = ty0 + (118 + i * 42) * k
        d.text((tx0 + 320 * k, yy), a, font=fmb, fill=ac)
        d.text((tx0 + 320 * k + 150 * k, yy), b, font=fm, fill=(226, 230, 228))
    for i, c in enumerate(((237, 106, 94), (245, 191, 79), ac, (70, 190, 255), (190, 130, 255), (235, 238, 236))):
        d.rectangle([tx0 + (320 + i * 44) * k, ty0 + 424 * k, tx0 + (356 + i * 44) * k, ty0 + 452 * k], fill=c)
    d.text((tx0 + 26 * k, ty0 + 474 * k), usuario, font=fmb, fill=ac)
    xx = tx0 + 26 * k + d.textlength(usuario, font=fmb)
    d.text((xx, ty0 + 474 * k), ":~$ ", font=fm, fill=(230, 233, 231))
    xx += d.textlength(":~$ ", font=fm)
    d.rectangle([xx, ty0 + 476 * k, xx + 14 * k, ty0 + 506 * k], fill=ac)
    # barra de tareas
    bh = int(52 * k)
    d.rectangle([0, h - bh, w, h], fill=(20, 23, 22))
    d.rounded_rectangle([10 * k, h - bh + 8 * k, 46 * k, h - 8 * k], radius=8 * k, fill=ac)
    logo(img, 28 * k, h - bh / 2, 40 * k, trazo=(10, 14, 12), verde=(10, 14, 12))
    d = ImageDraw.Draw(img)
    for i, c in enumerate(((240, 120, 60), (90, 160, 240), (235, 190, 90), (60, 64, 63), (60, 64, 63))):
        xx = (70 + i * 50) * k
        d.rounded_rectangle([xx, h - bh + 9 * k, xx + 34 * k, h - 9 * k], radius=8 * k, fill=c)
        if i >= 3:
            d.rectangle([xx + 8 * k, h - 5 * k, xx + 26 * k, h - 2 * k], fill=ac)
    fr = archivo(int(21 * k), 600, 100)
    hora = "18:%02d" % rnd.randint(31, 49)
    d.text((w - 82 * k, h - bh + 14 * k), hora, font=fr, fill=(232, 235, 233))
    for i in range(3):
        d.ellipse([w - (130 + i * 34) * k, h - bh + 18 * k, w - (114 + i * 34) * k, h - bh + 34 * k],
                  outline=(200, 205, 202), width=max(1, int(2 * k)))
    return img


# ----------------------------------------------------------------- etiquetas --
def etiqueta(eq):
    ident, apodo, modelo, cpu, ram, disco, sistema, precio, vendido = eq
    W, H = 1480, 1050
    img = Image.new("RGB", (W, H), CREAM)
    img = ruido_papel(img, 6, hash(ident) % 1000)
    d = ImageDraw.Draw(img)
    d.rectangle([28, 28, W - 28, H - 28], outline=(60, 62, 58), width=5)
    marca(d, img, 64, 60, 70, color=INK, verde=(24, 170, 84))
    d = ImageDraw.Draw(img)
    d.text((W - 64, 78), sistema, font=mono(44, 700), fill=(24, 150, 76), anchor="ra")
    y = 150
    if apodo:
        d.text((70, y), "«" + apodo + "»", font=mano(180, 700), fill=INK)
        d.text((76, y + 212), modelo, font=archivo(58, 650, 100), fill=(70, 72, 68))
    else:
        partes = modelo.split(" ", 1)
        d.text((72, y + 14), partes[0], font=archivo(60, 600, 100), fill=(90, 92, 88))
        nombre = partes[1]
        tam = 140
        while d.textlength(nombre, font=archivo(tam, 850, 100)) > W - 150:
            tam -= 6
        d.text((70, y + 84), nombre, font=archivo(tam, 850, 100), fill=INK)
    d.text((76, y + 300), f"{cpu.replace('Intel Core ', '')} · {ram} · {disco}", font=mono(50, 600), fill=(60, 62, 58))
    # precio
    fp = archivo(430, 900, 100)
    txt = f"{precio} €"
    col = (165, 162, 152) if vendido else INK
    d.text((W - 76, H - 128), txt, font=fp, fill=col, anchor="rs")
    d.text((76, H - 100), "IVA incluido · 1 año de garantía", font=mono(36, 500), fill=(90, 92, 88))
    if vendido:
        capa = Image.new("RGBA", (1020, 300), (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        rojo = (206, 36, 36, 240)
        dc.rounded_rectangle([8, 8, 1012, 292], radius=26, outline=rojo, width=20)
        dc.text((510, 146), "VENDIDO", font=archivo(200, 900, 108), fill=rojo, anchor="mm")
        capa = capa.rotate(8, expand=True, resample=Image.BICUBIC)
        img.paste(capa, (int(W / 2 - capa.width / 2 + 60), int(H - 330 - capa.height / 2)), capa)
    return img


def tarjeta(lineas, tam=(900, 520), fondo=CREAM, tinta=INK, f=None, borde=True):
    img = ruido_papel(Image.new("RGB", tam, fondo), 6, len(lineas[0]))
    d = ImageDraw.Draw(img)
    if borde:
        d.rectangle([16, 16, tam[0] - 16, tam[1] - 16], outline=tinta, width=4)
    alto = sum(t for _, t, _ in lineas) * 1.1
    y = (tam[1] - alto) / 2
    for txt, t, tipo in lineas:
        ff = {"mano": mano, "mono": mono, "arch": archivo}[tipo](t, 700)
        d.text((tam[0] / 2, y + t * 0.55), txt, font=ff, fill=tinta, anchor="mm")
        y += t * 1.1
    return img


# ------------------------------------------------------------------ carteles --
def cartel_linux():
    W, H = 1400, 1980
    fondo = (13, 20, 17)
    img = degradado(W, H, (16, 26, 21), (9, 13, 12))
    d = ImageDraw.Draw(img)
    # ilustracion original: un chip con pulso (el corazon del equipo)
    cx, cy, s = W / 2, 690, 330
    for i in range(9):
        t = (i - 4) * 70
        for (ax, ay, bx, by) in ((cx + t, cy - s - 95, cx + t, cy - s), (cx + t, cy + s, cx + t, cy + s + 95),
                                 (cx - s - 95, cy + t, cx - s, cy + t), (cx + s, cy + t, cx + s + 95, cy + t)):
            d.line([(ax, ay), (bx, by)], fill=(208, 200, 180), width=18)
    d.rounded_rectangle([cx - s, cy - s, cx + s, cy + s], radius=58, fill=(28, 40, 34), outline=(208, 200, 180), width=14)
    d.rounded_rectangle([cx - s + 56, cy - s + 56, cx + s - 56, cy + s - 56], radius=30, outline=(60, 82, 70), width=6)
    pts = [(-250, 0), (-150, 0), (-105, -60), (-60, 150), (0, -210), (55, 95), (95, 0), (250, 0)]
    pts = [(cx + a, cy + b + 10) for a, b in pts]
    brillo = Image.new("RGB", (W, H), (0, 0, 0))
    db = ImageDraw.Draw(brillo)
    db.line(pts, fill=GREEN, width=44, joint="curve")
    brillo = brillo.filter(ImageFilter.GaussianBlur(26))
    img = Image.composite(Image.new("RGB", (W, H), GREEN), img, brillo.convert("L").point(lambda v: int(v * 0.5)))
    d = ImageDraw.Draw(img)
    d.line(pts, fill=GREEN, width=22, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - 11, p[1] - 11, p[0] + 11, p[1] + 11], fill=GREEN)
    d.text((W / 2, 1300), "Linux", font=archivo(330, 900, 118), fill=(240, 234, 218), anchor="mm")
    d.text((W / 2, 1560), "dentro", font=archivo(250, 900, 118), fill=GREEN, anchor="mm")
    d.text((W / 2, 1760), "(y tan a gusto)", font=mano(130, 600), fill=(208, 200, 180), anchor="mm")
    d.text((W / 2, 1890), "sin licencias  ·  sin prisas  ·  con actualizaciones", font=mono(34, 500), fill=(130, 150, 138), anchor="mm")
    d.rectangle([40, 40, W - 40, H - 40], outline=(60, 82, 70), width=4)
    _ = fondo
    return img


def cartel_frase():
    W, H = 1400, 1980
    img = ruido_papel(Image.new("RGB", (W, H), (238, 230, 212)), 5, 3)
    d = ImageDraw.Draw(img)
    f = archivo(250, 900, 112)
    y = 250
    for i, t in enumerate(("Tu PC", "no está", "muerto.")):
        d.text((110, y), t, font=f, fill=INK)
        y += 262
    d.rectangle([118, y + 30, 118 + 760, y + 62], fill=(30, 190, 96))
    d.text((112, y + 150), "Solo necesita", font=mano(190, 650), fill=(60, 62, 58))
    d.text((112, y + 330), "un", font=mano(190, 650), fill=(60, 62, 58))
    marca(d, img, 300, y + 372, 150, color=INK, verde=(24, 170, 84), con_logo=False)
    d = ImageDraw.Draw(img)
    logo(img, W - 250, H - 250, 300, trazo=INK, verde=(24, 170, 84))
    d = ImageDraw.Draw(img)
    d.text((112, H - 170), "taller de segundas oportunidades", font=mono(38, 600), fill=(90, 92, 88))
    return img


def cartel_logo():
    W, H = 1400, 1400
    img = degradado(W, H, (10, 13, 12), (17, 22, 20))
    logo(img, W / 2, 560, 900)
    d = ImageDraw.Draw(img)
    f = archivo(170, 850, 118)
    tw = d.textlength("reboot_", font=f)
    d.text((W / 2 - tw / 2, 1010), "reboot", font=f, fill=(240, 240, 235))
    d.text((W / 2 - tw / 2 + d.textlength("reboot", font=f), 1010), "_", font=f, fill=GREEN)
    d.text((W / 2, 1270), "ordenadores con segunda vida", font=mono(40, 500), fill=(140, 150, 145), anchor="mm")
    return img


def rotulo():
    W, H = 4096, 520
    img = degradado(W, H, (15, 19, 17), (10, 13, 12))
    d = ImageDraw.Draw(img)
    alto = 250
    f = archivo(alto, 850, 118)
    ancho = alto * 1.32 + d.textlength("reboot_", font=f)
    marca(d, img, W / 2 - ancho / 2, 108, alto, color=(240, 236, 224))
    d = ImageDraw.Draw(img)
    fs = mono(58, 600)
    d.text((300, H / 2 + 6), "ORDENADORES CON SEGUNDA VIDA", font=fs, fill=(196, 190, 172), anchor="lm")
    d.text((W - 300, H / 2 + 6), "REPARACIÓN · PIEZAS · LINUX", font=fs, fill=(196, 190, 172), anchor="rm")
    return img


def pizarra():
    """Texto de tiza con canal alfa (se superpone al tablero del modelo)."""
    W, H = 900, 1300
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tiza = (238, 236, 228, 235)
    y = 90
    for t, tam, col in (("Tu PC", 220, tiza), ("no está", 220, tiza), ("muerto", 240, (120, 255, 160, 240)),
                        ("(solo dormido)", 120, tiza)):
        d.text((W / 2, y + tam * 0.45), t, font=mano(tam, 700), fill=col, anchor="mm")
        y += tam * 0.86
    d.line([(160, y + 50), (W - 160, y + 50)], fill=tiza, width=9)
    y += 110
    for t, tam in (("pasa y lo", 150), ("despertamos", 150)):
        d.text((W / 2, y + tam * 0.45), t, font=mano(tam, 600), fill=tiza, anchor="mm")
        y += tam * 0.9
    d.text((W / 2, y + 90), "reboot_", font=archivo(110, 850, 118), fill=(120, 255, 160, 240), anchor="mm")
    # textura de tiza: se comen trocitos de alfa
    a = img.split()[3]
    n = Image.effect_noise((W, H), 90).point(lambda v: 255 if v > 92 else 120)
    a = Image.composite(a, Image.new("L", (W, H), 0), n).filter(ImageFilter.GaussianBlur(0.8))
    img.putalpha(a)
    return img


def main():
    os.makedirs(GEN, exist_ok=True)
    for i, eq in enumerate(EQUIPOS):
        etiqueta(eq).save(os.path.join(GEN, f"tag_{eq[0]}.png"))
        if eq[0] in ("elitedesk800", "optiplex7050"):
            escritorio(1920, 1080, eq, i).save(os.path.join(GEN, f"screen_{eq[0]}.png"))
        else:
            escritorio(1600, 1000, eq, i).save(os.path.join(GEN, f"screen_{eq[0]}.png"))
    escritorio(1600, 1000, ("taller", "En el banco", "x Portátil", "pendiente", "pendiente", "SSD nuevo", "Linux Mint", 0, False),
               9).save(os.path.join(GEN, "screen_taller.png"))
    cartel_linux().save(os.path.join(GEN, "poster_linux.png"))
    cartel_frase().save(os.path.join(GEN, "poster_frase.png"))
    cartel_logo().save(os.path.join(GEN, "poster_logo.png"))
    rotulo().save(os.path.join(GEN, "fascia.png"))
    pizarra().save(os.path.join(GEN, "pizarra.png"))
    tarjeta([("Este todavía no.", 150, "mano"), ("(pero dadnos tiempo)", 96, "mano")]).save(os.path.join(GEN, "card_clasico.png"))
    tarjeta([("ABIERTO", 150, "arch"), ("pasa sin miedo", 110, "mano")], fondo=(16, 20, 18), tinta=(236, 232, 220)).save(
        os.path.join(GEN, "card_abierto.png"))
    for nom, txt, sub in (("ssd", "SSD nuevos", "el cambio que más se nota"), ("ram", "Memoria RAM", "DDR3 y DDR4"),
                          ("fan", "Ventiladores", "silencio, por favor"), ("cables", "Cables", "sí, ese también")):
        tarjeta([(txt, 100, "arch"), (sub, 84, "mano")], tam=(900, 420), fondo=(206, 178, 138)).save(os.path.join(GEN, f"label_{nom}.png"))
    print("Texturas generadas en", GEN)


if __name__ == "__main__":
    main()
