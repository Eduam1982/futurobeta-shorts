"""Video 03 · ¿Qué pasaría si el mundo se quedara sin CHIPS un año? — escenas v2 (1920x1080)."""
import sys
from kit_long import *
from kit_long import _glitch_fn
from v02_scenes_a import control_room, bed

def walker(lt, x0, x1, t0, dur, **kw):
    k = ease_in_out(clamp((lt - t0) / dur))
    p = person(lt, walk=(lt * 9) if t0 < lt < t0 + dur else None, **kw)
    if x1 < x0: p = p.transpose(Image.FLIP_LEFT_RIGHT)
    return p, x0 + (x1 - x0) * k
from v02_scenes_b import tractor

# ---------------- piezas ----------------
def upper(fr, p, x, base, frac=0.68):
    fr.alpha_composite(p.crop((0, 0, p.width, int(p.height * frac))), (int(x - p.width / 2), int(base - p.height * frac)))

def chip_icon(size=200, glow=0.0, col=(40, 46, 60), crack=False, label=None):
    S = size; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if glow > 0:
        g = radial(S, (255, 210, 60), int(200 * glow), 1.5); im.alpha_composite(g)
    m = S * 0.2
    for i in range(5):
        p = m + (S - 2 * m) * (i + 0.5) / 5
        for a, b in (((p, m * 0.4), (p, m)), ((p, S - m), (p, S - m * 0.4)), ((m * 0.4, p), (m, p)), ((S - m, p), (S - m * 0.4, p))):
            d.line((a, b), fill=(200, 205, 215), width=max(3, S // 30))
    d.rounded_rectangle((m, m, S - m, S - m), S // 14, fill=col, outline=(110, 120, 150), width=max(2, S // 50))
    d.rounded_rectangle((S * 0.35, S * 0.35, S * 0.65, S * 0.65), S // 30, fill=YEL if glow > 0 else (90, 100, 130))
    if crack:
        d.line((S * 0.25, S * 0.3, S * 0.5, S * 0.55, S * 0.45, S * 0.7, S * 0.75, S * 0.78), fill=RED, width=max(4, S // 25))
    if label:
        f = F(int(S * 0.12), "ExtraBold"); d.text((S / 2 - f.getlength(label) / 2, S * 0.82), label, font=f, fill=WHITE)
    return im

def factory(lit=True, size=1.0, label=None):
    im = Image.new("RGBA", (520, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((20, 120, 500, 350), fill=(200, 210, 225) if lit else (70, 76, 96))
    for i in range(4): d.polygon([(20 + i * 120, 120), (80 + i * 120, 60), (140 + i * 120, 120)], fill=(170, 180, 200) if lit else (60, 64, 84))
    d.rectangle((400, 20, 440, 120), fill=(150, 160, 180) if lit else (60, 64, 84))
    for i in range(6):
        d.rectangle((50 + i * 75, 180, 100 + i * 75, 230), fill=(120, 200, 255) if lit else (30, 34, 50))
    d.rectangle((220, 270, 300, 350), fill=(90, 100, 130))
    if label:
        f = F(40, "ExtraBold"); d.text((260 - f.getlength(label) / 2, 300 - 40), label, font=f, fill=(40, 50, 80) if lit else GREY)
    return im.resize((int(520 * size), int(360 * size)), Image.LANCZOS)

def world_map(fr, dim=False):
    ly, d = layer()
    col = (40, 70, 110, 255) if not dim else (30, 40, 60, 255)
    for poly in ([(250, 250), (520, 200), (620, 330), (560, 470), (430, 520), (330, 430)],   # Norteamérica
                 [(500, 560), (620, 560), (660, 720), (600, 900), (540, 860), (500, 700)],   # Sudamérica
                 [(860, 230), (1060, 210), (1080, 340), (960, 380), (880, 330)],              # Europa
                 [(900, 420), (1080, 420), (1120, 600), (1040, 800), (960, 780), (900, 600)],  # África
                 [(1080, 200), (1560, 180), (1660, 330), (1560, 480), (1300, 520), (1120, 400)],  # Asia
                 [(1500, 700), (1700, 690), (1730, 830), (1560, 840)]):                       # Oceanía
        d.polygon(poly, fill=col)
    d.polygon([(1575, 445), (1595, 450), (1600, 490), (1585, 505), (1572, 480)], fill=(70, 120, 170, 255))
    fr.alpha_composite(ly)

TAIWAN = (1585, 470); NETH = (985, 265)

def plane_cargo(t, size=0.6):
    return plane_side(t, size, (230, 232, 240))

def truck_small(t, size=0.4):
    v = vehicle("camion", t); return v.resize((int(v.width * size), int(v.height * size)), Image.LANCZOS)

def container_box(col, w=110):
    im = Image.new("RGBA", (w, int(w * 0.45)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, int(w * 0.45) - 1), fill=col)
    for i in range(1, 6): d.line((i * w / 6, 4, i * w / 6, w * 0.45 - 4), fill=tuple(max(0, c - 40) for c in col), width=3)
    return im

def calendar(t, n, label="MES", size=320, col=RED):
    im = Image.new("RGBA", (size, int(size * 1.1)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, size - 1, size * 1.1 - 1), size // 12, fill=WHITE); d.rectangle((0, 0, size, size * 0.28), fill=col)
    f = F(int(size * 0.14), "ExtraBold"); d.text((size / 2 - f.getlength(label) / 2, size * 0.06), label, font=f, fill=WHITE)
    s = str(n); f2 = F(int(size * (0.5 if len(s) <= 2 else 0.3)), "ExtraBold"); d.text((size / 2 - f2.getlength(s) / 2, size * 0.38), s, font=f2, fill=(20, 24, 40))
    return im

def shelves(fr, x0, y0, empty=1.0, w=700):
    d = ImageDraw.Draw(fr)
    d.rectangle((x0, y0, x0 + w, y0 + 420), fill=(60, 50, 44))
    for k in range(3):
        y = y0 + 40 + k * 130
        d.rectangle((x0 + 10, y + 90, x0 + w - 10, y + 100), fill=(110, 90, 70))
        for j in range(7):
            if (j * 7 + k * 3) % 10 / 10 < 1 - empty:
                d.rounded_rectangle((x0 + 30 + j * 95, y + 10, x0 + 90 + j * 95, y + 90), 8, fill=[CYAN, YEL, GREEN, RED][(j + k) % 4])
                d.rounded_rectangle((x0 + 40 + j * 95, y + 20, x0 + 80 + j * 95, y + 76), 6, fill=(25, 28, 36))

def crack_phone(t, cracked=True, w=260, h=480):
    ph = phone_screen(t, w, h, "ok")
    if cracked:
        d = ImageDraw.Draw(ph)
        for a in range(7):
            ang = a * 0.9 + 0.3
            d.line((w * 0.55, h * 0.4, w * 0.55 + math.cos(ang) * w * 0.6, h * 0.4 + math.sin(ang) * w * 0.6), fill=WHITE, width=4)
    return ph

def atm(t, msg="TARJETA VENCIDA", bad=True):
    im = Image.new("RGBA", (420, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 419, 639), 24, fill=(90, 100, 130))
    d.rectangle((40, 60, 380, 260), fill=(90, 20, 26) if bad else (20, 60, 40))
    f = F(36, "ExtraBold"); d.text((210 - f.getlength(msg) / 2, 140), msg, font=f, fill=WHITE)
    d.rectangle((120, 320, 300, 340), fill=(30, 30, 36))
    for r in range(3):
        for c in range(3): d.rounded_rectangle((110 + c * 70, 380 + r * 70, 160 + c * 70, 430 + r * 70), 8, fill=(140, 150, 170))
    return im

def bank_card(size=420, glow=0.0):
    im = Image.new("RGBA", (size, int(size * 0.63)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, size - 1, size * 0.63 - 1), size // 14, fill=(50, 90, 200))
    if glow > 0:
        g = radial(int(size * 0.5), (255, 220, 80), int(220 * glow), 1.4); im.alpha_composite(g, (int(size * 0.03), int(size * 0.07)))
        d = ImageDraw.Draw(im)
    d.rounded_rectangle((size * 0.12, size * 0.2, size * 0.32, size * 0.36), 10, fill=(230, 190, 80))
    d.line((size * 0.12, size * 0.28, size * 0.32, size * 0.28), fill=(180, 140, 40), width=3)
    f = F(int(size * 0.07), "Bold"); d.text((size * 0.12, size * 0.45), "**** 4417", font=f, fill=WHITE)
    return im

def icon_box(txt, col, size=220, chipglow=True, draw=None):
    im = Image.new("RGBA", (size, size + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, size - 1, size - 1), size // 6, fill=(30, 40, 70), outline=col, width=6)
    if draw: draw(d, size)
    im.alpha_composite(chip_icon(int(size * 0.38), 0.8), (int(size * 0.6), int(size * 0.6)))
    f = F(30, "ExtraBold"); d.text((size / 2 - f.getlength(txt) / 2, size + 8), txt, font=f, fill=WHITE)
    return im

def draw_passport(d, s): d.rounded_rectangle((s * 0.25, s * 0.15, s * 0.7, s * 0.8), 10, fill=(130, 30, 50)); d.ellipse((s * 0.37, s * 0.35, s * 0.58, s * 0.56), outline=YEL, width=4)
def draw_washer(d, s): d.rounded_rectangle((s * 0.2, s * 0.12, s * 0.75, s * 0.85), 12, fill=(230, 232, 240)); d.ellipse((s * 0.3, s * 0.32, s * 0.65, s * 0.67), fill=(120, 170, 220))
def draw_monitor(d, s):
    d.rectangle((s * 0.15, s * 0.2, s * 0.8, s * 0.65), fill=(10, 20, 20))
    d.line([(s * 0.18, s * 0.45), (s * 0.35, s * 0.45), (s * 0.42, s * 0.3), (s * 0.5, s * 0.58), (s * 0.56, s * 0.45), (s * 0.77, s * 0.45)], fill=GREEN, width=5)
def draw_light(d, s):
    d.rounded_rectangle((s * 0.38, s * 0.1, s * 0.62, s * 0.8), 14, fill=(40, 40, 46))
    for i, c in enumerate((RED, YEL, GREEN)): d.ellipse((s * 0.43, s * 0.15 + i * s * 0.21, s * 0.57, s * 0.29 + i * s * 0.21), fill=c)

def money(fr, x, y, n, lt):
    for i in range(n):
        paste(fr, bill(150, rot=(i * 37) % 30 - 15), x + ((i * 53) % 140) - 70, y - i * 18)

def cleanroom_worker(t, mood="neutral", pose="stand", scale=0.9, seed=0):
    p = person(t, 0, 0, 5, "short", mood, pose, seed=seed, scale=scale, coat=True)
    d = ImageDraw.Draw(p); w = p.width
    d.ellipse((w * 0.27, p.height * 0.08, w * 0.73, p.height * 0.33), outline=(240, 242, 248), width=int(w * 0.07))  # capucha
    d.rounded_rectangle((w * 0.36, p.height * 0.2, w * 0.64, p.height * 0.26), 6, fill=(230, 235, 245))  # tapabocas
    return p

def gauge_bar(fr, x, y, w, h, frac, col, label, val):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=(40, 50, 80))
    d.rounded_rectangle((x, y, x + max(h, w * frac), y + h), h // 2, fill=col)
    paste(fr, text_img(label, 38, WHITE), x + w / 2, y - 40)
    vi = text_img(val, 44, col); paste(fr, vi, x + w + 40 + vi.width / 2, y + h / 2)

# ---------------- escenas ----------------
def gancho(lt, D, s):
    fr = city_day(lt, (120, 180, 240), (205, 228, 250))
    crack_t = s[2] + 1.6
    drop = lt > crack_t - 0.5
    shelves(fr, 1150, GND - 430, empty=1.0, w=640)
    ImageDraw.Draw(fr).rectangle((1130, GND - 470, 1810, GND - 430), fill=(200, 60, 60))
    paste(fr, text_img("TIENDA", 36, WHITE), 1470, GND - 450)
    p, x = walker(lt, -150, 420, 0.0, 2.5, skin=1, hair=2, shirt=1, hair_style="short",
                  mood="happy" if not drop else ("surprised" if lt < crack_t + 2.5 else "sad"),
                  pose="phone" if lt < crack_t - 0.5 else ("arms_up" if lt < crack_t + 1.5 else "shrug"), phone_state="ok", seed=1, scale=1.05)
    if lt > crack_t + 2.5:
        p, x = walker(lt, 420, 1000, crack_t + 2.5, 2.0, skin=1, hair=2, shirt=1, hair_style="short", mood="sad", seed=1, scale=1.05)
    paste_base(fr, p, x, GND + 20)
    if s[1] - 0.3 < lt < s[2] + 2:
        cx = -400 + 1400 * ease_out(clamp((lt - s[1] + 0.3) / 2.5))
        paste_base(fr, car(lt, cx, True), cx, GND + 130)
    # el celular cae y se raja
    if drop:
        k = clamp((lt - crack_t + 0.5) / 0.5)
        py = 520 + (GND - 60 - 520) * k * k
        paste(fr, crack_phone(lt, lt > crack_t, 130, 240), 470, py, 1, 1, rot=200 * k)
        if lt > crack_t: fr.alpha_composite(sparks(lt - crack_t, 470, GND - 40, 18, 0.6, 2, WHITE))
    if lt > crack_t + 3.5:
        chip_at(fr, "AGOTADO", RED, 70, 1470, 330, lt, crack_t + 3.5)
    if lt < 2.6:
        big_text(fr, "¿Y SI SE ACABAN", 110, WHITE, 960, 200, lt, 0.1)
        big_text(fr, "LOS CHIPS?", 160, YEL, 960, 350, lt, 0.4)
    if lt > crack_t + 0.2:
        big_text(fr, "NI UN CHIP MÁS", 120, RED, 700, 220, lt, crack_t + 0.2)
    ox, oy = shake(lt, crack_t, 0.5, 30)
    fr = cam(fr, 1.0 + 0.05 * lt / D, ox, oy)
    if crack_t < lt < crack_t + 0.25: fr = flash(fr, 200 * (1 - (lt - crack_t) / 0.25))
    return fr

FABS = [(380, 380), (470, 330), (960, 300), (1020, 330), (1300, 330), (1450, 380), (1585, 470), (1500, 430), (1620, 360), (1120, 330)]
def plantea(lt, D, s):
    fr = space_bg(lt); world_map(fr, dim=lt > s[1])
    for i, (x, y) in enumerate(FABS):
        off = lt > 2.0 + i * 0.25
        paste(fr, factory(not off, 0.22), x, y)
        if off: paste(fr, cross_mark(50), x + 40, y - 30)
    if s[1] <= lt < s[2]:
        tt = lt - s[1]
        for k, (txt, col) in enumerate([("TERREMOTO", ORANGE), ("APAGÓN", YEL), ("CONFLICTO", RED)]):
            chip_at(fr, txt, col, 46, 560 + k * 400, 900, lt, s[1] + 0.3 + k * 0.4)
    if lt >= s[2]:
        dark(fr, 120) if False else None
        ly, ld = layer(); ld.rectangle((0, 0, W, H), fill=(0, 0, 0, 120)); fr.alpha_composite(ly)
        k, sc = pop(lt, s[2], 0.3)
        paste(fr, chip("ESCENARIO HIPOTÉTICO", YEL, 90), 960, 380, clamp(k * 3), (2.2 - 1.2 * ease_out(k)) if k < 1 else 1, rot=-4)
        chip_at(fr, "DATOS Y CASOS: REALES", GREEN, 50, 960, 580, lt, s[3] + 0.2)
        chip_at(fr, "MES A MES: SIMULACIÓN", CYAN, 50, 960, 690, lt, s[3] + 2.6)
    chip_at(fr, "1 AÑO SIN FÁBRICAS DE CHIPS", RED, 50, 960, 110, lt, 0.4, t1=s[2])
    return cam(fr, 1.0 + 0.04 * lt / D, *shake(lt, s[2], 0.4, 20))

def carx(lt, on):
    """carro grande con chips encendidos"""
    v = car(lt, 0, True).resize((1100, 524), Image.LANCZOS)
    ly = Image.new("RGBA", v.size, (0, 0, 0, 0))
    im = Image.new("RGBA", v.size, (0, 0, 0, 0)); im.alpha_composite(v)
    im.putalpha(im.getchannel("A").point(lambda a: int(a * 0.55)))
    return im

def quechip(lt, D, s):
    fr = Image.new("RGBA", (W, H), (12, 20, 46, 255))
    if lt < s[2]:
        k, sc = pop(lt, 0.0, 0.45)
        paste(fr, chip_icon(380, 0.6), 960, 470, 1, sc * (1 + 0.03 * math.sin(lt * 5)))
        if lt < s[1]: big_text(fr, "¿QUÉ CHIP?", 110, YEL, 960, 820, lt, 0.4)
        else:
            rg = random.Random(3)
            for i in range(int(clamp((lt - s[1]) / 1.2) * 24)):
                paste(fr, chip_icon(90, 0.4), rg.uniform(100, 1820), rg.uniform(120, 860))
            big_text(fr, "NO ES UNO SOLO", 100, WHITE, 960, 820, lt, s[1])
        return cam(fr, 1.0 + 0.05 * lt / D)
    if lt < s[3]:
        tt = lt - s[2]
        paste(fr, carx(lt, True), 960, 560)
        parts = [("FRENOS", 520, 740), ("AIRBAG", 900, 470), ("VENTANAS", 1180, 450), ("MOTOR", 1420, 640)]
        for i, (n, x, y) in enumerate(parts):
            t0 = 1.2 + i * 0.9
            if tt < t0: continue
            k, sc = pop(tt, t0)
            paste(fr, chip_icon(110, 1.0), x, y, clamp(k * 3), sc)
            paste(fr, chip(n, YEL, 34), x, y - 95, clamp(k * 3))
        n = int(1400 * ease_out(clamp(tt / 3.0)))
        big_text(fr, f"HASTA {n:,} CHIPS".replace(",", "."), 100, YEL, 960, 160, lt, s[2] + 0.1, wob=False)
        return cam(fr, 1.0 + 0.04 * lt / D)
    if lt < s[4]:
        tt = lt - s[3]
        paste(fr, bank_card(620, 0.5 + 0.5 * math.sin(lt * 4) ** 2), 960, 480, 1, pop(tt, 0.0)[1], rot=-6)
        big_text(fr, "TU TARJETA TIENE UNO", 90, WHITE, 960, 860, lt, s[3] + 0.2)
        return cam(fr, 1.0 + 0.04 * lt / D)
    tt = lt - s[4]
    items = [("PASAPORTE", (130, 30, 50), draw_passport), ("LAVADORA", CYAN, draw_washer), ("HOSPITAL", GREEN, draw_monitor), ("SEMÁFORO", YEL, draw_light)]
    for i, (n, col, dr) in enumerate(items):
        t0 = 0.3 + i * 0.8
        if tt < t0: continue
        k, sc = pop(tt, t0)
        paste(fr, icon_box(n, col, 280, draw=dr), 330 + i * 420, 520, clamp(k * 3), sc)
    return cam(fr, 1.0 + 0.04 * lt / D)

def donde(lt, D, s):
    fr = space_bg(lt + 3)
    if lt < s[3]:
        world_map(fr)
        tx, ty = TAIWAN
        if lt < s[1]:
            rg = random.Random(2)
            for i in range(14):
                a = (rg.uniform(200, 1700), rg.uniform(200, 850))
                signal_lines(fr, a, (tx, ty), lt + i * 0.2, YEL, 2, 160, 3)
            rings(fr, tx, ty, lt, YEL, 3, 140, 0.8, 5)
            big_text(fr, "MUY POCOS LUGARES", 90, WHITE, 960, 130, lt, 0.3)
            return cam(fr, 1.0 + 0.04 * lt / D)
        # zoom a Taiwán
        z = 1.0 + 1.6 * ease_in_out(clamp((lt - s[1]) / 1.2))
        fr2 = cam(fr, z, (tx - 960) * min(1, z - 1) / 1.6 * 0.95, (ty - 540) * min(1, z - 1) / 1.6 * 0.95)
        fr2 = fr2.convert("RGBA")
        if lt > s[1] + 1.0:
            paste(fr2, factory(True, 0.8, "TSMC"), 560, 600, clamp((lt - s[1] - 1.0) * 3))
            v = 70 * ease_out(clamp((lt - s[1] - 1.3) / 2.0))
            ly, ld = layer()
            ld.ellipse((1150, 260, 1650, 760), fill=(40, 50, 80, 255)); ld.pieslice((1150, 260, 1650, 760), -90, -90 + 3.6 * v, fill=YEL + (255,)); ld.ellipse((1270, 380, 1530, 640), fill=(12, 20, 46, 255))
            fr2.alpha_composite(ly)
            paste(fr2, text_img(f"{int(v)} %", 80, YEL), 1400, 510)
            paste(fr2, text_img("del negocio de fabricar chips por encargo", 34, WHITE), 1400, 800, clamp((lt - s[1] - 1.5) * 3))
        if lt > s[2]:
            chip_at(fr2, "TAIWÁN: 62 % DE LOS CHIPS MÁS AVANZADOS", RED, 48, 960, 130, lt, s[2] + 0.3)
        return fr2
    # Holanda: la máquina y su transporte
    fr = grad((120, 170, 230), (200, 225, 250)); d = ImageDraw.Draw(fr)
    d.rectangle((0, 760, W, H), fill=(80, 120, 70))
    tt = lt - s[3]
    if lt < s[4]:
        paste_base(fr, factory(True, 1.0, "ASML"), 960, 780)
        for k, x in enumerate((300, 1600)):
            mill = Image.new("RGBA", (200, 420), (0, 0, 0, 0)); md = ImageDraw.Draw(mill)
            md.polygon([(80, 420), (120, 420), (110, 120), (90, 120)], fill=(240, 240, 240))
            for a in range(4):
                ang = lt * 2 + a * 1.57
                md.line((100, 120, 100 + 95 * math.cos(ang), 120 + 95 * math.sin(ang)), fill=(240, 240, 240), width=14)
            paste_base(fr, mill, x, 790)
        chip_at(fr, "UNA SOLA EMPRESA EN HOLANDA", YEL, 52, 960, 140, lt, s[3] + 0.4)
        return cam(fr, 1.0 + 0.04 * lt / D)
    tt = lt - s[4]
    mach = Image.new("RGBA", (520, 300), (0, 0, 0, 0)); md = ImageDraw.Draw(mach)
    md.rounded_rectangle((0, 0, 519, 299), 20, fill=(235, 238, 245), outline=(120, 130, 160), width=6)
    md.rectangle((40, 60, 200, 240), fill=(60, 70, 100)); md.rectangle((240, 40, 480, 120), fill=(90, 100, 130))
    n_parts = int(100000 * ease_out(clamp(tt / 2.5)))
    paste(fr, mach, 960, 330, 1, 0.9)
    paste(fr, text_img(f"{n_parts:,} PIEZAS".replace(",", "."), 70, (40, 50, 80)), 960, 120)
    for i in range(3):
        t0 = 2.0 + i * 0.4
        if tt > t0: paste(fr, plane_cargo(lt, 0.45), 300 + i * 650 + 80 * (tt - t0), 560 - 30 * (tt - t0))
    nt = int(clamp((tt - 3.0) / 2.5) * 20)
    for i in range(nt): paste_base(fr, truck_small(lt, 0.3), 100 + (i % 10) * 175, 900 + (i // 10) * 120)
    nc = int(clamp((tt - 3.5) / 2.5) * 40)
    for i in range(nc): paste(fr, container_box([RED, CYAN, YEL, GREEN][i % 4], 70), 1500 + (i % 6) * 70 - 200, 700 - (i // 6) * 34)
    chip_at(fr, "3 AVIONES · 40 CONTENEDORES · 20 CAMIONES", WHITE, 40, 960, 1000 - 70, lt, s[4] + 3.0)
    return cam(fr, 1.0 + 0.03 * lt / D)

def tiempo(lt, D, s):
    fr = control_room(lt)
    d = ImageDraw.Draw(fr); d.rectangle((0, 560, W, 620), fill=(80, 90, 120))
    x = 100 + (1700 * clamp(lt / (D - 1)))
    wf = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); wd = ImageDraw.Draw(wf)
    wd.ellipse((0, 0, 159, 159), fill=(180, 190, 220))
    for i in range(6):
        for j in range(6): wd.rectangle((25 + i * 19, 25 + j * 19, 40 + i * 19, 40 + j * 19), fill=(120, 140, 200) if (i + j) % 2 else (150, 170, 230))
    paste(fr, wf, x, 520, 1, 1, rot=lt * 30)
    w1 = cleanroom_worker(lt, "neutral", "stand", 0.8, 1); upper(fr, w1, 400, 780, 0.68) if False else paste_base(fr, w1, 400, 1000)
    w2 = cleanroom_worker(lt + 1, "neutral", "wave", 0.8, 2); paste_base(fr, w2, 1500, 1000)
    m = 1 + int(clamp(lt / (D - 1)) * 5)
    paste(fr, calendar(lt, m, "MES", 260), 960, 830)
    big_text(fr, "DE 3 A 6 MESES POR CHIP", 80, YEL, 960, 110, lt, 0.4)
    return cam(fr, 1.0 + 0.04 * lt / D)

def dia1(lt, D, s):
    if lt < s[3]:
        fr = room((50, 60, 100), (90, 80, 70))
        shelves(fr, 1100, 300, empty=0.0, w=700)
        for k in range(3):
            p, x = walker(lt, -150 - k * 250, 400 + k * 220, 0.3 + k * 0.5, 2.5, skin=k + 1, hair=k, shirt=k + 2, hair_style=["short", "long", "cap"][k],
                          mood="happy", pose="stand", seed=k, scale=0.9)
            paste_base(fr, p, x, 1000)
        chip_at(fr, "DÍA 1: TODO NORMAL", GREEN, 56, 960, 150, lt, 0.4)
        return cam(fr, 1.0 + 0.04 * lt / D)
    fr = Image.new("RGBA", (W, H), (30, 36, 60, 255)); d = ImageDraw.Draw(fr)
    tt = lt - s[3]
    d.rectangle((0, 640, W, 690), fill=(70, 70, 80))
    for i in range(30): d.line((i * 70 - (tt * 140) % 70, 640, i * 70 - (tt * 140) % 70 + 30, 690), fill=(50, 50, 60), width=8)
    for i in range(3):
        x = ((tt * 140 + i * 640) % (W + 300)) - 150
        paste(fr, chip_icon(110, 0.3), x, 590)
    w = person(lt, 2, 1, 3, "cap", "neutral", "stand", seed=3, scale=0.95); paste_base(fr, w, 1500, 1000)
    chip_at(fr, "PIEZAS JUSTO A TIEMPO", YEL, 56, 960, 150, lt, s[3] + 0.3)
    chip_at(fr, "INVENTARIO: MUY POCO", RED, 46, 960, 260, lt, s[3] + 2.5)
    return cam(fr, 1.0 + 0.04 * lt / D)

def assembly(lt, stop_t):
    fr = Image.new("RGBA", (W, H), (34, 40, 64, 255)); d = ImageDraw.Draw(fr)
    d.rectangle((0, 700, W, 760), fill=(70, 70, 80))
    moving = lt < stop_t
    off = (lt if moving else stop_t) * 120
    for i in range(4):
        x = ((off + i * 520) % (W + 400)) - 200
        body = car(lt, 0, False)
        paste_base(fr, body, x, 720)
    d = ImageDraw.Draw(fr)
    on = not moving
    d.ellipse((1760, 120, 1860, 220), fill=RED if (on and int(lt * 4) % 2) else (90, 30, 30))
    return fr

def semana1(lt, D, s):
    if lt < s[3]:
        fr = Image.new("RGBA", (W, H), (12, 20, 46, 255))
        if lt < s[2]:
            big_text(fr, "SEMANA 1", 150, WHITE, 960, 420, lt, 0.05)
            big_text(fr, "ESTO YA PASÓ", 80, YEL, 960, 600, lt, s[1])
            return cam(fr, 1.0 + 0.05 * lt / D)
        tt = lt - s[2]
        coin = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); cd = ImageDraw.Draw(coin)
        cd.ellipse((0, 0, 299, 299), fill=(200, 140, 70), outline=(150, 100, 40), width=12); cd.text((110, 90), "1¢", font=F(110, "ExtraBold"), fill=(150, 100, 40))
        paste(fr, coin, 700, 480, 1, pop(tt, 0.3)[1])
        paste(fr, chip_icon(150, 0.6), 1150, 480, 1, pop(tt, 1.0)[1])
        chip_at(fr, "NEXPERIA · OCTUBRE DE 2025", YEL, 46, 960, 130, lt, s[2] + 0.2)
        big_text(fr, "MENOS DE UN CENTAVO", 90, RED, 960, 820, lt, s[2] + 4.0)
        return cam(fr, 1.0 + 0.04 * lt / D)
    stop = s[3] + 1.2
    fr = assembly(lt, stop)
    for k, x in enumerate((420, 1000)):
        p = person(lt + k, k + 2, k, k + 3, ["cap", "short"][k], "surprised" if lt > stop else "neutral", "shrug" if lt > stop + 1 else "stand", seed=k, scale=0.95)
        paste_base(fr, p, x, 1000)
    chip_at(fr, "HONDA MÉXICO: DETENIDA", RED, 46, 600, 150, lt, s[3] + 1.4)
    chip_at(fr, "HONDA CANADÁ: A LA MITAD", RED, 46, 1350, 150, lt, s[3] + 3.2)
    chip_at(fr, "VOLKSWAGEN: GOLF EN RIESGO", YEL, 46, 960, 260, lt, s[4])
    if lt > s[5]: big_text(fr, "SIN ELLOS NO SALE UN CARRO", 80, WHITE, 960, 420, lt, s[5])
    return cam(fr, 1.0 + 0.04 * lt / D, *shake(lt, stop, 0.4, 16))

def mes1(lt, D, s):
    fr = Image.new("RGBA", (W, H), (60, 110, 60, 255)); d = ImageDraw.Draw(fr)
    d.rounded_rectangle((560, 260, 1360, 800), 270, outline=(70, 70, 80), width=60)
    d.rectangle((100, 120, 520, 960), fill=(80, 80, 90)); d.rectangle((1400, 120, 1820, 960), fill=(80, 80, 90))
    n = int(clamp((lt - 1.0) / (s[3] - 1.0)) * 120)
    rg = random.Random(4)
    for i in range(n):
        side = i % 2
        x0 = 120 if side == 0 else 1420
        r = (i // 2) % 20; c = (i // 2) // 20
        x = x0 + c * 66; y = 140 + r * 41
        d.rounded_rectangle((x, y, x + 54, y + 30), 6, fill=[(240, 240, 245), (60, 90, 160), (200, 50, 50), (40, 40, 46)][rg.randrange(4)])
    if lt > s[2]:
        paste(fr, sat_mini(lt, 0.4), 960 + 80 * math.sin(lt), 120)
        chip_at(fr, "VISIBLE DESDE EL ESPACIO", YEL, 50, 960, 540, lt, s[2] + 0.2, t1=s[3])
    chip_at(fr, "MES 1 · FORD 2021, KENTUCKY", WHITE, 44, 960, 420, lt, s[1] + 0.5, t1=s[2])
    if lt > s[3]:
        ly, ld = layer(); ld.rectangle((0, 0, W, H), fill=(10, 16, 36, 225)); fr.alpha_composite(ly)
        v = 7.7 * ease_out(clamp((lt - s[3] - 0.3) / 2.0))
        big_text(fr, f"{v:.1f} MILLONES".replace(".", ","), 120, RED, 960, 340, lt, s[3] + 0.3, wob=False)
        paste(fr, text_img("de vehículos sin fabricar", 54, WHITE), 960, 450, clamp((lt - s[3]) * 2))
        m = int(210 * ease_out(clamp((lt - s[3] - 2.5) / 2.0)))
        if lt > s[3] + 2.5:
            big_text(fr, f"US${m}.000 MILLONES", 100, YEL, 960, 640, lt, s[3] + 2.5, wob=False)
            paste(fr, text_img("en ventas perdidas", 50, WHITE), 960, 740, clamp((lt - s[3] - 2.6) * 2))
    return cam(fr, 1.0 + 0.05 * lt / D)

def funciones(lt, D, s):
    fr = grad((150, 190, 230), (220, 230, 245)); d = ImageDraw.Draw(fr)
    d.rounded_rectangle((420, 300, 1100, 980), 60, fill=(60, 66, 80))
    d.rounded_rectangle((520, 120, 1000, 420), 50, fill=(70, 76, 92))
    p = person(lt, 1, 0, 4, "short", "sad" if lt > s[1] else "neutral", "shrug" if lt > s[1] + 1 else "stand", seed=2, scale=1.0, head_shake=0.5 if lt > s[1] else 0)
    upper(fr, p, 760, 820, 0.7)
    rg = random.Random(int(lt * 3))
    if lt > s[1]:
        for i in range(30):
            x = (i * 97 + lt * 60) % W; y = (i * 53 + lt * 140) % H
            ImageDraw.Draw(fr).ellipse((x, y, x + 12, y + 12), fill=WHITE)
    ic = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); idr = ImageDraw.Draw(ic)
    idr.rounded_rectangle((30, 120, 230, 220), 30, fill=(240, 120, 60));
    for k in range(3): idr.arc((60 + k * 50, 20, 110 + k * 50, 120), 90, 270, fill=(240, 120, 60), width=10)
    paste(fr, ic, 1450, 450, 1, pop(lt, 0.4)[1])
    if lt > s[1] + 0.3: paste(fr, cross_mark(200), 1450, 450, 1, pop(lt, s[1] + 0.3)[1])
    chip_at(fr, "GM QUITÓ LOS ASIENTOS CON CALEFACCIÓN", RED, 46, 960, 110, lt, s[1] + 0.6)
    chip_at(fr, "CARROS SIN ALGUNAS FUNCIONES", YEL, 50, 1350, 720, lt, 0.8)
    return cam(fr, 1.0 + 0.04 * lt / D)

def tucarro(lt, D, s):
    if lt < s[2]:
        fr = city_night(lt, -5, 0)
        fail = s[1] + 1.2
        k = clamp(lt / max(0.1, fail))
        cx = -300 + 1200 * ease_out(min(1, lt / (fail + 1.0)))
        paste_base(fr, car(lt if lt < fail + 1 else fail + 1, cx, lights=lt < fail + 0.6), cx, GND + 140)
        if lt > fail:
            ly, ld = layer()
            for i in range(4):
                q = ((lt - fail) * 0.6 + i * 0.25) % 1; r = 30 + 70 * q
                ld.ellipse((cx + 120 - r, GND - 60 - 200 * q - r, cx + 120 + r, GND - 60 - 200 * q + r), fill=(90, 90, 100, int(140 * (1 - q))))
            fr.alpha_composite(ly)
            wl = Image.new("RGBA", (140, 110), (0, 0, 0, 0)); wd = ImageDraw.Draw(wl)
            wd.rounded_rectangle((10, 20, 130, 100), 20, fill=ORANGE if int(lt * 4) % 2 else (120, 60, 20)); wd.text((52, 30), "!", font=F(60, "ExtraBold"), fill=WHITE)
            paste(fr, wl, cx, GND - 260)
        chip_at(fr, "DE NOCHE, EN LA CARRETERA", YEL, 46, 960, 140, lt, 0.4)
        return cam(fr, 1.0 + 0.04 * lt / D, *shake(lt, fail, 0.4, 14))
    fr = room((60, 64, 80), (70, 70, 76)); d = ImageDraw.Draw(fr)
    paste_base(fr, car(lt, 0, False), 650, 1000)
    mech = person(lt, 4, 3, 5, "cap", "sad", "shrug" if lt > s[3] else "stand", seed=7, scale=1.0)
    paste_base(fr, mech, 1150, 1000)
    drv = person(lt, 1, 2, 1, "short", "surprised" if lt > s[3] + 2 else "neutral", "stand", seed=1, scale=1.0, head_shake=0.6 if lt > s[3] + 4 else 0)
    paste_base(fr, drv, 1550, 1000)
    if lt > s[2] + 0.5: paste(fr, bubble("MÓDULO DE LA CAJA DAÑADO", 36), 1150, 320, clamp((lt - s[2] - 0.5) * 3))
    if lt > s[3] + 1.0:
        paste(fr, calendar(lt, "6-10", "MESES", 300), 380, 330, 1, pop(lt, s[3] + 1.0)[1])
        chip_at(fr, "O UNA TRANSMISIÓN NUEVA", RED, 44, 1150, 160, lt, s[3] + 3.0)
    return cam(fr, 1.0 + 0.04 * lt / D)

def mes2(lt, D, s):
    if lt < s[2]:
        fr = city_day(lt, (130, 160, 200), (190, 205, 225))
        ly, ld = layer(); ld.ellipse((300, GND - 10, 900, GND + 70), fill=(80, 120, 170, 200)); fr.alpha_composite(ly)
        k = clamp((lt - s[1]) / 0.6)
        p = person(lt, 3, 0, 4, "long", "surprised" if lt > s[1] + 0.6 else "neutral", "arms_up" if lt > s[1] + 0.6 else "phone", phone_state="ok", seed=4, scale=1.05)
        paste_base(fr, p, 450, GND + 20)
        if lt > s[1]:
            paste(fr, crack_phone(lt, False, 110, 200), 520 + 80 * k, 500 + 380 * k * k, 1 if k < 1 else 0.4, 1, rot=300 * k)
            if k >= 1: rings(fr, 600, GND + 30, lt, (180, 220, 255), 3, 200, 1.2, 6)
        return cam(fr, 1.0 + 0.04 * lt / D)
    if lt < s[4]:
        fr = room((50, 60, 100), (90, 80, 70))
        shelves(fr, 900, 300, empty=1.0, w=800)
        chip_at(fr, "AGOTADO", RED, 80, 1300, 220, lt, s[2] + 0.3)
        p = person(lt, 3, 0, 4, "long", "sad", "shrug", seed=4, scale=1.0); paste_base(fr, p, 450, 1000)
        if lt > s[3]:
            chip_at(fr, "PRECIOS POR LAS NUBES", RED, 56, 1300, 900, lt, s[3])
        return cam(fr, 1.0 + 0.04 * lt / D)
    fr = room((60, 50, 70), (110, 80, 60)); d = ImageDraw.Draw(fr)
    d.rectangle((600, 560, 1320, 1000), fill=(140, 100, 70))
    k = ease_out(clamp((lt - s[4]) / 0.8))
    d.rectangle((640, 600 + 120 * k, 1280, 760 + 120 * k), fill=(170, 125, 90), outline=(110, 80, 50), width=6)
    if k > 0.5:
        fr.alpha_composite(radial(500, (255, 220, 80), int(220 * k), 1.4), (710, 380))
        paste(fr, crack_phone(lt, False, 120, 220), 960, 620, 1, 1, rot=80)
        big_text(fr, "VALE ORO", 120, YEL, 960, 260, lt, s[4] + 0.8)
    p = person(lt, 3, 0, 4, "long", "happy", "arms_up", seed=4, scale=0.9); paste_base(fr, p, 1550, 1000)
    return cam(fr, 1.0 + 0.04 * lt / D)

def mes3(lt, D, s):
    fr = city_day(lt, (120, 170, 220), (200, 220, 240))
    if lt < s[1]:
        paste_base(fr, atm(lt, "TARJETA VENCIDA", lt > 1.5), 1300, GND)
        p = person(lt, 2, 1, 0, "bun", "surprised" if lt > 1.5 else "neutral", "stand", seed=5, scale=1.0, card=lt < 1.5)
        paste_base(fr, p, 900, GND + 20)
        chip_at(fr, "MES 3", YEL, 60, 960, 140, lt, 0.1)
        return cam(fr, 1.0 + 0.04 * lt / D)
    if lt < s[2]:
        tt = lt - s[1]
        box = Image.new("RGBA", (260, 360), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
        bd.rectangle((110, 160, 150, 360), fill=(90, 90, 100)); bd.rounded_rectangle((20, 20, 240, 180), 30, fill=(60, 90, 160)); bd.rectangle((60, 90, 200, 110), fill=(20, 30, 60))
        paste_base(fr, box, 600, GND + 20)
        wk = 1 + int(clamp(tt / 4.0) * 7)
        paste(fr, calendar(lt, wk, "SEMANA", 300, CYAN), 1250, 420)
        chip_at(fr, "REPONERLA: HASTA 8 SEMANAS (2023)", RED, 46, 960, 140, lt, s[1] + 0.5)
        p = person(lt, 2, 1, 0, "bun", "sad", "stand", seed=5, scale=1.0); paste_base(fr, p, 850, GND + 20)
        return cam(fr, 1.0 + 0.04 * lt / D)
    fr = Image.new("RGBA", (W, H), (12, 20, 46, 255))
    tt = lt - s[2]
    for i in range(int(clamp(tt / 3) * 60)):
        paste(fr, bank_card(150), 140 + (i % 12) * 150, 300 + (i // 12) * 110, 0.9)
    n = int(1000 * ease_out(clamp(tt / 2.5)))
    big_text(fr, f"{n:,} MILLONES DE TARJETAS".replace(",", "."), 80, YEL, 960, 150, lt, s[2] + 0.1, wob=False)
    chip_at(fr, "EN RIESGO DE NO EMITIRSE", RED, 50, 960, 900, lt, s[2] + 1.5)
    return cam(fr, 1.0 + 0.04 * lt / D)

def hospital(lt, D, s):
    fr = room((200, 215, 225), (170, 180, 190)); d = ImageDraw.Draw(fr)
    d.rounded_rectangle((200, 620, 900, 760), 30, fill=(230, 235, 245)); d.rectangle((220, 760, 260, 900), fill=(150, 160, 180)); d.rectangle((840, 760, 880, 900), fill=(150, 160, 180))
    pat = person(lt, 1, 0, 1, "short", "neutral", "sleep", scale=0.8).rotate(90, expand=True)
    fr.alpha_composite(pat, (250, 470))
    mon = Image.new("RGBA", (300, 240), (0, 0, 0, 0)); md = ImageDraw.Draw(mon)
    md.rounded_rectangle((0, 0, 299, 239), 16, fill=(30, 34, 46)); md.rectangle((16, 16, 284, 200), fill=(10, 20, 20))
    pts = [(16 + i * 6, 110 - (40 if (i + int(lt * 20)) % 15 == 0 else 0)) for i in range(45)]
    md.line(pts, fill=GREEN, width=4)
    paste(fr, mon, 1000, 420)
    nurse = person(lt, 3, 2, 5, "bun", "surprised" if lt > s[3] else "neutral", "stand", seed=6, scale=1.0, coat=True)
    paste_base(fr, nurse, 1350, 1000)
    if s[1] <= lt < s[3]:
        items = [("RESPIRADOR", CYAN), ("DESFIBRILADOR", RED), ("GLUCÓMETRO", GREEN), ("MARCAPASOS", YEL)]
        for i, (n, col) in enumerate(items):
            t0 = s[1] + i * 0.8
            if lt > t0:
                k, sc = pop(lt, t0)
                paste(fr, chip(n, col, 36, NAVY2 if col != RED else WHITE), 1650, 220 + i * 110, clamp(k * 3), sc)
        if lt > s[2]: chip_at(fr, "TODOS LLEVAN CHIPS", WHITE, 50, 700, 150, lt, s[2])
    if lt >= s[3]:
        box = Image.new("RGBA", (260, 200), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
        bd.polygon([(0, 60), (130, 0), (260, 60), (260, 200), (0, 200)], fill=(190, 150, 100)); bd.text((60, 100), "VACÍO", font=F(44, "ExtraBold"), fill=(110, 70, 40))
        paste(fr, box, 1650, 820, 1, pop(lt, s[3] + 0.5)[1])
        chip_at(fr, "PHILIPS PIDE PRIORIDAD PARA HOSPITALES", YEL, 44, 960, 140, lt, s[3] + 0.8, t1=s[4])
    if lt >= s[4]:
        gauge_bar(fr, 300, 230, 800, 50, ease_out(clamp((lt - s[4]) / 2.5)), RED, "RETRASOS", "2 SEMANAS → +1 AÑO")
    return cam(fr, 1.0 + 0.04 * lt / D)

def giro(lt, D, s):
    fr = space_bg(lt)
    fr.alpha_composite(radial(1100, (80, 140, 255), 140, 1.5), (960 - 550 - 400, 540 - 550))
    hm = host(lt, max(0, 0.5 + 0.5 * math.sin(lt * 15)), "surprised", scale=1.1, point=True)
    paste(fr, hm, 520, 600, 1, pop(lt, 0.0, 0.4)[1])
    big_text(fr, "LO QUE CASI", 110, WHITE, 1300, 380, lt, 0.1)
    big_text(fr, "NADIE SABE", 130, YEL, 1300, 520, lt, 0.4)
    if lt > s[1] + 2: big_text(fr, "NO HACE FALTA UNA GUERRA", 64, RED, 1300, 700, lt, s[1] + 2)
    return cam(fr, 1.0 + 0.06 * lt / D)

def casos(lt, D, s):
    if lt < s[2]:   # incendio Renesas + limpieza
        fr = Image.new("RGBA", (W, H), (230, 235, 240, 255)); d = ImageDraw.Draw(fr)
        d.rectangle((0, 820, W, H), fill=(200, 205, 215))
        for i in range(5): d.rectangle((120 + i * 360, 300, 380 + i * 360, 820), fill=(210, 215, 225), outline=(180, 185, 200), width=6)
        fire = lt < s[1]
        if fire:
            ly, ld = layer()
            for i in range(9):
                q = ((lt * 1.2 + i * 0.11) % 1); x = 700 + (i % 3) * 120; r = 60 + 60 * q
                ld.ellipse((x - r, 700 - 300 * q - r, x + r, 700 - 300 * q + r), fill=(255, 120 + int(80 * q), 40, int(220 * (1 - q))))
            for i in range(5):
                q = ((lt * 0.5 + i * 0.2) % 1); r = 100 + 120 * q
                ld.ellipse((900 - r, 400 - 300 * q - r, 900 + r, 400 - 300 * q + r), fill=(70, 70, 80, int(150 * (1 - q))))
            fr.alpha_composite(ly)
            chip_at(fr, "RENESAS, JAPÓN · MARZO DE 2021", YEL, 46, 960, 120, lt, 0.3)
            chip_at(fr, "30 % DE LOS CHIPS DE CONTROL PARA CARROS", RED, 42, 960, 220, lt, 3.0)
        else:
            for k in range(6):
                w = cleanroom_worker(lt + k, "neutral", "wave" if k % 2 else "stand", 0.75, k)
                paste_base(fr, w, 200 + k * 300 + 20 * math.sin(lt * 2 + k), 1000)
            n = int(1600 * ease_out(clamp((lt - s[1]) / 2.0)))
            big_text(fr, f"{n:,} TRABAJADORES AL DÍA".replace(",", "."), 80, (40, 50, 90), 960, 160, lt, s[1] + 0.1, wob=False)
        return cam(fr, 1.0 + 0.04 * lt / D)
    if lt < s[3]:   # helada Texas
        fr = grad((60, 70, 100), (150, 160, 190)); d = ImageDraw.Draw(fr)
        d.rectangle((0, 760, W, H), fill=(235, 240, 250))
        for k, (n, x) in enumerate([("SAMSUNG", 380), ("NXP", 960), ("INFINEON", 1540)]):
            on = lt < s[2] + 1.0 + k * 0.6
            paste_base(fr, factory(on, 0.75, n), x, 790)
        for i in range(60):
            x = (i * 131 + lt * 40) % W; y = (i * 71 + lt * 160) % H
            ImageDraw.Draw(fr).ellipse((x, y, x + 10, y + 10), fill=WHITE)
        chip_at(fr, "HELADA EN TEXAS · 2021", CYAN, 52, 960, 120, lt, s[2] + 0.2)
        return cam(fr, 1.0 + 0.04 * lt / D)
    if lt < s[4]:   # sequía Taiwán
        fr = grad((250, 200, 120), (255, 230, 180)); d = ImageDraw.Draw(fr)
        d.rectangle((0, 700, W, H), fill=(190, 150, 100))
        d.ellipse((150, 760, 900, 980), fill=(160, 120, 80))
        for i in range(8): d.line((200 + i * 80, 800 + (i % 3) * 30, 260 + i * 80, 860 + (i % 2) * 40), fill=(120, 90, 60), width=4)
        paste_base(fr, factory(True, 0.7, "TSMC"), 1550, 740)
        for k in range(3):
            tx = -400 + ((lt - s[3]) * 260 + k * 420)
            v = vehicle("camion", lt, col=(60, 120, 220)); paste_base(fr, v.resize((420, 195)), tx, 920)
            paste(fr, text_img("AGUA", 30, WHITE), tx, 800)
        chip_at(fr, "TAIWÁN: PEOR SEQUÍA EN MÁS DE 50 AÑOS", RED, 46, 960, 120, lt, s[3] + 0.3)
        return cam(fr, 1.0 + 0.04 * lt / D)
    fr = Image.new("RGBA", (W, H), (20, 26, 48, 255)); d = ImageDraw.Draw(fr)
    tt = lt - s[4]
    for k in range(6):
        x = 260 + k * 280
        lvl = 1.0 if k >= 3 else max(0.04, 1 - tt / 2.5)
        d.rounded_rectangle((x - 70, 360, x + 70, 860), 60, fill=(200, 205, 220))
        d.rounded_rectangle((x - 60, 860 - 490 * lvl, x + 60, 850), 50, fill=(255, 90, 60))
        d.rectangle((x - 25, 310, x + 25, 360), fill=(120, 130, 150))
    paste(fr, text_img("NEÓN", 60, (255, 120, 90)), 960, 905)
    chip_at(fr, "UCRANIA 2022: CERCA DE LA MITAD DEL NEÓN PARA CHIPS", YEL, 42, 960, 140, lt, s[4] + 0.3)
    return cam(fr, 1.0 + 0.04 * lt / D)

def fabricas(lt, D, s):
    fr = grad((120, 170, 230), (210, 228, 250)); d = ImageDraw.Draw(fr)
    d.rectangle((0, 820, W, H), fill=(120, 110, 90))
    prog = clamp(lt / (D - 1))
    h = int(420 * prog)
    d.rectangle((560, 820 - h, 1360, 820), fill=(200, 210, 225))
    for y in range(820 - h, 820, 60): d.line((560, y, 1360, y), fill=(170, 180, 200), width=3)
    d.rectangle((1500, 200, 1530, 820), fill=YEL); d.rectangle((1100, 200, 1700, 230), fill=YEL)
    hx = 1100 + 400 * (0.5 + 0.5 * math.sin(lt * 1.5)); d.line((hx, 230, hx, 400), fill=(40, 40, 40), width=6); d.rectangle((hx - 50, 400, hx + 50, 440), fill=(150, 160, 180))
    for k in range(3):
        w = person(lt + k, k + 1, k, 3, "cap", "neutral", "wave" if k == 1 else "stand", seed=k, scale=0.6)
        paste_base(fr, w, 300 + k * 120, 900)
    if lt < s[1] + 4:
        chip_at(fr, "MÁS DE US$10.000 MILLONES", GREEN, 50, 760, 120, lt, s[1] + 2.5)
        chip_at(fr, "1.200 MÁQUINAS", YEL, 50, 1300, 120, lt, s[1] + 4.0)
    if lt > s[1] + 5.5:
        gauge_bar(fr, 250, 150, 1000, 50, ease_out(clamp((lt - s[1] - 5.5) / 1.5)) * 19 / 38, GREEN, "TAIWÁN", "19 MESES")
        gauge_bar(fr, 250, 290, 1000, 50, ease_out(clamp((lt - s[1] - 6.5) / 1.5)), RED, "ESTADOS UNIDOS", "38 MESES")
    if lt > s[2]: big_text(fr, "NO LLEGA A TIEMPO", 110, RED, 960, 520, lt, s[2] + 0.3)
    return cam(fr, 1.0 + 0.04 * lt / D)

def costo(lt, D, s):
    fr = Image.new("RGBA", (W, H), (12, 20, 46, 255))
    if lt < s[1]:
        big_text(fr, "¿CUÁNTO COSTARÍA?", 130, YEL, 960, 480, lt, 0.05)
        return cam(fr, 1.0 + 0.08 * lt / D)
    tt = lt - s[1]
    chip_at(fr, "BLOOMBERG ECONOMICS", WHITE, 44, 960, 110, lt, s[1] + 0.2)
    if lt < s[2]:
        d = ImageDraw.Draw(fr)
        base = 900; h0 = 560; drop = 0.05 * ease_out(clamp((tt - 1.5) / 2.0))
        d.rounded_rectangle((560, base - h0, 860, base), 20, fill=(90, 100, 130))
        d.rounded_rectangle((1060, base - h0 * (1 - drop * 6), 1360, base), 20, fill=RED)
        paste(fr, text_img("ECONOMÍA MUNDIAL", 40, WHITE), 710, base + 40)
        paste(fr, text_img("CON BLOQUEO", 40, WHITE), 1210, base + 40)
        if tt > 2.0: big_text(fr, "-5 %", 160, RED, 1210, 260, lt, s[1] + 2.0)
    else:
        v = 10 * ease_out(clamp((lt - s[2] - 0.5) / 2.0))
        money(fr, 960, 950, int(clamp((lt - s[2]) / 3) * 30), lt)
        big_text(fr, f"{v:.0f} BILLONES DE DÓLARES", 100, RED, 960, 300, lt, s[2] + 0.5, wob=False)
        chip_at(fr, "ESCENARIO MÁS EXTREMO", YEL, 46, 960, 440, lt, s[2] + 0.3)
    return cam(fr, 1.0 + 0.04 * lt / D)

def ano1(lt, D, s):
    if lt < s[3]:
        fr = grad((60, 90, 160), (150, 190, 240)); d = ImageDraw.Draw(fr)
        d.rectangle((0, 820, W, H), fill=(80, 110, 80))
        paste_base(fr, factory(lt > 1.0, 1.1, "FÁBRICA"), 700, 840)
        if lt > 1.0: rings(fr, 700, 500, lt, GREEN, 3, 300, 0.7, 6)
        if lt > s[1]:
            n = int(clamp((lt - s[1]) / 3) * 24)
            for i in range(n):
                paste(fr, container_box([YEL, CYAN, RED, GREEN][i % 4], 100), 1250 + (i % 6) * 105, 800 - (i // 6) * 50)
            chip_at(fr, "MESES DE PEDIDOS ATRASADOS", RED, 46, 1500, 330, lt, s[1] + 1.0)
        chip_at(fr, "AÑO 1: VUELVEN A ARRANCAR", GREEN, 52, 960, 120, lt, 0.3)
        return cam(fr, 1.0 + 0.04 * lt / D)
    fr = control_room(lt)
    tt = lt - s[4]
    quake = s[4] + 2.5
    for k, x in enumerate((420, 1000, 1500)):
        w = cleanroom_worker(lt + k, "surprised" if quake < lt < quake + 2 else "happy", "arms_up" if lt > quake + 6 else "stand", 0.85, k)
        upper(fr, w, x, 720, 0.55)
    desk(fr) if False else ImageDraw.Draw(fr).rounded_rectangle((100, 640, 1820, 780), 20, fill=(50, 60, 96))
    if lt > quake + 1.5:
        hrs = int(10 * ease_out(clamp((lt - quake - 1.5) / 3.0)))
        paste(fr, digital(f"{hrs:02d} H", 90, GREEN), 1650, 330)
        pct = int(70 * ease_out(clamp((lt - quake - 1.5) / 3.0)))
        big_text(fr, f"{pct} % EN 10 HORAS", 90, GREEN, 900, 450 - 40 * 0, lt, quake + 1.5, wob=False)
    chip_at(fr, "TERREMOTO EN TAIWÁN · ABRIL DE 2024", YEL, 46, 960, 120, lt, s[4] + 0.3)
    return cam(fr, 1.0 + 0.04 * lt / D, *shake(lt, quake, 1.2, 28))

def consejos(lt, D, s):
    fr = Image.new("RGBA", (W, H), (12, 20, 46, 255))
    if lt < s[1]:
        hm = host(lt, max(0, 0.5 + 0.5 * math.sin(lt * 15)), "happy", scale=0.95, point=True)
        paste(fr, hm, 600, 600, 1, pop(lt, 0.0)[1])
        big_text(fr, "¿QUÉ APRENDEMOS?", 110, YEL, 1250, 460, lt, 0.2)
        return cam(fr, 1.0 + 0.06 * lt / D)
    if lt < s[1] + 1.5: big_text(fr, "3 COSAS SENCILLAS", 110, YEL, 960, 480, lt, s[1])
    txt = SCN["consejos"]["sents"][1]["text"]
    seg = SCN["consejos"]["sents"][1]["end"] - s[1]
    wt = lambda w: s[1] + seg * txt.find(w) / len(txt)
    t1, t2, t3 = wt("no botes"), wt("cuida"), wt("y ten")
    rows = [(t1, "GUARDA TU CELULAR VIEJO FUNCIONANDO"), (t2, "CUIDA Y REPARA ANTES DE CAMBIAR"), (t3, "TEN UNA SEGUNDA FORMA DE PAGO")]
    for i, (t0, n) in enumerate(rows):
        if lt < t0: continue
        k, sc = pop(lt, t0); y = 120 + i * 100
        paste(fr, chip(str(i + 1), YEL, 50), 90, y, clamp(k * 3), sc)
        im = text_img(n, 44, WHITE); paste(fr, im, 140 + im.width / 2, y, clamp(k * 3), sc)
        if lt > t0 + 1.2: paste(fr, check_mark(70), 1830, y, 1, pop(lt, t0 + 1.2)[1])
    d = ImageDraw.Draw(fr); d.rectangle((0, 900, W, H), fill=(40, 46, 66))
    if t1 <= lt < t2:
        d.rectangle((700, 560, 1220, 900), fill=(140, 100, 70)); d.rectangle((730, 650, 1190, 760), fill=(170, 125, 90))
        fr.alpha_composite(radial(400, (255, 220, 80), 180, 1.4), (760, 420))
        paste(fr, crack_phone(lt, False, 110, 200), 960, 600, 1, 1, rot=80)
    elif t2 <= lt < t3:
        p = person(lt, 2, 1, 4, "bun", "happy", "stand", seed=3, scale=1.0, coat=True); paste_base(fr, p, 700, 930)
        ph = phone_screen(lt, 260, 480, "off"); paste(fr, ph, 1150, 640, 1, 1, rot=-10)
        bat = Image.new("RGBA", (120, 200), (0, 0, 0, 0)); bd = ImageDraw.Draw(bat); bd.rounded_rectangle((0, 20, 119, 199), 14, fill=GREEN); bd.rectangle((40, 0, 80, 20), fill=GREEN)
        paste(fr, bat, 1150, 640 - 300 * (1 - ease_out(clamp((lt - t2) / 1.5))))
    elif lt >= t3:
        wal = Image.new("RGBA", (420, 300), (0, 0, 0, 0)); wd = ImageDraw.Draw(wal); wd.rounded_rectangle((0, 40, 419, 299), 30, fill=(120, 70, 40))
        paste(fr, wal, 960, 700)
        paste(fr, bill(220, rot=-10), 900, 560)
        paste(fr, bank_card(240), 1080, 580, 1, 1, rot=12)
    return cam(fr, 1.0 + 0.03 * lt / D)

def pregunta(lt, D, s):
    if lt < s[1]:
        fr = room((40, 50, 90), (70, 60, 52))
        p = person(lt, 1, 2, 1, "short", "neutral" if lt < 2.5 else "surprised", "stand", seed=1, scale=1.15)
        paste_base(fr, p, 960, 1000)
        def d_phone(d, s_): d.rounded_rectangle((s_ * 0.33, s_ * 0.12, s_ * 0.62, s_ * 0.85), 12, fill=(20, 24, 34))
        def d_laptop(d, s_): d.rectangle((s_ * 0.2, s_ * 0.2, s_ * 0.75, s_ * 0.55), fill=(20, 24, 34)); d.rectangle((s_ * 0.12, s_ * 0.55, s_ * 0.83, s_ * 0.62), fill=(150, 160, 180))
        def d_pad(d, s_): d.rounded_rectangle((s_ * 0.15, s_ * 0.3, s_ * 0.8, s_ * 0.62), 30, fill=(60, 66, 80)); d.ellipse((s_ * 0.6, s_ * 0.38, s_ * 0.68, s_ * 0.46), fill=RED)
        def d_watch(d, s_): d.rectangle((s_ * 0.4, s_ * 0.1, s_ * 0.56, s_ * 0.85), fill=(60, 66, 80)); d.rounded_rectangle((s_ * 0.3, s_ * 0.3, s_ * 0.66, s_ * 0.64), 16, fill=(20, 24, 34))
        devs = [("CELULAR", d_phone), ("PORTÁTIL", d_laptop), ("CONSOLA", d_pad), ("RELOJ", d_watch)]
        for i, (n, fn) in enumerate(devs):
            a = lt * 0.6 + i * 1.57
            x = 960 + 520 * math.cos(a); y = 500 + 200 * math.sin(a)
            paste(fr, icon_box(n, [CYAN, YEL, GREEN, RED][i], 170, draw=fn), x, y, clamp((lt - 0.3 - i * 0.2) * 3))
        big_text(fr, "¿CUÁL CUIDARÍAS MÁS?", 90, YEL, 960, 110, lt, 2.0)
        return cam(fr, 1.0 + 0.05 * lt / D)
    fr = space_bg(lt)
    k, sc = pop(lt, s[1], 0.45)
    bub = Image.new("RGBA", (760, 380), (0, 0, 0, 0)); bd = ImageDraw.Draw(bub)
    bd.rounded_rectangle((0, 0, 759, 320), 60, fill=WHITE); bd.polygon([(120, 300), (260, 300), (110, 380)], fill=WHITE)
    for i in range(3):
        on = int(lt * 4) % 3 == i
        bd.ellipse((240 + i * 110, 120, 320 + i * 110, 200), fill=(40, 50, 80) if on else (170, 175, 190))
    paste(fr, bub, 1250, 360, clamp(k * 3), sc)
    chip_at(fr, "DÉJALO EN LOS COMENTARIOS", CYAN, 50, 1250, 640, lt, s[1] + 0.2)
    hm = host(lt, max(0, 0.5 + 0.5 * math.sin(lt * 15)), "happy", wave=True, scale=0.95)
    paste(fr, hm, 500, 600)
    if lt > s[2]: big_text(fr, "¿QUÉ PASARÍA SI...?", 90, YEL, 1250, 800, lt, s[2])
    return cam(fr, 1.0 + 0.04 * lt / D)

V = "/home/claude/video03/"
SCN = {sc["id"]: sc for sc in json.load(open(V + "timeline.json"))}
SUB = {"mil cuatrocientos": "1.400", "setenta por ciento": "70 %", "sesenta y dos por ciento": "62 %", "cien mil": "100.000",
       "tres aviones": "3 aviones", "cuarenta contenedores": "40 contenedores", "veinte camiones": "20 camiones",
       "de tres a seis meses": "de 3 a 6 meses", "dos mil veinticinco": "2025", "dos mil veintiuno": "2021", "dos mil veintidós": "2022",
       "dos mil veintitrés": "2023", "dos mil veinticuatro": "2024", "siete millones setecientos mil": "7.700.000",
       "doscientos diez mil millones": "210.000 millones", "de seis a diez meses": "de 6 a 10 meses", "ocho semanas": "8 semanas",
       "mil millones de tarjetas": "1.000 millones de tarjetas", "dos semanas": "2 semanas", "treinta por ciento": "30 %",
       "mil seiscientos": "1.600", "cincuenta años": "50 años", "diez mil millones": "10.000 millones", "mil doscientas": "1.200",
       "diecinueve meses": "19 meses", "treinta y ocho": "38", "cinco por ciento": "5 %", "diez billones": "10 billones",
       "veinticinco años": "25 años", "setenta por ciento": "70 %", "diez horas": "10 horas"}

SCENES = {
    "gancho": (gancho, dict(first=True, mood="surprised")),
    "plantea": (plantea, dict()),
    "quechip": (quechip, dict(src="AlixPartners (2021)", mood="happy")),
    "donde": (donde, dict(src="TrendForce (2025); Bloomberg Economics (2026); CNBC; TrendForce sobre ASML")),
    "tiempo": (tiempo, dict(src="ECIA (tiempos de fabricación)")),
    "dia1": (dia1, dict(chip="DÍA 1")),
    "semana1": (semana1, dict(chip="SEMANA 1", src="Reuters; Mexico Business News; Caixin (octubre de 2025)")),
    "mes1": (mes1, dict(chip="MES 1", src="The Drive; AlixPartners (2021)")),
    "funciones": (funciones, dict(chip="MES 1", src="Fortune (noviembre de 2021)")),
    "tucarro": (tucarro, dict(chip="MES 1", src="CarBuzz / Crain's Detroit (2022)")),
    "mes2": (mes2, dict(chip="MES 2")),
    "mes3": (mes3, dict(chip="MES 3", src="NPR (2023); ABI Research (2021)")),
    "hospital": (hospital, dict(chip="MES 3", src="AdvaMed; Philips (2022); encuesta Deloitte vía MedTech Dive")),
    "giro": (giro, dict(chip="MES 6", beta=False, glitch=[(0, 0.3, 0.9)])),
    "casos": (casos, dict(chip="MES 6", src="Taipei Times; The Register; Data Center Dynamics; Fortune; Reuters")),
    "fabricas": (fabricas, dict(chip="MES 6", src="Intel; Exyte vía Tom's Hardware")),
    "costo": (costo, dict(src="Bloomberg Economics (2024 y 2026)")),
    "ano1": (ano1, dict(chip="AÑO 1", src="TSMC vía The Register y Taipei Times (abril de 2024)", online=True, mood="happy")),
    "consejos": (consejos, dict(beta=False)),
    "pregunta": (pregunta, dict(beta=False)),
}

if __name__ == "__main__":
    args = sys.argv[1:]
    frames = None; only = None
    if args and args[0] == "frames":
        frames = [0.15, 0.5, 0.85]; only = args[1:] or None
    elif args:
        only = args
    run(V + "timeline.json", "v03_scenes", V + "voz_fran.wav", V + "music.wav", V + "FuturoBeta_V03_chips.mp4",
        outdir=V + "scenes_v2", only=only, frames=frames)
