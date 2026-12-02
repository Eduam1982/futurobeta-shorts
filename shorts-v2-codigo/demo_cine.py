"""Demo 15 s, estilo cinematográfico (tema real del día a día): ¿Por qué tu celular se calienta?
Uso: python3 demo_cine.py            -> render completo (demo_cine.mp4)
     python3 demo_cine.py 1.0 5.5 ... -> cuadros de revisión chk_cine_<t>.png
"""
import math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from multiprocessing import Pool
from engine import F, clamp, ease_out, ease_in_out, ease_back

VW, VH, FPS, DUR = 1080, 1920, 30, 15.0
YEL = (255, 210, 60); WHITE = (248, 248, 252); RED = (255, 80, 60); ORANGE = (255, 150, 60)
CYAN = (90, 220, 255); GREEN = (90, 230, 140)

def lerp(a, b, k): return a + (b - a) * k
def lerpc(a, b, k): return tuple(int(lerp(x, y, k)) for x, y in zip(a, b))
def seg(t, a, b): return clamp((t - a) / (b - a))

# ---------------- mundo (lienzo grande, se recorta con la cámara) ----------------
BW, BH, HOR = 1700, 2700, 1500
def grad(w, h, stops):
    y = np.linspace(0, 1, h)[:, None]
    arr = np.zeros((h, w, 3))
    for c in range(3):
        arr[..., c] = np.interp(y, [s[0] for s in stops], [s[1][c] for s in stops])
    return Image.fromarray(arr.astype(np.uint8)).convert("RGBA")

def soft(size, col, a0=255, power=2.0, sx=1.0, sy=1.0):
    w, h = int(size * sx), int(size * sy)
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    a = np.clip(1 - r, 0, 1) ** power * a0
    arr = np.zeros((h, w, 4), np.uint8); arr[..., :3] = col; arr[..., 3] = a.astype(np.uint8)
    return Image.fromarray(arr)

def build_world():
    r = random.Random(11)
    hk = HOR / BH
    w = grad(BW, BH, [(0, (8, 8, 30)), (0.30, (34, 22, 70)), (hk - 0.08, (120, 60, 110)),
                      (hk - 0.01, (250, 150, 100)), (hk, (255, 190, 130)), (hk + 0.02, (60, 32, 70)),
                      (1, (10, 6, 20))])
    d = ImageDraw.Draw(w)
    for _ in range(260):  # estrellas
        x, y = r.uniform(0, BW), r.uniform(0, HOR * 0.6); s = r.uniform(0.8, 2.4)
        b = r.randint(150, 255); d.ellipse((x - s, y - s, x + s, y + s), fill=(b, b, 255, 255))
    # niebla rosada en el horizonte
    w.alpha_composite(soft(1400, (255, 170, 160), 120, 1.5, 1.6, 0.35), (-200, HOR - 300))
    w.alpha_composite(soft(1400, (255, 150, 130), 90, 1.5, 1.4, 0.3), (600, HOR - 240))
    # luces de ciudad desenfocadas (bokeh) en dos capas
    for blur, n, rr in ((3, 420, (2, 6)), (14, 70, (14, 34))):
        L = Image.new("RGBA", (BW, BH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        for _ in range(n):
            x = r.uniform(-50, BW + 50); y = r.uniform(HOR + 20, BH) if blur == 3 else r.uniform(HOR + 120, BH + 100)
            s = r.uniform(*rr) * (0.6 + 0.8 * (y - HOR) / (BH - HOR))
            c = r.choice([(255, 180, 90), (255, 140, 70), (255, 210, 150), (255, 120, 90), (180, 200, 255)])
            dl.ellipse((x - s, y - s, x + s, y + s), fill=c + (r.randint(140, 235),))
        w.alpha_composite(L.filter(ImageFilter.GaussianBlur(blur)))
    # torre de antena lejana (silueta) a la derecha
    tx, ty, th = 1290, HOR + 6, 420
    sil = (14, 10, 26, 255)
    d = ImageDraw.Draw(w)
    d.polygon([(tx - 46, ty), (tx + 46, ty), (tx + 5, ty - th), (tx - 5, ty - th)], outline=sil, fill=None)
    for k in range(9):
        y0 = ty - th * k / 9; y1 = ty - th * (k + 1) / 9
        x0 = 46 - 41 * k / 9; x1 = 46 - 41 * (k + 1) / 9
        d.line([(tx - x0, y0), (tx + x1, y1)], fill=sil, width=4); d.line([(tx + x0, y0), (tx - x1, y1)], fill=sil, width=4)
        d.line([(tx - x0, y0), (tx + x0, y0)], fill=sil, width=4)
    d.line([(tx - 46, ty), (tx - 5, ty - th)], fill=sil, width=7); d.line([(tx + 46, ty), (tx + 5, ty - th)], fill=sil, width=7)
    for k, s in ((0.8, 1), (0.62, -1)):
        yy = ty - th * k
        d.rectangle((tx + s * 10 - 9, yy - 26, tx + s * 10 + 9, yy + 26), fill=sil)
    d.line([(tx, ty - th), (tx, ty - th - 70)], fill=sil, width=5)
    return w, (tx, ty - th - 70)

WORLD, TOWER_TOP = build_world()
GLOW_R = soft(300, (255, 60, 40), 255, 2.2)
GLOW_O = soft(900, (255, 90, 40), 255, 1.3)
GLOW_C = soft(900, (80, 200, 255), 170, 1.8)

def camera(t):
    """centro (cx, cy) en el mundo y zoom"""
    keys = [(0.0, (850, 1700, 1.40)), (0.7, (850, 1650, 1.18)), (3.6, (850, 1620, 1.24)),
            (4.5, (900, 1420, 1.00)), (7.6, (930, 1400, 1.04)), (11.4, (930, 1400, 1.04)),
            (12.2, (1060, 1330, 1.30)), (15.0, (1080, 1320, 1.36))]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            k = ease_in_out(seg(t, t0, t1)) if t0 != 0.0 else ease_out(seg(t, t0, t1))
            return tuple(lerp(x, y, k) for x, y in zip(a, b))
    return keys[-1][1]

def world_view(t):
    cx, cy, z = camera(t)
    cw, ch = VW / z, VH / z
    x0 = clamp(cx - cw / 2, 0, BW - cw); y0 = clamp(cy - ch / 2, 0, BH - ch)
    fr = WORLD.resize((VW, VH), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
    to_scr = lambda wx, wy: ((wx - x0) * z, (wy - y0) * z)
    return fr, to_scr, z

# ---------------- teléfono ----------------
def phone(s, bars, batt, heat, cool=0.0, warn=0.0, plane=0.0, t=0.0):
    """dibuja el teléfono a escala s (supermuestreo x2)"""
    S = 2; pw, ph = int(400 * s * S), int(820 * s * S)
    im = Image.new("RGBA", (pw + 40, ph + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    o = 20; R = int(62 * s * S)
    d.rounded_rectangle((o, o, o + pw, o + ph), R, fill=(30, 30, 40, 255), outline=(150, 150, 170, 255), width=max(2, int(5 * s * S)))
    m = int(16 * s * S); sx0, sy0, sx1, sy1 = o + m, o + m, o + pw - m, o + ph - m
    scr = grad(sx1 - sx0, sy1 - sy0, [(0, (70, 60, 170)), (0.55, (150, 80, 170)), (1, (240, 130, 140))])
    mk = Image.new("L", scr.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, scr.width - 1, scr.height - 1), R - m, fill=255)
    im.paste(scr, (sx0, sy0), mk)
    d = ImageDraw.Draw(im); u = s * S
    d.rounded_rectangle((o + pw / 2 - 40 * u, sy0 + 14 * u, o + pw / 2 + 40 * u, sy0 + 44 * u), int(16 * u), fill=(10, 10, 14, 255))
    # barra de estado
    d.text((sx0 + 34 * u, sy0 + 16 * u), "8:15", font=F(int(26 * u), "Bold"), fill=WHITE)
    bx = sx1 - 128 * u
    if plane > 0.5:
        px, py = bx + 20 * u, sy0 + 31 * u
        d.polygon([(px - 22 * u, py), (px + 22 * u, py - 3 * u), (px + 22 * u, py + 3 * u)], fill=WHITE)
        d.polygon([(px - 2 * u, py), (px + 8 * u, py - 18 * u), (px + 13 * u, py - 18 * u), (px + 8 * u, py)], fill=WHITE)
        d.polygon([(px - 2 * u, py), (px + 8 * u, py + 18 * u), (px + 13 * u, py + 18 * u), (px + 8 * u, py)], fill=WHITE)
    else:
        for i in range(4):
            hh = (10 + 7 * i) * u; x = bx + i * 11 * u
            on = i < bars
            d.rectangle((x, sy0 + 44 * u - hh, x + 7 * u, sy0 + 44 * u), fill=WHITE if on else (255, 255, 255, 70))
    bx2 = sx1 - 70 * u
    d.rounded_rectangle((bx2, sy0 + 20 * u, bx2 + 50 * u, sy0 + 42 * u), int(5 * u), outline=WHITE, width=max(1, int(2 * u)))
    bc = GREEN if batt > 0.5 else (YEL if batt > 0.25 else RED)
    d.rectangle((bx2 + 4 * u, sy0 + 24 * u, bx2 + 4 * u + 42 * u * batt, sy0 + 38 * u), fill=bc)
    # reloj grande
    f = F(int(150 * u), "Bold"); tw = d.textlength("8:15", font=f)
    d.text((o + pw / 2 - tw / 2, sy0 + 150 * u), "8:15", font=f, fill=(255, 255, 255, 235))
    f2 = F(int(30 * u), "SemiBold"); txt = "martes, 1 de diciembre"; tw = d.textlength(txt, font=f2)
    d.text((o + pw / 2 - tw / 2, sy0 + 120 * u), txt, font=f2, fill=(255, 255, 255, 210))
    # aviso de temperatura
    if warn > 0:
        a = int(255 * warn); yy = sy0 + 400 * u + (1 - ease_out(warn)) * 40 * u
        d.rounded_rectangle((sx0 + 26 * u, yy, sx1 - 26 * u, yy + 120 * u), int(26 * u), fill=(250, 250, 252, int(a * 0.92)))
        cx, cy = sx0 + 80 * u, yy + 60 * u
        d.polygon([(cx, cy - 26 * u), (cx + 28 * u, cy + 22 * u), (cx - 28 * u, cy + 22 * u)], fill=(255, 150, 40, a))
        d.text((cx - 4 * u, cy - 14 * u), "!", font=F(int(30 * u), "Black"), fill=(30, 30, 30, a))
        d.text((cx + 46 * u, yy + 24 * u), "Temperatura alta", font=F(int(28 * u), "Bold"), fill=(20, 20, 30, a))
        d.text((cx + 46 * u, yy + 62 * u), "Rendimiento limitado", font=F(int(23 * u), "Medium"), fill=(70, 70, 90, a))
    # tinte de calor (rojo) o frío (azul) sobre la pantalla
    for col, k in (((255, 60, 30), heat * 0.55), ((60, 180, 255), cool * 0.18)):
        if k > 0.01:
            ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
            g = soft(int(ph * 1.1), col, int(255 * k), 1.2, pw / ph * 1.2, 1.0)
            ov.alpha_composite(g, (int(o + pw / 2 - g.width / 2), int(o + ph * 0.62 - g.height / 2)))
            ov.putalpha(Image.composite(ov.getchannel("A"), Image.new("L", im.size, 0), im.getchannel("A")))
            im.alpha_composite(ov)
    # brillo de vidrio
    hl = Image.new("RGBA", im.size, (0, 0, 0, 0)); dh = ImageDraw.Draw(hl)
    dh.polygon([(sx0, sy0 + ph * 0.05), (sx0 + pw * 0.55, sy0), (sx0, sy0 + ph * 0.42)], fill=(255, 255, 255, 22))
    im.alpha_composite(hl)
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)

def paste_c(fr, im, cx, cy, alpha=1.0):
    if alpha < 0.99:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def embers(fr, t, cx, cy, spread, k, n=26, seed=3):
    if k <= 0.01: return
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(L); r = random.Random(seed)
    for i in range(n):
        ph = r.random(); sp = r.uniform(0.25, 0.5); x0 = r.uniform(-spread, spread)
        p = (t * sp + ph) % 1.0
        x = cx + x0 + math.sin(t * 2 + i) * 18; y = cy - p * 520
        a = int(230 * k * math.sin(p * math.pi)); s = r.uniform(3, 7)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(255, r.randint(120, 200), 60, a))
    fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(1.5))); fr.alpha_composite(L)

def shimmer(fr, t, cx, top, width, k):
    if k <= 0.01: return
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for j in range(5):
        xb = cx - width / 2 + width * (j + 0.5) / 5
        pts = [(xb + math.sin(t * 5 + y * 0.03 + j) * 14, top - y) for y in range(0, 300, 12)]
        d.line(pts, fill=(255, 200, 160, int(70 * k)), width=6)
    fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(4)))

def waves(fr, t, x, y, tx, ty, strain, k, solid=0.0):
    """ondas de señal del teléfono hacia la antena"""
    if k <= 0.01: return
    ang = math.degrees(math.atan2(ty - y, tx - x))
    dist = math.hypot(tx - x, ty - y)
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    col = lerpc(CYAN, (255, 110, 70), strain)
    speed = lerp(260, 620, strain)
    for i in range(7):
        rr = (t * speed + i * dist / 7) % dist
        a = int(255 * k * (1 - rr / dist) ** 0.8)
        wdt = int(lerp(5, 11, strain))
        spread = lerp(28, 46, strain)
        d.arc((x - rr, y - rr, x + rr, y + rr), ang - spread, ang + spread, fill=col + (a,), width=wdt)
    # rayo hacia la antena: entrecortado (débil) o continuo (fuerte)
    nseg = 26
    for i in range(nseg):
        if solid < 0.5 and (math.sin(t * 23 + i * 1.7) > 0.1 or i > nseg * 0.75): continue
        p0, p1 = i / nseg, (i + 0.6) / nseg
        c2 = lerpc(col, GREEN, solid)
        d.line([(lerp(x, tx, p0), lerp(y, ty, p0)), (lerp(x, tx, p1), lerp(y, ty, p1))], fill=c2 + (int(230 * k),), width=5)
    fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(7))); fr.alpha_composite(L)

def chip(fr, t, t0, x, y, text, col, txtc=(20, 18, 30)):
    k = seg(t, t0, t0 + 0.4)
    if k <= 0: return
    f = F(52, "Black"); tw = ImageDraw.Draw(fr).textlength(text, font=f)
    w, h = int(tw + 64), 92
    im = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 30, 30 + w, 30 + h), 46, fill=col + (255,))
    sh = im.filter(ImageFilter.GaussianBlur(14)); sh.putalpha(sh.getchannel("A").point(lambda v: v // 2))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.alpha_composite(sh); out.alpha_composite(im)
    ImageDraw.Draw(out).text((62, 38), text, font=f, fill=txtc)
    s = max(0.05, ease_back(k))
    out = out.resize((max(1, int(out.width * s)), max(1, int(out.height * s))), Image.BILINEAR)
    paste_c(fr, out, x, y + math.sin(t * 2.5) * 6)

# ---------------- vista interna (chip y batería) ----------------
def inside(t, k_heat, batt):
    fr = grad(VW, VH, [(0, (12, 8, 26)), (0.5, (30, 12, 34)), (1, (8, 6, 16))])
    fr.alpha_composite(soft(1300, lerpc((255, 160, 60), (255, 50, 30), k_heat), int(70 + 90 * k_heat), 1.6), (540 - 650, 860 - 650))
    S = 2; im = Image.new("RGBA", (VW * S, VH * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    X = lambda v: v * S
    d.rounded_rectangle((X(230), X(300), X(850), X(1640)), X(90), fill=(18, 40, 44, 255), outline=(120, 140, 160, 255), width=X(5))
    r = random.Random(4)
    for _ in range(46):  # pistas
        x0 = r.uniform(270, 810); y0 = r.uniform(340, 1600)
        if r.random() < 0.5: pts = [(x0, y0), (x0 + r.uniform(-140, 140), y0), (x0 + r.uniform(-140, 140), y0 + r.uniform(-90, 90))]
        else: pts = [(x0, y0), (x0, y0 + r.uniform(-120, 120))]
        d.line([(X(a), X(b)) for a, b in pts], fill=(70, 200, 190, 90), width=X(3))
    for _ in range(18):  # componentes
        x0 = r.uniform(280, 760); y0 = r.uniform(360, 1200); w = r.uniform(26, 70); h = r.uniform(18, 50)
        d.rounded_rectangle((X(x0), X(y0), X(x0 + w), X(y0 + h)), X(4), fill=(40, 46, 56, 255))
    # chip de radio (el que trabaja de más)
    cx, cy, cs = 540, 760, 250
    hc = lerpc((90, 100, 120), (255, 90, 40), k_heat)
    for i in range(9):
        o = -cs / 2 + 18 + i * (cs - 36) / 8
        for (a, b, c, e) in ((cx + o - 5, cy - cs / 2 - 26, cx + o + 5, cy - cs / 2), (cx + o - 5, cy + cs / 2, cx + o + 5, cy + cs / 2 + 26),
                             (cx - cs / 2 - 26, cy + o - 5, cx - cs / 2, cy + o + 5), (cx + cs / 2, cy + o - 5, cx + cs / 2 + 26, cy + o + 5)):
            d.rectangle((X(a), X(b), X(c), X(e)), fill=(200, 190, 150, 255))
    d.rounded_rectangle((X(cx - cs / 2), X(cy - cs / 2), X(cx + cs / 2), X(cy + cs / 2)), X(22), fill=(28, 28, 34, 255), outline=hc + (255,), width=X(6))
    f = F(X(46), "Black"); tw = d.textlength("RADIO", font=f)
    d.text((X(cx) - tw / 2, X(cy - 28)), "RADIO", font=f, fill=hc + (255,))
    # batería
    bx0, by0, bx1, by1 = 300, 1300, 780, 1500
    d.rounded_rectangle((X(bx0), X(by0), X(bx1), X(by1)), X(26), fill=(26, 26, 32, 255), outline=(200, 200, 215, 255), width=X(6))
    d.rounded_rectangle((X(bx1), X(by0 + 70), X(bx1 + 24), X(by1 - 70)), X(6), fill=(200, 200, 215, 255))
    bc = GREEN if batt > 0.5 else (YEL if batt > 0.3 else RED)
    d.rounded_rectangle((X(bx0 + 16), X(by0 + 16), X(bx0 + 16 + (bx1 - bx0 - 32) * batt), X(by1 - 16)), X(16), fill=bc + (255,))
    pct = f"{int(round(batt * 100))} %"; f = F(X(70), "Black"); tw = d.textlength(pct, font=f)
    d.text((X(540) - tw / 2, X(1358)), pct, font=f, fill=(255, 255, 255, 255))
    im = im.resize((VW, VH), Image.LANCZOS)
    # brillo de calor del chip
    g = soft(int(500 + 260 * k_heat + 40 * math.sin(t * 9)), hc, int(110 + 140 * k_heat), 2.0)
    fr.alpha_composite(g, (int(cx - g.width / 2), int(cy - g.height / 2)))
    fr.alpha_composite(im)
    g2 = soft(int(300 + 120 * k_heat), (255, 200, 120), int(90 * k_heat), 2.4)
    fr.alpha_composite(g2, (int(cx - g2.width / 2), int(cy - g2.height / 2)))
    embers(fr, t, cx, cy - 120, 120, k_heat, n=30, seed=9)
    shimmer(fr, t, cx, cy - 150, 260, k_heat)
    return fr

# ---------------- subtítulos arriba (2-4 palabras) ----------------
CAPS = [(0.25, 1.9, "¿Por qué tu celular"), (1.9, 3.6, "se calienta?"), (3.9, 5.5, "Con poca señal,"),
        (5.5, 7.5, "grita más fuerte"), (7.9, 9.5, "gasta más energía"), (9.5, 11.3, "y se calienta."),
        (11.6, 13.2, "Busca señal"), (13.2, 15.0, "o modo avión.")]
def captions(fr, t):
    for a, b, txt in CAPS:
        if not a <= t < b: continue
        words = txt.split(); n = len(words)
        cur = min(n - 1, int((t - a) / ((b - a) * 0.8) * n))
        f = F(84, "ExtraBold"); d = ImageDraw.Draw(fr)
        widths = [d.textlength(w, font=f) for w in words]; sp = 22
        total = sum(widths) + sp * (n - 1); x = VW / 2 - total / 2; y = 250
        k = ease_out(seg(t, a, a + 0.25))
        L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        for i, w in enumerate(words):
            if i > cur: c = (255, 255, 255, 120)
            elif i == cur: c = YEL + (255,)
            else: c = WHITE + (255,)
            dl.text((x, y + (1 - k) * 30), w, font=f, fill=c); x += widths[i] + sp
        sh = L.filter(ImageFilter.GaussianBlur(8)); sh = Image.merge("RGBA", (*Image.new("RGB", L.size, (0, 0, 0)).split(), sh.getchannel("A")))
        fr.alpha_composite(sh); fr.alpha_composite(sh); fr.alpha_composite(L)

# ---------------- cuadro ----------------
def outside(t):
    fr, to_scr, z = world_view(t)
    tx, ty = to_scr(*TOWER_TOP)
    # luz roja de la antena
    b = 0.5 + 0.5 * math.sin(t * 5)
    g = GLOW_R.resize((int(140 + 80 * b), int(140 + 80 * b)))
    paste_c(fr, g, tx, ty, 0.6 + 0.4 * b)
    ImageDraw.Draw(fr).ellipse((tx - 7, ty - 7, tx + 7, ty + 7), fill=(255, 90, 80, 255))
    # trayectoria del teléfono
    keys = [(0.0, (540, 1080, 1.30)), (0.7, (540, 1060, 1.12)), (3.6, (540, 1040, 1.18)),
            (4.5, (330, 1330, 0.62)), (7.6, (330, 1330, 0.66)), (11.4, (330, 1330, 0.66)),
            (12.2, (380, 1180, 0.80)), (15.0, (390, 1170, 0.84))]
    for (t0, a), (t1, bb) in zip(keys, keys[1:]):
        if t <= t1:
            k = ease_in_out(seg(t, t0, t1)) if t0 else ease_out(seg(t, t0, t1))
            px, py, s = (lerp(x, y, k) for x, y in zip(a, bb)); break
    else:
        px, py, s = keys[-1][1]
    heat = clamp(seg(t, 0.0, 1.2) - seg(t, 11.6, 13.0))
    cool = seg(t, 11.8, 13.0)
    strain = seg(t, 4.5, 7.0) * (1 - seg(t, 11.6, 12.4))
    # aura
    au = GLOW_O.resize((int(900 * s * (1 + 0.06 * math.sin(t * 7))),) * 2)
    paste_c(fr, au, px, py, clamp((0.8 + 0.2 * math.exp(-((t - 0.5) / 0.25) ** 2)) * heat))
    paste_c(fr, au, px, py, 0.6 * heat)
    if cool > 0: paste_c(fr, GLOW_C.resize((int(900 * s),) * 2), px, py, 0.7 * cool)
    shimmer(fr, t, px, py - 410 * s, 300 * s, heat * (1 - seg(t, 4.2, 4.6)))
    # ondas hacia la antena
    wk = seg(t, 4.3, 4.9) * (1 - seg(t, 7.5, 7.9)) + seg(t, 11.9, 12.5)
    wk *= 1 - seg(t, 13.8, 14.1)
    waves(fr, t, px + 60 * s, py - 300 * s, tx, ty, strain, clamp(wk), solid=seg(t, 12.3, 12.6))
    # barras de señal: 1 (parpadea) -> se llenan en D
    bars = 1 if (t < 12.2 and (math.sin(t * 9) > -0.6)) else (0 if t < 12.2 else 1 + int(clamp((t - 12.2) / 0.9) * 3))
    batt = 0.38 - 0.10 * seg(t, 4.5, 11.4)
    ph = phone(s, bars, batt, heat, cool, warn=seg(t, 1.9, 2.3) * (1 - seg(t, 3.6, 3.9)), plane=1.0 if t > 13.9 else 0.0, t=t)
    paste_c(fr, ph, px, py)
    embers(fr, t, px, py - 380 * s, 170 * s, heat * (1 - seg(t, 4.2, 4.6)) + heat * seg(t, 4.6, 5.0) * 0.6, n=24)
    chip(fr, t, 1.3, 540 if t < 3.6 else 330, 1660 if t < 3.6 else 1660, "SEÑAL: 1 RAYA", (255, 255, 255)) if t < 3.75 else None
    if 4.6 <= t < 7.7: chip(fr, t, 4.8, 780, 1150, "ANTENA LEJOS", (255, 255, 255))
    if 5.6 <= t < 7.7: chip(fr, t, 5.8, 400, 1680, "POTENCIA AL MÁXIMO", RED, WHITE)
    if 12.6 <= t: chip(fr, t, 12.8, 540, 1680, "SEÑAL FUERTE = MENOS CALOR", GREEN)
    return fr, (px, py, s)

def frame(t):
    if t < 7.6 or t >= 12.0:
        fr, _ = outside(t)
    else:
        fr = None
    if 7.6 <= t < 12.0:
        kh = seg(t, 8.2, 10.4)
        batt = lerp(0.80, 0.34, seg(t, 8.0, 11.0))
        ins = inside(t, kh, batt)
        if 8.6 <= t: chip(ins, t, 8.6, 540, 1110, "MÁS ENERGÍA", YEL)
        if 9.9 <= t: chip(ins, t, 9.9, 540, 470, "MÁS CALOR", RED, WHITE)
        if t < 8.3:
            zi = ease_out(seg(t, 7.6, 8.3)); z = lerp(0.35, 1.0, zi)
            base = outside(t)[0]
            sub = ins.resize((max(1, int(VW * z)), max(1, int(VH * z))), Image.BILINEAR)
            sub.putalpha(Image.new("L", sub.size, int(255 * clamp(zi * 1.6))))
            px, py = lerp(330, 540, zi), lerp(1030, 960, zi)
            base.alpha_composite(sub, (int(px - sub.width / 2), int(py - sub.height / 2))); fr = base
        elif t < 11.4:
            fr = ins
        else:
            base = outside(t)[0]; ins.putalpha(int(255 * (1 - seg(t, 11.4, 12.0)))); base.alpha_composite(ins); fr = base
    # viñeta
    fr.alpha_composite(VIG)
    captions(fr, t)
    # barra de progreso
    d = ImageDraw.Draw(fr); d.rectangle((0, 0, VW * t / DUR, 9), fill=YEL)
    return fr.convert("RGB")

def _vig():
    yy, xx = np.mgrid[0:VH, 0:VW]
    r = np.sqrt(((xx - VW / 2) / (VW * 0.75)) ** 2 + ((yy - VH / 2) / (VH * 0.72)) ** 2)
    a = (np.clip(r - 0.55, 0, 1) * 330).clip(0, 170).astype(np.uint8)
    arr = np.zeros((VH, VW, 4), np.uint8); arr[..., 3] = a
    return Image.fromarray(arr)
VIG = _vig()

def render_frame(i): return frame(i / FPS).tobytes()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for a in sys.argv[1:]:
            frame(float(a)).save(f"chk_cine_{a}.png")
        sys.exit()
    n = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "demo_cine.tmp.mp4"],
                         stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(render_frame, range(n), chunksize=4):
            p.stdin.write(b)
    p.stdin.close(); p.wait()
    import os; os.replace("demo_cine.tmp.mp4", "demo_cine.mp4")
