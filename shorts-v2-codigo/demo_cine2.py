"""Demo 15 s estilo cinematográfico, tema real: un chip de menos de un centavo puede parar tu carro.
Datos (guion Video 03): carro moderno hasta 1.400 chips; Nexperia oct 2025 (chips de menos de 1 centavo
frenaron una fábrica de Honda en México); Ford 2021, camionetas sin terminar esperando chips en Kentucky.
Uso: python3 demo_cine2.py [tiempos...]"""
import math, random, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from multiprocessing import Pool
import demo_cine as dc
from demo_cine import (VW, VH, FPS, grad, soft, paste_c, chip, embers, lerp, lerpc, seg, WORLD, BW, BH, HOR, VIG,
                       YEL, WHITE, RED, CYAN, GREEN, ORANGE)
from engine import F, clamp, ease_out, ease_in_out, ease_back

DUR = 15.0
dc.CAPS = [(0.2, 1.8, "Este chip cuesta"), (1.8, 3.6, "menos de un centavo"), (3.8, 5.5, "Tu carro lleva"),
           (5.5, 7.5, "hasta 1.400 chips"), (7.8, 9.5, "Si falta uno,"), (9.5, 11.3, "no sale el carro."),
           (11.6, 13.3, "Pasó en 2021"), (13.3, 15.0, "y en 2025.")]

# ---------- chip y moneda ----------
def chip_img(size, glow=1.0):
    S = 2; n = int(size * S); im = Image.new("RGBA", (n + 60 * S, n + 60 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    o = 30 * S; pin = n * 0.09
    for i in range(6):
        p = o + n * 0.14 + i * n * 0.72 / 5
        for box in ((p - pin / 3, o - pin, p + pin / 3, o), (p - pin / 3, o + n, p + pin / 3, o + n + pin),
                    (o - pin, p - pin / 3, o, p + pin / 3), (o + n, p - pin / 3, o + n + pin, p + pin / 3)):
            d.rectangle(box, fill=(215, 200, 150, 255))
    d.rounded_rectangle((o, o, o + n, o + n), int(n * 0.1), fill=(26, 26, 32, 255), outline=(120, 220, 255, 255), width=max(2, int(n * 0.025)))
    d.rounded_rectangle((o + n * 0.2, o + n * 0.2, o + n * 0.8, o + n * 0.8), int(n * 0.06), outline=(90, 200, 255, 160), width=max(1, int(n * 0.012)))
    d.ellipse((o + n * 0.1, o + n * 0.1, o + n * 0.17, o + n * 0.17), fill=(90, 90, 110, 255))
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    g = soft(im.width, (90, 200, 255), int(150 * glow), 1.8); out.alpha_composite(g); out.alpha_composite(im)
    return out

def coin_img(size):
    S = 2; n = int(size * S); im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, n - 1, n - 1), fill=(176, 104, 62, 255))
    d.ellipse((n * 0.07, n * 0.07, n * 0.93, n * 0.93), outline=(225, 150, 100, 255), width=int(n * 0.02))
    f = F(int(n * 0.36), "Black"); tw = d.textlength("1¢", font=f)
    d.text((n / 2 - tw / 2, n * 0.3), "1¢", font=f, fill=(120, 64, 36, 255))
    hl = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(hl).ellipse((n * 0.12, n * 0.08, n * 0.6, n * 0.42), fill=(255, 220, 180, 50))
    im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(n * 0.04)))
    return im.resize((size, size), Image.LANCZOS)

# ---------- carro (vista lateral) ----------
CHIP_PTS = [(r.uniform(0.08, 0.92), r.uniform(0.25, 0.85)) for r in [random.Random(5)] for _ in range(70)]
def car_img(w, xray=0.0, nchips=0, t=0.0, col=(52, 62, 110)):
    S = 2; W, H = int(w * S), int(w * 0.42 * S)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    P = lambda x, y: (x * W, y * H)
    body = [P(0.02, 0.72), P(0.03, 0.52), P(0.14, 0.44), P(0.30, 0.40), P(0.40, 0.14), P(0.66, 0.12), P(0.80, 0.38),
            P(0.95, 0.44), P(0.99, 0.58), P(0.98, 0.74)]
    a_body = int(255 * (1 - 0.8 * xray))
    d.polygon(body, fill=col + (a_body,))
    d.line(body + [body[0]], fill=lerpc((150, 160, 200), CYAN, xray) + (255,), width=int(5 * S))
    win = [P(0.33, 0.40), P(0.42, 0.19), P(0.64, 0.18), P(0.75, 0.40)]
    d.polygon(win, fill=(20, 30, 60, int(255 * (1 - 0.7 * xray))))
    d.line([P(0.54, 0.18), P(0.54, 0.40)], fill=col + (a_body,), width=int(8 * S))
    d.line([P(0.06, 0.55), P(0.94, 0.55)], fill=(255, 255, 255, int(50 * (1 - xray))), width=int(4 * S))
    for cx in (0.22, 0.78):
        r = 0.16 * H / H * H
        x, y = cx * W, 0.74 * H
        d.ellipse((x - r, y - r, x + r, y + r), fill=(14, 14, 18, 255), outline=lerpc((60, 60, 70), CYAN, xray) + (255,), width=int(4 * S))
        d.ellipse((x - r * 0.5, y - r * 0.5, x + r * 0.5, y + r * 0.5), fill=(120, 125, 140, 255))
    im = im.resize((W // S, H // S), Image.LANCZOS)
    # luces
    out = Image.new("RGBA", (im.width + 400, im.height + 200), (0, 0, 0, 0))
    hx, hy = 200 + im.width * 0.97, 100 + im.height * 0.52
    out.alpha_composite(soft(int(w * 0.5), (255, 240, 200), 200, 1.6, 1.6, 0.5), (int(hx - w * 0.2), int(hy - w * 0.125)))
    tx_, ty_ = 200 + im.width * 0.03, 100 + im.height * 0.56
    out.alpha_composite(soft(int(w * 0.18), (255, 40, 40), 220, 1.8), (int(tx_ - w * 0.09), int(ty_ - w * 0.09)))
    out.alpha_composite(im, (200, 100))
    if nchips:
        L = Image.new("RGBA", out.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        for i, (u, v) in enumerate(CHIP_PTS[:nchips]):
            x, y = 200 + u * im.width, 100 + v * im.height * 0.95
            b = 0.6 + 0.4 * math.sin(t * 6 + i)
            dl.rectangle((x - 7, y - 7, x + 7, y + 7), fill=(120, 230, 255, int(255 * b)))
        out.alpha_composite(L.filter(ImageFilter.GaussianBlur(6))); out.alpha_composite(L)
    return out

# ---------- escenas ----------
def bg_world(cx, cy, z):
    cw, ch = VW / z, VH / z
    x0 = clamp(cx - cw / 2, 0, BW - cw); y0 = clamp(cy - ch / 2, 0, BH - ch)
    return WORLD.resize((VW, VH), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))

def scene_chip(t):
    z = lerp(1.25, 1.12, ease_out(seg(t, 0, 3.8)))
    fr = bg_world(600, 1350, z)
    fr.alpha_composite(Image.new("RGBA", (VW, VH), (6, 4, 16, 110)))
    k = ease_out(seg(t, 0.0, 0.7))
    kc = ease_out(seg(t, 1.6, 2.4))
    s = lerp(2.2, 1.0, k) * lerp(1.0, 0.32, kc)   # llega de cerca y luego se ve diminuto junto a la moneda
    ch = chip_img(int(260 * s), glow=1 + 0.5 * math.exp(-((t - 0.5) / 0.3) ** 2))
    paste_c(fr, ch, lerp(540, 760, kc), lerp(900, 1180, kc) + math.sin(t * 2) * 10, alpha=clamp(k * 1.5))
    # moneda que entra para comparar
    if kc > 0:
        paste_c(fr, coin_img(430), lerp(1400, 540, kc), 1380 + math.sin(t * 2 + 1) * 8)
    if t >= 2.3: chip(fr, t, 2.4, 540, 1700, "MENOS DE 1 CENTAVO DE DÓLAR", YEL)
    return fr

def scene_car(t):
    k = ease_in_out(seg(t, 3.6, 4.6))
    fr = bg_world(lerp(600, 560, k), lerp(1350, 1560, k), lerp(1.12, 1.0, k))
    fr.alpha_composite(Image.new("RGBA", (VW, VH), (6, 4, 16, int(lerp(110, 30, k)))))
    xr = seg(t, 4.8, 5.6)
    n = int(70 * seg(t, 5.2, 7.2))
    car = car_img(940, xray=xr, nchips=n, t=t)
    cx = lerp(1500, 540, ease_out(seg(t, 3.6, 4.9))) + (t - 5) * 8
    paste_c(fr, car, cx, 1190)
    # chip del primer plano que se encoge hacia el carro
    if t < 4.9:
        kk = ease_in_out(seg(t, 3.6, 4.9))
        paste_c(fr, chip_img(int(lerp(83, 30, kk))), lerp(760, 600, kk), lerp(1180, 1150, kk), alpha=1 - seg(t, 4.6, 4.9))
    cnt = int(1400 * ease_out(seg(t, 5.3, 7.3)))
    if t >= 5.3:
        chip(fr, t, 5.3, 540, 1650, f"HASTA {cnt:,} CHIPS".replace(",", "."), CYAN)
    return fr

FACT_BG = grad(VW, VH, [(0, (18, 16, 30)), (0.55, (40, 34, 56)), (0.75, (28, 24, 40)), (1, (10, 8, 16))])
def scene_factory(t):
    fr = FACT_BG.copy(); d = ImageDraw.Draw(fr)
    # luces del techo
    for i in range(5):
        x = 120 + i * 210
        fr.alpha_composite(soft(360, (255, 230, 190), 70, 1.8, 1.0, 0.6), (x - 180, 380 - 108))
        d.rectangle((x - 70, 372, x + 70, 384), fill=(255, 245, 225))
    stop = seg(t, 9.3, 9.8)                   # la línea se detiene
    alarm = stop > 0
    if alarm:
        b = 0.5 + 0.5 * math.sin(t * 12)
        fr.alpha_composite(Image.new("RGBA", (VW, VH), (255, 30, 30, int(55 * b * stop))))
    # banda transportadora
    d.rectangle((0, 1330, VW, 1370), fill=(60, 62, 80)); d.rectangle((0, 1370, VW, 1395), fill=(30, 30, 40))
    off = (min(t, 9.3 + 0.5 * stop) * 160) % 120
    for i in range(12):
        x = i * 120 - off; d.line([(x, 1335), (x + 40, 1365)], fill=(90, 92, 110), width=4)
    # carros sin terminar en la línea
    base = min(t, 9.3) * 160 + stop * 40
    for i in range(-1, 4):
        x = (i * 520 + base) % 2080 - 520
        c = car_img(430, xray=0.0, col=(70, 74, 92))
        paste_c(fr, c, x, 1250)
    # brazo robótico (articulado)
    ang = math.sin(t * 3) * 18 * (1 - stop)
    bx, by = 540, 470
    j1 = (bx + 160 * math.sin(math.radians(30 + ang)), by + 300 * math.cos(math.radians(30 + ang)) * 0.8)
    j2 = (j1[0] - 120, j1[1] + 240)
    for p, q, w_ in (((bx, by), j1, 40), (j1, j2, 30)):
        d.line([p, q], fill=(240, 150, 40), width=w_)
    for p in ((bx, by), j1, j2): d.ellipse((p[0] - 26, p[1] - 26, p[0] + 26, p[1] + 26), fill=(60, 60, 70))
    d.rectangle((bx - 90, by - 80, bx + 90, by), fill=(70, 70, 82))
    # el chip que falta: casilla vacía parpadeando
    if t >= 8.0:
        kk = seg(t, 8.0, 8.4); bl = 0.5 + 0.5 * math.sin(t * 10)
        L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        x0, y0, s = 540, 1000, 150 * ease_back(kk)
        dl.rounded_rectangle((x0 - s / 2, y0 - s / 2, x0 + s / 2, y0 + s / 2), 18, outline=(255, 70, 60, int(255 * bl)), width=8)
        dl.line([(x0 - s / 3, y0 - s / 3), (x0 + s / 3, y0 + s / 3)], fill=(255, 70, 60, int(255 * bl)), width=8)
        dl.line([(x0 + s / 3, y0 - s / 3), (x0 - s / 3, y0 + s / 3)], fill=(255, 70, 60, int(255 * bl)), width=8)
        fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(8))); fr.alpha_composite(L)
    # baliza roja
    if alarm:
        fr.alpha_composite(soft(420, (255, 40, 40), int(200 * stop), 1.6), (900 - 210, 520 - 210))
        d.ellipse((880, 500, 920, 540), fill=(255, 90, 80))
    if t >= 9.6: chip(fr, t, 9.6, 540, 1650, "LÍNEA DETENIDA", RED, WHITE)
    return fr

LOT = None
def build_lot():
    r = random.Random(8); W_, H_ = 2200, 3600
    im = grad(W_, H_, [(0, (34, 34, 42)), (1, (24, 24, 32))]); d = ImageDraw.Draw(im)
    cols = [(200, 200, 210), (40, 40, 50), (150, 30, 40), (60, 80, 140), (190, 190, 200), (90, 90, 100)]
    for row in range(26):
        y = 80 + row * 135
        d.line([(40, y - 10), (W_ - 40, y - 10)], fill=(200, 200, 160), width=3)
        for c in range(40):
            x = 60 + c * 53
            if r.random() < 0.06: continue
            cc = r.choice(cols)
            d.rounded_rectangle((x, y, x + 38, y + 100), 10, fill=cc + (255,))
            d.rounded_rectangle((x + 6, y + 26, x + 32, y + 50), 5, fill=(20, 26, 40, 255))
    return im

def scene_lot(t):
    global LOT
    if LOT is None: LOT = build_lot()
    k = ease_in_out(seg(t, 11.4, 15.0))
    z = lerp(1.9, 0.8, k)
    cw, ch = VW / z, VH / z; cx, cy = 1100, 1800
    fr = LOT.resize((VW, VH), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    fr.alpha_composite(soft(1400, (255, 200, 140), 50, 1.4), (540 - 700, 960 - 700))
    if t >= 12.0: chip(fr, t, 12.0, 540, 1250, "MILES DE CARROS SIN TERMINAR", WHITE)
    if t >= 13.4: chip(fr, t, 13.4, 540, 1650, "ESPERANDO CHIPS", YEL)
    return fr

def xfade(a, b, k):
    if k <= 0: return a
    if k >= 1: return b
    b = b.copy(); b.putalpha(int(255 * k)); a.alpha_composite(b); return a

def frame(t):
    if t < 3.6: fr = scene_chip(t)
    elif t < 7.6: fr = scene_car(t)
    elif t < 11.4: fr = scene_factory(t)
    else: fr = scene_lot(t)
    # fundidos cruzados entre escenas
    if 7.6 <= t < 8.1: fr = xfade(scene_car(t), fr, ease_in_out(seg(t, 7.6, 8.1)))
    if 11.4 <= t < 11.9: fr = xfade(scene_factory(t), fr, ease_in_out(seg(t, 11.4, 11.9)))
    fr.alpha_composite(VIG)
    dc.captions(fr, t)
    ImageDraw.Draw(fr).rectangle((0, 0, VW * t / DUR, 9), fill=YEL)
    return fr.convert("RGB")

def render_frame(i): return frame(i / FPS).tobytes()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for a in sys.argv[1:]: frame(float(a)).save(f"chk_c2_{a}.png")
        sys.exit()
    n = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                          "demo_cine2.tmp.mp4"], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(render_frame, range(n), chunksize=4): p.stdin.write(b)
    p.stdin.close(); p.wait(); os.replace("demo_cine2.tmp.mp4", "demo_cine2.mp4")
