"""Motor de animación: elementos con easing, fondo de red animado, cámara, glitch, subtítulos."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
FD = "/usr/share/fonts/opentype/inter/"
NAVY = (9, 17, 40); NAVY2 = (4, 8, 20); PANEL = (20, 32, 66)
YEL = (255, 204, 0); RED = (240, 64, 64); CYAN = (64, 214, 255); WHITE = (245, 247, 252)
GREY = (150, 160, 185); GREEN = (70, 210, 120); ORANGE = (255, 140, 40); DIM = (40, 52, 88)

_fc = {}
def F(size, w="Bold"):
    k = (size, w)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FD + f"Inter-{w}.otf", size)
    return _fc[k]

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(k): return 1 - (1 - k) ** 3
def ease_in_out(k): return 3 * k * k - 2 * k * k * k
def ease_back(k, s=1.7):
    k -= 1
    return k * k * ((s + 1) * k + s) + 1

# ---------- dibujo básico ----------
def text_img(text, size, color=WHITE, w="ExtraBold", align="center", shadow=True):
    f = F(size, w)
    lines = text.split("\n")
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 1.05)
    widths = [int(f.getlength(l)) for l in lines]
    pad = 10
    im = Image.new("RGBA", (max(widths) + pad * 2, lh * len(lines) + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = pad + ((im.width - 2 * pad - widths[i]) // 2 if align == "center" else 0)
        if shadow:
            d.text((x + 3, pad + i * lh + 4), l, font=f, fill=(0, 0, 0, 120))
        d.text((x, pad + i * lh), l, font=f, fill=color)
    return im

def wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if font.getlength(t) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = wd
    if cur: lines.append(cur)
    return lines

def chip(text, color=YEL, size=40, fg=NAVY2):
    f = F(size, "ExtraBold")
    b = f.getbbox(text)
    w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new("RGBA", (w + 64, size + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), im.height // 2, fill=color)
    d.text((32, 20 - b[1] + (size - h) // 2), text, font=f, fill=fg)
    return im

def panel(w, h, accent=YEL, fill=PANEL, r=26, width=4):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fill + (245,), outline=accent, width=width)
    return im

def card(title, body, w=520, accent=RED, ts=40, bs=34, icon=None):
    fb = F(bs, "SemiBold")
    lines = wrap(body, fb, w - 70) if body else []
    ih = icon.height + 14 if icon is not None else 0
    h = 40 + ih + ts + 20 + len(lines) * int(bs * 1.35) + 34
    im = panel(w, h, accent)
    d = ImageDraw.Draw(im)
    y = 30
    if icon is not None:
        im.alpha_composite(icon, ((w - icon.width) // 2, y)); y += ih
    d.text(((w - F(ts, "ExtraBold").getlength(title)) / 2, y), title, font=F(ts, "ExtraBold"), fill=accent)
    y += ts + 18
    for l in lines:
        d.text(((w - fb.getlength(l)) / 2, y), l, font=fb, fill=WHITE); y += int(bs * 1.35)
    return im

def row(text, accent=YEL, width=1300, size=40, num=None, h=92):
    f = F(size, "SemiBold")
    im = panel(width, h, accent, r=22)
    d = ImageDraw.Draw(im)
    if num is None:
        d.ellipse((34, h // 2 - 9, 52, h // 2 + 9), fill=accent); x = 76
    else:
        d.ellipse((20, h // 2 - 32, 84, h // 2 + 32), fill=accent)
        t = str(num); d.text((52 - F(40, "ExtraBold").getlength(t) / 2, h // 2 - 26), t, font=F(40, "ExtraBold"), fill=NAVY2); x = 108
    d.text((x, h // 2 - size * 0.62), text, font=f, fill=WHITE)
    return im

def stat_img(number, label, color=YEL, ns=150, ls=40, maxw=1000):
    a = text_img(number, ns, color)
    if not label: return a
    b = text_img("\n".join(wrap(label, F(ls, "SemiBold"), maxw)), ls, WHITE, "SemiBold")
    im = Image.new("RGBA", (max(a.width, b.width), a.height + b.height), (0, 0, 0, 0))
    im.alpha_composite(a, ((im.width - a.width) // 2, 0))
    im.alpha_composite(b, ((im.width - b.width) // 2, a.height - 6))
    return im

# ---------- íconos ----------
def wifi_icon(size=200, color=WHITE, crossed=True):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = size // 2, int(size * 0.78)
    for r in (0.62, 0.44, 0.26):
        R = int(size * r)
        d.arc((cx - R, cy - R, cx + R, cy + R), 225, 315, fill=color, width=max(6, size // 14))
    d.ellipse((cx - size // 14, cy - size // 14, cx + size // 14, cy + size // 14), fill=color)
    if crossed:
        d.line((size * 0.15, size * 0.15, size * 0.85, size * 0.9), fill=RED, width=max(8, size // 11))
    return im

def phone_base(w=300, h=580):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 44, fill=(30, 36, 52), outline=(100, 112, 145), width=6)
    d.rounded_rectangle((18, 40, w - 19, h - 40), 26, fill=(12, 18, 34))
    d.rounded_rectangle((w // 2 - 40, 16, w // 2 + 40, 26), 5, fill=(70, 80, 105))
    return im

def phone(label="Sin conexión", w=300, h=580, crossed=True, color=GREY):
    im = phone_base(w, h)
    s = int(w * 0.5)
    im.alpha_composite(wifi_icon(s, color, crossed), ((w - s) // 2, int(h * 0.26)))
    t = text_img(label, int(w * 0.1), WHITE, "SemiBold", shadow=False)
    im.alpha_composite(t, ((w - t.width) // 2, int(h * 0.58)))
    return im

def spinner(t, size=120, color=CYAN):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    a = (t * 360) % 360
    d.arc((8, 8, size - 8, size - 8), a, a + 270, fill=color, width=10)
    return im

def card_icon(size=200):
    im = Image.new("RGBA", (size, int(size * 0.66)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 18, fill=(60, 90, 170))
    d.rectangle((0, int(im.height * 0.22), im.width, int(im.height * 0.38)), fill=(20, 28, 50))
    d.rounded_rectangle((20, int(im.height * 0.55), 70, int(im.height * 0.78)), 6, fill=YEL)
    return im

def bill_icon(w=180):
    h = int(w * 0.5)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 10, fill=(70, 170, 100), outline=(30, 110, 60), width=4)
    d.ellipse((w // 2 - h // 3, h // 2 - h // 3, w // 2 + h // 3, h // 2 + h // 3), outline=(30, 110, 60), width=4)
    d.text((w // 2 - 10, h // 2 - 22), "$", font=F(36, "ExtraBold"), fill=(30, 110, 60))
    return im

def cross_mark(size=90, color=RED):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, size - 1, size - 1), fill=color)
    m = size * 0.3
    d.line((m, m, size - m, size - m), fill=WHITE, width=size // 9)
    d.line((size - m, m, m, size - m), fill=WHITE, width=size // 9)
    return im

def check_mark(size=70, color=GREEN):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, size - 1, size - 1), fill=color)
    d.line((size * 0.26, size * 0.52, size * 0.44, size * 0.7, size * 0.76, size * 0.32), fill=WHITE, width=size // 9)
    return im

def globe(t, size=420, lit=1.0, rot=0.25):
    """Globo con meridianos girando; lit=1 conectado (cian), 0 apagado."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size / 2; R = size * 0.46
    col = tuple(int(DIM[i] + (CYAN[i] - DIM[i]) * lit) for i in range(3))
    d.ellipse((c - R, c - R, c + R, c + R), fill=(14, 26, 58), outline=col, width=5)
    for k in range(6):
        ph = (t * rot + k / 6) % 1.0
        x = math.cos(ph * math.pi)  # -1..1
        rx = abs(R * x)
        d.ellipse((c - rx, c - R, c + rx, c + R), outline=col + (150,), width=2)
    for lat in (-0.6, -0.3, 0, 0.3, 0.6):
        y = c + R * lat; rx = R * math.sqrt(1 - lat * lat)
        d.ellipse((c - rx, y - rx * 0.12, c + rx, y + rx * 0.12), outline=col + (120,), width=2)
    rnd = random.Random(3)
    for i in range(26):
        a = rnd.uniform(0, 2 * math.pi); r = R * math.sqrt(rnd.uniform(0, 0.85))
        on = rnd.random() < lit
        x, y = c + r * math.cos(a), c + r * math.sin(a)
        rr = 6 + 2 * math.sin(t * 4 + i)
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=YEL if on else (70, 80, 110))
    return im

def mascot(blink=False, online=False):
    S = 230
    im = Image.new("RGBA", (S, S + 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line((S // 2, 70, S // 2, 30), fill=GREY, width=8)
    d.ellipse((S // 2 - 14, 14, S // 2 + 14, 42), fill=GREEN if online else YEL)
    d.rounded_rectangle((20, 70, S - 20, S + 40), 46, fill=(40, 62, 120), outline=YEL, width=6)
    d.rounded_rectangle((44, 98, S - 44, S + 12), 30, fill=(8, 14, 30))
    ey = 150
    for ex in (S // 2 - 42, S // 2 + 42):
        if blink: d.line((ex - 18, ey, ex + 18, ey), fill=CYAN, width=8)
        else: d.ellipse((ex - 18, ey - 22, ex + 18, ey + 22), fill=CYAN)
    if online: d.arc((S // 2 - 30, ey + 20, S // 2 + 30, ey + 56), 20, 160, fill=CYAN, width=6)
    else: d.arc((S // 2 - 30, ey + 34, S // 2 + 30, ey + 66), 200, 340, fill=CYAN, width=6)
    return im.resize((150, 196), Image.LANCZOS)

# ---------- fondo animado (red de nodos) ----------
class Network:
    def __init__(s, n=48, seed=7):
        r = random.Random(seed)
        s.nodes = [(r.uniform(-50, W + 50), r.uniform(-50, H + 50), r.uniform(0, 6.28), r.uniform(0.15, 0.4)) for _ in range(n)]
        pts = [(x, y) for x, y, _, _ in s.nodes]
        s.edges = set()
        for i, p in enumerate(pts):
            dd = sorted(range(len(pts)), key=lambda j: (pts[j][0] - p[0]) ** 2 + (pts[j][1] - p[1]) ** 2)
            for j in dd[1:4]:
                s.edges.add((min(i, j), max(i, j)))
        s.edges = sorted(s.edges)
        s.order = list(range(n)); r.shuffle(s.order)
        base = Image.new("RGB", (W, H), NAVY)
        d = ImageDraw.Draw(base)
        for y in range(H):
            k = y / H
            d.line((0, y, W, y), fill=tuple(int(NAVY[i] * (1 - k) + NAVY2[i] * k) for i in range(3)))
        # viñeta
        yy, xx = np.mgrid[0:H, 0:W]
        v = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
        v = np.clip(1 - 0.55 * np.clip(v - 0.55, 0, 1), 0.45, 1)
        arr = (np.asarray(base).astype(np.float32) * v[..., None]).astype(np.uint8)
        s.base = Image.fromarray(arr)

    def frame(s, t, lit):
        """lit: fracción de nodos encendidos (0..1)."""
        im = s.base.copy()
        d = ImageDraw.Draw(im)
        n = len(s.nodes)
        on = set(s.order[:int(round(lit * n))])
        P = []
        for x, y, ph, sp in s.nodes:
            P.append((x + 18 * math.sin(t * sp + ph), y + 14 * math.cos(t * sp * 0.8 + ph)))
        for i, j in s.edges:
            a, b = P[i], P[j]
            if i in on and j in on:
                d.line((a, b), fill=(28, 70, 110), width=2)
                k = (t * 0.35 + (i * 7 + j) * 0.137) % 1.0
                px, py = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
                d.ellipse((px - 3, py - 3, px + 3, py + 3), fill=(90, 200, 240))
            else:
                d.line((a, b), fill=(22, 30, 54), width=2)
        for i, (x, y) in enumerate(P):
            if i in on:
                d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(70, 180, 230))
            else:
                d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(34, 44, 74))
        return im

# ---------- elementos ----------
class E:
    """Imagen animada. (cx, cy) = centro. enter: pop/up/down/left/right/fade/zoom. float: amplitud de flotación."""
    def __init__(s, img, cx, cy, t0, t1=None, enter="up", dur=0.55, float_amp=6, exit="fade"):
        s.img, s.cx, s.cy, s.t0, s.t1, s.enter, s.dur, s.fa, s.exit = img, cx, cy, t0, t1, enter, dur, float_amp, exit
        s.ph = (cx * 0.013 + cy * 0.007) % 6.28

    def draw(s, fr, t):
        if t < s.t0 or (s.t1 is not None and t >= s.t1): return
        k = clamp((t - s.t0) / s.dur)
        a = ease_out(k); sc = 1.0; dx = dy = 0
        if s.enter == "pop": sc = 0.3 + 0.7 * ease_back(k, 2.2) if k < 1 else 1.0
        elif s.enter == "zoom": sc = 1.6 - 0.6 * ease_out(k)
        elif s.enter == "up": dy = 60 * (1 - a)
        elif s.enter == "down": dy = -60 * (1 - a)
        elif s.enter == "left": dx = -140 * (1 - a)
        elif s.enter == "right": dx = 140 * (1 - a)
        alpha = a if s.enter != "pop" else clamp(k * 3)
        if s.t1 is not None and s.t1 - t < 0.35:
            q = (s.t1 - t) / 0.35
            alpha = min(alpha, q)
            if s.exit == "pop": sc *= 0.7 + 0.3 * q
        dy += s.fa * math.sin(t * 1.6 + s.ph)
        img = s.img
        if abs(sc - 1) > 0.01:
            img = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))), Image.BILINEAR)
        if alpha < 0.99:
            img = img.copy(); img.putalpha(img.getchannel("A").point(lambda v, al=alpha: int(v * al)))
        fr.paste(img, (int(s.cx - img.width / 2 + dx), int(s.cy - img.height / 2 + dy)), img)

class Dyn:
    """fn(t) -> (img, cx, cy) o None, redibujado cada frame."""
    def __init__(s, fn, t0=0, t1=None, fade=0.35):
        s.fn, s.t0, s.t1, s.fade = fn, t0, t1, fade
    def draw(s, fr, t):
        if t < s.t0 or (s.t1 is not None and t >= s.t1): return
        r = s.fn(t - s.t0)
        if not r: return
        img, cx, cy = r
        al = clamp((t - s.t0) / s.fade) if s.fade else 1
        if s.t1 is not None: al = min(al, clamp((s.t1 - t) / 0.35))
        if al < 0.99:
            img = img.copy(); img.putalpha(img.getchannel("A").point(lambda v: int(v * al)))
        fr.paste(img, (int(cx - img.width / 2), int(cy - img.height / 2)), img)

class KText:
    """Título cinético: palabras que aparecen una por una con rebote."""
    def __init__(s, text, size, cx, cy, t0, color=YEL, stagger=0.09, t1=None, maxw=1500, highlight=None):
        f = F(size, "ExtraBold")
        s.words = []
        lines = []
        for para in text.split("\n"):
            lines += wrap(para, f, maxw)
        lh = int(size * 1.12)
        y0 = cy - lh * len(lines) / 2
        idx = 0
        sp = f.getlength(" ")
        for li, l in enumerate(lines):
            ws = l.split(" ")
            imgs = [text_img(w, size, (highlight.get(w, color) if highlight else color)) for w in ws]
            total = sum(i.width - 20 for i in imgs) + sp * (len(ws) - 1)
            x = cx - total / 2
            for im in imgs:
                s.words.append(E(im, x + (im.width - 20) / 2, y0 + li * lh + lh / 2, t0 + idx * stagger, t1, "pop", 0.45, 3))
                x += im.width - 20 + sp; idx += 1
    def draw(s, fr, t):
        for w in s.words: w.draw(fr, t)

def count_text(t, t0, dur, v0, v1, fmt):
    k = ease_out(clamp((t - t0) / dur))
    return fmt(v0 + (v1 - v0) * k)

def thousands(v):
    return f"{int(round(v)):,}".replace(",", ".")

# ---------- subtítulos ----------
def caption_chunks(sents):
    f = F(42, "SemiBold")
    out = []
    for s in sents:
        lines = wrap(s["text"], f, 1350)
        ng = max(1, math.ceil(len(lines) / 2))
        words = s["text"].split()
        per = math.ceil(len(words) / ng)
        groups = []
        for i in range(0, len(words), per):
            txt = " ".join(words[i:i + per])
            g = wrap(txt, f, 1350)
            if len(g) == 2:
                for extra in (60, 120, 200, 320):
                    g2 = wrap(txt, f, min(1350, f.getlength(txt) / 2 + extra))
                    if len(g2) <= 2: g = g2; break
            groups.append(g)
        total = sum(len(" ".join(g)) for g in groups)
        t = s["start"]
        for g in groups:
            d = (s["end"] - s["start"]) * len(" ".join(g)) / total
            out.append((t, t + d, g)); t += d
    return out

def caption_img(lines):
    f = F(42, "SemiBold")
    lh = 58
    w = int(max(f.getlength(l) for l in lines)) + 70
    im = Image.new("RGBA", (w, lh * len(lines) + 34), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 18, fill=(0, 0, 0, 170))
    for i, l in enumerate(lines):
        d.text(((w - f.getlength(l)) // 2, 14 + i * lh), l, font=f, fill=WHITE)
    return im

# ---------- efectos de cuadro ----------
def glitch(fr, amount, seed):
    a = np.asarray(fr).copy()
    r = random.Random(seed)
    sh = int(14 * amount)
    a[..., 0] = np.roll(a[..., 0], sh, axis=1)
    a[..., 2] = np.roll(a[..., 2], -sh, axis=1)
    for _ in range(int(8 * amount)):
        y = r.randint(0, H - 40); h = r.randint(8, 40); dx = r.randint(-60, 60)
        a[y:y + h] = np.roll(a[y:y + h], dx, axis=1)
    return Image.fromarray(a)

def camera(fr, z, ox=0, oy=0):
    if z <= 1.001 and not ox and not oy: return fr
    cw, ch = W / z, H / z
    x0 = (W - cw) / 2 + ox; y0 = (H - ch) / 2 + oy
    return fr.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
