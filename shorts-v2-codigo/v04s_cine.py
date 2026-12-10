"""Video 04 (¿qué pasaría si desaparece el dinero en efectivo?) — 7 Shorts formato CINE v3, voz Puck (Gemini).
Español neutro pensado en México (público principal), textos grandes para TV, gancho en la primera frase.
Uso: python3 v04s_cine.py N [tiempos...]"""
import sys, math, random
from kit_cine import *
from kit_cine import V
from v03s_cine import pos_terminal, seesaw

BASE = "/home/claude/v04s"
EUROPA = (800, 140, 1200, 440)

# ======================= piezas =======================
def shop(fr, lt, x, base, w=560, sign="TIENDA", lit=1.0, awn=(220, 60, 60), sign_col=YEL):
    d = ImageDraw.Draw(fr); h = int(w * 0.95)
    d.rectangle((x - w / 2, base - h, x + w / 2, base), fill=(120, 96, 110))
    win = lerpc((40, 40, 56), (255, 214, 140), lit)
    d.rectangle((x - w * 0.42, base - h * 0.55, x - w * 0.05, base - h * 0.12), fill=win)
    d.rectangle((x + w * 0.05, base - h * 0.55, x + w * 0.38, base), fill=lerpc((30, 30, 40), (200, 160, 110), lit))
    for i in range(8):
        c = awn if i % 2 == 0 else (245, 240, 235)
        d.polygon([(x - w / 2 + i * w / 8, base - h * 0.62), (x - w / 2 + (i + 1) * w / 8, base - h * 0.62),
                   (x - w / 2 + (i + 1) * w / 8 + 6, base - h * 0.7), (x - w / 2 + i * w / 8 - 6, base - h * 0.7)], fill=c)
    d.rounded_rectangle((x - w * 0.4, base - h * 0.95, x + w * 0.4, base - h * 0.75), 14, fill=(40, 34, 50))
    f = F(int(w * 0.11), "Black"); tw = f.getlength(sign)
    d.text((x - tw / 2, base - h * 0.93), sign, font=f, fill=sign_col if lit > 0.3 else (120, 110, 90))
    if lit > 0.3: glow(fr, x - w * 0.23, base - h * 0.33, w * 0.9, (255, 200, 120), 90 * lit)

def wallet(fr, lt, x, y, k=1.0, n=3, s=1.0):
    d = ImageDraw.Draw(fr)
    for i in range(n):
        if k <= 0.05: break
        b = V.bill(int(230 * s), (i - 1) * 8)
        paste_c(fr, b, x + (i - 1) * 40 * s, y - 70 * s * ease_out(k) - i * 12)
    d.rounded_rectangle((x - 170 * s, y - 60 * s, x + 170 * s, y + 110 * s), 26, fill=(90, 56, 40), outline=(60, 36, 24), width=6)
    d.line([(x - 150 * s, y + 10 * s), (x + 150 * s, y + 10 * s)], fill=(70, 44, 30), width=5)

def jar(fr, lt, x, y, n=5, s=1.0):
    for i in range(n): paste_c(fr, V.bill(int(150 * s), (i * 41) % 50 - 25), x + ((i * 37) % 90 - 45) * s, y + 60 * s - i * 26 * s)
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((x - 140 * s, y - 150 * s, x + 140 * s, y + 160 * s), 50, fill=(200, 230, 255, 60), outline=(230, 240, 255, 200), width=8)
    d.rounded_rectangle((x - 110 * s, y - 200 * s, x + 110 * s, y - 145 * s), 14, fill=(200, 160, 60, 255))
    fr.alpha_composite(L)

def queue(fr, lt, x0, base, n=5, s=0.9, gap=150, moods=None, seed=0):
    for i in range(n):
        md = (moods or ["neutral", "sad", "angry"])[(i + seed) % len(moods or [1, 2, 3])]
        man(fr, lt + i * 0.4, x0 + i * gap, base, s, skin=(i + seed) % 4, hair=(i * 3 + seed) % 5, shirt=(i * 2 + seed) % 6, mood=md, seed=i)

def hurricane(fr, lt, x, y, r=520, k=1.0):
    if k <= 0: return
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for arm in range(4):
        pts = []
        for j in range(60):
            p = j / 60; a = arm * math.pi / 2 + p * 5.5 - lt * 2.2; rr = r * (0.12 + p)
            pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr * 0.75))
        d.line(pts, fill=(235, 240, 250, int(200 * k)), width=int(60 * (0.6 + 0.4 * k)))
    d.ellipse((x - 50, y - 38, x + 50, y + 38), fill=(30, 40, 70, int(255 * k)))
    fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(16))); fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(4)))

def palm(fr, lt, x, base, bend=0.0, s=1.0):
    d = ImageDraw.Draw(fr); top = (x + bend * 160 * s, base - 520 * s)
    d.line([(x, base), ((x + top[0]) / 2 + bend * 40, base - 260 * s), top], fill=(120, 86, 60), width=int(34 * s))
    for i in range(6):
        a = -math.pi / 2 + (i - 2.5) * 0.55 + bend * 0.9 + math.sin(lt * 7 + i) * 0.12 * (0.3 + bend)
        e = (top[0] + math.cos(a) * 260 * s, top[1] + math.sin(a) * 140 * s + 90 * s)
        d.line([top, ((top[0] + e[0]) / 2, (top[1] + e[1]) / 2 - 40 * s), e], fill=(60, 150, 80), width=int(26 * s))

def rain(fr, lt, k=1.0, wind=0.5):
    if k <= 0: return
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(L); r = random.Random(5)
    for i in range(160):
        x = (r.random() * VW + lt * 900 * wind) % VW; y = (r.random() * VH + lt * 2200) % VH
        d.line([(x, y), (x - 40 * wind, y + 70)], fill=(200, 215, 240, int(150 * k)), width=4)
    fr.alpha_composite(L)

def rack(fr, lt, x, y, bad=False, s=1.0):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((x - 120 * s, y - 380 * s, x + 120 * s, y + 380 * s), 16, fill=(30, 34, 46), outline=(80, 90, 110), width=6)
    for i in range(11):
        yy = y - 340 * s + i * 66 * s
        d.rounded_rectangle((x - 95 * s, yy, x + 95 * s, yy + 48 * s), 6, fill=(46, 52, 68))
        for j in range(3):
            on = (int(lt * 8 + i * 3 + j * 5) % 4) != 0
            c = (RED if int(lt * 6) % 2 else (90, 20, 20)) if (bad and i == 5) else ((60, 220, 120) if on else (30, 70, 40))
            d.ellipse((x + 40 * s + j * 16 * s, yy + 16 * s, x + 52 * s + j * 16 * s, yy + 28 * s), fill=c)
    if bad: glow(fr, x, y - 340 * s + 5 * 66 * s + 24 * s, 380 * s, (255, 50, 40), 200 * (0.6 + 0.4 * math.sin(lt * 9)))

def doc(fr, lt, x, y, title="LEY", stamp=0.0, w=520, stamp_txt="APROBADA", stamp_col=RED):
    d = ImageDraw.Draw(fr); h = w * 1.3
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 18, fill=(245, 242, 232), outline=(200, 195, 180), width=5)
    f = F(int(w * 0.13), "Black"); d.text((x - f.getlength(title) / 2, y - h / 2 + w * 0.08), title, font=f, fill=(40, 40, 60))
    for i in range(7): d.rectangle((x - w * 0.38, y - h * 0.18 + i * h * 0.075, x + w * (0.38 - 0.1 * (i % 3)), y - h * 0.18 + i * h * 0.075 + 12), fill=(170, 170, 185))
    if stamp > 0:
        k = ease_back(clamp(stamp)); sw = w * 0.7
        im = Image.new("RGBA", (int(sw), int(sw * 0.36)), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((4, 4, sw - 5, sw * 0.36 - 5), 14, outline=stamp_col, width=10)
        ff = F(int(min(sw * 0.13, (sw - 60) / (len(stamp_txt) * 0.66))), "Black"); dd.text((sw / 2 - ff.getlength(stamp_txt) / 2, sw * 0.09), stamp_txt, font=ff, fill=stamp_col)
        im = im.rotate(-12, Image.BILINEAR, expand=True)
        paste_c(fr, img_scale(im, lerp(1.8, 1.0, k)), x + w * 0.05, y + h * 0.28, min(1, stamp * 2))

def tv(fr, lt, x, y, w=560, on=1.0, draw=None):
    d = ImageDraw.Draw(fr); h = w * 0.62
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 20, fill=(24, 24, 30))
    d.rectangle((x - w / 2 + 20, y - h / 2 + 20, x + w / 2 - 20, y + h / 2 - 20), fill=lerpc((10, 10, 14), (40, 70, 130), on))
    d.rectangle((x - 30, y + h / 2, x + 30, y + h / 2 + 40), fill=(40, 40, 48)); d.rectangle((x - 120, y + h / 2 + 40, x + 120, y + h / 2 + 54), fill=(40, 40, 48))
    if on > 0.3: glow(fr, x, y, w * 1.6, (90, 140, 255), 80 * on)
    if draw: draw(d, x, y, w, h)

def dead_bill(fr, x, y, w=260, k=1.0, rot=0):
    b = V.bill(w, rot)
    if k > 0:
        g = b.convert("LA").convert("RGBA"); g.putalpha(b.getchannel("A"))
        b = Image.blend(b, g, clamp(k))
    paste_c(fr, b, x, y)
    if k > 0.5:
        d = ImageDraw.Draw(fr); s = w * 0.32 * ease_back(clamp((k - 0.5) * 2))
        d.line([(x - s, y - s), (x + s, y + s)], fill=RED, width=16); d.line([(x + s, y - s), (x - s, y + s)], fill=RED, width=16)

def icons_row(fr, lt, y, n, hi, k=1.0, s=1.0, kind="bill"):
    for i in range(n):
        if i / n > k: break
        x = VW / 2 + (i - (n - 1) / 2) * 96 * s
        if kind == "bill":
            b = V.bill(int(86 * s), 0 if i < hi else 0)
            if i >= hi:
                g = b.convert("LA").convert("RGBA"); g.putalpha((b.getchannel("A").point(lambda v: v // 3))); b = g
            paste_c(fr, b, x, y)
        else:
            man(fr, lt + i * 0.3, x, y, 0.42 * s, skin=i % 4, hair=i % 5, shirt=(3 if i < hi else 1), mood="neutral", seed=i)

def map_pin(fr, lt, box, scale, y, mx, my, label, col=RED, t0=0.2):
    to = map_view(fr, box, scale, y); px, py = to(mx, my)
    pin(fr, lt, t0, px, py, col, label)
    return px, py

def clock_img(lt, hh, mm, size=300, spin=0.0):
    return V.clock_face(lt, hh, mm, size, spin=spin)

def qmark(fr, lt, x, y, size=260, t0=0.1):
    big_text(fr, "?", y, size, YEL, seg(lt, t0, t0 + 0.4), x)

def stall(fr, lt, x, base, w=500, col=(60, 150, 220)):
    d = ImageDraw.Draw(fr)
    d.rectangle((x - w / 2, base - 260, x + w / 2, base - 220), fill=(150, 110, 70))
    d.rectangle((x - w / 2 + 20, base - 220, x - w / 2 + 40, base), fill=(120, 90, 60)); d.rectangle((x + w / 2 - 40, base - 220, x + w / 2 - 20, base), fill=(120, 90, 60))
    d.polygon([(x - w / 2 - 30, base - 430), (x + w / 2 + 30, base - 430), (x + w / 2, base - 360), (x - w / 2, base - 360)], fill=col)
    d.rectangle((x - w / 2 + 20, base - 430, x - w / 2 + 34, base - 260), fill=(200, 200, 210)); d.rectangle((x + w / 2 - 34, base - 430, x + w / 2 - 20, base - 260), fill=(200, 200, 210))
    for i in range(6): d.ellipse((x - w / 2 + 40 + i * 72, base - 300, x - w / 2 + 100 + i * 72, base - 250), fill=[(240, 120, 40), (230, 60, 60), (250, 210, 60), (90, 190, 80)][i % 4])


# ======================= v2 (10 dic 2026): estilo del Short de los ríos =======================
_dark_kit = dark
def dark(fr, a):  # escenas más claras (se ve mucho en TV)
    _dark_kit(fr, a * 0.3)

_bg_room_kit = bg_room
def bg_room(wall=(44, 40, 66), floor=(36, 30, 40), lamp=(255, 200, 140)):
    w = lerpc(wall, (232, 222, 205), 0.45); fl = lerpc(floor, (190, 160, 130), 0.45)
    return _bg_room_kit(w, fl, lamp)

def _sky(top, bot, ground, gy=1350, ground2=None):
    fr = grad(VW, VH, [(0, top), (gy / VH - 0.001, bot), (gy / VH, ground), (1, ground2 or tuple(int(c * 0.7) for c in ground))])
    return fr

def clouds(fr, lt, y0=380, n=4, seed=1):
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(L); r = random.Random(seed)
    for i in range(n):
        x = (r.random() * 1400 + lt * 30 * (1 + i % 2)) % 1500 - 200; y = y0 + r.random() * 260; w = 180 + r.random() * 160
        for j in range(4): d.ellipse((x + j * w * 0.22, y - (j % 2) * 30, x + j * w * 0.22 + w * 0.45, y + w * 0.28), fill=(255, 255, 255, 200))
    fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(3)))

def bg_day(lt, D):
    fr = _sky((90, 160, 235), (190, 225, 250), (110, 175, 90))
    glow(fr, 820, 420, 500, (255, 240, 180), 120); clouds(fr, lt)
    return fr

def bg_street(lt, D):
    fr = _sky((100, 165, 230), (200, 225, 245), (150, 150, 158), 1300, (110, 110, 118))
    d = ImageDraw.Draw(fr); r = random.Random(3); x = -40 - (lt * 20) % 200
    while x < VW + 200:
        w = r.randint(130, 220); h = r.randint(260, 520); c = r.choice([(200, 190, 210), (180, 200, 220), (220, 200, 180), (190, 210, 195)])
        d.rectangle((x, 1300 - h, x + w, 1300), fill=c)
        for yy in range(1300 - h + 30, 1290, 60):
            for xx in range(int(x) + 20, int(x + w) - 20, 50): d.rectangle((xx, yy, xx + 26, yy + 34), fill=(250, 245, 220))
        x += w + 12
    d.rectangle((0, 1300, VW, 1340), fill=(200, 200, 205))
    for i in range(8): d.rectangle((i * 160 - (lt * 120) % 160, 1600, i * 160 + 80 - (lt * 120) % 160, 1614), fill=(240, 240, 240))
    clouds(fr, lt, 260, 3, 2)
    return fr

def bg_sunset(lt, D):
    fr = _sky((80, 70, 150), (255, 170, 110), (90, 80, 110))
    glow(fr, 540, 1330, 900, (255, 190, 120), 160)
    return fr

def bg_map(lt, D):
    return _sky((14, 22, 48), (26, 40, 78), (26, 40, 78), 1919)

BGV = {}
for _n in "a3 a6 b4 c3 d1 d4 f1 g1".split(): BGV[_n] = bg_street
for _n in "b5 b6 c4 d3 d5 d7 f6 f7 g2 g9".split(): BGV[_n] = bg_day
for _n in "a5 c5 d6 e3 g3 g5".split(): BGV[_n] = bg_sunset
for _n in "a2 b2 c2 d2_ e2 f2".split(): BGV[_n] = bg_map

def hook_card(fr, lt, l1, l2, t1=2.4):
    """Pregunta GIGANTE en el centro los primeros 2 s (como el Short de los ríos)."""
    if lt > t1 + 0.3: return
    a = 1 - seg(lt, t1, t1 + 0.3)
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0))
    big_text(L, l1, 470, 112, WHITE, ease_back(seg(lt, 0.0, 0.35)))
    big_text(L, l2, 610, 124, YEL, ease_back(seg(lt, 0.25, 0.6)))
    if a < 1: L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    fr.alpha_composite(L)

def punch(fr, lt, lines, y0=520, t0=0.1, cols=(WHITE, WHITE, YEL)):
    """Final con golpe: 3 líneas grandes."""
    for i, t in enumerate(lines):
        big_text(fr, t, y0 + i * 130, 104, cols[i % len(cols)], ease_back(seg(lt, t0 + i * 0.35, t0 + i * 0.35 + 0.35)))

def walkers(fr, lt, base=1470, n=3, seed=0, s=0.55):
    r = random.Random(seed)
    for i in range(n):
        sp = r.uniform(110, 170) * (1 if i % 2 == 0 else -1); x0 = r.uniform(0, VW)
        x = (x0 + lt * sp) % (VW + 300) - 150
        man(fr, lt, x, base + i * 18, s, skin=r.randint(0, 3), hair=r.randint(0, 4), shirt=r.randint(0, 5), mood="neutral", walk=lt * 9 + i, seed=i)

# ======================= SHORT 1: España, el día que la tarjeta dejó de servir =======================
def a1(lt, D):
    fr = bg_room((48, 40, 70), (40, 32, 40), (255, 200, 140))
    bad = lt > 1.1
    man(fr, lt, 330, 1600, 1.45, skin=1, hair=2, shirt=2, mood="surprised" if bad else "neutral", pose="stand", card=True)
    paste_c(fr, img_scale(pos_terminal(lt, "bad" if bad else "wait"), 1.1), 780, 1180)
    if bad: glow(fr, 780, 1080, 700, (255, 50, 40), 140 * (0.6 + 0.4 * math.sin(lt * 9)))
    hook_card(fr, lt, "¿Y SI TU TARJETA", "NO SIRVE?")
    big_text(fr, "RECHAZADA", 1720, 96, RED, seg(lt, 2.4, 2.8))
    return fr

def a2(lt, D):
    fr = BGV["a2"](lt, D); dark(fr, 90)
    map_pin(fr, lt, EUROPA, VW * 1.15, 960, 915, 322, "ESPAÑA", RED, 0.2)
    return fr

def a3(lt, D):
    fr = BGV["a3"](lt, D)
    off = seg(lt, 1.2, 1.6)
    shop(fr, lt, 300, 1500, 440, "CAFÉ", 1 - off); shop(fr, lt, 800, 1500, 440, "SÚPER", 1 - off, (60, 120, 220))
    walkers(fr, lt, 1560, 3, 1, 0.6)
    dark(fr, 500 * off)
    paste_c(fr, V.digital("12:33", 120, YEL if off < 0.5 else RED), 540, 760)
    tag(fr, lt, 0.3, 540, 620, "28 DE ABRIL DE 2025", WHITE)
    big_text(fr, "SE FUE LA LUZ", 1700, 96, RED, seg(lt, 1.4, 1.8))
    return fr

def a4(lt, D):
    fr = bg_room((30, 28, 40), (22, 20, 26), (90, 100, 140)); dark(fr, 60)
    k = seg(lt, 0.5, 0.9); k2 = seg(lt, 1.6, 2.0)
    paste_c(fr, img_scale(pos_terminal(lt, "wait"), 1.0), 300, 1000)
    if k > 0: ImageDraw.Draw(fr).rounded_rectangle((300 - 150, 1000 - 280 + 40, 300 + 150, 1000 - 280 + 250), 20, fill=(8, 8, 12, int(255 * k)))
    paste_c(fr, V.atm(lt, "SIN SERVICIO" if k2 > 0.5 else "RETIRO", k2 > 0.5), 780, 1020)
    tag(fr, lt, 0.7, 300, 1400, "TERMINAL APAGADA", RED, WHITE); tag(fr, lt, 1.8, 780, 1540, "CAJERO APAGADO", RED, WHITE)
    return fr

def a5(lt, D):
    fr = BGV["a5"](lt, D); dark(fr, 120)
    counter(fr, lt, 0.4, 2.2, 34, 900, "-{:,}", " %", 240, RED, label="GASTO DE LAS FAMILIAS")
    d = ImageDraw.Draw(fr); k = seg(lt, 0.4, 2.2)
    d.line([(220, 1250), (540, 1250 + 260 * k), (860, 1250 + 380 * k)], fill=RED, width=22)
    tag(fr, lt, 0.2, 540, 1720, "ESE MISMO DÍA", WHITE)
    return fr

def a6(lt, D):
    fr = BGV["a6"](lt, D); dark(fr, 130)
    shop(fr, lt, 540, 1350, 640, "BAR", 0.45)
    man(fr, lt, lerp(-100, 260, ease_out(seg(lt, 0, 0.9))), 1640, 1.2, skin=0, hair=1, shirt=1, mood="happy", pose="stand", walk=lt * 9 if lt < 0.9 else None)
    wallet(fr, lt, 470, 1420, seg(lt, 0.4, 0.9), 3, 0.6)
    man(fr, lt, 820, 1640, 1.2, skin=3, hair=3, shirt=4, mood="sad", pose="shrug", card=True, head_shake=seg(lt, 1.0, 2.0))
    big_text(fr, "SOLO EFECTIVO", 1760, 96, YEL, seg(lt, 0.8, 1.2))
    return fr

def a7(lt, D):
    fr = bg_dusk(lt, D, 600, 1450, 1.12, 1.2); dark(fr, 150)
    paste_c(fr, clock_img(lt, 12, 33, 420, spin=lt * 3), 540, 860)
    counter(fr, lt, 0.4, 2.2, 24, 1360, "{:,}", " HORAS", 170, YEL, label="SIN LUZ EN ALGUNAS ZONAS")
    return fr

def a8(lt, D):
    fr = bg_room((50, 42, 70), (40, 32, 40), (255, 200, 140))
    man(fr, lt, 360, 1620, 1.4, skin=2, hair=4, shirt=3, mood="surprised", pose="shrug")
    wallet(fr, lt, 780, 1150, seg(lt, 0.2, 0.7), 2, 1.0)
    punch(fr, lt, ["SIN LUZ", "SIN TARJETA", "SOLO EFECTIVO"])
    return fr

# ======================= SHORT 2: Acapulco después de Otis =======================
def b1(lt, D):
    fr = bg_dusk(lt, D, 560, 1450, 1.15, 1.2); dark(fr, 150 + 40 * math.sin(lt * 3))
    k = ease_out(seg(lt, 0, 0.5))
    paste_c(fr, img_scale(V.phone_screen(lt, 400, 760, "error"), lerp(1.1, 0.8, k)), 300, 1240)
    paste_c(fr, V.bank_card(260), 560, 1560)
    man(fr, lt, 820, 1760, 1.2, skin=2, hair=1, shirt=4, mood="surprised", pose="shrug", head_shake=seg(lt, 0.4, 1.6))
    rain(fr, lt, 0.6, 0.7)
    hook_card(fr, lt, "¿Y SI NO HAY", "LUZ NI SEÑAL?")
    big_text(fr, "SIN LUZ · SIN SEÑAL", 1840, 70, RED, seg(lt, 2.4, 2.8))
    return fr

def b2(lt, D):
    fr = BGV["b2"](lt, D); dark(fr, 90)
    map_pin(fr, lt, (230, 180, 700, 560), VW * 1.1, 960, 455, 505, "ACAPULCO", RED, 0.2)
    return fr

def b3(lt, D):
    fr = Image.new("RGBA", (VW, VH), (40, 50, 72, 255)); glow(fr, 540, 700, 1600, (90, 110, 150), 90)
    d = ImageDraw.Draw(fr); d.rectangle((0, 1450, VW, VH), fill=(30, 60, 90))
    for i in range(6): d.arc((i * 200 - 100 + (lt * 120) % 200, 1430, i * 200 + 100 + (lt * 120) % 200, 1500), 180, 360, fill=(200, 220, 240), width=6)
    k = seg(lt, 0.2, 1.0)
    hurricane(fr, lt, 560, 760, 560, k)
    for x in (180, 520, 880): palm(fr, lt, x, 1520, 0.4 + 0.5 * k + 0.1 * math.sin(lt * 5 + x), 0.8)
    rain(fr, lt, k, 0.9)
    tag(fr, lt, 0.4, 540, 1660, "25 DE OCTUBRE DE 2023", WHITE)
    big_text(fr, "HURACÁN OTIS · CATEGORÍA 5", 1790, 64, YEL, seg(lt, 0.8, 1.2))
    return fr

def b4(lt, D):
    fr = BGV["b4"](lt, D); dark(fr, 160)
    paste_c(fr, V.bank(0.85, True, lt), 270, 820)
    paste_c(fr, img_scale(V.atm(lt, "FUERA DE SERVICIO", True), 0.75), 800, 840)
    shop(fr, lt, 540, 1800, 600, "SOLO EFECTIVO", 0.7, (60, 150, 90))
    tag(fr, lt, 0.4, 300, 1040, "BANCOS CERRADOS", RED, WHITE); tag(fr, lt, 0.9, 780, 1130, "SIN CAJEROS", RED, WHITE)
    return fr

def b5(lt, D):
    fr = BGV["b5"](lt, D); dark(fr, 50)
    d = ImageDraw.Draw(fr)
    d.polygon([(560, 820), (1000, 1000), (120, 1000)], fill=(70, 110, 70)); d.rectangle((160, 1000, 960, 1420), fill=(90, 130, 90))
    d.rounded_rectangle((300, 1040, 820, 1140), 16, fill=(245, 242, 232))
    f = F(56, "Black"); d.text((560 - f.getlength("PLAN BILLETES") / 2, 1060), "PLAN BILLETES", font=f, fill=(40, 90, 50))
    man(fr, lt, 860, 1440, 1.05, skin=1, hair=0, shirt=2, mood="neutral")
    queue(fr, lt, -40 + 60 * seg(lt, 0, D), 1700, 5, 0.85, 170, ["neutral", "happy", "neutral"], 2)
    tag(fr, lt, 0.4, 540, 700, "5 DÍAS DESPUÉS", WHITE)
    tag(fr, lt, 1.6, 540, 1240, "RETIRO SIN COMISIÓN", YEL)
    return fr

def b6(lt, D):
    fr = BGV["b6"](lt, D); dark(fr, 70)
    man(fr, lt, 420, 1640, 1.4, skin=2, hair=4, shirt=0, mood="happy", pose="arms_up" if lt > 0.8 else "stand")
    for i in range(3):
        k = seg(lt, 0.3 + i * 0.15, 0.8 + i * 0.15)
        paste_c(fr, V.bill(200, (i - 1) * 15), lerp(900, 640, k) + i * 30, lerp(700, 1050, k) - i * 20, k)
    paste_c(fr, V.calendar(lt, 8, "DÍAS", 280, RED), 820, 1350)
    big_text(fr, "+ DE 1 SEMANA SIN EFECTIVO", 1760, 66, YEL, seg(lt, 0.6, 1.0))
    return fr

def b7(lt, D):
    fr = bg_room((52, 44, 70), (44, 34, 40), (255, 200, 140))
    jar(fr, lt, 720, 1150, int(1 + 5 * seg(lt, 0.2, 1.2)), 1.2)
    man(fr, lt, 320, 1620, 1.35, skin=1, hair=2, shirt=4, mood="neutral", pose="shrug")
    punch(fr, lt, ["SIN LUZ", "SIN BANCO", "SOLO EFECTIVO"])
    return fr

# ======================= SHORT 3: India, 86 de cada 100 billetes =======================
def c1(lt, D):
    fr = bg_room((30, 30, 52), (26, 22, 30), (110, 140, 255)); dark(fr, 40)
    def draw(d, x, y, w, h):
        f = F(int(w * 0.13), "Black"); t = "00:00"; d.text((x - f.getlength(t) / 2, y - h * 0.25), t, font=f, fill=RED)
    tv(fr, lt, 540, 900, 520, 1.0, draw)
    man(fr, lt, 930, 1780, 0.85, skin=3, hair=2, shirt=1, mood="surprised", pose="arms_up" if lt > 1.0 else "stand")
    hook_card(fr, lt, "86 DE CADA 100", "BILLETES SIN VALOR")
    for i in range(5):
        dead_bill(fr, 140 + i * 170, 1240 + (i % 2) * 50, 180, seg(lt, 1.6 + i * 0.25, 2.1 + i * 0.25), (i - 2) * 6)
    if lt > 2.4: counter(fr, lt, 2.4, 3.6, 86, 1500, "{:,}", " DE CADA 100", 100, YEL, label="BILLETES DEJAN DE VALER")
    return fr

def c2(lt, D):
    fr = BGV["c2"](lt, D); dark(fr, 90)
    map_pin(fr, lt, (1060, 200, 1560, 600), VW * 1.1, 960, 1300, 470, "INDIA", RED, 0.1)
    big_text(fr, "8 DE NOVIEMBRE DE 2016", 1660, 72, YEL, seg(lt, 0.2, 0.5))
    return fr

def c3(lt, D):
    fr = BGV["c3"](lt, D); dark(fr, 60)
    paste_c(fr, V.bank(1.0), 540, 760)
    queue(fr, lt, 90, 1500, 6, 0.75, 180, ["neutral", "sad", "neutral"], 1)
    k = seg(lt, 1.2, 2.2)
    d = ImageDraw.Draw(fr); d.rounded_rectangle((140, 1580, 940, 1660), 30, fill=(40, 40, 56))
    d.rounded_rectangle((140, 1580, 140 + 800 * 0.12 * k + 2, 1660), 30, fill=GREEN)
    tag(fr, lt, 1.4, 540, 1740, "BILLETES NUEVOS: NO ALCANZABAN", RED, WHITE)
    return fr

def c4(lt, D):
    fr = BGV["c4"](lt, D); dark(fr, 80)
    paste_c(fr, img_scale(V.atm(lt, "SIN EFECTIVO", True), 0.7), 140, 1050)
    queue(fr, lt, 330, 1450, 5, 0.7, 150, ["sad", "angry", "neutral"], 3)
    man(fr, lt, 780, 1640, 0.95, skin=3, hair=1, shirt=2, mood="angry", head_shake=seg(lt, 1.2, 2.4))
    stall(fr, lt, 780, 1800, 420)
    dead_bill(fr, 560, 1600, 160, seg(lt, 1.2, 1.6))
    tag(fr, lt, 0.5, 540, 700, "FILAS DE HORAS", YEL)
    return fr

def c5(lt, D):
    fr = BGV["c5"](lt, D); dark(fr, 120)
    k = seg(lt, 0.3, 2.0)
    n = int(12 * (1 - 0.75 * k) + 0.5)
    for i in range(n): paste_c(fr, V.bill(300, (i * 13) % 20 - 10), 540 + ((i * 29) % 60 - 30), 1250 - i * 34)
    counter(fr, lt, 0.3, 2.0, 75, 720, "-{:,}", " %", 220, RED, label="EFECTIVO EN CIRCULACIÓN")
    return fr

def c6(lt, D):
    fr = bg_room((40, 38, 60), (34, 28, 34), (255, 200, 140))
    d = ImageDraw.Draw(fr); d.rounded_rectangle((120, 1300, 960, 1460), 30, fill=(110, 80, 120)); d.rounded_rectangle((140, 1240, 380, 1320), 30, fill=(240, 240, 248))
    man(fr, lt, 560, 1520, 1.25, skin=2, hair=3, shirt=1, mood="surprised", pose="arms_up" if lt > 0.6 else "stand")
    for i in range(3): dead_bill(fr, 260 + i * 280, 820 + (i % 2) * 30, 200, seg(lt, 0.3 + i * 0.2, 0.8 + i * 0.2), (i - 1) * 10)
    punch(fr, lt, ["UNA NOCHE", "Y TU DINERO", "YA NO VALE"], 420)
    return fr

# ======================= SHORT 4: Nigeria, pagar por tu propio dinero =======================
def booth(fr, lt, x, base, w=520, sign="EFECTIVO"):
    d = ImageDraw.Draw(fr)
    d.rectangle((x - w / 2, base - 420, x + w / 2, base), fill=(210, 120, 50))
    d.rectangle((x - w / 2 + 40, base - 340, x + w / 2 - 40, base - 200), fill=(30, 30, 40))
    d.rectangle((x - w / 2 - 20, base - 210, x + w / 2 + 20, base - 180), fill=(170, 100, 40))
    d.rounded_rectangle((x - w / 2 + 20, base - 500, x + w / 2 - 20, base - 420), 14, fill=YEL)
    f = F(int(w * 0.12), "Black"); d.text((x - f.getlength(sign) / 2, base - 492), sign, font=f, fill=(40, 30, 20))

def d1(lt, D):
    fr = BGV["d1"](lt, D); dark(fr, 70)
    booth(fr, lt, 720, 1500, 520)
    man(fr, lt, 280, 1640, 1.3, skin=3, hair=0, shirt=2, mood="angry" if lt > 1.0 else "neutral")
    k = seg(lt, 0.5, 1.2); paste_c(fr, V.bill(200, -10), lerp(380, 640, k), lerp(1150, 1220, k), 1 - seg(lt, 1.2, 1.4))
    walkers(fr, lt, 1500, 2, 4, 0.5)
    hook_card(fr, lt, "¿PAGAR POR", "TU DINERO?")
    big_text(fr, "COMISIÓN", 1760, 96, RED, seg(lt, 2.4, 2.8))
    return fr

def d2_(lt, D):
    fr = BGV["d2_"](lt, D); dark(fr, 100)
    map_pin(fr, lt, (860, 380, 1160, 640), VW * 1.0, 760, 950, 500, "NIGERIA", RED, 0.1)
    k = seg(lt, 1.2, 2.0)
    dead_bill(fr, lerp(540, 300, k), 1350, 280, k, -6)
    if k > 0: b = V.bill(280, 6); paste_c(fr, b, lerp(540, 780, k), 1350, k)
    tag(fr, lt, 1.4, 300, 1560, "VIEJO", RED, WHITE); tag(fr, lt, 1.6, 780, 1560, "NUEVO", GREEN)
    tag(fr, lt, 0.3, 540, 1720, "INICIOS DE 2023", WHITE)
    return fr

def d3(lt, D):
    fr = BGV["d3"](lt, D); dark(fr, 70)
    paste_c(fr, V.bank(1.0), 340, 900)
    x = lerp(1250, 760, ease_out(seg(lt, 0.3, 1.6)))
    paste_c(fr, img_scale(V.vehicle("camion", lt), 0.9), x, 1330)
    if lt > 1.6: paste_c(fr, V.bill(120), 760 - 140, 1270)
    tag(fr, lt, 1.2, 540, 1640, "LOS NUEVOS CASI NO LLEGARON", RED, WHITE)
    return fr

def d4(lt, D):
    fr = BGV["d4"](lt, D); dark(fr, 90)
    paste_c(fr, img_scale(V.atm(lt, "SIN EFECTIVO", True), 0.8), 200, 1000)
    queue(fr, lt, 400, 1500, 5, 0.75, 150, ["sad", "angry", "neutral"], 0)
    paste_c(fr, clock_img(lt, 9, 0, 240, spin=lt * 4), 820, 700)
    tag(fr, lt, 0.6, 540, 1680, "CAJEROS VACÍOS · FILAS DE HORAS", YEL)
    return fr

def d5(lt, D):
    fr = BGV["d5"](lt, D); dark(fr, 80)
    booth(fr, lt, 540, 1380, 560)
    man(fr, lt, 260, 1660, 1.0, skin=3, hair=2, shirt=4, mood="sad")
    big_text(fr, "PAGAS 1,500", 640, 96, RED, seg(lt, 0.8, 1.2))
    big_text(fr, "PARA SACAR 10,000", 770, 80, WHITE, seg(lt, 1.4, 1.8))
    tag(fr, lt, 0.3, 540, 1720, "VENDÍAN EFECTIVO CON COMISIÓN", YEL)
    return fr

def d6(lt, D):
    fr = BGV["d6"](lt, D); dark(fr, 130)
    k = seg(lt, 0.3, 1.6)
    d = ImageDraw.Draw(fr); cx, cy, r = 540, 960, 300
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(80, 170, 100))
    d.pieslice((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * 0.15 * k, fill=RED)
    counter(fr, lt, 0.3, 1.6, 15, 1450, "{:,}", " %", 200, RED, label="SOLO POR SACAR TU DINERO")
    return fr

def d7(lt, D):
    fr = BGV["d7"](lt, D); dark(fr, 60)
    man(fr, lt, 380, 1620, 1.4, skin=3, hair=4, shirt=0, mood="surprised", pose="shrug")
    paste_c(fr, V.bill(260, 10), 790, 1150)
    punch(fr, lt, ["TU DINERO", "PERO PAGAS", "PARA SACARLO"])
    return fr

# ======================= SHORT 5: Visa 2018, una sola pieza =======================
def switch_box(fr, lt, x, y, s=1.0, bad=True):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((x - 300 * s, y - 70 * s, x + 300 * s, y + 70 * s), 16, fill=(40, 46, 60), outline=(100, 110, 130), width=6)
    for i in range(12):
        xx = x - 260 * s + i * 44 * s
        d.rectangle((xx, y - 20 * s, xx + 30 * s, y + 20 * s), fill=(20, 22, 28))
        on = (int(lt * 7 + i * 2) % 3) != 0
        c = (RED if int(lt * 6) % 2 else (90, 20, 20)) if bad else ((60, 220, 120) if on else (30, 70, 40))
        d.ellipse((xx + 8 * s, y - 50 * s, xx + 22 * s, y - 36 * s), fill=c)
    if bad: glow(fr, x, y, 900 * s, (255, 60, 40), 160 * (0.6 + 0.4 * math.sin(lt * 8)))

def e1(lt, D):
    fr = bg_room((26, 26, 40), (20, 20, 26), (90, 110, 160)); dark(fr, 40)
    k = ease_out(seg(lt, 0, 0.6))
    switch_box(fr, lt, 540, 960, lerp(1.4, 1.0, k), lt > 0.8)
    if lt > 0.8:
        r = random.Random(int(lt * 15)); d = ImageDraw.Draw(fr)
        for i in range(8):
            a = r.random() * 6.28; L_ = r.uniform(60, 180)
            d.line([(540, 960), (540 + math.cos(a) * L_, 960 + math.sin(a) * L_)], fill=YEL, width=5)
    man(fr, lt, 300, 1720, 1.1, skin=1, hair=3, shirt=0, mood="angry" if lt > 0.8 else "neutral", card=True, head_shake=seg(lt, 0.9, 2.0))
    paste_c(fr, img_scale(pos_terminal(lt, "bad" if lt > 0.8 else "wait"), 0.6), 780, 1450)
    hook_card(fr, lt, "UNA SOLA PIEZA", "FRENÓ MILLONES")
    big_text(fr, "RECHAZADA", 1820, 80, RED, seg(lt, 2.4, 2.8))
    return fr

def e2(lt, D):
    fr = BGV["e2"](lt, D); dark(fr, 90)
    map_pin(fr, lt, EUROPA, VW * 1.15, 760, 930, 270, "EUROPA", RED, 0.2)
    st = "bad" if int(lt * 1.2) % 2 else "wait"
    paste_c(fr, img_scale(pos_terminal(lt, st), 0.8), 540, 1400)
    tag(fr, lt, 0.4, 540, 1720, "1 DE JUNIO DE 2018", WHITE)
    return fr

def e3(lt, D):
    fr = BGV["e3"](lt, D); dark(fr, 130)
    k = ease_out(seg(lt, 0.3, 2.2))
    if lt > 0.3: big_text(fr, f"{5.2 * k:.1f} MILLONES", 900, 140, RED, seg(lt, 0.3, 0.6))
    big_text(fr, "DE PAGOS FALLARON", 1030, 70, WHITE, seg(lt, 0.5, 0.9))
    paste_c(fr, clock_img(lt, 10, 0, 300, spin=lt * 3), 540, 1400)
    tag(fr, lt, 0.8, 540, 1650, "DURANTE 10 HORAS", YEL)
    return fr

def e4(lt, D):
    fr = bg_room((22, 24, 36), (16, 18, 24), (80, 120, 200)); dark(fr, 30)
    for i, x in enumerate((180, 420, 660, 900)): rack(fr, lt + i, x, 900, bad=(i == 2), s=0.85)
    tag(fr, lt, 0.6, 540, 1420, "CENTRO DE DATOS", WHITE)
    big_text(fr, "CONMUTADOR DAÑADO", 1600, 84, RED, seg(lt, 1.2, 1.6))
    return fr

def e5(lt, D):
    fr = bg_room((48, 52, 66), (40, 42, 50), (220, 230, 255))
    V.shelves(fr, 190, 560, 0.1, 700)
    d = ImageDraw.Draw(fr); d.rectangle((120, 1280, 960, 1360), fill=(70, 74, 90))
    paste_c(fr, img_scale(pos_terminal(lt, "bad"), 0.6), 820, 1190)
    man(fr, lt, 420, 1700, 1.15, skin=0, hair=2, shirt=3, mood="angry", card=True, head_shake=seg(lt, 0.6, 1.8))
    queue(fr, lt, 640, 1760, 3, 0.7, 150, ["sad", "angry", "neutral"], 1)
    tag(fr, lt, 0.6, 540, 1800, "SIN PODER PAGAR LA COMIDA", YEL)
    return fr

def e6(lt, D):
    fr = bg_room((44, 40, 62), (36, 30, 38), (255, 210, 160))
    doc(fr, lt, 540, 960, "LO SENTIMOS", seg(lt, 1.0, 1.4), 600, "COMPENSACIÓN", GREEN)
    tag(fr, lt, 0.4, 540, 1560, "DISCULPAS PÚBLICAS", WHITE)
    return fr

def e7(lt, D):
    fr = bg_dusk(lt, D, 560, 1450, 1.1, 1.16); dark(fr, 150)
    k = seg(lt, 0.2, 1.6)
    pts = [(160, 600), (540, 520), (920, 600), (140, 1300), (540, 1420), (940, 1300)]
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    for i, p in enumerate(pts):
        if i / len(pts) > k: break
        dl.line([(540, 960), p], fill=(120, 200, 255, 200), width=8)
    fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(6))); fr.alpha_composite(L)
    for i, p in enumerate(pts):
        if i / len(pts) > k: break
        paste_c(fr, img_scale(pos_terminal(lt, "wait"), 0.38), p[0], p[1])
    d = ImageDraw.Draw(fr); d.rounded_rectangle((440, 880, 640, 1040), 20, fill=(40, 46, 62), outline=(120, 200, 255), width=6)
    glow(fr, 540, 960, 500, (120, 200, 255), 160)
    big_text(fr, "UNA CAJA QUE NADIE VEÍA", 1720, 74, YEL, seg(lt, 1.0, 1.4))
    return fr

def e8(lt, D):
    fr = bg_room((50, 42, 70), (40, 32, 40), (255, 200, 140))
    man(fr, lt, 360, 1620, 1.4, skin=1, hair=0, shirt=5, mood="surprised", pose="shrug", card=True)
    paste_c(fr, img_scale(pos_terminal(lt, "bad"), 0.8), 790, 1150)
    punch(fr, lt, ["UNA PIEZA", "10 HORAS", "5.2 MILLONES"])
    return fr

# ======================= SHORT 6: Suecia, volvió al billete =======================
def door_sign(fr, lt, x, y, flip=0.0):
    d = ImageDraw.Draw(fr); w, h = 520, 260
    sx = abs(math.cos(flip * math.pi)); ww = max(6, w * sx)
    good = flip > 0.5
    d.rounded_rectangle((x - ww / 2, y - h / 2, x + ww / 2, y + h / 2), 20, fill=(40, 120, 70) if good else (150, 30, 36), outline=WHITE, width=8)
    if sx > 0.3:
        t = "SÍ EFECTIVO" if good else "NO EFECTIVO"; f = F(int(70 * sx), "Black")
        d.text((x - f.getlength(t) / 2, y - 40), t, font=f, fill=WHITE)

def f1(lt, D):
    fr = BGV["f1"](lt, D); dark(fr, 60)
    shop(fr, lt, 540, 1550, 700, "TIENDA", 0.9, (60, 120, 220))
    door_sign(fr, lt, 540, 960, seg(lt, 1.0, 1.8))
    man(fr, lt, lerp(1180, 820, ease_out(seg(lt, 0, 1.2))), 1760, 1.1, skin=0, hair=2, shirt=3, mood="happy" if lt > 1.8 else "neutral", walk=lt * 9 if lt < 1.2 else None)
    hook_card(fr, lt, "EL PAÍS SIN EFECTIVO", "VOLVIÓ AL BILLETE")
    return fr

def f2(lt, D):
    fr = BGV["f2"](lt, D); dark(fr, 100)
    map_pin(fr, lt, EUROPA, VW * 1.15, 760, 985, 228, "SUECIA", RED, 0.1)
    icons_row(fr, lt, 1350, 10, 1, seg(lt, 0.6, 1.8), 1.0)
    big_text(fr, "1 DE CADA 10 COMPRAS", 1560, 80, YEL, seg(lt, 1.2, 1.6))
    return fr

def f3(lt, D):
    fr = bg_room((22, 24, 36), (16, 18, 24), (200, 80, 80)); dark(fr, 40)
    rack(fr, lt, 300, 820, True, 0.85)
    d = ImageDraw.Draw(fr); k = seg(lt, 0.4, 0.8)
    d.rounded_rectangle((520, 640, 900, 1000), 30, outline=RED, width=14)
    d.arc((600, 480, 820, 720), 180, 360, fill=RED, width=22) if k > 0 else None
    for i, x in enumerate((240, 540, 840)): paste_c(fr, img_scale(pos_terminal(lt, "bad" if lt > 1.2 + i * 0.2 else "wait"), 0.5), x, 1400)
    tag(fr, lt, 0.4, 540, 1120, "CIBERATAQUE · ENERO 2024", RED, WHITE)
    tag(fr, lt, 1.6, 540, 1700, "TIENDAS SIN PODER COBRAR", YEL)
    return fr

def f4(lt, D):
    fr = bg_room((52, 44, 70), (44, 34, 40), (255, 200, 140))
    paste_c(fr, V.bank(0.8), 280, 720)
    jar(fr, lt, 720, 1220, int(1 + 5 * seg(lt, 0.4, 1.6)), 1.1)
    tag(fr, lt, 0.6, 540, 1010, "TEN EFECTIVO EN CASA", YEL)
    tag(fr, lt, 0.3, 540, 1700, "LO RECOMIENDA EL BANCO CENTRAL", WHITE)
    return fr

def f5(lt, D):
    fr = bg_room((44, 40, 62), (36, 30, 38), (255, 210, 160))
    doc(fr, lt, 540, 820, "LEY", seg(lt, 1.6, 2.0), 460, "APROBADA", RED)
    shop(fr, lt, 260, 1640, 380, "SÚPER", 1.0, (220, 60, 60))
    d = ImageDraw.Draw(fr); x, y = 820, 1420
    d.rounded_rectangle((x - 190, y - 160, x + 190, y + 220), 16, fill=(230, 235, 240)); d.rectangle((x - 30, y - 110, x + 30, y + 50), fill=GREEN); d.rectangle((x - 80, y - 60, x + 80, y), fill=GREEN)
    tag(fr, lt, 0.8, 540, 1760, "DEBEN ACEPTAR BILLETES", YEL)
    return fr

def f6(lt, D):
    fr = BGV["f6"](lt, D); dark(fr, 80)
    tilt = lerp(-14, 16, ease_in_out(seg(lt, 0.3, 2.0)))
    d = ImageDraw.Draw(fr); a_ = math.radians(tilt); x, y, L_ = 540, 1150, 330
    d.polygon([(x - 70, y + 220), (x + 70, y + 220), (x, y + 20)], fill=(90, 90, 110))
    p1 = (x - math.cos(a_) * L_, y - math.sin(a_) * L_); p2 = (x + math.cos(a_) * L_, y + math.sin(a_) * L_)
    d.line([p1, p2], fill=(200, 205, 220), width=26)
    paste_c(fr, V.phone_screen(lt, 160, 300, "ok"), p1[0], p1[1] - 170)
    paste_c(fr, V.bill(240), p2[0], p2[1] - 70)
    for i in range(3): paste_c(fr, V.bill(240, (i - 1) * 6), p2[0], p2[1] - 100 - i * 30)
    big_text(fr, "VOLVIÓ A CONFIAR EN EL PAPEL", 1720, 66, YEL, seg(lt, 1.0, 1.4))
    return fr

def f7(lt, D):
    fr = BGV["f7"](lt, D); dark(fr, 60)
    man(fr, lt, 380, 1620, 1.4, skin=0, hair=1, shirt=2, mood="neutral", pose="shrug")
    paste_c(fr, V.bill(260), 790, 1150)
    punch(fr, lt, ["EL PAÍS", "MÁS DIGITAL", "VOLVIÓ AL PAPEL"])
    return fr

# ======================= SHORT 7: México, 85 de cada 100 =======================
def g1(lt, D):
    fr = BGV["g1"](lt, D); dark(fr, 40)
    shop(fr, lt, 540, 1450, 760, "TIENDITA", 1.0, (230, 70, 60))
    man(fr, lt, 300, 1700, 1.1, skin=2, hair=1, shirt=3, mood="happy")
    k = seg(lt, 0.6, 1.4); paste_c(fr, V.bill(170, -8), lerp(380, 640, k), lerp(1300, 1250, k))
    man(fr, lt, 760, 1700, 1.0, skin=1, hair=3, shirt=1, mood="happy")
    hook_card(fr, lt, "85 DE CADA 100", "PAGAN EN EFECTIVO")
    if lt > 2.4: counter(fr, lt, 2.4, 3.6, 85, 520, "{:,}", " DE CADA 100", 110, YEL, label="PREFIEREN EFECTIVO EN COMPRAS CHICAS")
    return fr

def g2(lt, D):
    fr = BGV["g2"](lt, D); dark(fr, 40)
    t1, t2, t3 = 0.0, D * 0.33, D * 0.62
    if lt >= t1: shop(fr, lt, 230, 1050, 360, "TIENDITA", 1.0, (230, 70, 60))
    if lt >= t2: stall(fr, lt, 760, 1080, 400, (230, 120, 60))
    if lt >= t3: paste_c(fr, img_scale(V.vehicle("bus", lt), 0.95), lerp(1200, 540, ease_out(seg(lt, t3, t3 + 0.6))), 1460)
    walkers(fr, lt, 1560, 3, 7, 0.55)
    tag(fr, lt, t1 + 0.1, 230, 1150, "LA TIENDITA", WHITE); tag(fr, lt, t2 + 0.1, 760, 1150, "EL MERCADO", WHITE); tag(fr, lt, t3 + 0.3, 540, 1700, "EL TRANSPORTE", WHITE)
    return fr

def g3(lt, D):
    fr = BGV["g3"](lt, D); dark(fr, 110)
    icons_row(fr, lt, 1200, 10, 6, seg(lt, 0.2, 1.4), 1.0, "people")
    paste_c(fr, img_scale(V.bank_card(300), 0.8), 540, 760)
    if lt > 1.0:
        d = ImageDraw.Draw(fr); s = 160 * ease_back(seg(lt, 1.0, 1.3)); d.line([(540 - s, 760 - s * 0.6), (540 + s, 760 + s * 0.6)], fill=RED, width=20)
    big_text(fr, "6 DE CADA 10", 1450, 130, YEL, seg(lt, 0.8, 1.2))
    big_text(fr, "SIN TARJETA DE CRÉDITO", 1580, 60, WHITE, seg(lt, 1.0, 1.4))
    return fr

def g4(lt, D):
    fr = bg_room((48, 52, 66), (40, 42, 50), (220, 230, 255))
    V.shelves(fr, 190, 560, 0.0, 700)
    man(fr, lt, 400, 1700, 1.3, skin=2, hair=4, shirt=0, mood="sad", pose="shrug")
    dead_bill(fr, 780, 1250, 260, seg(lt, 0.6, 1.4))
    big_text(fr, "SIN PODER COMPRAR LO BÁSICO", 1780, 66, YEL, seg(lt, 0.8, 1.2))
    return fr

def g5(lt, D):
    fr = BGV["g5"](lt, D); dark(fr, 120)
    big_text(fr, "3", 900, 520, YEL, seg(lt, 0.0, 0.4))
    big_text(fr, "COSAS PARA HACER HOY", 1300, 80, WHITE, seg(lt, 0.3, 0.7))
    return fr

def g6(lt, D):
    fr = bg_room((52, 44, 70), (44, 34, 40), (255, 200, 140))
    jar(fr, lt, 540, 1050, int(1 + 6 * seg(lt, 0.2, 1.6)), 1.4)
    big_text(fr, "1. EFECTIVO PARA EMERGENCIAS", 1640, 64, YEL, seg(lt, 0.3, 0.7))
    return fr

def g7(lt, D):
    fr = bg_room((44, 40, 62), (36, 30, 38), (255, 210, 160))
    items = [(V.bank_card(320), 220), (V.phone_screen(lt, 200, 380, "ok"), 540), (V.bill(300), 860)]
    for i, (im, x) in enumerate(items):
        k = seg(lt, 0.2 + i * 0.35, 0.6 + i * 0.35)
        if k > 0: paste_c(fr, img_scale(im, 0.5 + 0.5 * ease_back(k)), x, 1020)
    big_text(fr, "2. DOS FORMAS DE PAGO", 1640, 72, YEL, seg(lt, 0.3, 0.7))
    return fr

def g8(lt, D):
    fr = bg_room((50, 44, 64), (40, 34, 40), (255, 210, 160))
    d = ImageDraw.Draw(fr); x, y = 540, 980
    d.rounded_rectangle((x - 300, y - 380, x + 300, y + 380), 18, fill=(250, 240, 180))
    for i in range(9): d.line([(x - 260, y - 280 + i * 80), (x + 260, y - 280 + i * 80)], fill=(150, 180, 220), width=4)
    k = seg(lt, 0.4, 2.0); txt = "TEL. DEL BANCO:"; f = F(58, "Black")
    n = int(len(txt) * k); d.text((x - 250, y - 250), txt[:n], font=f, fill=(40, 50, 120))
    if k >= 1: d.text((x - 250, y - 160), "_ _ _ _ _ _ _ _", font=f, fill=(40, 50, 120))
    px = x - 250 + f.getlength(txt[:n]); d.line([(px + 10, y - 200), (px + 150, y - 420)], fill=(240, 180, 60), width=24)
    big_text(fr, "3. EL TELÉFONO DEL BANCO EN PAPEL", 1640, 58, YEL, seg(lt, 0.3, 0.7))
    return fr

def g9(lt, D):
    fr = BGV["g9"](lt, D); dark(fr, 60)
    man(fr, lt, 360, 1620, 1.4, skin=2, hair=3, shirt=4, mood="happy", pose="stand")
    d = ImageDraw.Draw(fr)
    for i in range(3):
        y = 900 + i * 140; d.rounded_rectangle((640, y - 50, 740, y + 50), 14, outline=WHITE, width=8)
        if lt > 0.3 + i * 0.3: d.line([(660, y), (685, y + 30), (725, y - 30)], fill=GREEN, width=14)
        d.rectangle((770, y - 12, 980, y + 12), fill=(200, 200, 215))
    big_text(fr, "¿CUÁL YA HACES?", 1740, 92, YEL, seg(lt, 0.3, 0.7))
    return fr

SHORTS = {
    1: ([a1, a2, a3, a4, a5, a6, a7, a8], 245.0, "V04S1_tarjeta_no_sirve_espana_cine.mp4", "QUIEN NUNCA CARGA EFECTIVO"),
    2: ([b1, b2, b3, b4, b5, b6, b7], 20.0, "V04S2_acapulco_otis_efectivo_cine.mp4", "QUIEN VIVE EN LA COSTA"),
    3: ([c1, c2, c3, c4, c5, c6], 65.0, "V04S3_india_86_billetes_cine.mp4", "QUIEN GUARDA BILLETES EN CASA"),
    4: ([d1, d2_, d3, d4, d5, d6, d7], 110.0, "V04S4_nigeria_pagar_por_tu_dinero_cine.mp4", "QUIEN SIEMPRE PAGA CON TRANSFERENCIA"),
    5: ([e1, e2, e3, e4, e5, e6, e7, e8], 155.0, "V04S5_una_pieza_frena_pagos_cine.mp4", "QUIEN SOLO PAGA CON EL CELULAR"),
    6: ([f1, f2, f3, f4, f5, f6, f7], 200.0, "V04S6_suecia_volvio_al_billete_cine.mp4", "QUIEN DICE QUE EL EFECTIVO YA FUE"),
    7: ([g1, g2, g3, g4, g5, g6, g7, g8, g9], 290.0, "V04S7_mexico_85_de_100_efectivo_cine.mp4", "TU MAMÁ"),
}

if __name__ == "__main__":
    n = int(sys.argv[1]); scenes, mo, name, share = SHORTS[n]
    sh = Short(n, scenes, mo, base=BASE, share=share)
    if len(sys.argv) > 2:
        sh.render(None, frames=[float(x) for x in sys.argv[2:]])
    else:
        os.makedirs(BASE + "/out", exist_ok=True)
        sh.render(BASE + "/out/" + name, procs=2)
