"""Video 02 (¿qué pasaría si deja de funcionar el GPS?) — Shorts 10-14 rehechos en formato CINE v3 con voz Puck (Gemini).
Cada Short es una historia completa con gancho. Uso: python3 v02s_cine.py N [tiempos...]"""
import sys, math, random, json
from kit_cine import *
from kit_cine import V
from v02_scenes_b import tractor
from kit_parts import satellite, sun_img
from v03s_cine import pos_terminal, chain

BASE = "/home/claude/v02s"

# ======================= piezas =======================
def phone_map(lt, w=440, lost=0.0, state="map", content=True):
    return V.phone_screen(lt, w, int(w * 1.9), state, content=V.map_content(lt, lost) if content else None)

def phone_clock(lt, w=440, txt="8:15", col=WHITE):
    def c(d, W, H):
        f = F(int(W * 0.3), "Bold"); tw = d.textlength(txt, font=f)
        d.text((W / 2 - tw / 2, H * 0.32), txt, font=f, fill=col)
    return V.phone_screen(lt, w, int(w * 1.9), "ok", content=c)

def beam(fr, a, b, lt, col=CYAN, w=10, k=1.0):
    if k <= 0: return
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.line([a, b], fill=col + (int(200 * k),), width=w)
    for q in range(3):
        p = (lt * 1.1 + q / 3) % 1; x, y = lerp(a[0], b[0], p), lerp(a[1], b[1], p)
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=WHITE + (int(255 * k),))
    fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(8))); fr.alpha_composite(L)

def sat(fr, lt, x, y, s=1.0, hit=False, clock=None, clock_col=GREEN):
    im = img_scale(satellite(lt, hit), s); paste_c(fr, im, x, y + math.sin(lt * 1.5) * 8)
    if clock: tag(fr, 99, 0, x, y + im.height * 0.55, clock, clock_col)

def sun_flare(fr, lt, x0, y0, x1, y1, k=1.0, n=50):
    if k <= 0: return
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(L); r = random.Random(3)
    for i in range(n):
        p = (lt * 0.7 + r.random()) % 1
        x = lerp(x0, x1, p) + r.uniform(-60, 60) * (1 - p); y = lerp(y0, y1, p) + r.uniform(-60, 60) * (1 - p)
        s = r.uniform(6, 16) * (1 - 0.5 * p)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(255, r.randint(120, 200), 50, int(230 * k * (1 - p * 0.6))))
    fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(6))); fr.alpha_composite(L)

def field(fr, lt, horizon=1050, rows=True):
    d = ImageDraw.Draw(fr)
    d.rectangle((0, horizon, VW, VH), fill=(70, 96, 50))
    if rows:
        for i in range(-6, 14):
            x0 = 540 + i * 140; d.line([(540 + i * 22, horizon), (x0 + (x0 - 540) * 1.4, VH)], fill=(92, 72, 46), width=26)

def radio_box(lt, bad=0.0):
    im = Image.new("RGBA", (520, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 40, 519, 319), 40, fill=(60, 52, 70), outline=(120, 110, 140), width=6)
    d.line([(380, 40), (470, 0)], fill=(150, 150, 170), width=8)
    d.rounded_rectangle((40, 90, 300, 190), 14, fill=(20, 30, 40))
    r = random.Random(int(lt * 20))
    if bad > 0:
        for i in range(40): x = 50 + r.random() * 240; y = 100 + r.random() * 80; d.point((x, y), fill=(200, 200, 200))
        d.text((70, 120), "SIN SEÑAL", font=F(30, "Black"), fill=RED)
    else:
        d.text((70, 120), "DAB 98.1", font=F(30, "Black"), fill=GREEN)
    for i in range(3): d.ellipse((340 + (i % 2) * 70, 90 + (i // 2) * 90, 400 + (i % 2) * 70, 150 + (i // 2) * 90), fill=(90, 84, 104))
    return im

def eye(fr, lt, x, y, blink=0.0, s=1.0):
    d = ImageDraw.Draw(fr); w, h = 420 * s, 220 * s * (1 - 0.95 * blink)
    d.ellipse((x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=(245, 245, 250), outline=(40, 40, 50), width=10)
    if h > 40: d.ellipse((x - 80 * s, y - min(80 * s, h / 2), x + 80 * s, y + min(80 * s, h / 2)), fill=(80, 130, 200)); d.ellipse((x - 35 * s, y - 35 * s, x + 35 * s, y + 35 * s), fill=(10, 10, 14))

def runway(fr, lt, y=1400):
    d = ImageDraw.Draw(fr)
    d.polygon([(380, y - 300), (700, y - 300), (1100, VH), (-20, VH)], fill=(40, 40, 48))
    for i in range(8):
        p = ((i / 8) + lt * 0.4) % 1; yy = y - 300 + p * (VH - y + 300); w = 6 + p * 30
        d.rectangle((540 - w / 4, yy, 540 + w / 4, yy + 12 + 30 * p), fill=(230, 230, 230))
    for i in range(10):
        p = i / 10; yy = y - 300 + p * (VH - y + 300); xl = lerp(380, -20, p); xr = lerp(700, 1100, p)
        for xx in (xl, xr): glow(fr, xx, yy, 40 + 50 * p, (255, 210, 120), 220)

def europe_map(fr, lt, t0):
    to = map_view(fr, (800, 140, 1200, 440), VW * 1.1, 960)
    hx, hy = to(985, 210); tx, ty = to(1010, 270)
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(14):
        if i % 2: continue
        p0, p1 = i / 14, (i + 1) / 14
        d.line([(lerp(hx, tx, p0), lerp(hy, ty, p0)), (lerp(hx, tx, p1), lerp(hy, ty, p1))], fill=(255, 255, 255, 220), width=8)
    fr.alpha_composite(L)
    pin(fr, lt, t0, hx, hy, CYAN); pin(fr, lt, t0 + 0.3, tx, ty, CYAN)
    tag(fr, lt, t0 + 0.2, hx - 150, hy - 20, "HELSINKI", WHITE); tag(fr, lt, t0 + 0.5, tx + 120, ty + 60, "TARTU", WHITE)
    if lt > t0 + 1.0: missing_slot(fr, lt, t0 + 1.0, (hx + tx) / 2, (hy + ty) / 2, 120)

# ======================= SHORT 10: la hora viene del espacio =======================
def a1(lt, D):
    fr = bg_space(lt); k = ease_out(seg(lt, 0, 0.5))
    sat(fr, lt, 760, 560, 0.8, clock="RELOJ ATÓMICO", clock_col=YEL) if lt > 0.6 else sat(fr, lt, 760, 560, 0.8)
    paste_c(fr, img_scale(phone_clock(lt, 380), lerp(1.5, 1.0, k)), 420, 1080)
    beam(fr, (740, 640), (440, 840), lt, YEL, 10, seg(lt, 0.4, 0.8))
    glow(fr, 420, 1080, 700 * (1 + 0.5 * math.exp(-((lt - 0.4) / 0.25) ** 2)), (255, 220, 100), 120)
    tag(fr, lt, 1.0, 540, 1720, "LA HORA VIENE DEL ESPACIO", YEL)
    return fr

def a2(lt, D):
    fr = bg_dusk(lt, D, 560, 1500, 1.05, 1.1); dark(fr, 60)
    sat(fr, lt, 540, 600, 0.75, clock="RELOJ ATÓMICO", clock_col=YEL)
    items = [(220, V.tower_cell(lt, True, 0.9), "CELULAR"), (540, V.pylon(0.9), "ELECTRICIDAD"), (860, V.bank(0.75), "BANCOS")]
    for i, (x, im, lab) in enumerate(items):
        t0 = 0.6 + i * D / 5
        if lt < t0: continue
        paste_c(fr, im, x, 1250)
        beam(fr, (540, 680), (x, 1080), lt + i, CYAN, 6, seg(lt, t0, t0 + 0.3))
        tag(fr, lt, t0 + 0.2, x, 1500 + (i % 2) * 120, lab, CYAN)
    return fr

def a3(lt, D):
    fr = bg_space(lt)
    x = lerp(540, 1250, ease_in_out(seg(lt, 0.2, D))); sat(fr, lt, x, 520, 0.7)
    tag(fr, lt, 0.3, 540, 760, "SATÉLITE VIEJO: RETIRADO", (180, 180, 200))
    d = ImageDraw.Draw(fr); d.rounded_rectangle((180, 1000, 900, 1460), 30, fill=(24, 28, 40), outline=(90, 100, 130), width=6)
    for i in range(6): d.rectangle((230, 1060 + i * 50, 230 + 300 + (i * 97) % 300, 1080 + i * 50), fill=(70, 200, 120))
    if lt > 1.4:
        k = seg(lt, 1.4, 1.8); d.rounded_rectangle((300, 1150, 780, 1330), 20, fill=(150, 30, 36))
        big_text(fr, "ERROR", 1240, 90, WHITE, k)
    tag(fr, lt, 0.5, 540, 1680, "ENERO 2016", WHITE)
    return fr

def a4(lt, D):
    fr = bg_space(lt)
    k = seg(lt, 0.2, 1.6)
    for i in range(15):
        x = 140 + (i % 5) * 200; y = 520 + (i // 5) * 230
        bad = k * 15 > i
        sat(fr, lt + i * 0.3, x, y, 0.32)
        ImageDraw.Draw(fr).ellipse((x + 40, y - 70, x + 70, y - 40), fill=RED if bad else GREEN)
    big_text(fr, "+0,000013 s", 1300, 120, RED, seg(lt, 1.6, 2.0))
    tag(fr, lt, 0.4, 540, 1680, "15 SATÉLITES CON LA HORA CORRIDA", RED, WHITE)
    return fr

def a5(lt, D):
    fr = bg_room((32, 30, 46), (22, 20, 28), (150, 170, 255))
    bad = seg(lt, 0.4, 0.8)
    paste_c(fr, radio_box(lt, bad), 300, 820)
    tag(fr, lt, 0.6, 540, 1260, "RADIO DIGITAL BBC: FALLA", RED, WHITE)
    d = ImageDraw.Draw(fr)
    for i in range(3):
        x = 780; y = 640 + i * 230
        d.rounded_rectangle((x - 150, y - 90, x + 150, y + 90), 16, fill=(40, 44, 58))
        b = 0.5 + 0.5 * math.sin(lt * 10 + i)
        glow(fr, x + 100, y, 120, (255, 50, 40), 230 * b * seg(lt, 1.5, 1.8))
        ImageDraw.Draw(fr).ellipse((x + 85, y - 15, x + 115, y + 15), fill=(255, 80, 70) if lt > 1.5 else (60, 200, 100))
    counter(fr, lt, 2.0, 4.5, 12, 1450, "{:,}", " HORAS", 110, YEL, label="DE ALARMAS EN TELECOMUNICACIONES")
    return fr

def a6(lt, D):
    fr = bg_dusk(lt, D, 600, 1400, 1.15, 1.2); dark(fr, 110)
    bl = max(0, math.sin(min(lt, 1.6) * math.pi / 0.8)) if lt < 1.6 else 0
    eye(fr, lt, 540, 880, bl)
    big_text(fr, "0,000013 s", 1250, 110, YEL, seg(lt, 0.1, 0.4))
    tag(fr, lt, 0.8, 540, 1650, "MENOS QUE UN PARPADEO", YEL)
    return fr

def a7(lt, D):
    fr = bg_dusk(lt, D, 600, 1450, 1.1, 1.2); dark(fr, 60)
    man(fr, lt, 400, 1560, 1.4, skin=2, hair=1, shirt=4, mood="surprised", pose="shrug")
    paste_c(fr, phone_clock(lt, 220), 800, 980)
    big_text(fr, "?", 800, 260, YEL, seg(lt, 0.1, 0.5), 860)
    tag(fr, lt, 0.4, 540, 1700, "¿TE LO IMAGINABAS?", YEL)
    return fr

# ======================= SHORT 11: GPS falso =======================
def b1(lt, D):
    fr = bg_dusk(lt, D, 560, 1450, 1.2, 1.1); dark(fr, 80)
    k = ease_out(seg(lt, 0, 0.5)); lost = seg(lt, 0.6, 1.2)
    paste_c(fr, img_scale(phone_map(lt, 460, lost), lerp(1.4, 1.0, k)), 540, 980)
    if lost > 0: glow(fr, 540, 980, 900, (255, 50, 40), 120 * (0.5 + 0.5 * math.sin(lt * 9)))
    tag(fr, lt, 1.0, 540, 1720, "¿Y SI TU GPS TE MIENTE?", RED, WHITE)
    return fr

def b2(lt, D):
    fr = bg_dusk(lt, D, 560, 1560, 1.0, 1.05); dark(fr, 50)
    sat(fr, lt, 820, 560, 0.6)
    beam(fr, (800, 630), (300, 980), lt, GREEN, 6, 1 - seg(lt, 1.6, 2.0))
    paste_c(fr, truck(lt, 520, False), 760, 1300)
    rings(fr, lt, 860, 1150, RED, seg(lt, 0.8, 1.2))
    paste_c(fr, V.plane(260), 300, 980 + math.sin(lt * 2) * 10)
    if lt > 1.6: pin(fr, lt, 1.6, 300 + 240 * seg(lt, 1.6, 2.4), 1120, RED, "POSICIÓN FALSA")
    tag(fr, lt, 0.5, 540, 700, "SPOOFING", RED, WHITE)
    return fr

def rings(fr, lt, x, y, col, k):
    if k <= 0: return
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for q in range(4):
        r = ((lt * 0.9 + q / 4) % 1) * 520
        d.ellipse((x - r, y - r, x + r, y + r), outline=col + (int(220 * k * (1 - r / 520)),), width=10)
    fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(4))); fr.alpha_composite(L)

def b3(lt, D):
    fr = bg_dusk(lt, D, 560, 1300, 1.1, 1.15); dark(fr, 60)
    for i in range(6):
        x = (lt * 160 + i * 260) % 1500 - 200; y = 520 + (i % 3) * 230
        paste_c(fr, V.plane(220), x, y)
        if lt > 1.0: glow(fr, x, y, 160, (255, 60, 50), 120)
    counter(fr, lt, 0.8, 3.8, 1500, 1350, "{:,}", "", 150, RED, label="VUELOS AL DÍA CON GPS FALSO")
    tag(fr, lt, 0.3, 540, 1700, "AGOSTO 2024 · OPSGROUP", WHITE)
    return fr

def b4(lt, D):
    fr = bg_room((24, 26, 40), (16, 16, 22), (120, 160, 255))
    d = ImageDraw.Draw(fr); d.polygon([(0, 700), (VW, 700), (VW, 1100), (0, 1100)], fill=(40, 70, 120))
    d.rectangle((0, 1100, VW, VH), fill=(30, 32, 42))
    ang = -lt * 4
    paste_c(fr, V.clock_face(lt, 9, int((-lt * 240) % 60), 420, spin=0), 540, 1320)
    tag(fr, lt, 0.4, 540, 1660, "EL RELOJ IBA HACIA ATRÁS", RED, WHITE)
    return fr

def b5(lt, D):
    fr = grad(VW, VH, [(0, (8, 10, 26)), (1, (20, 14, 40))])
    europe_map(fr, lt, 0.3)
    tag(fr, lt, 1.2, 540, 1650, "FINNAIR: 1 MES SIN VUELOS", RED, WHITE)
    return fr

def b6(lt, D):
    fr = bg_dusk(lt, D, 560, 1300, 1.1, 1.15); dark(fr, 40)
    paste_c(fr, V.plane(520), 540, 900 + math.sin(lt * 1.5) * 12)
    glow(fr, 540, 1250, 400, (90, 230, 140), 200 * seg(lt, 0.3, 0.6))
    big_text(fr, "✓", 1250, 160, GREEN, seg(lt, 0.3, 0.6)) if False else None
    tag(fr, lt, 0.4, 540, 1300, "TIENEN OTROS SISTEMAS", GREEN)
    return fr

def b7(lt, D):
    fr = bg_dusk(lt, D, 560, 1350, 1.12, 1.18); dark(fr, 90)
    runway(fr, lt)
    paste_c(fr, V.plane(380), 540 + math.sin(lt * 5) * 30, 820 + lt * 40)
    tag(fr, lt, 0.3, 540, 1700, "ATERRIZAR: MÁS DIFÍCIL", ORANGE)
    return fr

def b8(lt, D):
    fr = bg_dusk(lt, D, 560, 1350, 1.12, 1.18); dark(fr, 90)
    paste_c(fr, img_scale(phone_map(lt, 360, 0.8), 1.0), 540, 960)
    big_text(fr, "?", 640, 260, YEL, seg(lt, 0.1, 0.4), 840)
    tag(fr, lt, 0.3, 540, 1700, "¿SABÍAS QUE SE PUEDE ENGAÑAR?", YEL)
    return fr

# ======================= SHORT 12: el Sol frenó los tractores =======================
def c1(lt, D):
    fr = bg_dusk(lt, D, 560, 1400, 1.15, 1.08); dark(fr, 40)
    field(fr, lt)
    k = ease_out(seg(lt, 0, 0.5))
    paste_c(fr, img_scale(sun_img(lt, 440, 0.8), lerp(1.4, 1.0, k)), 540, 680)
    paste_c(fr, tractor(lt, 1.1), 540, 1300 + math.sin(lt * 8) * 4)
    tag(fr, lt, 1.0, 540, 1700, "¿EL SOL PUEDE FRENAR UN TRACTOR?", YEL)
    return fr

def c2(lt, D):
    fr = bg_dusk(lt, D, 560, 1400, 1.12, 1.16); dark(fr, 80)
    big_text(fr, "SÍ", 800, 340, YEL, seg(lt, 0.0, 0.4))
    paste_c(fr, V.calendar(lt, 10, "MAYO 2024", 300, RED), 540, 1300)
    return fr

def c3(lt, D):
    fr = bg_space(lt)
    paste_c(fr, sun_img(lt, 440, 1.0), 260, 640)
    sun_flare(fr, lt, 340, 700, 820, 1150, seg(lt, 0.2, 0.6))
    sat(fr, lt, 820, 1050, 0.6, hit=lt > 1.2)
    tag(fr, lt, 1.4, 540, 1650, "LA MÁS FUERTE EN 20 AÑOS", ORANGE)
    return fr

def c4(lt, D):
    fr = bg_dusk(lt, D, 560, 1400, 1.05, 1.1); dark(fr, 20)
    field(fr, lt)
    sat(fr, lt, 820, 380, 0.5)
    x = lerp(200, 880, seg(lt, 0, D))
    beam(fr, (800, 440), (x, 1180), lt, GREEN, 6)
    paste_c(fr, tractor(lt, 0.9), x, 1300)
    tag(fr, lt, 0.5, 540, 1700, "PRECISIÓN DE CENTÍMETROS", GREEN)
    return fr

def c5(lt, D):
    fr = bg_dusk(lt, D, 560, 1400, 1.05, 1.1); dark(fr, 40)
    field(fr, lt)
    dx = 260 * ease_in_out(seg(lt, 0.3, 1.6))
    paste_c(fr, tractor(lt, 0.9), 540 + dx, 1300 + math.sin(lt * 6) * 6)
    d = ImageDraw.Draw(fr); d.line([(540, 1480), (540 + dx, 1480)], fill=YEL, width=8)
    d.line([(540, 1450), (540, 1510)], fill=YEL, width=8)
    if lt > 1.0: big_text(fr, "3 METROS", 1600, 100, YEL, seg(lt, 1.0, 1.3))
    return fr

def c6(lt, D):
    fr = bg_dusk(lt, D, 560, 1400, 1.08, 1.12); dark(fr, 50)
    field(fr, lt)
    paste_c(fr, tractor(lt, 0.8), 700, 1260)
    man(fr, lt, 300, 1560, 1.15, skin=3, hair=2, shirt=6, mood="worried", pose="shrug")
    tag(fr, lt, 0.4, 540, 1720, "SIEMBRA DETENIDA", RED, WHITE)
    return fr

def c7(lt, D):
    fr = bg_dusk(lt, D, 560, 1450, 1.08, 1.12); dark(fr, 50)
    field(fr, lt, rows=False)
    for i in range(3): paste_c(fr, tractor(lt, 0.55), 230 + i * 310, 1180)
    man(fr, lt, 540, 1600, 1.0, skin=1, hair=3, shirt=2, mood="sad", pose="stand")
    tag(fr, lt, 0.3, 540, 760, "NEBRASKA", WHITE)
    tag(fr, lt, 0.9, 540, 1720, "TODOS DETENIDOS", ORANGE)
    return fr

def c8(lt, D):
    fr = bg_space(lt)
    paste_c(fr, sun_img(lt, 360, 0.6), 180, 700)
    d = ImageDraw.Draw(fr); d.ellipse((820, 640, 980, 800), fill=(40, 100, 200)); d.ellipse((860, 670, 920, 720), fill=(60, 160, 80))
    d.line([(330, 720), (800, 720)], fill=WHITE, width=4)
    counter(fr, lt, 0.4, 3.0, 150000000, 1050, "{:,}", " KM", 96, YEL)
    tag(fr, lt, 2.4, 540, 1650, "Y FRENÓ LA SIEMBRA", ORANGE)
    return fr

def c9(lt, D):
    fr = bg_dusk(lt, D, 560, 1450, 1.1, 1.16); dark(fr, 60)
    field(fr, lt)
    man(fr, lt, 400, 1560, 1.3, skin=3, hair=2, shirt=6, mood="surprised", pose="shrug")
    sat(fr, lt, 800, 600, 0.45)
    big_text(fr, "?", 800, 240, YEL, seg(lt, 0.1, 0.5), 860)
    tag(fr, lt, 0.4, 540, 1720, "¿LO SABÍAS?", YEL)
    return fr

# ======================= SHORT 13: Einstein y el GPS =======================
def d1(lt, D):
    fr = bg_dusk(lt, D, 600, 1350, 1.2, 1.1); dark(fr, 80)
    k = ease_out(seg(lt, 0, 0.5))
    paste_c(fr, img_scale(phone_map(lt, 420), lerp(1.4, 1.0, k)), 540, 980)
    glow(fr, 540, 980, 900 * (1 + 0.5 * math.exp(-((lt - 0.4) / 0.25) ** 2)), (120, 180, 255), 120)
    tag(fr, lt, 1.0, 540, 1720, "TEORÍA DE LA RELATIVIDAD", CYAN)
    return fr

def d2(lt, D):
    fr = bg_space(lt)
    a = lt * 0.5
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(L).arc((90, 900, 990, 1900), 200, 340, fill=(120, 180, 255, 160), width=6); fr.alpha_composite(L)
    x = 540 + math.cos(math.pi * (1.1 + 0.25 * math.sin(a))) * 450; y = 1400 + math.sin(math.pi * (1.1 + 0.25 * math.sin(a))) * 500
    sat(fr, lt, 540 + 380 * math.cos(-1.9 + lt * 0.4), 1400 - 480 * abs(math.sin(-1.9 + lt * 0.4)), 0.55)
    counter(fr, lt, 0.3, 2.2, 20000, 520, "{:,}", " KM", 120, YEL, label="DE ALTURA")
    return fr

def d3(lt, D):
    fr = bg_space(lt)
    paste_c(fr, V.clock_face(lt, 8, 15, 300), 300, 900); tag(fr, lt, 0.2, 300, 1110, "TIERRA", WHITE)
    paste_c(fr, V.clock_face(lt, 8, 15 + int(seg(lt, 0.5, 2) * 2), 300, rim=YEL), 780, 900); tag(fr, lt, 0.2, 780, 1110, "SATÉLITE", YEL)
    big_text(fr, "+38 MILLONÉSIMAS", 1350, 90, YEL, seg(lt, 1.2, 1.6))
    big_text(fr, "DE SEGUNDO CADA DÍA", 1460, 60, WHITE, seg(lt, 1.4, 1.8))
    return fr

def d4(lt, D):
    fr = bg_space(lt)
    ImageDraw.Draw(fr).ellipse((534, 954, 546, 966), fill=YEL); glow(fr, 540, 960, 120, (255, 220, 100), 200)
    big_text(fr, "PARECE NADA", 1300, 100, WHITE, seg(lt, 0, 0.3))
    return fr

def d5(lt, D):
    fr = bg_dusk(lt, D, 560, 1450, 1.12, 1.16); dark(fr, 80)
    paste_c(fr, phone_map(lt, 460, 0.0), 540, 980)
    k = seg(lt, 0.3, D - 0.3)
    pin(fr, lt, 0.1, 540 + 300 * k, 980 - 380 * k, RED)
    counter(fr, lt, 0.3, D - 0.3, 10, 1500, "{:,}", " KM DE ERROR", 100, RED, label="POR DÍA")
    return fr

def d6(lt, D):
    fr = bg_space(lt)
    sat(fr, lt, 540, 700, 0.8)
    ok = seg(lt, 1.0, 1.4)
    paste_c(fr, V.clock_face(lt, 8, 15, 260, rim=lerpc(YEL, GREEN, ok)), 540, 1150)
    beam(fr, (540, 790), (540, 1010), lt, GREEN, 6, ok)
    tag(fr, lt, 1.2, 540, 1500, "CORREGIDO CON LA RELATIVIDAD", GREEN)
    return fr

def d7(lt, D):
    fr = bg_dusk(lt, D, 560, 1560, 1.0, 1.04); dark(fr, 60)
    x = lerp(150, 950, seg(lt, 0, D))
    man(fr, lt, x, 1560, 1.0, skin=4, hair=0, shirt=3, mood="surprised" if lt > D * 0.6 else "neutral", pose="phone", walk=lt * 6)
    tag(fr, lt, D * 0.5, 540, 1700, "TE MANDARÍA A OTRO BARRIO", RED, WHITE)
    return fr

def d8(lt, D):
    fr = bg_dusk(lt, D, 560, 1450, 1.1, 1.16); dark(fr, 60)
    man(fr, lt, 380, 1560, 1.3, skin=4, hair=0, shirt=3, mood="happy", pose="phone")
    d = ImageDraw.Draw(fr); d.polygon([(640, 1100), (840, 940), (1040, 1100)], fill=(80, 60, 90)); d.rectangle((680, 1100, 1000, 1400), fill=(110, 90, 120)); d.rectangle((800, 1240, 880, 1400), fill=(255, 210, 140))
    big_text(fr, "?", 760, 240, YEL, seg(lt, 0.1, 0.4), 840)
    tag(fr, lt, 0.3, 540, 1700, "EINSTEIN TE LLEVA A CASA", YEL)
    return fr

# ======================= SHORT 14: ¿llegarías sin GPS? =======================
def e1(lt, D):
    fr = bg_dusk(lt, D, 560, 1560, 1.15, 1.05); dark(fr, 70)
    off = lt > 0.8
    paste_c(fr, phone_map(lt, 340, 0, "off" if off else "map", not off), 760, 1060)
    man(fr, lt, 330, 1580, 1.3, skin=2, hair=4, shirt=1, mood="worried" if off else "neutral", pose="stand")
    tag(fr, lt, 0.9, 540, 1720, "¿LLEGARÍAS SIN CELULAR?", YEL)
    return fr

def e2(lt, D):
    fr = bg_dusk(lt, D, 560, 1560, 1.0, 1.04); dark(fr, 50)
    x = lerp(200, 880, seg(lt, 0, D))
    man(fr, lt, x, 1560, 1.1, skin=0, hair=2, shirt=5, mood="neutral", pose="phone", walk=lt * 6)
    tag(fr, lt, 0.3, 540, 1700, "SIEMPRE CON EL MAPA", CYAN)
    return fr

def e3(lt, D):
    fr = bg_dusk(lt, D, 600, 1400, 1.12, 1.16); dark(fr, 100)
    span = D / 3
    items = [(sun_img(lt, 260, 0.8), "TORMENTA SOLAR", ORANGE), (None, "INTERFERENCIAS", RED), (img_scale(satellite(lt, True), 0.45), "ERROR EN SATÉLITES", YEL)]
    for i, (im, lab, col) in enumerate(items):
        t0 = 0.2 + i * span
        if lt < t0: continue
        y = 640 + i * 360
        if im is not None: paste_c(fr, im, 300, y)
        else: rings(fr, lt, 300, y, RED, 1.0)
        tag(fr, lt, t0, 720, y, lab, col, WHITE if col == RED else (20, 18, 30))
    return fr

def e4(lt, D):
    fr = bg_dusk(lt, D, 600, 1400, 1.12, 1.16); dark(fr, 100)
    big_text(fr, "3", 900, 420, YEL, seg(lt, 0, 0.35))
    big_text(fr, "COSAS", 1200, 110, WHITE, seg(lt, 0.2, 0.5))
    return fr

def e5(lt, D):
    fr = grad(VW, VH, [(0, (16, 18, 34)), (1, (26, 22, 40))])
    paste_c(fr, img_scale(V.phone_screen(lt, 900, 1100, "map", V.map_content(lt, 0, False)), 1.0), 540, 960)
    pts = [(300, 700, "CASA", GREEN), (780, 640, "TRABAJO", CYAN), (640, 1260, "HOSPITAL", RED)]
    for i, (x, y, lab, col) in enumerate(pts):
        t0 = 0.3 + i * (D - 0.6) / 3
        pin(fr, lt, t0, x, y, col); tag(fr, lt, t0 + 0.1, x, y + 90, lab, col, WHITE if col == RED else (20, 18, 30))
    tag(fr, lt, 0.1, 540, 1650, "1. APRÉNDETE ESTAS 3 RUTAS", YEL)
    return fr

def e6(lt, D):
    fr = bg_room((50, 44, 60), (40, 34, 40), (255, 210, 160))
    k = ease_out(seg(lt, 0.1, 0.9))
    d = ImageDraw.Draw(fr); w = 200 + 560 * k
    d.rectangle((540 - w / 2, 720, 540 + w / 2, 1240), fill=(236, 226, 196), outline=(170, 150, 110), width=6)
    for i in range(1, 4):
        x = 540 - w / 2 + w * i / 4; d.line([(x, 720), (x, 1240)], fill=(200, 186, 150), width=4)
    if k > 0.8:
        d.line([(400, 1150), (520, 980), (700, 900)], fill=(220, 60, 50), width=10); d.ellipse((690, 890, 710, 910), fill=(220, 60, 50))
    tag(fr, lt, 0.5, 540, 1650, "2. MAPA DE PAPEL", YEL)
    return fr

def e7(lt, D):
    fr = bg_dusk(lt, D, 560, 1560, 1.0, 1.04); dark(fr, 50)
    d = ImageDraw.Draw(fr); d.rectangle((0, 1420, VW, 1520), fill=(30, 28, 40))
    paste_c(fr, img_scale(V.vehicle("moto", lt), 0.9), lerp(-150, 1250, (lt / max(D, 1)) % 1), 1380)
    paste_c(fr, truck(lt, 440), 760, 1200)
    paste_c(fr, tractor(lt, 0.55), 260, 1220)
    tag(fr, lt, 0.4, 540, 760, "DOMICILIOS · TRANSPORTE · CAMPO", WHITE)
    tag(fr, lt, 1.2, 540, 1680, "3. TEN UN PLAN B", YEL)
    return fr

def e8(lt, D):
    fr = bg_dusk(lt, D, 560, 1450, 1.1, 1.16); dark(fr, 60)
    man(fr, lt, 380, 1560, 1.3, skin=2, hair=4, shirt=1, mood="happy", pose="stand")
    d = ImageDraw.Draw(fr); d.polygon([(640, 1100), (840, 940), (1040, 1100)], fill=(80, 60, 90)); d.rectangle((680, 1100, 1000, 1400), fill=(110, 90, 120)); d.rectangle((800, 1240, 880, 1400), fill=(255, 210, 140))
    big_text(fr, "?", 760, 240, YEL, seg(lt, 0.1, 0.4), 840)
    tag(fr, lt, 0.3, 540, 1700, "¿TÚ LLEGARÍAS SIN GPS?", YEL)
    return fr

SHORTS = {
    1: ([a1, a2, a3, a4, a5, a6, a7], 20.0, "V02S3_hora_del_espacio_cine.mp4", "QUIEN SIEMPRE MIRA LA HORA"),
    2: ([b1, b2, b3, b4, b5, b6, b7, b8], 65.0, "V02S4_gps_falso_aviones_cine.mp4", "QUIEN VIAJA EN AVIÓN"),
    3: ([c1, c2, c3, c4, c5, c6, c7, c8, c9], 110.0, "V02S5_sol_freno_tractores_cine.mp4", "QUIEN TRABAJE EN EL CAMPO"),
    4: ([d1, d2, d3, d4, d5, d6, d7, d8], 155.0, "V02S6_einstein_gps_cine.mp4", "UN FAN DE LA CIENCIA"),
    5: ([e1, e2, e3, e4, e5, e6, e7, e8], 200.0, "V02S7_llegar_sin_gps_cine.mp4", "QUIEN NO SE SABE EL CAMINO"),
}

if __name__ == "__main__":
    n = int(sys.argv[1]); scenes, mo, name, share = SHORTS[n]
    sh = Short(n, scenes, mo, base=BASE, share=share)
    if len(sys.argv) > 2:
        sh.render(None, frames=[float(x) for x in sys.argv[2:]])
    else:
        os.makedirs(BASE + "/out", exist_ok=True)
        sh.render(BASE + "/out/" + name)
