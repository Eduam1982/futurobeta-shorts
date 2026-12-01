"""Videos largos v2 (1920x1080) con el estilo aprobado el 30 nov 2026: escenas ilustradas a pantalla completa,
personajes que actúan cada frase, gancho fuerte, zoom + flash en cortes, golpe de zoom por frase, subtítulos karaoke.
Uso: un archivo de escenas define SCENES = {id: (fn, meta)} y llama run(timeline, voz, music, out, SCENES)."""
import random, math, os, sys, json, subprocess
import kit_parts as KP
KP.VW, KP.VH = 1920, 1080
KP.GROUND = 860
_r = random.Random(3)
KP.STARS = [(_r.uniform(0, 1920), _r.uniform(0, 1080), _r.uniform(1, 3.2), _r.uniform(0, 6.28)) for _ in range(220)]
_b = []; _x = -20; _r2 = random.Random(11)
while _x < 1920:
    w = _r2.randint(150, 250); h = _r2.randint(300, 640)
    wins = [(wx, wy, _r2.random() < 0.72) for wy in range(50, h - 80, 66) for wx in range(24, w - 40, 58)]
    _b.append((_x, w, h, _r2.uniform(0, 1), wins, _r2.choice([(28, 38, 72), (34, 44, 82), (24, 32, 62)])))
    _x += w + _r2.randint(6, 20)
KP.BUILD = _b
from kit_parts import *
from kit_parts import Image, ImageDraw, np, F, text_img, chip, globe, clamp, ease_out, ease_in_out, ease_back, wrap
from kit_parts import YEL, RED, CYAN, WHITE, GREY, GREEN, ORANGE, NAVY, NAVY2
from characters import person, host
from engine import wifi_icon, card_icon, cross_mark, check_mark, glitch as _glitch_fn
import wave

W, H = 1920, 1080
FPS = 30
GND = 860


def pop(lt, t0, d=0.35):
    k = clamp((lt - t0) / d)
    return k, (0.3 + 0.7 * ease_back(k, 2.2) if k < 1 else 1.0)

def chip_at(fr, txt, col, size, x, y, lt, t0, fg=None, t1=None):
    if lt < t0 or (t1 is not None and lt > t1): return
    k, sc = pop(lt, t0)
    a = clamp(k * 3) * (clamp((t1 - lt) / 0.3) if t1 is not None else 1)
    paste(fr, chip(txt, col, size, fg if fg else (WHITE if col == RED else NAVY2)), x, y, a, sc)

def big_text(fr, txt, size, col, x, y, lt, t0, t1=None, wob=True):
    if lt < t0 or (t1 is not None and lt > t1): return
    k, sc = pop(lt, t0, 0.4)
    a = clamp(k * 3) * (clamp((t1 - lt) / 0.3) if t1 is not None else 1)
    im = text_img(txt, size, col)
    if im.width * sc > W - 80: sc *= (W - 80) / (im.width * sc)
    paste(fr, im, x, y, a, sc * (1 + (0.012 * math.sin(lt * 7) if wob and k >= 1 else 0)))

def grad(top, bot):
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(fr)
    for y in range(0, H, 6):
        k = y / H
        d.rectangle((0, y, W, y + 6), fill=tuple(int(top[i] * (1 - k) + bot[i] * k) for i in range(3)))
    return fr

def city_day(t, top=(120, 180, 240), bot=(200, 225, 250), bcol=(70, 90, 130), win=(170, 200, 235), lit=False, ground=GND):
    fr = grad(top, bot); d = ImageDraw.Draw(fr)
    for x, w, h, off, wins, col in KP.BUILD:
        c = tuple(int(bcol[i] * (0.85 + 0.15 * ((x // 7) % 3) / 2)) for i in range(3))
        d.rectangle((x, ground - h, x + w, ground), fill=c)
        for wx, wy, on in wins:
            d.rectangle((x + wx, ground - h + wy, x + wx + 30, ground - h + wy + 38), fill=(255, 214, 110) if (lit and on) else win)
    d.rectangle((0, ground, W, H), fill=(52, 54, 66))
    d.rectangle((0, ground + 26, W, ground + 34), fill=(90, 92, 104))
    for i in range(9):
        d.rectangle((i * 230 + 30, ground + 92, i * 230 + 150, ground + 102), fill=(220, 210, 140))
    return fr

def city_night(t, out_t=-5, aur=0.0):
    return city(t, out_t, aur)

def room(wall=(46, 54, 90), floor=(70, 56, 46), win=None):
    fr = Image.new("RGBA", (W, H), wall + (255,)); d = ImageDraw.Draw(fr)
    d.rectangle((0, 780, W, H), fill=floor)
    d.rectangle((0, 770, W, 786), fill=tuple(max(0, c - 20) for c in wall))
    if win:
        d.rounded_rectangle((1240, 120, 1700, 520), 14, fill=win, outline=(230, 230, 240), width=14)
        d.line((1470, 120, 1470, 520), fill=(230, 230, 240), width=10); d.line((1240, 320, 1700, 320), fill=(230, 230, 240), width=10)
    return fr

def phone_screen(t, w, h, state="ok", content=None, bezel=(25, 28, 36)):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), int(w * 0.14), fill=bezel)
    col = {"ok": (20, 40, 80), "error": (90, 20, 26), "off": (14, 16, 22), "map": (225, 232, 220)}[state]
    d.rounded_rectangle((int(w * 0.06), int(h * 0.05), w - int(w * 0.06), h - int(h * 0.05)), int(w * 0.09), fill=col)
    if content: content(d, w, h)
    if state == "error":
        d.line((w / 2 - w * 0.2, h / 2 - w * 0.2, w / 2 + w * 0.2, h / 2 + w * 0.2), fill=RED, width=int(w * 0.07))
        d.line((w / 2 + w * 0.2, h / 2 - w * 0.2, w / 2 - w * 0.2, h / 2 + w * 0.2), fill=RED, width=int(w * 0.07))
    return im

def map_content(t, lost=0.0, dot=True):
    def c(d, w, h):
        for i in range(7):
            d.line((w * 0.06, h * (0.12 + i * 0.12), w * 0.94, h * (0.08 + i * 0.13)), fill=(250, 250, 250), width=max(4, int(w * 0.04)))
        for i in range(4):
            d.line((w * (0.2 + i * 0.2), h * 0.05, w * (0.15 + i * 0.22), h * 0.95), fill=(250, 250, 250), width=max(4, int(w * 0.035)))
        d.rectangle((w * 0.55, h * 0.3, w * 0.8, h * 0.45), fill=(150, 210, 150))
        if dot:
            r = w * 0.07
            if lost > 0:
                x = w / 2 + math.cos(t * 6) * w * 0.25 * lost; y = h / 2 + math.sin(t * 4.3) * h * 0.18 * lost
                d.ellipse((w / 2 - w * 0.3 * lost, h / 2 - w * 0.3 * lost, w / 2 + w * 0.3 * lost, h / 2 + w * 0.3 * lost), fill=(120, 170, 255))
            else:
                x, y = w / 2, h / 2
            d.ellipse((x - r * 1.8, y - r * 1.8, x + r * 1.8, y + r * 1.8), fill=(150, 190, 255))
            d.ellipse((x - r, y - r, x + r, y + r), fill=(40, 110, 255), outline=WHITE, width=max(2, int(r * 0.35)))
    return c

def clock_face(t, hh, mm, size=260, ring=False, col=WHITE, rim=RED, spin=0.0, digital=None):
    S = size
    im = Image.new("RGBA", (S + 80, S + 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = (S + 80) / 2, S / 2 + 70
    wob = 6 * math.sin(t * 40) if ring else 0
    if ring:
        for sx in (-1, 1):
            bx = cx + sx * S * 0.33 + wob; d.ellipse((bx - S * 0.16, 10, bx + S * 0.16, 10 + S * 0.3), fill=YEL)
    d.ellipse((cx - S / 2 + wob, cy - S / 2, cx + S / 2 + wob, cy + S / 2), fill=col, outline=rim, width=max(6, S // 18))
    for i in range(12):
        a = math.radians(i * 30)
        d.line((cx + wob + math.sin(a) * S * 0.38, cy - math.cos(a) * S * 0.38, cx + wob + math.sin(a) * S * 0.44, cy - math.cos(a) * S * 0.44), fill=(30, 30, 40), width=max(3, S // 36))
    mm2 = mm + spin * t * 60
    am = math.radians(mm2 * 6); ah = math.radians((hh % 12) * 30 + mm2 * 0.5)
    d.line((cx + wob, cy, cx + wob + math.sin(ah) * S * 0.25, cy - math.cos(ah) * S * 0.25), fill=(30, 30, 40), width=max(6, S // 18))
    d.line((cx + wob, cy, cx + wob + math.sin(am) * S * 0.36, cy - math.cos(am) * S * 0.36), fill=RED, width=max(4, S // 28))
    d.ellipse((cx - S * 0.05 + wob, cy - S * 0.05, cx + S * 0.05 + wob, cy + S * 0.05), fill=(30, 30, 40))
    return im

def digital(txt, size=120, col=GREEN, bg=(10, 14, 24)):
    f = F(size, "ExtraBold")
    w = int(f.getlength(txt)) + size
    im = Image.new("RGBA", (w, int(size * 1.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, int(size * 1.6) - 1), size // 4, fill=bg, outline=(70, 80, 110), width=6)
    d.text((size // 2, int(size * 0.2)), txt, font=f, fill=col)
    return im

def sat_mini(t, size=0.5, bad=False, rot=0):
    s = satellite(t, hit=bad, size=size)
    return s.rotate(rot, Image.BILINEAR, expand=True) if rot else s

def signal_lines(fr, a, b, t, col=CYAN, n=4, alpha=200, width=4):
    ly, d = layer()
    d.line((a, b), fill=col + (alpha // 2,), width=width)
    for k in range(n):
        q = (t * 0.9 + k / n) % 1
        x = a[0] + (b[0] - a[0]) * q; y = a[1] + (b[1] - a[1]) * q
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=col + (alpha,))
    fr.alpha_composite(ly)

def rings(fr, x, y, t, col=CYAN, n=3, maxr=160, speed=1.0, width=6):
    ly, d = layer()
    for k in range(n):
        q = (t * speed + k / n) % 1
        r = maxr * q
        d.ellipse((x - r, y - r, x + r, y + r), outline=col + (int(230 * (1 - q)),), width=width)
    fr.alpha_composite(ly)

def bubble(txt, size=40, col=WHITE, fg=(20, 24, 40)):
    f = F(size, "ExtraBold"); w = int(f.getlength(txt)) + size * 2
    im = Image.new("RGBA", (w, int(size * 2.4)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, int(size * 1.8)), size // 2, fill=col)
    d.polygon([(w * 0.25, size * 1.7), (w * 0.4, size * 1.7), (w * 0.22, size * 2.4)], fill=col)
    d.text((size, size * 0.35), txt, font=f, fill=fg)
    return im

def vehicle(kind, t, moving=True, col=None, siren=False):
    """camion, bus, moto, ambulancia, taxi (cajas planas), mirando a la derecha"""
    S = 2
    if kind == "moto":
        im = Image.new("RGBA", (260 * S, 200 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for wx in (50, 210):
            d.ellipse(((wx - 40) * S, 120 * S, (wx + 40) * S, 200 * S), fill=(30, 30, 36)); d.ellipse(((wx - 15) * S, 145 * S, (wx + 15) * S, 175 * S), fill=(150, 150, 160))
        d.polygon([(60 * S, 150 * S), (200 * S, 150 * S), (220 * S, 110 * S), (100 * S, 100 * S)], fill=col or (220, 60, 60))
        d.rectangle((20 * S, 40 * S, 110 * S, 110 * S), fill=(240, 150, 60), outline=(150, 80, 20), width=4 * S)
        return im.resize((260, 200), Image.LANCZOS)
    if kind in ("camion", "bus", "ambulancia", "taxi", "bomberos"):
        L = {"camion": 560, "bus": 600, "ambulancia": 460, "taxi": 420, "bomberos": 560}[kind]
        c = col or {"camion": (90, 130, 200), "bus": (240, 180, 50), "ambulancia": (245, 245, 250), "taxi": (250, 200, 40), "bomberos": (220, 50, 50)}[kind]
        im = Image.new("RGBA", (L * S, 260 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if kind == "camion":
            d.rounded_rectangle((0, 20 * S, 380 * S, 200 * S), 14 * S, fill=(220, 225, 235))
            d.rounded_rectangle((390 * S, 80 * S, 550 * S, 200 * S), 24 * S, fill=c); d.rectangle((430 * S, 100 * S, 520 * S, 140 * S), fill=(140, 190, 230))
        elif kind == "bus":
            d.rounded_rectangle((0, 30 * S, L * S, 210 * S), 30 * S, fill=c)
            for i in range(5): d.rounded_rectangle(((30 + i * 110) * S, 60 * S, (120 + i * 110) * S, 120 * S), 10 * S, fill=(140, 190, 230))
        else:
            top = 60 if kind == "taxi" else 30
            d.rounded_rectangle((0, (top + 60) * S, L * S, 210 * S), 30 * S, fill=c)
            d.rounded_rectangle((L * 0.25 * S, top * S, L * 0.8 * S, (top + 90) * S), 26 * S, fill=c)
            d.rounded_rectangle((L * 0.55 * S, (top + 15) * S, L * 0.76 * S, (top + 70) * S), 10 * S, fill=(140, 190, 230))
            if kind == "ambulancia":
                d.rectangle((L * 0.3 * S, 130 * S, L * 0.3 * S + 70 * S, 150 * S), fill=RED); d.rectangle((L * 0.3 * S + 25 * S, 105 * S, L * 0.3 * S + 45 * S, 175 * S), fill=RED)
            if kind == "taxi":
                d.rectangle((L * 0.45 * S, 30 * S, L * 0.6 * S, 60 * S), fill=(30, 30, 30))
            if siren or kind in ("ambulancia", "bomberos"):
                on = int(t * 6) % 2
                d.rounded_rectangle((L * 0.4 * S, (top - 26) * S, L * 0.5 * S, top * S), 6 * S, fill=RED if on else (90, 30, 30))
                d.rounded_rectangle((L * 0.5 * S, (top - 26) * S, L * 0.6 * S, top * S), 6 * S, fill=(60, 120, 255) if not on else (30, 40, 90))
        for wx in (90, L - 100):
            d.ellipse(((wx - 45) * S, 165 * S, (wx + 45) * S, 255 * S), fill=(30, 30, 36))
            d.ellipse(((wx - 18) * S, 192 * S, (wx + 18) * S, 228 * S), fill=(150, 150, 160))
        return im.resize((L, 260), Image.LANCZOS)
    return car(t, 0)

def plane(size=300, col=WHITE, ang=0):
    im = Image.new("RGBA", (400, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(200, 20), (222, 60), (222, 160), (380, 230), (380, 262), (222, 222), (218, 320), (270, 360), (270, 380), (200, 360), (130, 380), (130, 360), (182, 320), (178, 222), (20, 262), (20, 230), (178, 160), (178, 60)], fill=col)
    im = im.resize((size, size), Image.LANCZOS)
    return im.rotate(-ang, Image.BILINEAR, expand=True) if ang else im

def plane_side(t, size=1.0, col=(245, 247, 252)):
    S = 2
    im = Image.new("RGBA", (700 * S, 240 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((40 * S, 90 * S, 660 * S, 160 * S), 35 * S, fill=col)
    d.polygon([(640 * S, 95 * S), (700 * S, 125 * S), (640 * S, 155 * S)], fill=col)
    d.polygon([(60 * S, 95 * S), (20 * S, 20 * S), (110 * S, 20 * S), (150 * S, 95 * S)], fill=(220, 60, 60))
    d.polygon([(300 * S, 130 * S), (420 * S, 130 * S), (330 * S, 230 * S), (270 * S, 230 * S)], fill=(200, 205, 220))
    for i in range(12): d.ellipse(((170 + i * 36) * S, 105 * S, (186 + i * 36) * S, 121 * S), fill=(90, 140, 200))
    d.polygon([(600 * S, 100 * S), (650 * S, 110 * S), (640 * S, 125 * S), (600 * S, 120 * S)], fill=(90, 140, 200))
    return im.resize((int(700 * size), int(240 * size)), Image.LANCZOS)

def tower_cell(t, ok=True, size=1.0):
    im = Image.new("RGBA", (300, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(150, 60), (60, 560), (90, 560), (150, 160), (210, 560), (240, 560)], fill=(170, 175, 190))
    for y in (200, 300, 400, 500):
        d.line((150 - (y - 60) * 0.18, y, 150 + (y - 60) * 0.18, y), fill=(170, 175, 190), width=8)
    for sx in (-1, 1): d.rounded_rectangle((150 + sx * 40 - 16, 80, 150 + sx * 40 + 16, 160), 6, fill=(220, 225, 235))
    d.ellipse((135, 40, 165, 70), fill=GREEN if ok else (RED if int(t * 6) % 2 else (90, 30, 30)))
    return im.resize((int(300 * size), int(560 * size)), Image.LANCZOS)

def bank(size=1.0, bad=False, t=0):
    im = Image.new("RGBA", (420, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(20, 110), (210, 10), (400, 110)], fill=(220, 225, 235))
    d.rectangle((40, 110, 380, 140), fill=(200, 205, 220))
    for i in range(5): d.rectangle((60 + i * 66, 150, 92 + i * 66, 330), fill=(220, 225, 235))
    d.rectangle((20, 330, 400, 370), fill=(200, 205, 220))
    f = F(46, "ExtraBold"); d.text((210 - f.getlength("BANCO") / 2, 50), "BANCO", font=f, fill=(60, 70, 100))
    if bad and int(t * 5) % 2: d.rectangle((20, 10, 400, 370), outline=RED, width=10)
    return im.resize((int(420 * size), int(380 * size)), Image.LANCZOS)

def pylon(size=1.0, spark=False):
    im = Image.new("RGBA", (300, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(150, 20), (50, 560), (80, 560), (150, 120), (220, 560), (250, 560)], fill=(150, 160, 175))
    for y, w in ((110, 140), (200, 120)):
        d.line((150 - w, y, 150 + w, y), fill=(150, 160, 175), width=10)
    return im.resize((int(300 * size), int(560 * size)), Image.LANCZOS)


def bill(w=170, rot=0):
    im = Image.new("RGBA", (w, int(w * 0.5)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, int(w * 0.5) - 1), 10, fill=(90, 190, 110), outline=(40, 120, 60), width=5)
    d.ellipse((w / 2 - 24, w * 0.25 - 24, w / 2 + 24, w * 0.25 + 24), outline=(40, 120, 60), width=5)
    d.text((w / 2 - 10, w * 0.25 - 22), "$", font=F(36, "ExtraBold"), fill=(40, 120, 60))
    return im.rotate(rot, Image.BILINEAR, expand=True) if rot else im


# ---------- subtítulos karaoke horizontales ----------
def caption_chunks(sents, maxw=8):
    out = []
    for s in sents:
        words = s["text"].split()
        n = max(1, math.ceil(len(words) / maxw)); per = math.ceil(len(words) / n)
        groups = [words[i:i + per] for i in range(0, len(words), per)]
        total = sum(len(" ".join(g)) for g in groups); t = s["start"]
        for g in groups:
            dd = (s["end"] - s["start"]) * len(" ".join(g)) / total
            L = sum(len(w) + 1 for w in g); acc = t; wt = []
            for w in g:
                wd = dd * (len(w) + 1) / L; wt.append((acc, acc + wd)); acc += wd
            out.append((t, t + dd, g, wt)); t += dd
    return out

def draw_captions(fr, t, chunks, y=1000):
    cur = None
    for c in chunks:
        if c[0] <= t < c[1] + 0.2: cur = c
        if c[0] > t: break
    if not cur: return
    g, wt = cur[2], cur[3]
    k = next((i for i, (a, b) in enumerate(wt) if a <= t < b), len(g) - 1)
    size = 54
    ims = [text_img(w, size, YEL if j == k else WHITE) for j, w in enumerate(g)]
    gap = 22
    total = sum(im.width - 20 for im in ims) + gap * (len(g) - 1)
    ly, d = layer()
    d.rounded_rectangle((W / 2 - total / 2 - 30, y - 46, W / 2 + total / 2 + 30, y + 46), 22, fill=(0, 0, 0, 140))
    fr.alpha_composite(ly)
    xx = W / 2 - total / 2
    for j, im in enumerate(ims):
        paste(fr, im, xx + (im.width - 20) / 2, y, 1.0, 1.08 if j == k else 1.0)
        xx += im.width - 20 + gap


# ---------- render ----------
SUBS = {}
WM = None

def load_env(path):
    with wave.open(path) as w:
        sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
    hop = sr // FPS; n = len(a) // hop
    rms = np.sqrt(np.mean(a[:n * hop].reshape(n, hop) ** 2, axis=1))
    rms = rms / (np.percentile(rms, 95) + 1e-6)
    return np.clip((np.convolve(rms, [0.25, 0.5, 0.25], mode="same") - 0.12) * 1.4, 0, 1)

def make_frame(sc, fn, meta, chunks, env, t):
    s = [x["start"] for x in sc["sents"]] + [sc["dur"]] * 4
    D = sc["dur"]
    fr = fn(t, D, s).convert("RGBA")
    # golpe de zoom en cada frase
    for st in s[1:len(sc["sents"])]:
        if 0 <= t - st < 0.3:
            fr = cam(fr, 1.0 + 0.045 * (1 - (t - st) / 0.3)); break
    for g0, g1, amt in meta.get("glitch", []):
        if g0 <= t < g1:
            fr = _glitch_fn(fr.convert("RGB"), amt, int(t * 30)).convert("RGBA")
    if t < 0.2 and not meta.get("first"):
        fr = flash(cam(fr, 1.0 + 0.18 * (1 - t / 0.2)), 170 * (1 - t / 0.2))
    fr = fr.convert("RGBA")
    if meta.get("chip"):
        k, sc_ = pop(t, 0.15)
        c = chip(meta["chip"], YEL, 40)
        paste(fr, c, 60 + c.width / 2, 70, clamp(k * 3), sc_)
    if meta.get("src") and t > 0.6:
        im = text_img("Fuente: " + meta["src"], 24, (200, 205, 220), "Medium")
        paste(fr, im, 40 + im.width / 2, H - 26)
    fr.alpha_composite(WM, (W - WM.width - 40, 30))
    if meta.get("beta", True):
        gt = sc["start"] + t
        mo = float(env[min(len(env) - 1, int(gt * FPS))])
        hm = host(gt, mo, meta.get("mood", "worried"), scale=0.36, online=meta.get("online", False))
        fr.alpha_composite(hm, (W - hm.width - 16, H - hm.height - 14))
    draw_captions(fr, t, chunks)
    return fr.convert("RGB")

def render_scene(args):
    sc, scenes_mod, voz, outdir, frames_only = args
    import importlib
    mod = importlib.import_module(scenes_mod)
    global WM
    WM = text_img("¿QUÉ PASARÍA SI...?", 28, (150, 160, 195), "ExtraBold")
    fn, meta = mod.SCENES[sc["id"]]
    sents = [dict(x) for x in sc["sents"]]
    for x in sents:
        for a, b in getattr(mod, "SUB", {}).items(): x["text"] = x["text"].replace(a, b)
    chunks = caption_chunks(sents)
    env = load_env(voz)
    if frames_only:
      try:
        for q in frames_only:
            make_frame(sc, fn, meta, chunks, env, sc["dur"] * q).resize((960, 540)).save(f"{outdir}/chk_{sc['id']}_{int(q * 100)}.jpg", quality=82)
      except Exception as e:
        import traceback; return sc["id"] + " ERROR " + traceback.format_exc().splitlines()[-3] + " | " + repr(e)
      return sc["id"]
    out = f"{outdir}/{sc['id']}.mp4"; tmp = out[:-4] + ".part.mp4"
    if os.environ.get("SKIP_DONE") and os.path.exists(out): return sc["id"] + " (ya estaba)"
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for fi in range(sc["frames"]):
        p.stdin.write(make_frame(sc, fn, meta, chunks, env, fi / FPS).tobytes())
    p.stdin.close()
    if p.wait() != 0: raise SystemExit("ffmpeg falló " + sc["id"])
    os.replace(tmp, out)
    return sc["id"]

def run(timeline, scenes_mod, voz, music, out, outdir="scenes_v2", only=None, frames=None, procs=2):
    from multiprocessing import Pool
    tl = json.load(open(timeline))
    os.makedirs(outdir, exist_ok=True)
    jobs = [(sc, scenes_mod, voz, outdir, frames) for sc in tl if (not only or sc["id"] in only)]
    jobs.sort(key=lambda j: -j[0]["dur"])
    with Pool(procs) as pool:
        for r in pool.imap_unordered(render_scene, jobs):
            print("ok", r, flush=True)
    if frames or only: return
    with open(f"{outdir}/concat.txt", "w") as f:
        for sc in tl: f.write(f"file '{sc['id']}.mp4'\n")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{outdir}/concat.txt", "-c", "copy", f"{outdir}/mudo.mp4"], check=True)
    T = sum(sc["frames"] for sc in tl) / FPS
    fc = (f"[1:a]apad=whole_dur={T}[v0];[2:a]atrim=0:{T},volume=0.20,afade=t=out:st={T - 2}:d=2[m];"
          "[v0]asplit=2[v][sc];[m][sc]sidechaincompress=threshold=0.04:ratio=5:attack=20:release=400[md];"
          "[v][md]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", f"{outdir}/mudo.mp4", "-i", voz, "-i", music,
                    "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", out + ".part.mp4"], check=True)
    os.replace(out + ".part.mp4", out)
    print("video", out, round(T, 1), "s")
