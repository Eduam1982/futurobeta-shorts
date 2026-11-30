"""Demo vertical 15 s sin audio: Short a pantalla completa, gancho fuerte, personajes y objetos interactuando.
Tema: ¿El SOL puede apagar internet? (Parte 6)."""
import math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import F, text_img, chip, globe, clamp, ease_out, ease_in_out, ease_back, wrap
from engine import YEL, RED, CYAN, WHITE, GREY, GREEN, ORANGE, NAVY, NAVY2
from characters import person, host

VW, VH, FPS, DUR = 1080, 1920, 30, 15.0
rnd = random.Random(3)

# ---------------- utilidades ----------------
def paste(fr, im, cx, cy, alpha=1.0, sc=1.0, rot=0):
    if sc != 1.0:
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
    if rot:
        im = im.rotate(rot, Image.BILINEAR, expand=True)
    if alpha < 0.99:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def paste_base(fr, im, cx, by):
    """pega con la base (pies) en by"""
    fr.alpha_composite(im, (int(cx - im.width / 2), int(by - im.height)))

def cam(fr, z=1.0, ox=0, oy=0):
    if z <= 1.001 and not ox and not oy: return fr
    z = max(z, 1.02)
    cw, ch = VW / z, VH / z
    x0 = min(max((VW - cw) / 2 + ox, 0), VW - cw); y0 = min(max((VH - ch) / 2 + oy, 0), VH - ch)
    return fr.resize((VW, VH), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))

def shake(t, t0, dur=0.45, amp=26):
    k = (t - t0) / dur
    if not 0 <= k <= 1: return 0, 0
    a = amp * (1 - k)
    return a * math.sin(t * 91), a * math.cos(t * 73)

def radial(size, col, a0=255, power=2.0):
    yy, xx = np.mgrid[0:size, 0:size]
    r = np.sqrt((xx - size / 2) ** 2 + (yy - size / 2) ** 2) / (size / 2)
    a = np.clip(1 - r, 0, 1) ** power * a0
    arr = np.zeros((size, size, 4), np.uint8); arr[..., :3] = col; arr[..., 3] = a.astype(np.uint8)
    return Image.fromarray(arr)

STARS = [(rnd.uniform(0, VW), rnd.uniform(0, VH), rnd.uniform(1, 3.2), rnd.uniform(0, 6.28)) for _ in range(170)]
def space_bg(t):
    fr = Image.new("RGBA", (VW, VH), (5, 8, 22, 255)); d = ImageDraw.Draw(fr)
    for x, y, r, ph in STARS:
        b = int(150 + 100 * math.sin(t * 2.2 + ph))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(b, b, min(255, b + 30)))
    return fr

# ---------------- sol ----------------
SUN_GLOW = radial(1500, (255, 150, 30), 200, 1.6)
def sun_img(t, size=760, angry=0.0):
    S = size
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pul = 1 + 0.02 * math.sin(t * 6) + angry * 0.03 * math.sin(t * 23)
    r = S * 0.36 * pul
    c = S / 2
    for i in range(14):  # bandas de color
        k = i / 13
        rr = r * (1 - k * 0.75)
        col = (255, int(120 + 110 * k), int(20 + 90 * k))
        d.ellipse((c - rr, c - rr, c + rr, c + rr), fill=col)
    rg = random.Random(int(t * 8))
    for i in range(22):  # manchas / granulado
        a = rg.uniform(0, 6.28); dd = rg.uniform(0, r * 0.85); s = rg.uniform(6, 22)
        x, y = c + dd * math.cos(a), c + dd * math.sin(a)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 235, 140, 120))
    for i in range(7):  # protuberancias (arcos en el borde)
        a = t * 0.35 + i * 0.9
        h = (0.10 + 0.07 * math.sin(t * 3 + i)) * S * (1 + angry * 0.8)
        x, y = c + r * math.cos(a), c + r * math.sin(a)
        d.arc((x - h, y - h, x + h, y + h), math.degrees(a) - 90, math.degrees(a) + 90, fill=(255, 110, 20), width=int(S * 0.018))
    return im

def flare(t, x0, y0, x1, y1, n=60, spread=90, col=(255, 160, 40), seed=1):
    """chorro de partículas de (x0,y0) a (x1,y1) (t = segundos desde inicio)"""
    im = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rg = random.Random(seed)
    for i in range(n):
        off = rg.uniform(0, 1); sp = rg.uniform(0.7, 1.3); side = rg.uniform(-1, 1)
        k = (t * 0.55 * sp + off) % 1.0
        if t * 0.55 * sp + off < 1.0 and k < off: continue
        x = x0 + (x1 - x0) * k + side * spread * math.sin(k * 3.14)
        y = y0 + (y1 - y0) * k + side * spread * 0.5 * math.sin(k * 3.14)
        s = 4 + 7 * (1 - k)
        d.ellipse((x - s, y - s, x + s, y + s), fill=col + (230,))
        d.line((x, y, x - (x1 - x0) * 0.04, y - (y1 - y0) * 0.04), fill=col + (120,), width=int(s))
    return im

# ---------------- satélite ----------------
def satellite(t, hit=False, size=1.0):
    S = 2
    im = Image.new("RGBA", (520 * S, 260 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = 260 * S, 130 * S
    for sx in (-1, 1):
        x0 = cx + sx * 70 * S; x1 = cx + sx * 245 * S
        d.rectangle((min(x0, x1), cy - 55 * S, max(x0, x1), cy + 55 * S), fill=(30, 60, 140), outline=(150, 190, 255), width=3 * S)
        for k in range(1, 5):
            xx = x0 + (x1 - x0) * k / 5
            d.line((xx, cy - 55 * S, xx, cy + 55 * S), fill=(110, 150, 230), width=2 * S)
        d.line((cx - 55 * S, cy, cx + 55 * S, cy), fill=(180, 180, 190), width=6 * S)
    d.rounded_rectangle((cx - 60 * S, cy - 70 * S, cx + 60 * S, cy + 70 * S), 14 * S, fill=(210, 200, 170), outline=(250, 240, 210), width=3 * S)
    d.ellipse((cx - 30 * S, cy - 105 * S, cx + 30 * S, cy - 65 * S), outline=(230, 230, 240), width=5 * S)
    led = RED if (hit and int(t * 8) % 2) else GREEN
    d.ellipse((cx - 14 * S, cy - 14 * S, cx + 14 * S, cy + 14 * S), fill=led)
    return im.resize((int(520 * size), int(260 * size)), Image.LANCZOS)

def sparks(t, cx, cy, n=26, power=1.0, seed=5, col=(255, 230, 120)):
    im = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if t < 0 or t > 0.9: return im
    rg = random.Random(seed)
    for i in range(n):
        a = rg.uniform(0, 6.28); v = rg.uniform(250, 650) * power
        x = cx + math.cos(a) * v * t; y = cy + math.sin(a) * v * t + 500 * t * t
        l = 18 * (1 - t / 0.9)
        d.line((x, y, x - math.cos(a) * l * 2, y - math.sin(a) * l * 2), fill=col + (int(255 * (1 - t / 0.9)),), width=5)
    if t < 0.25:
        g = radial(int(380 * power), (255, 240, 180), int(255 * (1 - t / 0.25)), 1.4)
        im.alpha_composite(g, (int(cx - g.width / 2), int(cy - g.height / 2)))
    return im

# ---------------- ciudad ----------------
BUILD = []
x = -20
r2 = random.Random(11)
while x < VW:
    w = r2.randint(150, 250); h = r2.randint(520, 980)
    off_t = r2.uniform(0.0, 1.0)
    wins = [(wx, wy, r2.random() < 0.72) for wy in range(60, h - 120, 70) for wx in range(24, w - 40, 58)]
    BUILD.append((x, w, h, off_t, wins, r2.choice([(28, 38, 72), (34, 44, 82), (24, 32, 62)])))
    x += w + r2.randint(6, 20)
GROUND = 1450

def city(t, out_t, aur=0.0):
    """out_t = segundos desde el apagón (negativo = antes)"""
    fr = Image.new("RGBA", (VW, VH), (0, 0, 0, 255)); d = ImageDraw.Draw(fr, "RGBA")
    for y in range(0, GROUND, 4):
        k = y / GROUND
        d.rectangle((0, y, VW, y + 4), fill=(int(10 + 20 * k), int(14 + 26 * k), int(40 + 40 * k)))
    if aur > 0:  # aurora
        for i in range(5):
            pts = [(xx, 260 + i * 55 + 70 * math.sin(xx * 0.006 + t * 1.3 + i)) for xx in range(0, VW + 40, 40)]
            col = (60, 255, 150) if i % 2 == 0 else (150, 90, 255)
            d.line(pts, fill=col + (int(110 * aur),), width=34 - i * 4)
    for x, w, h, off_t, wins, col in BUILD:
        top = GROUND - h
        d.rectangle((x, top, x + w, GROUND), fill=col)
        lit_bld = out_t < off_t * 0.9
        flick = -0.25 < out_t - off_t * 0.9 < 0 and int(t * 25) % 2
        for wx, wy, on in wins:
            if on and lit_bld and not flick:
                d.rectangle((x + wx, top + wy, x + wx + 30, top + wy + 38), fill=(255, 214, 110))
            else:
                d.rectangle((x + wx, top + wy, x + wx + 30, top + wy + 38), fill=(16, 22, 44))
    d.rectangle((0, GROUND, VW, VH), fill=(26, 28, 40))
    d.rectangle((0, GROUND + 40, VW, GROUND + 52), fill=(60, 62, 76))
    for i in range(6):
        d.rectangle((i * 220 + 30, GROUND + 110, i * 220 + 140, GROUND + 122), fill=(200, 190, 120))
    return fr

def pole(fr, t, out_t):
    d = ImageDraw.Draw(fr, "RGBA")
    px = 880
    d.rectangle((px - 14, 700, px + 14, GROUND + 30), fill=(90, 70, 50))
    d.rectangle((px - 130, 740, px + 130, 762), fill=(90, 70, 50))
    for sx in (-120, 0, 120):
        d.line((px + sx, 745, -50, 820 + abs(sx) * 0.1), fill=(20, 20, 26), width=5)
    # transformador
    tx, ty = px + 40, 820
    d.rounded_rectangle((tx, ty, tx + 90, ty + 130), 14, fill=(120, 130, 140), outline=(170, 180, 190), width=4)
    if -0.1 < out_t < 1.6:  # humo y chispas al fallar
        for i in range(4):
            k = ((out_t * 0.8) + i * 0.25) % 1
            s = 30 + 60 * k
            d.ellipse((tx + 45 - s + 20 * k, ty - 30 - 220 * k - s, tx + 45 + s + 20 * k, ty - 30 - 220 * k + s), fill=(80, 80, 90, int(140 * (1 - k))))
    # farola
    lx = 230
    d.rectangle((lx - 10, 900, lx + 10, GROUND + 30), fill=(60, 66, 80))
    d.line((lx, 905, lx + 90, 905), fill=(60, 66, 80), width=14)
    on = out_t < 0.35 or (out_t < 0.8 and int(t * 20) % 3 == 0)
    if on:
        cone = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); cd = ImageDraw.Draw(cone)
        cd.polygon([(lx + 70, 915), (lx + 110, 915), (lx + 330, GROUND + 40), (lx - 150, GROUND + 40)], fill=(255, 220, 120, 45))
        fr.alpha_composite(cone)
        d.ellipse((lx + 66, 896, lx + 114, 930), fill=(255, 230, 150))
    else:
        d.ellipse((lx + 66, 896, lx + 114, 930), fill=(70, 70, 80))
    return (tx + 45, ty + 40)

def car(t, x, lights=True):
    S = 2
    im = Image.new("RGBA", (420 * S, 200 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10 * S, 70 * S, 410 * S, 150 * S), 30 * S, fill=(220, 60, 60))
    d.rounded_rectangle((90 * S, 20 * S, 310 * S, 90 * S), 30 * S, fill=(200, 50, 50))
    d.rounded_rectangle((110 * S, 32 * S, 200 * S, 80 * S), 10 * S, fill=(120, 170, 220))
    d.rounded_rectangle((212 * S, 32 * S, 292 * S, 80 * S), 10 * S, fill=(120, 170, 220))
    for wx in (95, 320):
        a = -t * 600 if lights else 0
        d.ellipse(((wx - 42) * S, 112 * S, (wx + 42) * S, 196 * S), fill=(30, 30, 36))
        d.ellipse(((wx - 18) * S, 136 * S, (wx + 18) * S, 172 * S), fill=(150, 150, 160))
    d.ellipse((380 * S, 88 * S, 408 * S, 112 * S), fill=(255, 240, 170) if lights else (90, 90, 90))
    im = im.resize((420, 200), Image.LANCZOS)
    return im

# ---------------- captions estilo karaoke ----------------
def captions(fr, t, segs, y=1700):
    for t0, t1, txt in segs:
        if t0 <= t < t1:
            words = txt.split()
            k = int((t - t0) / (t1 - t0) * len(words))
            f = F(66, "ExtraBold")
            lines = wrap(txt, f, 940)
            yy = y - len(lines) * 40
            idx = 0
            for l in lines:
                ws = l.split()
                ims = [text_img(w, 66, YEL if idx + j == k else WHITE) for j, w in enumerate(ws)]
                gap = 18
                total = sum(im.width - 20 for im in ims) + gap * (len(ws) - 1)
                xx = VW / 2 - total / 2
                for im in ims:
                    paste(fr, im, xx + (im.width - 20) / 2, yy + 40)
                    xx += im.width - 20 + gap; idx += 1
                yy += 84
            return

def beta(fr, t, x, y, sc=0.5, mood="worried", point=False, wave=False):
    mouth = max(0, 0.5 + 0.5 * math.sin(t * 17) * math.sin(t * 3.1))
    hm = host(t, mouth, mood, scale=sc, point=point, wave=wave, online=False)
    fr.alpha_composite(hm, (int(x - hm.width / 2), int(y - hm.height)))

# ---------------- escenas ----------------
SEGS = [
    (2.2, 4.0, "El Sol a veces lanza una tormenta"),
    (4.0, 5.6, "de partículas contra la Tierra"),
    (5.6, 7.2, "Si llega con fuerza..."),
    (7.2, 10.0, "los transformadores se queman y la ciudad se apaga"),
    (10.0, 12.8, "En 1989 pasó en Quebec: 6 millones sin luz"),
    (12.8, 15.0, "¿Y si pasa HOY?"),
]

def scene_hook(t):
    fr = space_bg(t)
    z = 1.0 + 0.25 * ease_out(clamp(t / 2.2))
    fr.alpha_composite(SUN_GLOW, (VW // 2 - 750, 860 - 750))
    sun = sun_img(t, 1100, angry=1.0)
    paste(fr, sun, VW / 2, 860, sc=1 + 0.06 * math.sin(t * 9))
    if t > 0.35:  # llamarada directo a la cámara
        fl = flare(t - 0.35, VW / 2, 860, VW / 2 + 40, 2100, n=90, spread=420, seed=2)
        fr.alpha_composite(fl)
    ox, oy = shake(t, 0.85, 0.7, 34)
    fr = cam(fr, z, ox, oy)
    d = ImageDraw.Draw(fr, "RGBA")
    if 0.85 < t < 1.25:
        d.rectangle((0, 0, VW, VH), fill=(255, 255, 255, int(255 * (1 - (t - 0.85) / 0.4))))
    if t < 0.4:
        d.rectangle((0, 0, VW, 26), fill=RED); d.rectangle((0, VH - 26, VW, VH), fill=RED)
    # texto del gancho, palabra por palabra
    words = [("EL SOL PUEDE", WHITE, 110, 0.05, 640), ("APAGAR", RED, 190, 0.35, 800), ("TU CELULAR", YEL, 130, 0.65, 960)]
    for txt, col, size, t0, y in words:
        if t >= t0:
            k = clamp((t - t0) / 0.35)
            sc = 0.3 + 0.7 * ease_back(k, 2.4) if k < 1 else 1 + 0.015 * math.sin(t * 8)
            paste(fr, text_img(txt, size, col), VW / 2, y, clamp(k * 3), sc)
    # título + parte SOLO al inicio, luego suben y se van
    out = ease_in_out(clamp((t - 1.7) / 0.5))
    ty = 210 - 360 * out
    paste(fr, chip("PARTE 6 DE 7", RED, 40, WHITE), VW / 2, ty - 70, 1 - out)
    paste(fr, text_img("¿EL SOL PUEDE APAGAR INTERNET?", 50, YEL), VW / 2, ty + 20, 1 - out)
    return fr

def scene_space(t):  # t local 0..3.4
    fr = space_bg(t + 3)
    z = 1.08 - 0.06 * t / 3.4
    fr.alpha_composite(radial(1000, (255, 150, 30), 170, 1.6), (-500 + 40, -500 + 330))
    paste(fr, sun_img(t + 3, 820, angry=0.5), 40, 330)
    e = globe(t, size=560).convert("RGBA")
    ex, ey = 860, 1310
    # escudo magnético que se dobla
    d = ImageDraw.Draw(fr, "RGBA")
    for i in range(4):
        rr = 330 + i * 45 + 10 * math.sin(t * 5 + i)
        d.arc((ex - rr, ey - rr, ex + rr, ey + rr), 190, 290, fill=(80, 200, 255, 150 - i * 30), width=8)
    paste(fr, e, ex, ey)
    fr.alpha_composite(flare(t, 120, 380, ex - 140, ey - 140, n=110, spread=160, seed=7))
    # satélite en el camino: lo golpean y gira
    hit_t = 1.4
    sx, sy = 560 + 30 * math.sin(t), 820
    rot = 0 if t < hit_t else (t - hit_t) * 160
    if t > hit_t: sx += (t - hit_t) * 120; sy += (t - hit_t) * 90
    paste(fr, satellite(t, hit=t > hit_t, size=0.95), sx, sy, rot=rot)
    fr.alpha_composite(sparks(t - hit_t, sx, sy, 30, 1.0, 9))
    if t > hit_t + 0.2:
        b = chip("SATÉLITE DAÑADO", RED, 46, WHITE)
        paste(fr, b, sx, sy - 210, clamp((t - hit_t - 0.2) * 4), 0.8 + 0.2 * ease_back(clamp((t - hit_t - 0.2) * 3)))
    # Beta flotando señalando
    beta(fr, t, 200, 1530 + 14 * math.sin(t * 2), 0.62, "surprised" if t > hit_t else "worried", point=True)
    ox, oy = shake(t, hit_t, 0.45, 22)
    return cam(fr, z, ox, oy)

def scene_city(t):  # t local 0..4.4 ; apagón a 1.6
    out_t = t - 1.6
    fr = city(t, out_t, aur=clamp((t - 0.6) / 0.8))
    tp = pole(fr, t, out_t)
    # ola verde que llega del cielo
    if 0.9 < t < 1.9:
        k = (t - 0.9) / 1.0
        d = ImageDraw.Draw(fr, "RGBA")
        yy = -200 + 1300 * ease_in_out(k)
        d.rectangle((0, yy - 120, VW, yy + 40), fill=(80, 255, 160, int(90 * (1 - k))))
    fr.alpha_composite(sparks(out_t, tp[0], tp[1], 40, 1.3, 4))
    # carro que pasa y se detiene
    cx = -300 + 1180 * ease_out(clamp(t / 1.8))
    paste_base(fr, car(t if t < 1.8 else 1.8, cx, lights=out_t < 0.3), cx, GROUND + 45)
    # persona 1: camina mirando el celular, se asusta, se encoge
    walking = t < 1.5
    x1 = -100 + 420 * ease_out(clamp(t / 1.5))
    mood1 = "neutral" if out_t < 0.1 else ("surprised" if out_t < 1.4 else "sad")
    pose1 = "phone" if out_t < 1.4 else "shrug"
    p1 = person(t, 1, 2, 1, "short", mood1, pose1 if not walking else "stand", seed=1, scale=1.25,
                walk=(t * 9) if walking else None, phone=walking, phone_state="ok" if out_t < 0.2 else "error")
    jump = -50 * math.sin(clamp((out_t - 0.05) / 0.35) * math.pi) if out_t > 0 else 0
    paste_base(fr, p1, x1, GROUND + 70 + jump)
    # persona 2: sale con la luz, mueve la cabeza enojada
    p2 = person(t, 3, 0, 4, "long", "angry" if out_t > 0.6 else "neutral", "phone", seed=4, scale=1.18,
                phone_state="ok" if out_t < 0.4 else "error", head_shake=1.0 if out_t > 0.7 else 0.0)
    paste_base(fr, p2, 650, GROUND + 60)
    d = ImageDraw.Draw(fr, "RGBA")
    if out_t > 0.5:
        b = chip("SIN LUZ", RED, 64, WHITE); paste(fr, b, VW / 2, 470, 1, 0.6 + 0.4 * ease_back(clamp((out_t - 0.5) * 3)))
    if out_t > 1.0:
        b = chip("SIN SEÑAL", YEL, 48); paste(fr, b, 650, 900, 1, 0.6 + 0.4 * ease_back(clamp((out_t - 1.0) * 3)))
    beta(fr, t, 110, 1440, 0.40, "worried")
    z = 1.02 + 0.06 * (t / 4.4)
    ox, oy = shake(t, 1.6, 0.6, 30)
    fr = cam(fr, z, ox, oy)
    if 0 < out_t < 0.12:
        ImageDraw.Draw(fr, "RGBA").rectangle((0, 0, VW, VH), fill=(255, 240, 200, 160))
    return fr

ICON = None
def mini_person(lit):
    im = Image.new("RGBA", (44, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = YEL if lit else (50, 58, 84)
    d.ellipse((12, 0, 32, 20), fill=c); d.rounded_rectangle((6, 22, 38, 70), 12, fill=c)
    return im
MP_ON, MP_OFF = mini_person(True), mini_person(False)

def scene_fact(t):  # t local 0..2.8
    fr = Image.new("RGBA", (VW, VH), (8, 14, 34, 255)); d = ImageDraw.Draw(fr, "RGBA")
    paste(fr, chip("1989 · QUEBEC, CANADÁ", YEL, 52), VW / 2, 220, clamp(t * 4), 0.7 + 0.3 * ease_back(clamp(t * 3)))
    # contador
    v = int(6_000_000 * ease_out(clamp((t - 0.2) / 1.4)))
    paste(fr, text_img(f"{v:,}".replace(",", "."), 150, RED), VW / 2, 400)
    paste(fr, text_img("personas sin luz", 60, WHITE), VW / 2, 520)
    # grilla de personitas que se apagan
    cols, rows = 14, 6
    for r in range(rows):
        for c in range(cols):
            i = r * cols + c
            off = t > 0.3 + i * 0.012
            fr.alpha_composite(MP_OFF if off else MP_ON, (int(VW / 2 - cols * 33 + c * 66), 620 + r * 86))
    # operador en sala de control con alarma
    d.rounded_rectangle((90, 1200, 990, 1420), 24, fill=(30, 40, 70), outline=(70, 90, 140), width=5)
    for i in range(6):
        on = int(t * 6 + i) % 2
        d.ellipse((150 + i * 140, 1250, 210 + i * 140, 1310), fill=RED if on else (90, 30, 30))
    d.rectangle((140, 1340, 940, 1380), fill=(20, 26, 46))
    op = person(t, 0, 1, 2, "short", "surprised", "arms_up", seed=3, scale=1.1)
    fr.alpha_composite(op.crop((0, 0, op.width, int(op.height * 0.62))), (int(VW / 2 - op.width / 2), 1200 - int(op.height * 0.62) + 40))
    d = ImageDraw.Draw(fr, "RGBA")
    d.rounded_rectangle((90, 1200, 990, 1420), 24, outline=(70, 90, 140), width=5)
    # reloj 9 horas
    ang = t * 600
    cx, cy = 900, 1060
    d.ellipse((cx - 70, cy - 70, cx + 70, cy + 70), fill=(20, 28, 56), outline=YEL, width=6)
    d.line((cx, cy, cx + 55 * math.cos(math.radians(ang - 90)), cy + 55 * math.sin(math.radians(ang - 90))), fill=WHITE, width=6)
    d.line((cx, cy, cx + 38 * math.cos(math.radians(ang / 12 - 90)), cy + 38 * math.sin(math.radians(ang / 12 - 90))), fill=YEL, width=8)
    if t > 1.2: paste(fr, chip("9 HORAS", YEL, 44), cx, cy + 115, clamp((t - 1.2) * 4))
    if 0.25 < t < 1.6 and int(t * 8) % 2:  # parpadeo rojo de alarma
        d.rectangle((0, 0, VW, VH), outline=RED, width=22)
    return cam(fr, 1.06 - 0.04 * t / 2.8)

def scene_end(t):  # t local 0..2.2
    fr = city(t + 10, 5, aur=1.0)
    # dos personas miran al cielo y señalan la aurora
    p1 = person(t, 1, 2, 1, "short", "surprised", "arms_up", seed=1, scale=1.25)
    p2 = person(t, 3, 0, 4, "long", "surprised", "wave", seed=4, scale=1.18)
    paste_base(fr, p1, 300, GROUND + 70); paste_base(fr, p2, 700, GROUND + 60)
    k = clamp(t / 0.4)
    paste(fr, text_img("¿Y SI PASA", 130, WHITE), VW / 2, 560, clamp(k * 3), 0.3 + 0.7 * ease_back(k, 2.4) if k < 1 else 1)
    k2 = clamp((t - 0.25) / 0.4)
    if t > 0.25:
        paste(fr, text_img("HOY?", 230, RED), VW / 2, 740, clamp(k2 * 3), (0.3 + 0.7 * ease_back(k2, 2.4) if k2 < 1 else 1 + 0.03 * math.sin(t * 10)))
    beta(fr, t, VW - 130, 1520, 0.42, "surprised", wave=True)
    return cam(fr, 1.0 + 0.1 * ease_out(clamp(t / 2.2)))

SCENES = [(0.0, 2.2, scene_hook), (2.2, 5.6, scene_space), (5.6, 10.0, scene_city), (10.0, 12.8, scene_fact), (12.8, 15.0, scene_end)]

def frame(t):
    for t0, t1, fn in SCENES:
        if t0 <= t < t1:
            fr = fn(t - t0)
            lt = t - t0
            if t0 > 0 and lt < 0.18:  # corte con zoom + flash
                fr = cam(fr, 1.0 + 0.25 * (1 - lt / 0.18))
                ImageDraw.Draw(fr, "RGBA").rectangle((0, 0, VW, VH), fill=(255, 255, 255, int(180 * (1 - lt / 0.18))))
            break
    fr = fr.convert("RGBA")
    captions(fr, t, SEGS)
    # barra de progreso (retención)
    d = ImageDraw.Draw(fr)
    d.rectangle((0, 0, int(VW * t / DUR), 10), fill=YEL)
    return fr.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for t in map(float, sys.argv[2:]):
            frame(t).resize((540, 960)).save(f"v2_{t}.png")
        sys.exit()
    out = "demo_short_v2.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "tmp_" + out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    import os; os.replace("tmp_" + out, out)
    print("ok")
