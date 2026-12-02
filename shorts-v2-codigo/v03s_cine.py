"""Video 03 (¿qué pasaría si el mundo se queda sin chips?) — 7 Shorts formato CINE v3.
Uso: python3 v03s_cine.py N            -> render final shorts/V03S<N>_cine.mp4
     python3 v03s_cine.py N 1.0 5.2 ... -> cuadros de revisión"""
import sys, math, random, json
from kit_cine import *
from kit_cine import V

# ======================= dibujos extra =======================
def pickup_img(w, xray=0.0, slot=False, lt=0.0, col=(150, 155, 170), dust=0.0):
    S = 2; W, H = int(w * S), int(w * 0.42 * S)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); P = lambda x, y: (x * W, y * H)
    col = lerpc(col, (110, 92, 74), 0.55 * dust)
    a = int(255 * (1 - 0.8 * xray))
    body = [P(0.02, 0.74), P(0.02, 0.48), P(0.50, 0.46), P(0.52, 0.16), P(0.74, 0.14), P(0.86, 0.42), P(0.98, 0.48), P(0.99, 0.74)]
    d.polygon(body, fill=col + (a,)); d.line(body + [body[0]], fill=lerpc((190, 195, 210), CYAN, xray) + (255,), width=int(5 * S))
    d.polygon([P(0.55, 0.42), P(0.57, 0.2), P(0.72, 0.19), P(0.82, 0.42)], fill=(20, 30, 60, int(255 * (1 - 0.7 * xray))))
    d.line([P(0.05, 0.46), P(0.48, 0.46)], fill=(90, 95, 110, a), width=int(6 * S))
    for cx in (0.2, 0.8):
        r = 0.17 * H; x, y = cx * W, 0.76 * H
        d.ellipse((x - r, y - r, x + r, y + r), fill=(14, 14, 18, 255), outline=lerpc((60, 60, 70), CYAN, xray) + (255,), width=int(4 * S))
        d.ellipse((x - r * 0.5, y - r * 0.5, x + r * 0.5, y + r * 0.5), fill=(120, 125, 140, 255))
    im = im.resize((W // S, H // S), Image.LANCZOS)
    if slot:
        pass
    return im

def chip_on(fr, x, y, s=60, a=255, col=(120, 230, 255)):
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((x - s / 2, y - s / 2, x + s / 2, y + s / 2), 8, fill=col + (a,))
    fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(10))); fr.alpha_composite(L)
    paste_c(fr, chip_img(int(s * 1.3), 0.6), x, y)

def link_line(fr, a, b, lt, col=CYAN, w=6):
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.line([a, b], fill=col + (200,), width=w)
    p = (lt * 1.2) % 1; x, y = lerp(a[0], b[0], p), lerp(a[1], b[1], p)
    d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=WHITE + (255,))
    fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(6))); fr.alpha_composite(L)

def wheel_brake(fr, lt, x, y, r=330, heat=0.0):
    d = ImageDraw.Draw(fr)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(18, 18, 22))
    rr = r * 0.72; glow(fr, x, y, rr * 2.4, (255, 120, 40), 220 * heat)
    d = ImageDraw.Draw(fr)
    d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=lerpc((140, 140, 150), (255, 120, 60), heat), outline=(90, 90, 100), width=10)
    ang = lt * (6 - 5 * heat)
    for i in range(6):
        a = ang + i * math.pi / 3
        d.line([(x, y), (x + math.cos(a) * rr * 0.9, y + math.sin(a) * rr * 0.9)], fill=(70, 70, 80), width=26)
    d.ellipse((x - 60, y - 60, x + 60, y + 60), fill=(60, 60, 70))
    d.rounded_rectangle((x + rr * 0.5, y - rr * 0.6, x + rr * 0.95, y + rr * 0.1), 30, fill=(230, 60, 50))

def steering(fr, lt, x, y, bag=0.0):
    d = ImageDraw.Draw(fr); R = 300
    d.ellipse((x - R, y - R, x + R, y + R), outline=(30, 30, 36), width=60)
    d.line([(x - R, y), (x + R, y)], fill=(30, 30, 36), width=50)
    d.line([(x, y), (x, y + R)], fill=(30, 30, 36), width=50)
    d.ellipse((x - 110, y - 110, x + 110, y + 110), fill=(40, 40, 48))
    if bag > 0:
        b = ease_out(bag); s = 110 + 330 * b
        glow(fr, x, y, s * 2.4, (255, 255, 255), 120 * b)
        ImageDraw.Draw(fr).ellipse((x - s, y - s * 0.9, x + s, y + s * 0.9), fill=(240, 240, 245), outline=(200, 200, 210), width=6)

def window_scene(fr, lt, x, y, down=0.0):
    d = ImageDraw.Draw(fr); w, h = 760, 520
    d.rounded_rectangle((x - w / 2 - 40, y - h / 2 - 40, x + w / 2 + 40, y + h / 2 + 300), 60, fill=(52, 62, 110))
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 40, fill=(250, 170, 120))
    glass_top = y - h / 2 + h * down
    if glass_top < y + h / 2:
        L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        dl.rounded_rectangle((x - w / 2, glass_top, x + w / 2, y + h / 2), 40, fill=(60, 120, 200, 170))
        dl.polygon([(x - w / 2 + 60, glass_top + 20), (x - w / 2 + 200, glass_top + 20), (x - w / 2 + 80, min(y + h / 2, glass_top + 260))], fill=(255, 255, 255, 50))
        fr.alpha_composite(L)

def engine_block(fr, lt, x, y, on=1.0):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((x - 360, y - 220, x + 360, y + 260), 40, fill=(70, 74, 88), outline=(130, 135, 150), width=8)
    for i in range(4):
        px = x - 255 + i * 170; ph = math.sin(lt * 14 * on + i * math.pi / 2) * 50 * on
        d.rectangle((px - 55, y - 300 + ph, px + 55, y - 160 + ph), fill=(190, 195, 205))
        d.rectangle((px - 15, y - 160 + ph, px + 15, y + 40), fill=(120, 125, 135))
    glow(fr, x, y + 40, 600, (255, 150, 60), 90 * on)

def house_cut(fr, lt, chips_k):
    d = ImageDraw.Draw(fr)
    d.polygon([(140, 820), (540, 520), (940, 820)], fill=(60, 50, 80))
    d.rectangle((180, 820, 900, 1520), fill=(44, 40, 66), outline=(90, 80, 120), width=8)
    d.line([(180, 1170), (900, 1170)], fill=(90, 80, 120), width=8); d.line([(540, 820), (540, 1520)], fill=(90, 80, 120), width=8)
    items = [(300, 1000, "tv"), (450, 1080, "router"), (680, 1000, "nevera"), (800, 1080, "micro"), (300, 1400, "lavadora"), (460, 1440, "cel"), (700, 1420, "consola"), (820, 1360, "luz")]
    for i, (x, y, k) in enumerate(items):
        if k == "tv": d.rectangle((x - 90, y - 60, x + 90, y + 50), fill=(20, 24, 40), outline=(120, 130, 160), width=5)
        elif k == "nevera": d.rounded_rectangle((x - 60, y - 120, x + 60, y + 150), 14, fill=(220, 225, 235))
        elif k == "lavadora": d.rounded_rectangle((x - 80, y - 90, x + 80, y + 110), 14, fill=(225, 228, 238)); d.ellipse((x - 50, y - 40, x + 50, y + 60), fill=(120, 170, 220))
        elif k == "micro": d.rounded_rectangle((x - 70, y - 40, x + 70, y + 40), 8, fill=(180, 185, 200))
        elif k == "router": d.rounded_rectangle((x - 50, y - 15, x + 50, y + 15), 6, fill=(30, 30, 36))
        elif k == "cel": d.rounded_rectangle((x - 22, y - 40, x + 22, y + 40), 8, fill=(20, 20, 26), outline=(140, 140, 160), width=3)
        elif k == "consola": d.rounded_rectangle((x - 70, y - 25, x + 70, y + 25), 10, fill=(30, 30, 40))
        else: d.ellipse((x - 25, y - 25, x + 25, y + 25), fill=(255, 230, 160))
    for i, (x, y, k) in enumerate(items):
        if chips_k * len(items) > i:
            b = 0.6 + 0.4 * math.sin(lt * 5 + i)
            glow(fr, x + 40, y - 30, 120, (120, 230, 255), 220 * b)
            ImageDraw.Draw(fr).rectangle((x + 30, y - 40, x + 50, y - 20), fill=(160, 240, 255))

def finger(fr, lt, x, y, k=1.0):
    d = ImageDraw.Draw(fr); sk = (224, 172, 140)
    d.rounded_rectangle((x - 170, y - 140, x + 170, y + 900), 170, fill=sk)
    d.rounded_rectangle((x - 120, y - 100, x + 120, y + 180), 90, fill=(245, 205, 190), outline=(210, 160, 140), width=6)
    d.line([(x - 150, y + 420), (x + 150, y + 430)], fill=(200, 150, 120), width=6)
    paste_c(fr, chip_img(int(90 * ease_back(clamp(k)))), x, y + 40)

def pos_terminal(lt, state="wait"):
    im = Image.new("RGBA", (360, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 359, 559), 40, fill=(40, 42, 52))
    col = {"wait": (30, 60, 110), "bad": (150, 30, 36), "ok": (30, 120, 70)}[state]
    d.rounded_rectangle((30, 40, 330, 250), 20, fill=col)
    f = F(44, "ExtraBold"); t = {"wait": "PAGO", "bad": "RECHAZADA", "ok": "APROBADO"}[state]
    d.text((180 - f.getlength(t) / 2, 120), t, font=f, fill=WHITE)
    for r in range(3):
        for c in range(3): d.rounded_rectangle((50 + c * 95, 290 + r * 85, 120 + c * 95, 350 + r * 85), 12, fill=(110, 115, 130))
    return im

def cash(w=260):
    im = Image.new("RGBA", (w, int(w * 0.5)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, w * 0.5 - 1), 12, fill=(110, 170, 110), outline=(60, 120, 60), width=5)
    d.ellipse((w * 0.38, w * 0.1, w * 0.62, w * 0.4), outline=(60, 120, 60), width=5)
    return im

def fire(fr, lt, x, y, w=500, k=1.0):
    if k <= 0: return
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(L); r = random.Random(4)
    for i in range(40):
        ph = r.random(); p = (lt * r.uniform(0.6, 1.1) + ph) % 1
        xx = x + r.uniform(-w / 2, w / 2) * (1 - p * 0.5) + math.sin(lt * 4 + i) * 20
        yy = y - p * w * 1.2; s = (1 - p) * r.uniform(40, 90)
        c = lerpc((255, 230, 120), (255, 60, 20), p)
        d.ellipse((xx - s, yy - s * 1.3, xx + s, yy + s), fill=c + (int(220 * k * (1 - p)),))
    glow(fr, x, y - w * 0.4, w * 2.4, (255, 110, 40), 200 * k)
    fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(10))); fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(2)))

def smoke(fr, lt, x, y, w=500, k=1.0):
    if k <= 0: return
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(L); r = random.Random(9)
    for i in range(22):
        ph = r.random(); p = (lt * 0.25 + ph) % 1
        xx = x + r.uniform(-w / 3, w / 3) + p * 160; yy = y - p * 900; s = 60 + p * 220
        d.ellipse((xx - s, yy - s, xx + s, yy + s), fill=(60, 56, 66, int(150 * k * (1 - p))))
    fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(24)))

def chain(fr, lt, y, broken=0.0):
    d = ImageDraw.Draw(fr)
    for i in range(7):
        x = 120 + i * 140; off = 0
        if i >= 4: off = 60 * broken
        if i == 3 and broken > 0: off = -30 * broken
        vert = i % 2
        if vert: d.rounded_rectangle((x - 40 + off, y - 80 + 40 * broken * (i == 3), x + 40 + off, y + 80), 40, outline=(200, 205, 220), width=22)
        else: d.rounded_rectangle((x - 90 + off, y - 45, x + 90 + off, y + 45), 45, outline=(170, 175, 195), width=22)
    if broken > 0: glow(fr, 600, y, 400, (255, 80, 60), 200 * broken)

def windmill(fr, lt, x, y, s=1.0):
    d = ImageDraw.Draw(fr)
    d.polygon([(x - 50 * s, y), (x + 50 * s, y), (x + 30 * s, y - 300 * s), (x - 30 * s, y - 300 * s)], fill=(40, 34, 50))
    cx, cy = x, y - 300 * s
    for i in range(4):
        a = lt * 1.2 + i * math.pi / 2
        p1 = (cx + math.cos(a) * 30 * s, cy + math.sin(a) * 30 * s); p2 = (cx + math.cos(a) * 230 * s, cy + math.sin(a) * 230 * s)
        d.line([p1, p2], fill=(30, 26, 40), width=int(26 * s))
    d.ellipse((cx - 18 * s, cy - 18 * s, cx + 18 * s, cy + 18 * s), fill=(30, 26, 40))

def big_machine(fr, lt, x, y, s=1.0, glow_k=1.0, ghost=False):
    d = ImageDraw.Draw(fr)
    if ghost:
        d.rounded_rectangle((x - 380 * s, y - 300 * s, x + 380 * s, y + 300 * s), int(40 * s), outline=(120, 140, 180), width=6)
        return
    glow(fr, x, y, 1100 * s, (120, 180, 255), 120 * glow_k)
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((x - 380 * s, y - 300 * s, x + 380 * s, y + 300 * s), int(40 * s), fill=(210, 215, 228), outline=(150, 160, 180), width=8)
    d.rounded_rectangle((x - 330 * s, y - 250 * s, x - 40 * s, y + 250 * s), int(24 * s), fill=(180, 186, 200))
    d.rounded_rectangle((x + 10 * s, y - 250 * s, x + 330 * s, y - 20 * s), int(24 * s), fill=(180, 186, 200))
    d.rounded_rectangle((x + 10 * s, y + 20 * s, x + 330 * s, y + 250 * s), int(24 * s), fill=(60, 70, 100))
    b = 0.5 + 0.5 * math.sin(lt * 4)
    d.ellipse((x + 130 * s, y + 100 * s, x + 210 * s, y + 180 * s), fill=lerpc((80, 120, 255), (190, 220, 255), b))
    for i in range(5): d.line([(x - 300 * s, y - 200 * s + i * 90 * s), (x - 70 * s, y - 200 * s + i * 90 * s)], fill=(140, 146, 160), width=6)

def seesaw(fr, lt, x, y, tilt):
    d = ImageDraw.Draw(fr); a = math.radians(tilt)
    d.polygon([(x - 70, y + 220), (x + 70, y + 220), (x, y + 20)], fill=(90, 90, 110))
    L = 440; p1 = (x - math.cos(a) * L, y - math.sin(a) * L); p2 = (x + math.cos(a) * L, y + math.sin(a) * L)
    d.line([p1, p2], fill=(200, 205, 220), width=26)
    return p1, p2

def person_count_row(fr, lt, y, n, s=0.55, k=1.0):
    shown = int(n * k)
    for i in range(shown):
        row = i // 6; col = i % 6
        x = 140 + col * 160 + (row % 2) * 80; yy = y + row * 150
        p = V.cleanroom_worker(lt + i * 0.3, "neutral", "stand", 0.9, seed=i); p = img_scale(p, s)
        fr.alpha_composite(p, (int(x - p.width / 2), int(yy - p.height)))

# ======================= SHORT 1: un chip de 1 centavo =======================
def s1_1(lt, D):
    fr = bg_dusk(lt, D, 600, 1350, 1.22, 1.12); dark(fr, 110)
    k = ease_out(seg(lt, 0, 0.6)); kc = ease_out(seg(lt, 1.0, 1.8))
    s = lerp(2.4, 1.0, k) * lerp(1.0, 0.32, kc)
    glow(fr, 540, 900, 900 * (1 + 0.6 * math.exp(-((lt - 0.4) / 0.25) ** 2)), (90, 200, 255), 160 * k)
    paste_c(fr, chip_img(int(260 * s), 1.4), lerp(540, 760, kc), lerp(900, 1180, kc) + math.sin(lt * 2) * 10, clamp(k * 1.5))
    if kc > 0: paste_c(fr, coin_img(430), lerp(1400, 540, kc), 1380)
    tag(fr, lt, 1.4, 540, 1700, "MENOS DE 1 CENTAVO DE DÓLAR", YEL)
    return fr

def s1_2(lt, D):
    stop = 1.2
    fr = bg_factory(lt, seg(lt, stop, stop + 0.4))
    factory_line(fr, lt, stop_at=stop)
    tag(fr, lt, 0.3, 540, 1650, "OCTUBRE 2025", WHITE)
    if lt > stop + 0.3: tag(fr, lt, stop + 0.3, 540, 1770, "FÁBRICAS DETENIDAS", RED, WHITE)
    return fr

def s1_3(lt, D):
    fr = bg_dusk(lt, D, 560, 1560, 1.0, 1.06); dark(fr, 40)
    d = ImageDraw.Draw(fr); d.rectangle((0, 1380, VW, 1460), fill=(30, 28, 40))
    for i in range(8): d.rectangle((i * 160 - (lt * 300 % 160), 1415, i * 160 + 80 - (lt * 300 % 160), 1425), fill=(220, 210, 160))
    stopk = seg(lt, 1.0, 1.6)
    x = lerp(-300, 380, ease_out(seg(lt, 0, 1.6)))
    tr = truck(lt, 620); paste_c(fr, tr, x, 1300)
    for i in range(3):
        bx = x - 250 + i * 110; ImageDraw.Draw(fr).rounded_rectangle((bx - 45, 1170, bx + 45, 1240), 6, fill=(200, 160, 100), outline=(140, 100, 60), width=4)
    # barrera
    d = ImageDraw.Draw(fr); bxp = 850
    d.rectangle((bxp - 12, 1180, bxp + 12, 1400), fill=(80, 80, 90))
    ang = lerp(-80, 0, ease_out(stopk)); a = math.radians(ang)
    p2 = (bxp - math.cos(a) * 420, 1190 + math.sin(a) * 420)
    for j in range(6):
        q1 = (lerp(bxp, p2[0], j / 6), lerp(1190, p2[1], j / 6)); q2 = (lerp(bxp, p2[0], (j + 1) / 6), lerp(1190, p2[1], (j + 1) / 6))
        d.line([q1, q2], fill=(230, 40, 40) if j % 2 else WHITE, width=30)
    tag(fr, lt, 1.3, 540, 1650, "ENVÍOS FRENADOS", RED, WHITE)
    tag(fr, lt, 0.5, 540, 760, "NEXPERIA", WHITE)
    return fr

def s1_4(lt, D):
    fr = grad(VW, VH, [(0, (8, 10, 26)), (1, (20, 14, 40))])
    to = map_view(fr, (200, 160, 700, 560), VW * 1.05, 980)
    mx, my = to(470, 455); cx, cy = to(430, 260)
    fac = V.factory(True, 0.55); facd = V.factory(False, 0.55)
    paste_c(fr, facd if lt > 0.9 else fac, mx, my - 120)
    pin(fr, lt, 0.3, mx, my, RED)
    if lt > 0.9: big_text(fr, "STOP", my - 120, 70, RED, seg(lt, 0.9, 1.2), mx)
    paste_c(fr, fac, cx, cy - 120);
    if lt > 2.2:
        L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(L).rectangle((cx, cy - 220, cx + 150, cy - 20), fill=(6, 6, 20, 170)); fr.alpha_composite(L)
    pin(fr, lt, 1.8, cx, cy, ORANGE)
    tag(fr, lt, 0.6, 540, 1520, "MÉXICO: DETENIDA", RED, WHITE)
    tag(fr, lt, 2.2, 540, 1650, "CANADÁ: A LA MITAD", ORANGE)
    return fr

def s1_5(lt, D):
    fr = bg_factory(lt, 0.4 * seg(lt, 0.8, 1.2))
    factory_line(fr, lt, speed=60, robot=False)
    man(fr, lt, 300, 1500, 1.25, skin=2, hair=1, shirt=3, mood="surprised" if lt > 0.8 else "neutral", pose="phone")
    man(fr, lt, 800, 1500, 1.15, skin=0, hair=3, shirt=5, mood="worried", pose="stand", coat=True)
    if lt > 0.8:
        paste_c(fr, V.text_img("!", 160, YEL), 300, 640 + math.sin(lt * 8) * 8)
    tag(fr, lt, 0.4, 540, 760, "VOLKSWAGEN", WHITE)
    tag(fr, lt, 1.0, 540, 1680, "PRODUCCIÓN EN RIESGO", RED, WHITE)
    return fr

def s1_6(lt, D):
    fr = bg_dusk(lt, D, 600, 1300, 1.15, 1.2); dark(fr, 120)
    k = ease_out(seg(lt, 0, 0.5))
    paste_c(fr, chip_img(380, 1.2), 300, 900, 0.35 + 0.65 * (1 - seg(lt, 1.2, 1.7)))
    tag(fr, lt, 0.2, 300, 1180, "AVANZADO", (180, 180, 200))
    hk = seg(lt, 1.2, 1.7)
    glow(fr, 780, 960, 500 * hk, (255, 210, 80), 200 * hk)
    paste_c(fr, chip_img(int(lerp(120, 200, hk)), 0.4), 780, 960)
    tag(fr, lt, 0.5, 780, 1180, "SIMPLE", YEL)
    tag(fr, lt, 1.5, 540, 1650, "LOS MÁS SIMPLES Y BARATOS", YEL)
    return fr

def s1_7(lt, D):
    fr = bg_factory(lt, seg(lt, 1.6, 2.0))
    d = ImageDraw.Draw(fr); d.rectangle((0, 1330, VW, 1395), fill=(50, 52, 66))
    c = car_img(820, xray=seg(lt, 0.2, 0.8), nchips=int(60 * seg(lt, 0.4, 1.2)), t=lt)
    paste_c(fr, c, 470, 1220)
    if lt > 1.3: missing_slot(fr, lt, 1.3, 520, 1180, 110)
    # puerta de salida
    d = ImageDraw.Draw(fr); gx = 950
    d.rectangle((gx - 20, 700, gx + 20, 1395), fill=(80, 82, 96))
    gk = seg(lt, 1.8, 2.3); d.rectangle((gx - 120, 700, gx + 120, lerp(700, 1330, gk)), fill=(110, 40, 40) if gk > 0 else (0, 0, 0, 0)) if gk > 0 else None
    tag(fr, lt, 1.9, 540, 1650, "FALTA 1 = NO SALE", RED, WHITE)
    return fr

def s1_8(lt, D):
    fr = bg_dusk(lt, D, 600, 1400, 1.1, 1.18); dark(fr, 80)
    tilt = lerp(-14, 16, ease_in_out(seg(lt, 0.4, 1.6)))
    p1, p2 = seesaw(fr, lt, 540, 1250, tilt)
    paste_c(fr, car_img(360), p1[0] + 40, p1[1] - 80)
    glow(fr, p2[0] - 30, p2[1] - 50, 300, (90, 200, 255), 200)
    paste_c(fr, chip_img(110, 1.0), p2[0] - 30, p2[1] - 50)
    tag(fr, lt, 1.4, 540, 1650, "LA MÁS IMPORTANTE", YEL)
    return fr

def s1_9(lt, D):
    fr = bg_dusk(lt, D, 600, 1450, 1.1, 1.2); dark(fr, 60)
    man(fr, lt, 420, 1560, 1.45, skin=1, hair=2, shirt=1, mood="surprised", pose="shrug")
    glow(fr, 760, 1050, 380, (90, 200, 255), 200); paste_c(fr, chip_img(130, 1.0), 760, 1050 + math.sin(lt * 3) * 12)
    big_text(fr, "?", 760, 300, YEL, seg(lt, 0.2, 0.6), 780)
    tag(fr, lt, 0.6, 540, 1700, "¿LO SABÍAS?", YEL)
    return fr

# ======================= SHORT 2: 1.400 chips en tu carro =======================
def s2_1(lt, D):
    fr = bg_dusk(lt, D, 560, 1560, 1.0, 1.05); dark(fr, 30)
    xr = seg(lt, 0.3, 0.9); n = int(70 * seg(lt, 0.6, 3.0))
    c = car_img(980, xray=xr, nchips=n, t=lt); paste_c(fr, c, 540 + math.sin(lt) * 6, 1180)
    counter(fr, lt, 0.6, 3.4, 1400, 1600, "{:,}", " CHIPS", 110, CYAN, label="EN UN SOLO CARRO")
    return fr

def s2_2(lt, D):
    fr = bg_room((30, 28, 44), (20, 18, 26), (255, 160, 90))
    heat = seg(lt, 0.4, 1.0)
    wheel_brake(fr, lt, 540, 1050, 340, heat)
    chip_on(fr, 860, 640, 70); link_line(fr, (860, 640), (760, 900), lt)
    tag(fr, lt, 0.3, 540, 1600, "FRENOS", RED, WHITE)
    return fr

def s2_3(lt, D):
    fr = bg_room((40, 36, 58), (24, 22, 30), (200, 220, 255))
    steering(fr, lt, 540, 1050, seg(lt, 0.3, 0.7))
    chip_on(fr, 880, 650, 70); link_line(fr, (880, 650), (680, 920), lt)
    tag(fr, lt, 0.4, 540, 1600, "AIRBAG", ORANGE)
    return fr

def s2_4(lt, D):
    fr = bg_dusk(lt, D, 560, 1450, 1.15, 1.2); dark(fr, 50)
    window_scene(fr, lt, 540, 960, ease_in_out(seg(lt, 0.2, 1.1)))
    chip_on(fr, 880, 1300, 70); link_line(fr, (880, 1300), (760, 1130), lt)
    tag(fr, lt, 0.3, 540, 1620, "VENTANAS", CYAN)
    return fr

def s2_5(lt, D):
    fr = bg_room((34, 30, 46), (22, 20, 28), (255, 150, 70))
    engine_block(fr, lt, 540, 1060, seg(lt, 0.1, 0.4))
    chip_on(fr, 880, 620, 70); link_line(fr, (880, 620), (760, 820), lt)
    tag(fr, lt, 0.2, 540, 1600, "MOTOR", GREEN)
    return fr

def s2_6(lt, D):
    fr = bg_dusk(lt, D, 560, 1560, 1.0, 1.04); dark(fr, 40)
    d = ImageDraw.Draw(fr); d.rectangle((0, 1300, VW, 1400), fill=(30, 28, 40))
    for i in range(8): d.rectangle((i * 160 - (lt * 400 % 160), 1345, i * 160 + 80 - (lt * 400 % 160), 1355), fill=(220, 210, 160))
    c = car_img(900, xray=0.35, nchips=40, t=lt)
    paste_c(fr, c, 540, 1180 + math.sin(lt * 9) * 3)
    glow(fr, 540 + 450, 1190, 500, (255, 240, 200), 160)
    phase = int(lt / max(D / 3, 0.1))
    labels = ["FRENAS", "SUBES EL VIDRIO", "ARRANCAS"]
    tag(fr, lt, 0.2, 540, 1620, labels[min(2, phase)], [RED, CYAN, GREEN][min(2, phase)], WHITE if phase == 0 else (20, 18, 30))
    return fr

def s2_7(lt, D):
    fr = bg_dusk(lt, D, 600, 1350, 1.12, 1.18); dark(fr, 110)
    items = [("TARJETA", None), ("PASAPORTE", V.draw_passport), ("LAVADORA", V.draw_washer), ("SEMÁFORO", V.draw_light)]
    span = max(D - 0.6, 1.0)
    for i, (txt, fn) in enumerate(items):
        t0 = 0.2 + i * span / 4; k = seg(lt, t0, t0 + 0.4)
        if k <= 0: continue
        x = 300 + (i % 2) * 480; y = 780 + (i // 2) * 560
        if txt == "TARJETA":
            im = Image.new("RGBA", (300, 350), (0, 0, 0, 0)); im.alpha_composite(V.bank_card(300, 0.8), (0, 60))
            ImageDraw.Draw(im).text((150 - F(34, "ExtraBold").getlength(txt) / 2, 300), txt, font=F(34, "ExtraBold"), fill=WHITE)
        else:
            im = V.icon_box(txt, CYAN, 300, draw=fn)
        paste_c(fr, img_scale(im, ease_back(k)), x, y)
    return fr

def s2_8(lt, D):
    fr = bg_dusk(lt, D, 560, 1500, 1.12, 1.16); dark(fr, 90)
    house_cut(fr, lt, seg(lt, 0.2, 2.2))
    man(fr, lt, 640, 1520, 0.62, skin=2, hair=4, shirt=0, mood="neutral", pose="phone")
    tag(fr, lt, 1.6, 540, 1680, "RODEADO DE CHIPS", CYAN)
    return fr

def s2_9(lt, D):
    fr = bg_dusk(lt, D, 560, 1500, 1.16, 1.22); dark(fr, 100)
    house_cut(fr, lt, 1.0)
    big_text(fr, "?", 680, 380, YEL, seg(lt, 0.1, 0.5))
    tag(fr, lt, 0.4, 540, 1680, "¿CUÁNTOS HAY EN TU CASA?", YEL)
    return fr

# ======================= SHORT 3: camionetas desde el espacio =======================
_LOT2 = None
def lot_img():
    global _LOT2
    if _LOT2 is None:
        r = random.Random(3); W_, H_ = 2400, 3400
        im = grad(W_, H_, [(0, (60, 70, 50)), (1, (46, 54, 40))]); d = ImageDraw.Draw(im)
        d.ellipse((150, 300, W_ - 150, H_ - 300), fill=(52, 50, 58)); d.ellipse((260, 420, W_ - 260, H_ - 420), outline=(220, 220, 200), width=8)
        d.ellipse((520, 760, W_ - 520, H_ - 760), fill=(60, 74, 52))
        cols = [(225, 225, 232), (40, 40, 50), (150, 30, 40), (60, 80, 140), (190, 190, 200), (110, 110, 120)]
        for y in range(330, H_ - 330, 62):
            for x in range(180, W_ - 180, 40):
                cx, cy = (x - W_ / 2) / (W_ / 2 - 150), (y - H_ / 2) / (H_ / 2 - 300)
                ix, iy = (x - W_ / 2) / (W_ / 2 - 560), (y - H_ / 2) / (H_ / 2 - 800)
                if cx * cx + cy * cy < 1 and (ix * ix + iy * iy > 1 or r.random() < 0.6):
                    d.rounded_rectangle((x, y, x + 28, y + 52), 6, fill=r.choice(cols)); d.rectangle((x + 5, y + 8, x + 23, y + 22), fill=(20, 26, 40))
        _LOT2 = im
    return _LOT2

def s3_1(lt, D):
    k = ease_in_out(seg(lt, 0.0, D))
    if lt < 1.2:
        fr = bg_space(lt)
        from kit_parts import satellite
        paste_c(fr, img_scale(satellite(lt), 1.3), 540 + lt * 40, 700)
        glow(fr, 540, 1500, 300, (255, 255, 255), 120)
        return fr
    zz = lerp(0.6, 1.0, ease_out(seg(lt, 1.2, D)))
    L = lot_img(); cw, ch = VW / zz, VH / zz; cx, cy = L.width / 2, L.height / 2
    fr = L.resize((VW, VH), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    if lt < 1.5: fr.alpha_composite(Image.new("RGBA", (VW, VH), (255, 255, 255, int(255 * (1 - seg(lt, 1.2, 1.5))))))
    tag(fr, lt, 1.5, 540, 1680, "VISTAS DESDE EL ESPACIO", WHITE)
    return fr

def s3_2(lt, D):
    zz = lerp(1.0, 1.8, ease_in_out(seg(lt, 0, D)))
    L = lot_img(); cw, ch = VW / zz, VH / zz; cx, cy = L.width / 2, L.height * 0.3
    fr = L.resize((VW, VH), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    dark(fr, 40)
    tag(fr, lt, 0.4, 540, 1500, "KENTUCKY, 2021", WHITE)
    tag(fr, lt, 2.5, 540, 1640, "DECENAS DE MILES A MEDIO ARMAR", YEL)
    return fr

def s3_3(lt, D):
    fr = bg_dusk(lt, D, 560, 1560, 1.0, 1.05); dark(fr, 40)
    xr = seg(lt, 0.6, 1.2)
    pk = pickup_img(940, xray=xr); paste_c(fr, pk, 540, 1200)
    if xr > 0:
        L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L); r = random.Random(6)
        for i in range(40):
            x = 120 + r.random() * 840; y = 1060 + r.random() * 220
            dl.rectangle((x - 6, y - 6, x + 6, y + 6), fill=(120, 230, 255, int(220 * xr)))
        fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(5))); fr.alpha_composite(L)
    if lt > 1.6: missing_slot(fr, lt, 1.6, 700, 1120, 120)
    tag(fr, lt, 1.9, 540, 1650, "FALTAN LOS CHIPS", RED, WHITE)
    return fr

def s3_4(lt, D):
    fr = bg_dusk(lt, D, 600, 1350, 1.15, 1.2); dark(fr, 120)
    counter(fr, lt, 0.4, 3.6, 7700000, 760, "{:,}", "", 130, YEL, label="VEHÍCULOS SIN FABRICAR")
    counter(fr, lt, 4.4, 7.4, 210000, 1180, "US$ {:,}", "", 110, RED, label="MILLONES EN VENTAS PERDIDAS")
    tag(fr, lt, 0.2, 540, 1650, "2021: TODA LA INDUSTRIA", WHITE)
    return fr

def s3_5(lt, D):
    fr = bg_room((40, 34, 52), (30, 26, 34), (255, 210, 170))
    finger(fr, lt, 540, 820, seg(lt, 0.2, 0.6))
    tag(fr, lt, 0.6, 540, 1650, "MÁS PEQUEÑO QUE UNA UÑA", YEL)
    return fr

def s3_6(lt, D):
    fr = bg_dusk(lt, D, 560, 1560, 1.0, 1.05); dark(fr, 70)
    paste_c(fr, pickup_img(900, dust=0.6), 540, 1220)
    x = lerp(-150, 1200, seg(lt, 0, D))
    man(fr, lt, x, 1500, 0.95, skin=4, hair=2, shirt=4, mood="sad", walk=lt * 6)
    tag(fr, lt, 1.2, 540, 1680, "METAL PARQUEADO", (180, 180, 200))
    return fr

def s3_7(lt, D):
    fr = bg_room((36, 40, 64), (28, 26, 36), (255, 220, 170))
    man(fr, lt, 360, 1540, 1.4, skin=2, hair=1, shirt=2, mood="sad", pose="stand")
    n = 1 + int(seg(lt, 0.2, max(D - 0.4, 0.3)) * 8)
    paste_c(fr, V.calendar(lt, n, "MESES", 320, RED), 770, 900)
    tag(fr, lt, 0.5, 540, 1700, "¿ESPERASTE MESES?", YEL)
    return fr

# ======================= SHORT 5: tarjeta 8 semanas =======================
def s5_1(lt, D):
    fr = bg_dusk(lt, D, 600, 1350, 1.2, 1.12); dark(fr, 110)
    k = ease_out(seg(lt, 0, 0.5))
    glow(fr, 540, 820, 900 * (1 + 0.5 * math.exp(-((lt - 0.3) / 0.25) ** 2)), (90, 140, 255), 150 * k)
    paste_c(fr, img_scale(V.bank_card(520, 0.8), lerp(1.6, 1.0, k)), 540, 820)
    n = 1 + int(seg(lt, 0.6, 2.4) * 7)
    paste_c(fr, V.calendar(lt, n, "SEMANAS", 300, RED), 540, 1330)
    tag(fr, lt, 2.0, 540, 1720, "8 SEMANAS DE ESPERA", RED, WHITE)
    return fr

def s5_2(lt, D):
    fr = bg_room((30, 30, 50), (22, 22, 30), (150, 180, 255))
    xr = seg(lt, 0.4, 1.0)
    card = V.bank_card(700, 1.2 * xr); paste_c(fr, card, 540, 960)
    glow(fr, 540 - 700 * 0.28, 960 - 700 * 0.035, 400 * xr, (255, 220, 80), 220 * xr)
    tag(fr, lt, 0.2, 540, 560, "2023", WHITE)
    tag(fr, lt, 1.2, 540, 1500, "CADA TARJETA = 1 CHIP", YEL)
    return fr

def s5_3(lt, D):
    fr = bg_factory(lt)
    d = ImageDraw.Draw(fr); d.rounded_rectangle((220, 900, 860, 1340), 30, fill=(90, 96, 120), outline=(150, 156, 180), width=8)
    d.rectangle((300, 980, 780, 1080), fill=(20, 24, 36))
    for i in range(6):
        p = (lt * 0.9 + i / 6) % 1
        y = 1340 + p * 300; a = int(255 * (1 - p))
        c = V.bank_card(220); c = c.convert("L").convert("RGBA") if True else c
        c.putalpha(c.getchannel("A").point(lambda v: min(v, a)))
        fr.alpha_composite(c, (int(430 + math.sin(i) * 60), int(y)))
    counter(fr, lt, 0.4, 3.6, 1000, 640, "{:,}", " MILLONES", 110, YEL, label="DE TARJETAS EN RIESGO")
    tag(fr, lt, 2.4, 540, 1760, "SIN EMITIR", (180, 180, 200))
    return fr

def s5_4(lt, D):
    fr = bg_room((50, 40, 60), (40, 32, 38), (255, 200, 150))
    d = ImageDraw.Draw(fr); d.rectangle((0, 1250, VW, 1300), fill=(100, 70, 50))
    state = "wait" if lt < 1.4 else "bad"
    paste_c(fr, img_scale(pos_terminal(lt, state), 0.8), 780, 1020)
    if state == "bad": glow(fr, 780, 960, 500, (255, 50, 40), 180 * (0.5 + 0.5 * math.sin(lt * 10)))
    man(fr, lt, 340, 1600, 1.45, skin=3, hair=1, shirt=3, mood="sad" if lt > 1.5 else "neutral", pose="stand", card=True)
    tag(fr, lt, 1.6, 540, 1720, "TARJETA VENCIDA", RED, WHITE)
    return fr

def s5_5(lt, D):
    fr = bg_room((36, 50, 60), (30, 34, 36), (200, 255, 210))
    man(fr, lt, 330, 1600, 1.45, skin=1, hair=0, shirt=1, mood="happy", pose="stand")
    k1 = seg(lt, 0.3, 0.7); k2 = seg(lt, 0.8, 1.2)
    paste_c(fr, img_scale(cash(300), ease_back(k1)), 760, 880)
    paste_c(fr, img_scale(V.bank_card(320), ease_back(k2)), 760, 1180)
    tag(fr, lt, 1.2, 540, 1700, "PLAN B", GREEN)
    return fr

def s5_6(lt, D):
    fr = bg_dusk(lt, D, 600, 1400, 1.12, 1.18); dark(fr, 90)
    d = ImageDraw.Draw(fr); d.rounded_rectangle((240, 820, 840, 1260), 50, fill=(90, 60, 40), outline=(60, 40, 26), width=10)
    paste_c(fr, V.bank_card(360), 540, 860); paste_c(fr, cash(300), 600, 800)
    d = ImageDraw.Draw(fr); d.rounded_rectangle((240, 900, 840, 1260), 50, fill=(110, 74, 50))
    big_text(fr, "?", 600, 260, YEL, seg(lt, 0.1, 0.5))
    tag(fr, lt, 0.3, 540, 1600, "¿TIENES UNA?", YEL)
    return fr

# ======================= SHORT 6: incendio en Japón =======================
def s6_1(lt, D):
    fr = bg_dusk(lt, D, 600, 1450, 1.15, 1.08); dark(fr, 70)
    f = V.factory(True, 1.5); paste_c(fr, f, 540, 1210)
    fk = seg(lt, 0.0, 0.5)
    smoke(fr, lt, 560, 1000, 500, fk); fire(fr, lt, 560, 1150, 420, fk)
    tag(fr, lt, 0.5, 540, 1650, "INCENDIO EN JAPÓN", RED, WHITE)
    return fr

def s6_2(lt, D):
    fr = bg_factory(lt, 0.6)
    fire(fr, lt, 540, 1450, 700, 1.0); smoke(fr, lt, 540, 1100, 700, 0.8)
    tag(fr, lt, 0.4, 540, 640, "MARZO 2021 · RENESAS", WHITE)
    k = seg(lt, 2.4, 3.6)
    if k > 0:
        L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        dl.ellipse((340, 860, 740, 1260), fill=(40, 44, 60, 230)); dl.pieslice((340, 860, 740, 1260), -90, -90 + 108 * ease_out(k), fill=YEL + (255,))
        fr.alpha_composite(L); big_text(fr, "30 %", 1060, 110, WHITE, k)
    tag(fr, lt, 3.4, 540, 1500, "DE LOS CHIPS PARA CARROS", YEL)
    return fr

def s6_3(lt, D):
    fr = bg_dusk(lt, D, 560, 1560, 1.0, 1.04); dark(fr, 40)
    c = car_img(980, xray=1.0, t=lt); paste_c(fr, c, 540, 1180)
    glow(fr, 540 - 980 * 0.28, 1260, 320, (255, 80, 60), 230 * seg(lt, 0.3, 0.6)); tag(fr, lt, 0.4, 260, 1450, "FRENOS", RED, WHITE)
    glow(fr, 540 + 980 * 0.34, 1180, 320, (90, 230, 140), 230 * seg(lt, 1.0, 1.3)); tag(fr, lt, 1.1, 800, 1450, "MOTOR", GREEN)
    return fr

def s6_4(lt, D):
    fr = bg_factory(lt)
    person_count_row(fr, lt, 1100, 24, 0.55, seg(lt, 0.2, 2.6))
    counter(fr, lt, 0.2, 3.0, 1600, 1550, "{:,}", "", 140, YEL, label="TRABAJADORES AL DÍA")
    return fr

def s6_5(lt, D):
    fr = grad(VW, VH, [(0, (8, 10, 26)), (1, (20, 14, 40))])
    to = map_view(fr, (200, 150, 1800, 900), VW * 1.0, 960)
    jx, jy = to(1700, 330)
    pr = (lt * 0.8) % 1
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    for q in (pr, (pr + 0.5) % 1):
        r = q * 900; dl.ellipse((jx - r, jy - r, jx + r, jy + r), outline=(255, 90, 60, int(220 * (1 - q))), width=8)
    fr.alpha_composite(L)
    pin(fr, lt, 0.1, jx, jy, RED)
    for i, (mx, my) in enumerate([(430, 330), (470, 455), (960, 290), (1300, 330), (600, 650)]):
        x, y = to(mx, my); t0 = 0.8 + i * 0.4
        f = V.factory(lt < t0, 0.22); paste_c(fr, f, x, y)
    tag(fr, lt, 0.4, jx - 120, jy + 120, "JAPÓN", RED, WHITE)
    tag(fr, lt, 2.2, 540, 1650, "SE SINTIÓ EN OTROS PAÍSES", YEL)
    return fr

def s6_6(lt, D):
    fr = bg_dusk(lt, D, 600, 1400, 1.12, 1.18); dark(fr, 100)
    chain(fr, lt, 960, seg(lt, 0.5, 1.0))
    big_text(fr, "?", 600, 260, YEL, seg(lt, 0.6, 1.0))
    tag(fr, lt, 0.8, 540, 1600, "¿TAN FRÁGIL?", YEL)
    return fr

# ======================= SHORT 7: la máquina de 3 aviones =======================
def s7_1(lt, D):
    fr = bg_dusk(lt, D, 600, 1250, 1.2, 1.1); dark(fr, 50)
    k = ease_out(seg(lt, 0, 0.6))
    big_machine(fr, lt, 540, 1200, lerp(1.3, 0.85, k))
    for i in range(3):
        t0 = 0.8 + i * 0.5; x = lerp(1400, -500, seg(lt, t0, t0 + 3.2))
        if lt > t0: paste_c(fr, plane(lt, 520), x, 520 + i * 150)
    tag(fr, lt, 1.0, 540, 1700, "3 AVIONES PARA MOVERLA", YEL)
    return fr

def s7_2(lt, D):
    fr = bg_dusk(lt, D, 560, 1500, 1.08, 1.14); dark(fr, 40)
    d = ImageDraw.Draw(fr); d.rectangle((0, 1380, VW, VH), fill=(26, 34, 30))
    for i, x in enumerate((140, 900)): windmill(fr, lt + i, x, 1380, 0.9)
    for i in range(6):
        x = 260 + i * 100; h = 100 + (i * 37) % 80
        d.rectangle((x, 1380 - h, x + 80, 1380), fill=(40, 34, 50)); d.polygon([(x - 6, 1380 - h), (x + 40, 1380 - h - 50), (x + 86, 1380 - h)], fill=(40, 34, 50))
        d.rectangle((x + 25, 1380 - h + 30, x + 55, 1380 - h + 60), fill=(255, 210, 140))
    f = V.factory(True, 0.8); paste_c(fr, f, 540, 1230)
    pin(fr, lt, 0.4, 540, 1050, CYAN)
    tag(fr, lt, 0.6, 540, 680, "HOLANDA", WHITE)
    tag(fr, lt, 1.8, 540, 1650, "ASML: UNA SOLA EMPRESA", CYAN)
    return fr

def s7_3(lt, D):
    fr = bg_dusk(lt, D, 600, 1450, 1.12, 1.18); dark(fr, 90)
    txt = "Cada máquina tiene unas cien mil piezas, y trasladarla exige tres aviones de carga, cuarenta contenedores y veinte camiones."
    du = json.load(open("/home/claude/v03s/lines7.json"))[2][1]
    tp = lambda w: du * txt.index(w) / len(txt)
    t_av, t_co, t_ca = tp("tres aviones"), tp("cuarenta"), tp("veinte")
    if lt < t_av:
        big_machine(fr, lt, 540, 1000, 0.8)
        r = random.Random(5); k = seg(lt, 0.3, t_av)
        for i in range(60):
            a = r.uniform(0, 6.28); dd = r.uniform(200, 520) * k
            x, y = 540 + math.cos(a) * dd, 1000 + math.sin(a) * dd
            ImageDraw.Draw(fr).rectangle((x - 8, y - 8, x + 8, y + 8), fill=(200, 205, 220))
        counter(fr, lt, 0.2, 1.6, 100000, 1550, "{:,}", "", 130, YEL, label="PIEZAS")
    elif lt < t_co:
        l2 = lt - t_av
        for i in range(3): paste_c(fr, plane(lt, 520), lerp(1300, 380, ease_out(seg(l2, i * 0.2, i * 0.2 + 0.9))), 700 + i * 220)
        big_text(fr, "3 AVIONES", 1550, 120, YEL, seg(l2, 0.0, 0.3))
    elif lt < t_ca:
        l3 = lt - t_co; n = int(40 * ease_out(seg(l3, 0.0, max(t_ca - t_co - 0.2, 0.4))))
        cols = [(200, 60, 50), (60, 120, 200), (230, 170, 40), (60, 160, 90)]
        for i in range(n):
            x = 180 + (i % 5) * 180; y = 1350 - (i // 5) * 85
            paste_c(fr, V.container_box(cols[i % 4], 170), x, y)
        big_text(fr, "40 CONTENEDORES", 560, 100, YEL, seg(l3, 0.0, 0.3))
    else:
        l4 = lt - t_ca
        for i in range(4):
            paste_c(fr, truck(lt, 480), lerp(1400, 300, ease_out(seg(l4, i * 0.15, i * 0.15 + 0.7))), 900 + i * 190)
        big_text(fr, "20 CAMIONES", 560, 110, YEL, seg(l4, 0.0, 0.3))
    return fr

def s7_4(lt, D):
    fr = grad(VW, VH, [(0, (8, 10, 26)), (1, (20, 14, 40))])
    to = map_view(fr, (200, 150, 1800, 900), VW * 1.0, 960)
    for i, (mx, my) in enumerate([(430, 330), (1300, 330), (600, 650), (1000, 560), (1580, 760)]):
        x, y = to(mx, my); k = seg(lt, 0.2 + i * 0.15, 0.5 + i * 0.15)
        ImageDraw.Draw(fr).ellipse((x - 18, y - 18, x + 18, y + 18), outline=(120, 130, 160, int(255 * k)), width=5)
    nx, ny = to(985, 265); pin(fr, lt, 0.2, nx, ny, CYAN)
    big_text(fr, "SOLO 1", 1350, 140, CYAN, seg(lt, 1.0, 1.4))
    tag(fr, lt, 1.4, 540, 1650, "NO HAY OTRA EMPRESA", YEL)
    return fr

def s7_5(lt, D):
    fr = bg_factory(lt)
    big_machine(fr, lt, 540, 1050, 0.8, ghost=True)
    big_text(fr, "?", 1050, 220, (150, 160, 190), 1.0)
    man(fr, lt, 860, 1520, 1.1, skin=0, hair=2, shirt=5, mood="sad", pose="stand", coat=True)
    paste_c(fr, V.calendar(lt, "?", "ESPERA", 260, RED), 220, 1350 + math.sin(lt * 3) * 8)
    tag(fr, lt, 1.0, 540, 1700, "NO SE REEMPLAZA RÁPIDO", RED, WHITE)
    return fr

def s7_6(lt, D):
    fr = bg_factory(lt)
    big_machine(fr, lt, 540, 900, 1.05)
    for i, x in enumerate((240, 540, 840)):
        man(fr, lt, x, 1560, 0.75, skin=i, hair=i + 1, shirt=i + 2, mood="surprised", pose="stand", coat=True)
    big_text(fr, "?", 900, 200, YEL, seg(lt, 0.3, 0.7), 900)
    tag(fr, lt, 0.5, 540, 1720, "¿TE LO IMAGINABAS?", YEL)
    return fr

# ======================= SHORT 4: carro sin calefacción =======================
def seat(fr, lt, x, y, s=1.0, heat=0.0, crossed=0.0):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((x - 170 * s, y - 420 * s, x + 130 * s, y + 40 * s), int(70 * s), fill=(60, 40, 36), outline=(90, 64, 56), width=8)
    d.rounded_rectangle((x - 210 * s, y + 20 * s, x + 260 * s, y + 200 * s), int(60 * s), fill=(70, 48, 42), outline=(96, 70, 60), width=8)
    d.rounded_rectangle((x - 110 * s, y - 520 * s, x + 70 * s, y - 400 * s), int(40 * s), fill=(60, 40, 36))
    if heat > 0:
        L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        for j in range(3):
            xb = x - 80 * s + j * 80 * s
            pts = [(xb + math.sin(lt * 5 + yy * 0.04 + j) * 16, y - 120 * s - yy) for yy in range(0, 260, 10)]
            dl.line(pts, fill=(255, 140, 60, int(220 * heat)), width=12)
        fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(3))); fr.alpha_composite(L)
    if crossed > 0:
        k = ease_out(crossed); c = (255, 60, 50, 255)
        L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        r = 230 * s; cx, cy = x, y - 250 * s
        dl.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c, width=22)
        dl.line([(cx - r * 0.7, cy - r * 0.7), (cx - r * 0.7 + 1.4 * r * k, cy - r * 0.7 + 1.4 * r * k)], fill=c, width=22)
        fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(8))); fr.alpha_composite(L)

def s4_1(lt, D):
    fr = bg_room((34, 30, 48), (22, 20, 28), (255, 170, 110))
    seat(fr, lt, 540, 1200, 1.15, heat=1 - seg(lt, 0.8, 1.2), crossed=seg(lt, 0.9, 1.4))
    tag(fr, lt, 1.2, 540, 1650, "SIN ASIENTOS CON CALEFACCIÓN", RED, WHITE)
    return fr

def s4_2(lt, D):
    fr = bg_factory(lt)
    factory_line(fr, lt, speed=90, robot=True)
    d = ImageDraw.Draw(fr)
    k = seg(lt, 1.6, 2.4)
    d.rounded_rectangle((300, 700, 780, 960), 30, fill=(30, 32, 44), outline=(120, 130, 160), width=6)
    for i, lab in enumerate(["A/C", "RADIO", "CALOR"]):
        x = 380 + i * 160; a = 1 - k if lab == "CALOR" else 1
        L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        dl.ellipse((x - 55, 770, x + 55, 880), fill=(70, 74, 92, int(255 * a)), outline=(255, 140, 60, int(255 * a)) if lab == "CALOR" else (140, 150, 170, 255), width=5)
        f = F(26, "ExtraBold"); dl.text((x - f.getlength(lab) / 2, 812), lab, font=f, fill=(255, 255, 255, int(255 * a)))
        fr.alpha_composite(L)
    if k > 0.5: missing_slot(fr, lt, 2.0, 700, 825, 110)
    tag(fr, lt, 0.4, 540, 560, "2021 · GENERAL MOTORS", WHITE)
    tag(fr, lt, 2.6, 540, 1650, "PARA AHORRAR CHIPS", YEL)
    return fr

def s4_3(lt, D):
    fr = bg_dusk(lt, D, 560, 1560, 1.0, 1.04); dark(fr, 60)
    d = ImageDraw.Draw(fr); d.rectangle((0, 1300, VW, 1400), fill=(30, 28, 40))
    sp = 400 * (1 - seg(lt, 1.2, 2.4))
    off = (lt * sp) % 160
    for i in range(8): d.rectangle((i * 160 - off, 1345, i * 160 + 80 - off, 1355), fill=(220, 210, 160))
    paste_c(fr, car_img(900, t=lt), 540, 1180)
    if lt > 1.0:
        b = 0.5 + 0.5 * math.sin(lt * 9)
        glow(fr, 540 + 380, 1190, 300, (255, 170, 40), 230 * b); glow(fr, 540 - 430, 1205, 300, (255, 170, 40), 230 * b)
    man(fr, lt, 860, 1560, 0.8, skin=1, hair=3, shirt=1, mood="surprised", pose="phone") if lt > 2.4 else None
    tag(fr, lt, 1.4, 540, 1650, "FALLA: CAJA DE CAMBIOS", ORANGE)
    return fr

def s4_4(lt, D):
    fr = bg_room((40, 44, 54), (30, 30, 34), (255, 230, 190))
    d = ImageDraw.Draw(fr)
    d.rectangle((150, 640, 180, 1500), fill=(230, 180, 40)); d.rectangle((900, 640, 930, 1500), fill=(230, 180, 40))
    d.rectangle((150, 900, 930, 930), fill=(200, 160, 40))
    paste_c(fr, car_img(700), 540, 820)
    man(fr, lt, 330, 1520, 1.05, skin=4, hair=0, shirt=6, mood="worried", pose="shrug")
    man(fr, lt, 760, 1520, 1.0, skin=2, hair=1, shirt=1, mood="sad", pose="stand")
    tag(fr, lt, 1.2, 540, 1640, "OPCIÓN 1: TRANSMISIÓN NUEVA", WHITE)
    tag(fr, lt, 3.4, 540, 1770, "OPCIÓN 2: ESPERAR 6 A 10 MESES", RED, WHITE)
    return fr

def s4_5(lt, D):
    fr = bg_dusk(lt, D, 600, 1450, 1.1, 1.16); dark(fr, 100)
    paste_c(fr, car_img(900, xray=1.0, nchips=1, t=lt), 540, 1250)
    k = ease_out(seg(lt, 0.1, 0.6))
    glow(fr, 540, 820, 700 * k, (90, 200, 255), 220)
    paste_c(fr, chip_img(int(240 * k) + 1, 1.2), 540, 820)
    tag(fr, lt, 0.6, 540, 1650, "UN CHIP DECIDÍA", CYAN)
    return fr

def s4_6(lt, D):
    fr = bg_room((36, 40, 64), (28, 26, 36), (255, 220, 170))
    man(fr, lt, 540, 1560, 1.4, skin=2, hair=1, shirt=2, mood="worried", pose="shrug")
    big_text(fr, "?", 640, 260, YEL, seg(lt, 0.1, 0.4), 760)
    tag(fr, lt, 0.2, 540, 1700, "¿TÚ QUÉ HABRÍAS HECHO?", YEL)
    return fr

SHORTS = {
    1: ([s1_1, s1_2, s1_3, s1_4, s1_5, s1_6, s1_7, s1_8, s1_9], 0.0, "V03S1_chip_un_centavo_cine.mp4"),
    2: ([s2_1, s2_2, s2_3, s2_4, s2_5, s2_6, s2_7, s2_8, s2_9], 45.0, "V03S2_1400_chips_carro_cine.mp4"),
    3: ([s3_1, s3_2, s3_3, s3_4, s3_5, s3_6, s3_7], 90.0, "V03S3_camionetas_espacio_cine.mp4"),
    4: ([s4_1, s4_2, s4_3, s4_4, s4_5, s4_6], 135.0, "V03S4_carro_sin_calefaccion_cine.mp4"),
    5: ([s5_1, s5_2, s5_3, s5_4, s5_5, s5_6], 180.0, "V03S5_tarjeta_8_semanas_cine.mp4"),
    6: ([s6_1, s6_2, s6_3, s6_4, s6_5, s6_6], 225.0, "V03S6_incendio_japon_cine.mp4"),
    7: ([s7_1, s7_2, s7_3, s7_4, s7_5, s7_6], 270.0, "V03S7_maquina_3_aviones_cine.mp4"),
}

if __name__ == "__main__":
    n = int(sys.argv[1]); scenes, mo, name = SHORTS[n]
    sh = Short(n, scenes, mo)
    if len(sys.argv) > 2:
        sh.render(None, frames=[float(x) for x in sys.argv[2:]])
    else:
        os.makedirs("/home/claude/v03s/out", exist_ok=True)
        sh.render("/home/claude/v03s/out/" + name)
