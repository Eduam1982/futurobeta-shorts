"""Video 05 — Shorts 3 a 7 (24 dic 2026). Mismo estilo y motor que V05S2 (clase ShortV5: zona segura,
zoom de golpe, SUSCRÍBETE a la mitad, final que empata con el inicio), Beta pequeño al inicio,
voz Francisco (vidIQ) con el "suscríbete" hablado al final.
Fuentes: S3 Detroit 2003 (bombas eléctricas, hervir el agua hasta el 18 ago; Michigan Public, WWD) y Ready.gov
(un galón por persona al día); S4 USDA (refrigerador 4 h, congelador lleno 48 h, a la mitad 24 h);
S5 ENTSO-E (centrales hidroeléctricas con arranque en negro, apagón ibérico 2025) y panel de expertos (16 h);
S6 Northridge 1994 (llamadas al Observatorio Griffith, LA Times) y Falchi et al. 2016 (Vía Láctea oculta a más
de 1/3 de la humanidad); S7 Ready.gov/FEMA (kit básico).
Uso: python3 v05s37_cine.py N [grid|portada]   (N = 3..7)"""
import sys, os, math, random
from v05s_cine import *          # ShortV5, beta_corner, fridge, faucet, building, flashlight, big_x, ...
import kit_cine

BASE = os.environ.get("V05BASE", "/home/claude/v05s")
KIT = ((60, 120, 150), (40, 70, 90))        # cocina turquesa
NIGHT = ((30, 36, 70), (24, 24, 40))

# ---------------- piezas nuevas ----------------
def bottle(fr, x, base, h=300, fill=1.0, col=(120, 190, 250)):
    d = ImageDraw.Draw(fr); w = h * 0.36
    d.rounded_rectangle((x - w / 2, base - h, x + w / 2, base), 26, fill=(220, 235, 250), outline=(150, 175, 205), width=5)
    d.rectangle((x - w * 0.22, base - h - 40, x + w * 0.22, base - h + 6), fill=(60, 120, 220))
    fh = (h - 30) * clamp(fill)
    if fh > 2: d.rounded_rectangle((x - w / 2 + 8, base - 8 - fh, x + w / 2 - 8, base - 8), 18, fill=col)

def pot(fr, lt, x, y, w=360, boil=1.0, flame=1.0):
    d = ImageDraw.Draw(fr)
    if flame > 0:
        L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        for i in range(7):
            fx = x - w * 0.36 + i * w * 0.12; hh = (60 + 25 * math.sin(lt * 13 + i)) * flame
            dl.polygon([(fx - 22, y + 150), (fx + 22, y + 150), (fx, y + 150 - hh)], fill=(80, 140, 255, 230))
        fr.alpha_composite(L)
    d.rectangle((x - w * 0.55, y + 150, x + w * 0.55, y + 175), fill=(50, 50, 58))
    d.rounded_rectangle((x - w / 2, y - 110, x + w / 2, y + 140), 30, fill=(170, 175, 190), outline=(110, 115, 130), width=6)
    d.rounded_rectangle((x - w / 2 - 50, y - 70, x - w / 2, y - 40), 12, fill=(80, 84, 96)); d.rounded_rectangle((x + w / 2, y - 70, x + w / 2 + 50, y - 40), 12, fill=(80, 84, 96))
    d.ellipse((x - w / 2 + 10, y - 130, x + w / 2 - 10, y - 90), fill=(120, 190, 250))
    if boil > 0:
        r = random.Random(int(lt * 8))
        for i in range(10):
            bx = x + r.uniform(-w * 0.4, w * 0.4); by = y - 112 - r.uniform(0, 30) * boil
            d.ellipse((bx - 12, by - 12, bx + 12, by + 12), outline=WHITE, width=4)
        L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        for i in range(5):
            a = (lt * 0.6 + i * 0.2) % 1.0; sx = x - 120 + i * 60 + 30 * math.sin(lt * 2 + i)
            dl.ellipse((sx - 40, y - 200 - 300 * a - 40, sx + 40, y - 200 - 300 * a + 40), fill=(255, 255, 255, int(110 * (1 - a) * boil)))
        fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(12)))

def pump(fr, lt, x, y, run=1.0, s=1.0):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((x - 150 * s, y - 90 * s, x + 150 * s, y + 90 * s), 24, fill=(60, 150, 110) if run > 0.5 else (90, 95, 105))
    ang = lt * 9 * run
    d.ellipse((x - 70 * s, y - 70 * s, x + 70 * s, y + 70 * s), fill=(30, 34, 44))
    for k in range(4):
        a = ang + k * math.pi / 2
        d.line([(x, y), (x + math.cos(a) * 60 * s, y + math.sin(a) * 60 * s)], fill=(200, 210, 220), width=int(14 * s))
    d.rectangle((x + 150 * s, y - 25 * s, x + 260 * s, y + 25 * s), fill=(150, 160, 175))

def chest_freezer(fr, lt, x, y, w=640, full=1.0, open_=0.0):
    d = ImageDraw.Draw(fr); h = w * 0.55
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 30, fill=(238, 244, 250), outline=(150, 165, 185), width=6)
    # interior visible (corte)
    d.rounded_rectangle((x - w / 2 + 40, y - h / 2 + 50, x + w / 2 - 40, y + h / 2 - 40), 18, fill=(190, 220, 245))
    r = random.Random(3); n = int(18 * full)
    cols = [(230, 90, 80), (250, 200, 70), (120, 200, 120), (130, 160, 240), (240, 150, 90)]
    ix0, iy1 = x - w / 2 + 60, y + h / 2 - 55
    for i in range(n):
        cx = ix0 + (i % 6) * (w - 120) / 6; cy = iy1 - (i // 6) * 70
        d.rounded_rectangle((cx, cy - 60, cx + (w - 140) / 6, cy), 10, fill=cols[i % 5])
    for k in range(6):   # escarcha
        fx = x - w / 2 + 60 + k * (w - 120) / 5
        d.line([(fx, y - h / 2 + 50), (fx + 20, y - h / 2 + 80)], fill=WHITE, width=5)
    d.rectangle((x - w / 2 - 10, y - h / 2 - 34, x + w / 2 + 10, y - h / 2 + 6), fill=(210, 220, 232))

def can(fr, x, base, h=170, col=(220, 70, 60)):
    d = ImageDraw.Draw(fr); w = h * 0.62
    d.rounded_rectangle((x - w / 2, base - h, x + w / 2, base), 14, fill=(200, 205, 214))
    d.rectangle((x - w / 2, base - h * 0.78, x + w / 2, base - h * 0.22), fill=col)
    d.ellipse((x - w / 2, base - h - 14, x + w / 2, base - h + 14), fill=(225, 228, 235))

def opener(fr, x, y, s=1.0):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((x - 30 * s, y - 20 * s, x + 200 * s, y + 20 * s), 14, fill=(200, 60, 60))
    d.ellipse((x - 70 * s, y - 60 * s, x + 30 * s, y + 40 * s), fill=(180, 185, 195)); d.ellipse((x - 40 * s, y - 30 * s, x, y + 10 * s), fill=(90, 95, 105))

def radio(fr, lt, x, y, s=1.0, on=1.0):
    d = ImageDraw.Draw(fr); w, h = 420 * s, 260 * s
    d.line([(x + w * 0.3, y - h / 2), (x + w * 0.45, y - h / 2 - 200 * s)], fill=(60, 60, 70), width=int(10 * s))
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 30, fill=(200, 110, 60))
    d.ellipse((x - w * 0.42, y - h * 0.32, x - w * 0.42 + h * 0.64, y + h * 0.32), fill=(60, 40, 30))
    for k in range(5): d.ellipse((x - w * 0.42 + 20 + k * 22, y - 10, x - w * 0.42 + 34 + k * 22, y + 4), fill=(110, 80, 60))
    d.rounded_rectangle((x + w * 0.05, y - h * 0.3, x + w * 0.42, y - h * 0.02), 10, fill=(250, 230, 150) if on else (90, 90, 90))
    d.ellipse((x + w * 0.15, y + h * 0.08, x + w * 0.32, y + h * 0.3), fill=(60, 40, 30))
    if on:
        for k in range(3):
            a = (lt * 1.2 + k / 3) % 1.0; r = 150 * s + 200 * s * a
            d.arc((x - r - 60 * s, y - r, x + r - 60 * s, y + r), 200, 250, fill=(255, 255, 255), width=int(8 * s))

def powerbank(fr, lt, x, y, s=1.0, charge=1.0):
    d = ImageDraw.Draw(fr); w, h = 220 * s, 380 * s
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 34, fill=(40, 44, 60))
    for k in range(4):
        on = (k + 1) / 4 <= charge + 0.01
        d.rounded_rectangle((x - w * 0.3, y + h * 0.3 - k * h * 0.17 - h * 0.12, x + w * 0.3, y + h * 0.3 - k * h * 0.17), 8, fill=(80, 220, 120) if on else (70, 74, 90))
    d.line([(x, y - h / 2), (x, y - h / 2 - 80 * s), (x + 200 * s, y - h / 2 - 80 * s)], fill=(30, 30, 36), width=int(12 * s))

def batteries(fr, x, y, n=3, s=1.0):
    d = ImageDraw.Draw(fr)
    for i in range(n):
        bx = x + i * 80 * s
        d.rounded_rectangle((bx - 28 * s, y - 90 * s, bx + 28 * s, y + 90 * s), 14, fill=(230, 180, 40))
        d.rectangle((bx - 28 * s, y + 30 * s, bx + 28 * s, y + 90 * s), fill=(40, 40, 46)); d.rectangle((bx - 10 * s, y - 104 * s, bx + 10 * s, y - 90 * s), fill=(200, 200, 205))

def box(fr, x, base, w=520, h=320, label="TU KIT"):
    d = ImageDraw.Draw(fr)
    d.polygon([(x - w / 2, base - h), (x - w / 2 - 60, base - h - 90), (x - 40, base - h - 60), (x, base - h)], fill=(196, 150, 96))
    d.polygon([(x + w / 2, base - h), (x + w / 2 + 60, base - h - 90), (x + 40, base - h - 60), (x, base - h)], fill=(186, 140, 88))
    d.rectangle((x - w / 2, base - h, x + w / 2, base), fill=(210, 162, 104), outline=(150, 110, 70), width=6)
    f = F(64, "Black"); d.text((x - f.getlength(label) / 2, base - h / 2 - 36), label, font=f, fill=(90, 60, 30))

def dam(fr, lt, x, base, on=1.0):
    d = ImageDraw.Draw(fr)
    d.rectangle((0, base - 520, x - 60, base), fill=(60, 120, 190))                        # embalse
    d.polygon([(x - 120, base - 560), (x + 60, base - 560), (x + 200, base), (x - 120, base)], fill=(170, 172, 180))
    for k in range(4): d.line([(x - 100 + k * 50, base - 540), (x - 60 + k * 80, base - 20)], fill=(140, 142, 150), width=6)
    if on > 0:
        L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        for k in range(3):
            y = base - 140 + k * 40; ph = (lt * 2 + k * 0.3) % 1.0
            dl.rectangle((x + 140, y, x + 140 + 380 * on, y + 26), fill=(120, 190, 250, 200))
            dl.ellipse((x + 140 + 380 * ph - 20, y - 6, x + 140 + 380 * ph + 20, y + 32), fill=(255, 255, 255, 160))
        fr.alpha_composite(L)
    # turbina
    cx, cy = x + 120, base - 80; ang = lt * 10 * on
    d.ellipse((cx - 70, cy - 70, cx + 70, cy + 70), fill=(40, 44, 56))
    for k in range(5):
        a = ang + k * 2 * math.pi / 5; d.line([(cx, cy), (cx + math.cos(a) * 60, cy + math.sin(a) * 60)], fill=(250, 210, 60), width=14)

def bolt(fr, x, y, s=1.0, col=YEL):
    d = ImageDraw.Draw(fr)
    pts = [(0, -1), (0.45, -1), (0.15, -0.15), (0.55, -0.15), (-0.2, 1), (0.05, 0.1), (-0.35, 0.1)]
    d.polygon([(x + px * 160 * s, y + py * 160 * s) for px, py in pts], fill=col, outline=(40, 30, 10))

def pylon_line(fr, lt, y, n, lit_frac):
    d = ImageDraw.Draw(fr)
    xs = [140 + i * (800 / (n - 1)) for i in range(n)]
    for i, x in enumerate(xs):
        on = i / max(n - 1, 1) <= lit_frac
        col = (250, 210, 60) if on else (110, 115, 130)
        d.polygon([(x - 50, y + 220), (x + 50, y + 220), (x + 10, y - 100), (x - 10, y - 100)], outline=col, fill=None, width=8)
        d.line([(x - 70, y - 40), (x + 70, y - 40)], fill=col, width=8)
        if i < n - 1:
            d.line([(x + 70, y - 40), (xs[i + 1] - 70, y - 40)], fill=(250, 210, 60) if on and (i + 1) / max(n - 1, 1) <= lit_frac else (90, 95, 110), width=5)
        if on: glow(fr, x, y - 40, 160, (255, 220, 90), 90)

def star_sky(fr, lt, k=1.0, milky=1.0, seed=11):
    """Cielo con estrellas y la Vía Láctea (banda difusa). k = cuánto se ve."""
    if k <= 0: return
    L = Image.new("RGBA", (VW // 4, VH // 4), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    if milky > 0:
        for i in range(40):
            t = i / 39; cx = -40 + t * (VW // 4 + 80); cy = 40 + t * 220 + 20 * math.sin(t * 6)
            dl.ellipse((cx - 30, cy - 18, cx + 30, cy + 18), fill=(200, 190, 255, int(70 * k * milky)))
    L = L.filter(ImageFilter.GaussianBlur(10)).resize((VW, VH), Image.BILINEAR); fr.alpha_composite(L)
    d = ImageDraw.Draw(fr); r = random.Random(seed)
    for i in range(int(420 * k)):
        x, y = r.uniform(0, VW), r.uniform(0, VH * 0.62); s = r.choice([1.5, 2, 2, 3, 4])
        tw = 0.6 + 0.4 * math.sin(lt * 3 + i)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 255, 255, int(255 * tw)))

def sky_glow(fr, a=1.0):
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    for i in range(30):
        y = VH * 0.62 - i * 30; dl.rectangle((0, y - 30, VW, y), fill=(255, 140, 60, int(9 * (30 - i) * a)))
    fr.alpha_composite(L)

def observatory(fr, x, base, s=1.0):
    d = ImageDraw.Draw(fr)
    d.pieslice((x - 340 * s, base - 160 * s, x + 340 * s, base + 160 * s), 180, 360, fill=(30, 40, 60))
    d.rectangle((x - 140 * s, base - 250 * s, x + 140 * s, base - 120 * s), fill=(220, 220, 230))
    d.pieslice((x - 150 * s, base - 400 * s, x + 150 * s, base - 100 * s), 180, 360, fill=(235, 235, 245))
    d.rectangle((x - 20 * s, base - 400 * s, x + 20 * s, base - 260 * s), fill=(40, 44, 60))

def call_content(name):
    def c(d, w, h):
        d.ellipse((w * 0.3, h * 0.16, w * 0.7, h * 0.36), fill=(80, 90, 130))
        f = F(int(w * 0.075), "Black"); d.text((w / 2 - f.getlength(name) / 2, h * 0.42), name, font=f, fill=WHITE)
        f2 = F(int(w * 0.06), "Bold"); t = "LLAMANDO…"; d.text((w / 2 - f2.getlength(t) / 2, h * 0.5), t, font=f2, fill=(170, 220, 255))
        d.ellipse((w * 0.4, h * 0.72, w * 0.6, h * 0.83), fill=(70, 200, 110))
    return c

def subs_scene(bg, extra=None):
    """Última frase: 'Suscríbete…' — Beta grande + botón que hace clic."""
    def s(lt, D):
        fr = bg_room(*bg); dark(fr, 160)
        if extra: extra(fr, lt)
        from characters import host
        b = host(lt, min(1.0, lt), "happy", wave=True, scale=1.0); b = img_scale(b, 0.9 * ease_back(seg(lt, 0, 0.4)) + 0.01)
        fr.alpha_composite(b, (int(540 - b.width / 2), int(820 - b.height / 2)))
        pressed = lt > D * 0.55
        btn = Image.new("RGBA", (620, 150), (0, 0, 0, 0)); dd = ImageDraw.Draw(btn)
        dd.rounded_rectangle((0, 0, 619, 149), 75, fill=(90, 96, 112) if pressed else (230, 40, 40))
        f = F(66, "ExtraBold"); tx = "SUSCRITO" if pressed else "SUSCRÍBETE"; dd.text((310 - f.getlength(tx) / 2, 36), tx, font=f, fill=WHITE)
        paste_c(fr, img_scale(btn, (0.92 if D * 0.55 < lt < D * 0.55 + 0.12 else 1.0) * ease_back(seg(lt, 0.2, 0.5)) + 0.01), 540, 1300)
        return fr
    return s

def hud_from(label, vals, col_last=GREEN):
    def h(p, t, sh=None):
        i = max(j for j in range(len(sh.scenes)) if sh.starts[j] <= t) if sh else 0
        v = vals[min(i, len(vals) - 1)]
        return (label, v, col_last if i >= len(vals) - 2 else YEL)
    return h

# ======================= S3: ¿y si también se va el agua? =======================
def a0(lt, D):  # Abres la llave... y no sale nada.
    fr = bg_room(*KIT, (255, 230, 190))
    faucet(fr, lt, 640, 900, 0.0, 1.0)
    hero(fr, lt, 290, 1760, 1.3, P, mood="surprised")
    beta_corner(fr, lt, x=860, base=1500, k=seg(lt, 0.0, 0.4))
    hook_card(fr, lt, "¿Y SI TAMBIÉN", "SE VA EL AGUA?")
    return fr
def a1(lt, D):  # ... las bombas que la suben son eléctricas.
    fr = bg_room((70, 90, 130), (50, 56, 70)); off = seg(lt, D * 0.45, D * 0.6)
    building(fr, lt, 330, 1500, 420, 1000, 1 - off)
    d = ImageDraw.Draw(fr); d.rectangle((600, 560, 640, 1440), fill=(150, 160, 175))
    lvl = 560 + 880 * off; d.rectangle((606, lvl, 634, 1440), fill=(110, 180, 245))
    pump(fr, lt, 720, 1420, 1 - off)
    tag(fr, lt, 0.3, 760, 1240, "BOMBA ELÉCTRICA", YEL)
    if off > 0.5: big_text(fr, "SIN LUZ, NO SUBE", 700, 104, RED, ease_back(seg(lt, D * 0.6, D * 0.6 + 0.4)))
    return fr
def a2(lt, D):  # Ya pasó: ... hervir el agua durante días antes de tomarla.
    h = D * 0.48
    if lt < h:
        fr = city_vert(lt, out_t=0.2); dark(fr, 60)
        tag(fr, lt, 0.2, 540, 660, "YA PASÓ", YEL)
        big_text(fr, "BOMBAS APAGADAS", 1500, 100, WHITE, ease_back(seg(lt, 0.6, 1.0)))
    else:
        u = lt - h; fr = bg_room((150, 90, 60), (70, 40, 30), (255, 200, 140))
        pot(fr, u, 540, 1080, 420, 1.0, 1.0)
        big_text(fr, "MILLONES A HERVIR", 680, 100, YEL, ease_back(seg(u, 0.1, 0.5)))
        big_text(fr, "DURANTE DÍAS", 1500, 110, WHITE, ease_back(seg(u, 0.8, 1.2)))
    return fr
def a3(lt, D):  # ... llena botellas y ollas mientras todavía sale.
    fr = bg_room(*KIT, (255, 230, 190))
    faucet(fr, lt, 430, 640, 1.0 - seg(lt, D * 0.85, D), 0.8)
    for i in range(3): bottle(fr, 640 + i * 140, 1420, 300, seg(lt, 0.2 + i * 0.8, 1.2 + i * 0.8))
    hero(fr, lt, 230, 1800, 1.1, P, mood="angry")
    big_text(fr, "LLENA BOTELLAS", 1540, 104, YEL, ease_back(seg(lt, 0.1, 0.5)))
    return fr
def a4(lt, D):  # Calcula casi cuatro litros por persona al día.
    fr = bg_room((40, 110, 170), (30, 60, 100))
    for i in range(4): bottle(fr, 270 + i * 180, 1330, 330, 1.0) if lt > i * 0.25 else None
    big_text(fr, "CASI 4 LITROS", 720, 130, YEL, ease_back(seg(lt, 0.1, 0.5)))
    big_text(fr, "POR PERSONA AL DÍA", 1500, 88, WHITE, ease_back(seg(lt, 0.6, 1.0)))
    return fr
def a5(lt, D):  # Y cuando el agua regrese, hiérvela antes de tomarla.
    fr = bg_room((150, 90, 60), (70, 40, 30), (255, 200, 140))
    faucet(fr, lt, 260, 640, 1.0, 0.6)
    pot(fr, lt, 640, 1150, 400, seg(lt, 0.6, 1.4), 1.0)
    big_text(fr, "HIÉRVELA", 1540, 140, YEL, ease_back(seg(lt, 0.3, 0.7)))
    return fr
def a6(lt, D):  # ¿Cuántos litros tienes hoy en tu casa?
    fr = bg_room(*KIT); hero(fr, lt, 540, 1830, 1.55, P, mood="surprised", pose="shrug")
    punch(fr, lt, ["¿CUÁNTOS LITROS", "TIENES HOY?"], 660, cols=(WHITE, YEL))
    return fr
a7 = subs_scene(((40, 110, 170), (30, 60, 100)), lambda fr, lt: [bottle(fr, 180, 1700, 260, 1.0), bottle(fr, 900, 1700, 260, 1.0)])

# ======================= S4: tu refrigerador contra el reloj =======================
def b0(lt, D):
    fr = bg_room((150, 110, 60), (70, 50, 30), (255, 210, 150)); dark(fr, 260)
    fridge(fr, lt, 400, 1100, 400, 0.0)
    paste_c(fr, V.clock_face(lt, 0, int(lt * 15) % 60, 280, ring=True), 820, 820)
    hero(fr, lt, 820, 1830, 1.1, P, mood="worried")
    beta_corner(fr, lt, x=880, base=1300, k=seg(lt, 0.0, 0.4), h=200)
    hook_card(fr, lt, "¿CUÁNTO AGUANTA", "TU REFRIGERADOR?")
    return fr
def b1(lt, D):  # Cerrado, mantiene la comida fría unas cuatro horas.
    fr = bg_room((150, 110, 60), (70, 50, 30)); dark(fr, 260)
    fridge(fr, lt, 330, 1150, 400, 0.0)
    paste_c(fr, V.clock_face(lt, 4, 0, 320, ring=True), 790, 1060)
    big_text(fr, "UNAS 4 HORAS", 700, 130, YEL, ease_back(seg(lt, 0.2, 0.6)))
    big_text(fr, "CERRADO", 1540, 110, GREEN, ease_back(seg(lt, 0.8, 1.2)))
    return fr
def b2(lt, D):  # Tu congelador, si está lleno, aguanta unas cuarenta y ocho horas.
    fr = bg_room((70, 120, 190), (40, 60, 100)); dark(fr, 120)
    chest_freezer(fr, lt, 540, 1150, 720, 1.0)
    big_text(fr, "LLENO: 48 HORAS", 720, 118, YEL, ease_back(seg(lt, 0.5, 0.9)))
    return fr
def b3(lt, D):  # Si está a la mitad, solo veinticuatro.
    fr = bg_room((70, 120, 190), (40, 60, 100)); dark(fr, 120)
    chest_freezer(fr, lt, 540, 1150, 720, 0.5)
    big_text(fr, "A LA MITAD: 24", 720, 118, RED, ease_back(seg(lt, 0.2, 0.6)))
    return fr
def b4(lt, D):  # Así que no abras la puerta para ver cómo va.
    fr = bg_room((150, 110, 60), (70, 50, 30)); dark(fr, 260)
    fridge(fr, lt, 540, 1100, 440, 0.12 * seg(lt, 0.0, 0.5) * (1 - seg(lt, 0.9, 1.2)))
    big_x(fr, 540, 1100, 230, seg(lt, 0.6, 0.9))
    big_text(fr, "NO LA ABRAS", 1540, 130, RED, ease_back(seg(lt, 0.3, 0.7)))
    return fr
def b5(lt, D):  # Come primero lo del refrigerador, después lo del congelador, y deja las latas para el final.
    fr = bg_room((90, 70, 130), (50, 40, 70))
    t1, t2, t3 = 0.1, D * 0.38, D * 0.68
    if lt > t1: fridge(fr, lt, 200, 1080, 220, 0.0); big_text(fr, "1", 660, 120, YEL, ease_back(seg(lt, t1, t1 + 0.3)), x=200)
    if lt > t2: chest_freezer(fr, lt, 540, 1160, 300, 1.0); big_text(fr, "2", 660, 120, YEL, ease_back(seg(lt, t2, t2 + 0.3)), x=540)
    if lt > t3:
        for i in range(3): can(fr, 820 + i * 80, 1260, 150, [(220, 70, 60), (60, 150, 220), (240, 180, 50)][i])
        big_text(fr, "3", 660, 120, YEL, ease_back(seg(lt, t3, t3 + 0.3)), x=900)
    big_text(fr, "EN ESTE ORDEN", 1540, 104, WHITE, ease_back(seg(lt, 0.3, 0.7)))
    return fr
def b6(lt, D):  # ¿Qué es lo primero que te comerías?
    fr = bg_room((150, 110, 60), (70, 50, 30)); hero(fr, lt, 540, 1830, 1.55, P, mood="happy", pose="shrug")
    punch(fr, lt, ["¿QUÉ TE", "COMERÍAS PRIMERO?"], 660, cols=(WHITE, YEL))
    return fr
b7 = subs_scene(((90, 70, 130), (50, 40, 70)), lambda fr, lt: chest_freezer(fr, lt, 540, 1700, 520, 1.0))

# ======================= S5: para prender la luz se necesita luz =======================
def c0(lt, D):
    fr = city_vert(lt, out_t=-5); dark(fr, 80)
    bolt(fr, 540, 1150, 1.4 + 0.08 * math.sin(lt * 8), (120, 120, 130))
    hook_card(fr, lt, "¿PARA PRENDER LA LUZ", "SE NECESITA LUZ?")
    if lt > 2.7: big_text(fr, "¡SÍ!", 1500, 160, YEL, ease_back(seg(lt, 2.7, 3.0)))
    beta_corner(fr, lt, x=860, base=1480, k=seg(lt, 0.0, 0.4))
    return fr
def c1(lt, D):  # ... las centrales no pueden arrancar solas ...
    fr = bg_day(lt, D); dark(fr, 180)
    paste_c(fr, img_scale(V.factory(lit=False, size=1.0), 1.1), 540, 1150)
    big_x(fr, 540, 1150, 180, seg(lt, D * 0.35, D * 0.45))
    tag(fr, lt, 0.4, 540, 680, "CENTRAL ELÉCTRICA", WHITE)
    big_text(fr, "NO ARRANCA SOLA", 1540, 104, RED, ease_back(seg(lt, D * 0.4, D * 0.4 + 0.4)))
    return fr
def c2(lt, D):  # ... arranque en negro: hidroeléctricas que se encienden sin ayuda y luego le dan energía a las demás ...
    fr = bg_room((80, 150, 200), (50, 90, 70)); h = D * 0.45
    if lt < h:
        dam(fr, lt, 420, 1420, seg(lt, 0.8, 1.6))
        big_text(fr, "ARRANQUE EN NEGRO", 700, 96, YEL, ease_back(seg(lt, 0.3, 0.7)))
        if lt > 1.6: bolt(fr, 820, 1000, 0.9)
    else:
        u = lt - h; dark(fr, 120)
        pylon_line(fr, u, 1150, 5, seg(u, 0.3, D - h - 0.6))
        big_text(fr, "UNA POR UNA", 1540, 120, YEL, ease_back(seg(u, 0.2, 0.6)))
    return fr
def c3(lt, D):  # Ya pasó: cuando dos países enteros se quedaron sin luz ... dieciséis horas.
    fr = city_vert(lt, out_t=-5); back = seg(lt, D * 0.35, D * 0.95)
    dark(fr, int(140 * (1 - back)))
    tag(fr, lt, 0.2, 540, 660, "YA PASÓ", YEL)
    paste_c(fr, V.clock_face(lt, int(16 * back) % 12, 0, 300, ring=True, spin=lt * 2), 540, 1050)
    big_text(fr, f"{max(1, int(16 * back))} HORAS" if lt > D * 0.35 else "SIN LUZ", 1500, 130, YEL, ease_back(seg(lt, 0.4, 0.8)))
    return fr
def c4(lt, D):  # Ahora imagina hacerlo en todo el planeta al mismo tiempo.
    fr = bg_space(lt)
    paste_c(fr, V.globe(lt, 820, 0.05, 0.25 + lt * 0.03), 540, 1060)
    big_text(fr, "TODO EL PLANETA", 1540, 110, YEL, ease_back(seg(lt, 0.2, 0.6)))
    return fr
def c5(lt, D):  # ¿Cuánto crees que tardaría?
    fr = bg_space(lt); paste_c(fr, V.clock_face(lt, 0, 0, 380, ring=True, spin=lt * 6), 540, 1100)
    punch(fr, lt, ["¿CUÁNTO", "TARDARÍA?"], 640, cols=(WHITE, YEL), t0=0.0)
    return fr
c6 = subs_scene(((40, 60, 110), (24, 30, 60)), lambda fr, lt: bolt(fr, 900, 1650, 0.7))

# ======================= S6: la primera noche — el cielo que no conoces =======================
def d0(lt, D):
    fr = city_vert(lt, out_t=1.2);
    beta_corner(fr, lt, x=860, base=1480, k=seg(lt, 0.0, 0.4))
    hook_card(fr, lt, "¿QUÉ VERÍAS", "LA PRIMERA NOCHE?")
    return fr
def d1(lt, D):  # Sales a la calle... y ves algo que nunca habías visto.
    fr = bg_room(*NIGHT); dark(fr, 220)
    star_sky(fr, lt, seg(lt, 0.8, D), seg(lt, 1.6, D))
    hero(fr, lt, 540, 1840, 1.4, P, mood="surprised" if lt > 1.4 else "neutral")
    return fr
def d2(lt, D):  # Ya pasó: un terremoto dejó sin luz a una ciudad gigante, y mucha gente llamó al observatorio...
    h = D * 0.45
    if lt < h:
        fr = city_vert(lt, out_t=0.6)
        sx = int(18 * math.sin(lt * 40) * (1 - seg(lt, 0.0, 1.4)))
        fr = fr.transform(fr.size, Image.AFFINE, (1, 0, sx, 0, 1, 0)) if sx else fr
        tag(fr, lt, 0.2, 540, 660, "YA PASÓ: TERREMOTO", YEL)
        big_text(fr, "CIUDAD SIN LUZ", 1500, 110, WHITE, ease_back(seg(lt, 0.8, 1.2)))
    else:
        u = lt - h; fr = bg_room(*NIGHT); dark(fr, 160)
        star_sky(fr, u, 0.7, 0.8)
        observatory(fr, 760, 1500, 0.8)
        paste_c(fr, V.phone_screen(u, 380, 700, "ok", call_content("OBSERVATORIO")), 290, 1080)
        big_text(fr, "¿QUÉ ES ESE CIELO?", 1540, 92, YEL, ease_back(seg(u, 0.3, 0.7)))
    return fr
def d3(lt, D):  # Era la Vía Láctea.
    fr = bg_room(*NIGHT); dark(fr, 260); star_sky(fr, lt, 1.0, 1.0)
    big_text(fr, "¡LA VÍA LÁCTEA!", 760, 120, YEL, ease_back(seg(lt, 0.0, 0.3)))
    return fr
def d4(lt, D):  # Hoy, más de una de cada tres personas en el mundo no puede verla...
    fr = city_vert(lt, out_t=-5); sky_glow(fr, 1.0)
    for i in range(3):
        x = 300 + i * 240; from characters import person
        p = img_scale(person(lt, skin=i, hair=i, shirt=i + 2, mood="sad" if i == 0 else "neutral"), 0.55)
        fr.alpha_composite(p, (int(x - p.width / 2), int(1480 - p.height)))
    if lt > 1.2: big_x(fr, 300, 1250, 90, seg(lt, 1.2, 1.5))
    big_text(fr, "1 DE CADA 3", 700, 140, YEL, ease_back(seg(lt, 0.2, 0.6)))
    big_text(fr, "NO LA PUEDE VER", 1540, 100, WHITE, ease_back(seg(lt, 1.0, 1.4)))
    return fr
def d5(lt, D):  # Sin luz, el cielo se llenaría de estrellas.
    fr = bg_room(*NIGHT); dark(fr, 260); star_sky(fr, lt, 1.0, 1.0, seed=21)
    hero(fr, lt, 540, 1840, 1.4, P, mood="happy")
    big_text(fr, "LLENO DE ESTRELLAS", 1540, 96, YEL, ease_back(seg(lt, 0.3, 0.7)))
    return fr
def d6(lt, D):  # ¿Tú has visto la Vía Láctea alguna vez?
    fr = bg_room(*NIGHT); dark(fr, 200); star_sky(fr, lt, 0.8, 0.9, seed=5)
    hero(fr, lt, 540, 1840, 1.55, P, mood="surprised", pose="shrug")
    punch(fr, lt, ["¿TÚ YA LA", "HAS VISTO?"], 640, cols=(WHITE, YEL), t0=0.0)
    return fr
d7 = subs_scene(NIGHT, lambda fr, lt: star_sky(fr, lt, 0.8, 0.8, seed=8))

# ======================= S7: las 5 cosas que deberías tener hoy =======================
YEL_ROOM = ((200, 160, 60), (110, 80, 40))
def e0(lt, D):
    fr = bg_room(*YEL_ROOM, (255, 235, 190))
    box(fr, 560, 1500, 520, 300, "TU KIT")
    hero(fr, lt, 220, 1820, 1.2, P, mood="neutral")
    beta_corner(fr, lt, x=880, base=1100, k=seg(lt, 0.0, 0.4))
    hook_card(fr, lt, "¿QUÉ DEBES TENER", "HOY EN CASA?")
    return fr
def e1(lt, D):
    fr = bg_room(*YEL_ROOM); box(fr, 540, 1500, 560, 320, "TU KIT")
    big_text(fr, "5 COSAS", 860, 180, WHITE, ease_back(seg(lt, 0.0, 0.25)))
    return fr
def e2(lt, D):  # Uno: agua ...
    fr = bg_room((40, 110, 170), (30, 60, 100))
    for i in range(3): bottle(fr, 300 + i * 240, 1350, 380, 1.0) if lt > 0.2 + i * 0.3 else None
    big_text(fr, "1. AGUA", 700, 140, YEL, ease_back(seg(lt, 0.0, 0.4)))
    big_text(fr, "4 L POR PERSONA · 3 DÍAS", 1540, 74, WHITE, ease_back(seg(lt, 1.0, 1.4)))
    return fr
def e3(lt, D):  # Dos: comida que no necesite refrigerador, y un abrelatas manual.
    fr = bg_room((170, 70, 60), (80, 40, 34))
    for i in range(3): can(fr, 300 + i * 200, 1300, 260, [(220, 70, 60), (60, 150, 220), (240, 180, 50)][i]) if lt > 0.2 + i * 0.25 else None
    if lt > D * 0.55: opener(fr, 420, 1450, 1.3)
    big_text(fr, "2. COMIDA", 700, 140, YEL, ease_back(seg(lt, 0.0, 0.4)))
    if lt > D * 0.55: big_text(fr, "+ ABRELATAS", 1540, 100, WHITE, ease_back(seg(lt, D * 0.55, D * 0.55 + 0.4)))
    return fr
def e4(lt, D):  # Tres: linterna y pilas de repuesto.
    fr = bg_room((70, 70, 110), (40, 40, 60)); dark(fr, 60)
    flashlight(fr, lt, 420, 1080, 1.0, -0.35)
    batteries(fr, 520, 1350, 3, 1.2)
    big_text(fr, "3. LINTERNA", 640, 140, YEL, ease_back(seg(lt, 0.0, 0.4)))
    big_text(fr, "+ PILAS", 1540, 110, WHITE, ease_back(seg(lt, 0.8, 1.2)))
    return fr
def e5(lt, D):  # Cuatro: un radio de pilas ...
    fr = bg_room((60, 130, 90), (30, 70, 50))
    radio(fr, lt, 560, 1120, 1.4, 1.0)
    big_text(fr, "4. RADIO", 680, 140, YEL, ease_back(seg(lt, 0.0, 0.4)))
    big_text(fr, "NOTICIAS SIN INTERNET", 1540, 84, WHITE, ease_back(seg(lt, 1.0, 1.4)))
    return fr
def e6(lt, D):  # Y cinco: una batería portátil cargada para tu celular.
    fr = bg_room((110, 70, 160), (60, 40, 90))
    powerbank(fr, lt, 380, 1150, 1.2, seg(lt, 0.3, 2.0))
    paste_c(fr, V.phone_screen(lt, 300, 560, "ok"), 760, 1100)
    big_text(fr, "5. BATERÍA", 660, 140, YEL, ease_back(seg(lt, 0.0, 0.4)))
    return fr
def e7(lt, D):  # ¿Cuántas de estas tienes ya?
    fr = bg_room(*YEL_ROOM); box(fr, 540, 1520, 560, 300, "TU KIT")
    punch(fr, lt, ["¿CUÁNTAS", "TIENES YA?"], 660, cols=(WHITE, YEL), t0=0.0)
    return fr
e8 = subs_scene(YEL_ROOM, lambda fr, lt: box(fr, 540, 1760, 420, 220, "TU KIT"))

SHORTS37 = {
    3: ([a0, a1, a2, a3, a4, a5, a6, a7], 30.0, "V05S3_si_tambien_se_va_el_agua_cine.mp4", "QUIEN NUNCA GUARDA AGUA",
        hud_from("AGUA GUARDADA", ["0 L", "0 L", "0 L", "LLENANDO", "4 L/DÍA", "HERVIR", "¿Y TÚ?", "✓"])),
    4: ([b0, b1, b2, b3, b4, b5, b6, b7], 30.0, "V05S4_tu_refrigerador_contra_el_reloj_cine.mp4", "QUIEN SIEMPRE ABRE EL REFRI",
        hud_from("SIN LUZ", ["0 H", "4 H", "48 H", "24 H", "NO ABRIR", "1 · 2 · 3", "¿Y TÚ?", "✓"])),
    5: ([c0, c1, c2, c3, c4, c5, c6], 30.0, "V05S5_para_prender_la_luz_se_necesita_luz_cine.mp4", "QUIEN DICE QUE LA LUZ VUELVE RÁPIDO",
        hud_from("CENTRALES", ["0", "0", "1 → TODAS", "16 H", "EL PLANETA", "¿?", "✓"])),
    6: ([d0, d1, d2, d3, d4, d5, d6, d7], 30.0, "V05S6_la_primera_noche_sin_luz_cine.mp4", "QUIEN NUNCA HA VISTO LA VÍA LÁCTEA",
        hud_from("NOCHE 1", ["CON LUZ", "SIN LUZ", "YA PASÓ", "VÍA LÁCTEA", "1 DE CADA 3", "ESTRELLAS", "¿Y TÚ?", "✓"])),
    7: ([e0, e1, e2, e3, e4, e5, e6, e7, e8], 30.0, "V05S7_cinco_cosas_para_tener_hoy_cine.mp4", "TU FAMILIA",
        hud_from("TU KIT", ["0 DE 5", "0 DE 5", "1 DE 5", "2 DE 5", "3 DE 5", "4 DE 5", "5 DE 5", "5 DE 5", "✓"])),
}

if __name__ == "__main__":
    n = int(sys.argv[1]); scenes, mo, name, share, hud = SHORTS37[n]
    sh = ShortV5(n, scenes, mo, base=BASE, share=share, hud=hud)
    if len(sys.argv) > 2 and sys.argv[2] == "grid":
        kit_cine._CUR = sh
        ts = [0.9] + [round(sh.starts[i] + (sh.starts[i + 1] - sh.starts[i]) * 0.7, 2) for i in range(len(scenes))]
        ims = [sh.frame(t).resize((270, 480)) for t in ts]
        g = Image.new("RGB", (5 * 270, ((len(ims) + 4) // 5) * 480))
        for i, im in enumerate(ims): g.paste(im, ((i % 5) * 270, (i // 5) * 480))
        g.save(BASE + f"/grid_v05s_{n}.jpg", quality=80)
    else:
        os.makedirs(BASE + "/out", exist_ok=True)
        sh.render(BASE + "/out/" + name, procs=2)
