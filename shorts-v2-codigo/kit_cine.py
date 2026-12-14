"""Kit de Shorts formato CINE v3 (aprobado 2 dic 2026): mundo cinematográfico, cámara suave, fundidos,
subtítulos arriba (2-4 palabras) sincronizados con la voz, etiquetas flotantes, cierre con Beta.
Un Short = lista de escenas (una por frase). Cada escena: fn(lt, D) -> imagen RGBA 1080x1920."""
import math, random, os, sys, json, re, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from multiprocessing import Pool
import demo_cine as dc
from demo_cine import VW, VH, FPS, grad, soft, paste_c, lerp, lerpc, seg, YEL, WHITE, RED, CYAN, GREEN, ORANGE, VIG
import demo_cine2 as d2
from demo_cine2 import chip_img, coin_img, car_img, bg_world, build_lot
from engine import F, clamp, ease_out, ease_in_out, ease_back
from characters import person, host
import v03_scenes as V          # dibujos sueltos (tarjeta, calendario, fábrica, camión, avión, íconos)

LEAD = 0.25                     # silencio antes de la voz
XF = 0.32                       # duración del fundido entre escenas

# ---------------- utilidades de dibujo ----------------
def tag(fr, lt, t0, x, y, text, col=WHITE, txtc=(20, 18, 30)):
    if lt >= t0: dc.chip(fr, lt, t0, x, y, text, col, txtc)

def glow(fr, x, y, size, col, a=200, power=1.8):
    if size < 4 or a <= 0: return
    g = soft(int(size), col, int(min(255, a)), power); fr.alpha_composite(g, (int(x - g.width / 2), int(y - g.height / 2)))

def img_scale(im, s):
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)

def man(fr, lt, x, base, s=1.2, **kw):
    """persona con la base (pies) en base"""
    p = person(lt, **kw); p = img_scale(p, s)
    fr.alpha_composite(p, (int(x - p.width / 2), int(base - p.height)))

def shadow_floor(fr, x, y, w):
    g = soft(int(w), (0, 0, 0), 150, 1.4); g = g.resize((int(w), int(w * 0.18)))
    fr.alpha_composite(g, (int(x - w / 2), int(y - w * 0.09)))

def dark(fr, a):
    fr.alpha_composite(Image.new("RGBA", (VW, VH), (6, 4, 16, int(a))))

def big_text(fr, txt, y, size=150, col=WHITE, k=1.0, x=VW / 2):
    if k <= 0: return
    f = F(size, "Black"); tw = int(ImageDraw.Draw(fr).textlength(txt, font=f))
    im = Image.new("RGBA", (tw + 80, int(size * 1.5)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((40, size * 0.15), txt, font=f, fill=col + (255,))
    sh = im.filter(ImageFilter.GaussianBlur(14)); sh = Image.merge("RGBA", (*Image.new("RGB", im.size, (0, 0, 0)).split(), sh.getchannel("A")))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.alpha_composite(sh); out.alpha_composite(im)
    s = max(0.05, ease_back(clamp(k)))
    if tw + 80 > VW - 40: s *= (VW - 40) / (tw + 80)
    paste_c(fr, img_scale(out, s), x, y)

# ---------------- fondos ----------------
def bg_dusk(lt, D, cx=560, cy=1450, z0=1.05, z1=1.15, dx=0, dy=0):
    k = ease_in_out(clamp(lt / max(D, 0.1)))
    return bg_world(cx + dx * k, cy + dy * k, lerp(z0, z1, k))

_FACT = None
def bg_factory(lt, alarm=0.0):
    global _FACT
    if _FACT is None:
        f = grad(VW, VH, [(0, (16, 14, 28)), (0.5, (40, 34, 56)), (0.72, (30, 26, 42)), (1, (10, 8, 16))])
        d = ImageDraw.Draw(f)
        for i in range(5):
            x = 120 + i * 210
            f.alpha_composite(soft(380, (255, 230, 190), 80, 1.8), (x - 190, 380 - 190))
            d.rectangle((x - 70, 372, x + 70, 384), fill=(255, 245, 225))
        for i in range(9):
            x = i * 135; d.line([(x, 300), (x, 1500)], fill=(46, 40, 62), width=10)
        d.rectangle((0, 1500, VW, VH), fill=(26, 22, 34))
        _FACT = f
    fr = _FACT.copy()
    if alarm > 0:
        b = 0.5 + 0.5 * math.sin(lt * 12)
        fr.alpha_composite(Image.new("RGBA", (VW, VH), (255, 30, 30, int(60 * b * alarm))))
        glow(fr, 900, 520, 420, (255, 40, 40), 200 * alarm)
        ImageDraw.Draw(fr).ellipse((880, 500, 920, 540), fill=(255, 90, 80))
    return fr

_SPACE = None
def bg_space(lt):
    global _SPACE
    if _SPACE is None:
        f = grad(VW, VH, [(0, (2, 3, 12)), (1, (8, 10, 30))]); d = ImageDraw.Draw(f); r = random.Random(2)
        for _ in range(400):
            x, y, s = r.uniform(0, VW), r.uniform(0, VH), r.uniform(0.6, 2.2); b = r.randint(120, 255)
            d.ellipse((x - s, y - s, x + s, y + s), fill=(b, b, 255))
        # planeta (arco) abajo
        f.alpha_composite(soft(2600, (70, 140, 255), 120, 1.3), (VW // 2 - 1300, 1500 - 1300 + 600))
        d.ellipse((-700, 1450, VW + 700, 1450 + 2400), fill=(20, 50, 100))
        d.ellipse((-680, 1470, VW + 680, 1470 + 2380), fill=(28, 70, 130))
        _SPACE = f
    return _SPACE.copy()

def bg_room(wall=(44, 40, 66), floor=(36, 30, 40), lamp=(255, 200, 140)):
    f = grad(VW, VH, [(0, tuple(int(c * 0.6) for c in wall)), (0.62, wall), (0.63, floor), (1, tuple(int(c * 0.6) for c in floor))])
    glow(f, 540, 600, 1300, lamp, 70, 1.5)
    return f

# ---------------- objetos ----------------
def factory_line(fr, lt, speed=160, stop_at=None, y=1330, car_col=(70, 74, 92), missing_at=None, robot=True):
    """banda con carros sin terminar; se detiene en stop_at (tiempo local)"""
    d = ImageDraw.Draw(fr)
    stp = seg(lt, stop_at, stop_at + 0.5) if stop_at is not None else 0
    tt = min(lt, stop_at) if stop_at is not None and lt > stop_at else lt
    d.rectangle((0, y, VW, y + 40), fill=(60, 62, 80)); d.rectangle((0, y + 40, VW, y + 65), fill=(30, 30, 40))
    off = (tt * speed) % 120
    for i in range(12):
        x = i * 120 - off; d.line([(x, y + 5), (x + 40, y + 35)], fill=(90, 92, 110), width=4)
    for i in range(-1, 4):
        x = (i * 520 + tt * speed) % 2080 - 520
        paste_c(fr, car_img(430, col=car_col), x, y - 80)
    if robot:
        ang = math.sin(lt * 3) * 18 * (1 - stp)
        bx, by = 540, 470
        j1 = (bx + 160 * math.sin(math.radians(30 + ang)), by + 300 * math.cos(math.radians(30 + ang)) * 0.8)
        j2 = (j1[0] - 120, j1[1] + 240)
        for p, q, w_ in (((bx, by), j1, 40), (j1, j2, 30)): d.line([p, q], fill=(240, 150, 40), width=w_)
        for p in ((bx, by), j1, j2): d.ellipse((p[0] - 26, p[1] - 26, p[0] + 26, p[1] + 26), fill=(60, 60, 70))
        d.rectangle((bx - 90, by - 80, bx + 90, by), fill=(70, 70, 82))
    if missing_at is not None and lt >= missing_at:
        missing_slot(fr, lt, missing_at, 540, 1000)
    return stp

def missing_slot(fr, lt, t0, x0, y0, s0=150):
    kk = seg(lt, t0, t0 + 0.4); bl = 0.5 + 0.5 * math.sin(lt * 10)
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    s = s0 * ease_back(kk); c = (255, 70, 60, int(255 * bl))
    dl.rounded_rectangle((x0 - s / 2, y0 - s / 2, x0 + s / 2, y0 + s / 2), 18, outline=c, width=8)
    dl.line([(x0 - s / 3, y0 - s / 3), (x0 + s / 3, y0 + s / 3)], fill=c, width=8)
    dl.line([(x0 + s / 3, y0 - s / 3), (x0 - s / 3, y0 + s / 3)], fill=c, width=8)
    fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(8))); fr.alpha_composite(L)

def truck(lt, w=620, lights=True):
    v = V.vehicle("camion", lt); v = img_scale(v, w / v.width)
    out = Image.new("RGBA", (v.width + 300, v.height + 120), (0, 0, 0, 0))
    if lights:
        out.alpha_composite(soft(int(w * 0.5), (255, 240, 200), 190, 1.6, 1.4, 0.5), (int(v.width + 150 - w * 0.12), int(60 + v.height * 0.55 - w * 0.125)))
    out.alpha_composite(v, (150, 60))
    return out

def plane(lt, w=700):
    p = V.plane_side(lt, w / 700, (225, 228, 238))
    out = Image.new("RGBA", (p.width + 100, p.height + 100), (0, 0, 0, 0))
    b = 0.5 + 0.5 * math.sin(lt * 8)
    out.alpha_composite(p, (50, 50))
    d = ImageDraw.Draw(out); d.ellipse((50 + p.width * 0.04 - 6, 50 + p.height * 0.1 - 6, 50 + p.width * 0.04 + 6, 50 + p.height * 0.1 + 6), fill=(255, 60, 60, int(255 * b)))
    return out

def counter(fr, lt, t0, t1, val, y, fmt="{:,}", suffix="", size=130, col=YEL, label=None):
    if lt < t0: return
    k = ease_out(seg(lt, t0, t1))
    txt = fmt.format(int(val * k)).replace(",", ".") + suffix
    big_text(fr, txt, y, size, col, seg(lt, t0, t0 + 0.35))
    if label: big_text(fr, label, y + size * 0.85, int(size * 0.38), WHITE, seg(lt, t0 + 0.1, t0 + 0.45))

_MAP = None
def world_map_img():
    global _MAP
    if _MAP is None:
        im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        col = (60, 90, 140, 255)
        for poly in ([(250, 250), (520, 200), (620, 330), (560, 470), (430, 520), (330, 430)],
                     [(500, 560), (620, 560), (660, 720), (600, 900), (540, 860), (500, 700)],
                     [(860, 230), (1060, 210), (1080, 340), (960, 380), (880, 330)],
                     [(900, 420), (1080, 420), (1120, 600), (1040, 800), (960, 780), (900, 600)],
                     [(1080, 200), (1560, 180), (1660, 330), (1560, 480), (1300, 520), (1120, 400)],
                     [(1500, 700), (1700, 690), (1730, 830), (1560, 840)],
                     [(1690, 280), (1720, 300), (1705, 380), (1680, 400), (1670, 350)]):   # Japón
            d.polygon(poly, fill=col)
        im = im.filter(ImageFilter.GaussianBlur(1.2))
        _MAP = im
    return _MAP

def map_view(fr, box, scale_to=VW, y=960, alpha=1.0):
    """recorta la región box=(x0,y0,x1,y1) del mapa (coordenadas 1920x1080) y la pega centrada"""
    m = world_map_img().crop(box); s = scale_to / m.width; m = img_scale(m, s)
    paste_c(fr, m, VW / 2, y, alpha)
    return lambda mx, my: (VW / 2 - m.width / 2 + (mx - box[0]) * s, y - m.height / 2 + (my - box[1]) * s)

def pin(fr, lt, t0, x, y, col=RED, label=None, lcol=WHITE):
    k = seg(lt, t0, t0 + 0.35)
    if k <= 0: return
    p = 0.5 + 0.5 * math.sin(lt * 6)
    glow(fr, x, y, 160 + 60 * p, col, 200 * k)
    s = 22 * ease_back(k); ImageDraw.Draw(fr).ellipse((x - s, y - s, x + s, y + s), fill=col + (255,), outline=WHITE, width=4)
    if label: dc.chip(fr, lt, t0 + 0.1, x, y - 90, label, lcol)

# ---------------- subtítulos (arriba, 2-4 palabras) ----------------
def chunks_for(sents, lines):
    out = []
    for txt, (st, du) in zip(sents, lines):
        words = txt.split(); groups, cur = [], []
        for w in words:
            if cur and (len(" ".join(cur + [w])) > 20 or len(cur) >= 4):
                groups.append(cur); cur = []
            cur.append(w)
        if cur: groups.append(cur)
        if len(groups) > 1 and len(groups[-1]) == 1 and len(" ".join(groups[-2] + groups[-1])) <= 24:
            last = groups.pop(); groups[-1] = groups[-1] + last
        tot = sum(len(" ".join(g)) + 1 for g in groups); acc = 0
        for g in groups:
            l = len(" ".join(g)) + 1
            a = st + du * acc / tot; acc += l; b = st + du * acc / tot
            out.append((a + LEAD, b + LEAD, g))
    return out

def draw_caps(fr, t, chunks):
    for i, (a, b, words) in enumerate(chunks):
        nb = chunks[i + 1][0] if i + 1 < len(chunks) else b + 0.6
        if not (a <= t < max(b, min(nb, b + 0.5))): continue
        n = len(words); lens = [len(w) + 1 for w in words]; tot = sum(lens)
        p = clamp((t - a) / max(b - a, 0.05)) * tot; cur = 0; acc = 0
        for j, l in enumerate(lens):
            if p >= acc: cur = j
            acc += l
        f = F(84, "ExtraBold"); d = ImageDraw.Draw(fr)
        widths = [d.textlength(w, font=f) for w in words]; sp = 22
        total = sum(widths) + sp * (n - 1)
        if total > VW - 80:
            f = F(int(84 * (VW - 80) / total), "ExtraBold"); widths = [d.textlength(w, font=f) for w in words]; total = sum(widths) + sp * (n - 1)
        x = VW / 2 - total / 2; y = 250; k = ease_out(seg(t, a, a + 0.2))
        L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        for j, w in enumerate(words):
            c = (YEL + (255,)) if j == cur else (WHITE + (255,) if j < cur else (255, 255, 255, 150))
            dl.text((x, y + (1 - k) * 26), w, font=f, fill=c); x += widths[j] + sp
        sh = L.filter(ImageFilter.GaussianBlur(8)); sh = Image.merge("RGBA", (*Image.new("RGB", L.size, (0, 0, 0)).split(), sh.getchannel("A")))
        fr.alpha_composite(sh); fr.alpha_composite(sh); fr.alpha_composite(L)
        return

# ---------------- cierre ----------------
def load_env(path):
    with wave.open(path) as w:
        sr = w.getframerate(); n = w.getnframes(); ch = w.getnchannels()
        a = np.frombuffer(w.readframes(n), np.int16).astype(np.float32)
    if ch > 1: a = a.reshape(-1, ch).mean(1)
    hop = sr // FPS
    r = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a) - hop, hop)]) / 32768
    r = r / (r.max() + 1e-6)
    return np.clip((np.convolve(r, [0.25, 0.5, 0.25], mode="same") - 0.12) * 1.4, 0, 1), len(a) / sr

def cta_frame(t, dur, env):
    fr = bg_world(560, 1500, 1.1 + 0.02 * t); dark(fr, 120)
    glow(fr, 540, 820, 1100, (60, 140, 255), 120)
    mo = float(env[min(len(env) - 1, int(t * FPS))]) if env is not None else 0.4 * max(0, math.sin(t * 15))
    k = ease_back(clamp(t / 0.5), 2)
    hm = host(t, mo, "happy", wave=True, scale=1.0); hm = img_scale(hm, 1.35 * (0.4 + 0.6 * k))
    fr.alpha_composite(hm, (int(540 - hm.width / 2), int(860 - hm.height / 2)))
    tc = min(1.8, dur - 1.2); pressed = t > tc
    btn = Image.new("RGBA", (660, 156), (0, 0, 0, 0)); d = ImageDraw.Draw(btn)
    d.rounded_rectangle((0, 0, 659, 155), 78, fill=(90, 96, 112) if pressed else (230, 40, 40))
    f = F(66, "ExtraBold"); txt = "SUSCRITO" if pressed else "SUSCRÍBETE"
    d.text((330 - f.getlength(txt) / 2, 38), txt, font=f, fill=WHITE)
    bs = (0.92 if tc < t < tc + 0.15 else 1.0) * (0.5 + 0.5 * ease_back(clamp(t / 0.5)))
    paste_c(fr, img_scale(btn, bs), 540, 1360, clamp(t * 3))
    hx = 540 + 150 + 300 * (1 - ease_out(clamp((t - 0.4) / 1.0))); hy = 1410 + 260 * (1 - ease_out(clamp((t - 0.4) / 1.0)))
    cur = Image.new("RGBA", (90, 120), (0, 0, 0, 0)); cd = ImageDraw.Draw(cur)
    cd.polygon([(10, 5), (10, 95), (32, 74), (50, 112), (64, 105), (46, 68), (78, 66)], fill=WHITE, outline=(20, 20, 30))
    paste_c(fr, cur, hx, hy, clamp((t - 0.3) * 3))
    if pressed: glow(fr, 540, 1360, 700 * seg(t, tc, tc + 0.4), (255, 220, 120), 160 * (1 - seg(t, tc + 0.4, tc + 1.2)))
    tag(fr, t, 0.4, 540, 1580, "VIDEO COMPLETO EN EL CANAL", YEL)
    return fr

def end_frame(t, dur, share):
    fr = bg_world(560, 1500, 1.12 + 0.02 * t); dark(fr, 140)
    glow(fr, 540, 900, 1000, (60, 140, 255), 110)
    k = ease_back(clamp(t / 0.35), 2)
    hm = host(t, 0.0, "happy", wave=True, scale=1.0); hm = img_scale(hm, 0.9 * (0.4 + 0.6 * k))
    fr.alpha_composite(hm, (int(540 - hm.width / 2), int(700 - hm.height / 2)))
    big_text(fr, "ENVÍASELO A", 1130, 78, WHITE, seg(t, 0.05, 0.35))
    big_text(fr, share, 1230, 70, YEL, seg(t, 0.15, 0.45))
    tc = 0.9; pressed = t > tc
    btn = Image.new("RGBA", (560, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(btn)
    d.rounded_rectangle((0, 0, 559, 129), 65, fill=(90, 96, 112) if pressed else (230, 40, 40))
    f = F(56, "ExtraBold"); txt = "SUSCRITO" if pressed else "SUSCRÍBETE"
    d.text((280 - f.getlength(txt) / 2, 32), txt, font=f, fill=WHITE)
    paste_c(fr, img_scale(btn, (0.92 if tc < t < tc + 0.12 else 1.0) * (0.5 + 0.5 * ease_back(clamp((t - 0.2) / 0.35)))), 540, 1460, clamp((t - 0.2) * 4))
    if pressed: glow(fr, 540, 1460, 600 * seg(t, tc, tc + 0.3), (255, 220, 120), 150 * (1 - seg(t, tc + 0.3, tc + 1.0)))
    return fr

# ---------------- render ----------------
SPLIT = lambda t: [p for p in re.split(r'(?<=[.!?])\s+(?=[¿¡A-ZÁÉÍÓÚÑ])', t.strip()) if p]

class Short:
    def __init__(self, n, scenes, music_off=0.0, base="/home/claude/v03s", share=None):
        self.n = n; self.scenes = scenes; self.share = share
        TX = open(f"{base}/textos.txt").read().strip().split("\n")
        self.sents = SPLIT(TX[n - 1])
        self.lines = json.load(open(f"{base}/lines{n}.json"))
        assert len(self.sents) == len(self.lines) == len(scenes), (len(self.sents), len(self.lines), len(scenes))
        self.voz = f"{base}/voz/S{n}.wav"
        vd = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", self.voz], capture_output=True, text=True).stdout)
        self.vend = LEAD + vd + 0.35
        self.starts = [0.0] + [LEAD + s for s, _ in self.lines[1:]] + [self.vend]
        self.chunks = chunks_for(self.sents, self.lines)
        self.cta = "/home/claude/v03s/voz/cta.wav"
        if share:
            self.env, self.cta_dur = None, 2.0
        else:
            self.env, cl = load_env(self.cta)
            self.cta_dur = cl + 0.7
        self.T = self.vend + self.cta_dur
        self.music_off = music_off

    def scene_at(self, i, t):
        a, b = self.starts[i], self.starts[i + 1]
        fr = self.scenes[i](t - a, b - a)
        # cámara: golpe suave al entrar y acercamiento continuo
        lt = t - a; z = 1.0 + 0.035 * clamp(lt / max(b - a, 0.1)) + 0.04 * (1 - ease_out(clamp(lt / 0.35)))
        if z > 1.001:
            cw, ch = VW / z, VH / z; x0, y0 = (VW - cw) / 2, (VH - ch) / 2
            fr = fr.resize((VW, VH), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
        return fr

    def frame(self, t):
        if t >= self.vend:
            fr = end_frame(t - self.vend, self.cta_dur, self.share) if self.share else cta_frame(t - self.vend, self.cta_dur, self.env)
            if t < self.vend + XF:
                prev = self.scene_at(len(self.scenes) - 1, self.vend - 0.01)
                k = ease_in_out(seg(t, self.vend, self.vend + XF)); fr.putalpha(int(255 * k)); prev.alpha_composite(fr); fr = prev
        else:
            i = max(j for j in range(len(self.scenes)) if self.starts[j] <= t)
            fr = self.scene_at(i, t)
            if i > 0 and t < self.starts[i] + XF:
                prev = self.scene_at(i - 1, t)
                k = ease_in_out(seg(t, self.starts[i], self.starts[i] + XF)); fr.putalpha(int(255 * k)); prev.alpha_composite(fr); fr = prev
            fr.alpha_composite(VIG); fr.alpha_composite(TOPBAND)
            draw_caps(fr, t, self.chunks)
        ImageDraw.Draw(fr).rectangle((0, 0, VW * t / self.T, 10), fill=YEL)
        return fr.convert("RGB")

    def portada(self, out, t=1.0):
        """Portada llamativa (13 dic 2026): el cuadro del gancho (pregunta gigante + persona + objeto),
        sin subtítulos, sin banda superior ni barra de progreso. JPEG 1080x1920 para YouTube/TikTok."""
        global _CUR
        _CUR = self
        fr = self.scene_at(0, t)
        fr.alpha_composite(VIG)
        fr.convert("RGB").save(out, quality=90)
        return out

    def render(self, out, frames=None, procs=4):
        global _CUR
        _CUR = self
        if frames:
            for t in frames: self.frame(t).resize((540, 960)).save(f"chk_s{self.n}_{t}.png")
            return
        mudo = out + ".mudo.mp4"; n = int(self.T * FPS)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", mudo], stdin=subprocess.PIPE)
        with Pool(procs) as pool:
            for b in pool.imap(_rf, range(n), chunksize=6): p.stdin.write(b)
        p.stdin.close()
        if p.wait() != 0: raise SystemExit("ffmpeg falló")
        T = self.T; mo = self.music_off; L = int(LEAD * 1000)
        if self.share:
            fc = (f"[1:a]adelay={L}|{L},apad=whole_dur={T}[v0];"
                  f"[2:a]atrim={mo}:{mo + T},asetpts=PTS-STARTPTS,apad=whole_dur={T},volume=0.22,afade=t=in:d=0.6,afade=t=out:st={T - 1.0}:d=1.0[m];"
                  "[v0]asplit=2[v][sc];[m][sc]sidechaincompress=threshold=0.04:ratio=5:attack=20:release=400[md];"
                  "[v][md]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
            ins = ["-i", mudo, "-i", self.voz, "-i", "/home/claude/video03/music.wav"]
        else:
            fc = (f"[1:a]adelay={L}|{L}[vz];[3:a]adelay={int(self.vend*1000 + 150)}|{int(self.vend*1000 + 150)}[ct];"
                  f"[vz][ct]amix=inputs=2:normalize=0,apad=whole_dur={T}[v0];"
                  f"[2:a]atrim={mo}:{mo + T},asetpts=PTS-STARTPTS,apad=whole_dur={T},volume=0.22,afade=t=in:d=0.6,afade=t=out:st={T - 0.9}:d=0.9[m];"
                  "[v0]asplit=2[v][sc];[m][sc]sidechaincompress=threshold=0.04:ratio=5:attack=20:release=400[md];"
                  "[v][md]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
            ins = ["-i", mudo, "-i", self.voz, "-i", "/home/claude/video03/music.wav", "-i", self.cta]
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error"] + ins +
                       ["-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                        "-t", f"{T:.3f}", out + ".part.mp4"], check=True)
        os.replace(out + ".part.mp4", out); os.remove(mudo)
        print("listo", out, round(T, 1), "s")

_CUR = None
def _topband():
    a = np.zeros((VH, VW, 4), np.uint8); y = np.arange(VH)
    a[..., 3] = (np.clip(1 - y / 520, 0, 1) ** 1.5 * 150).astype(np.uint8)[:, None]
    return Image.fromarray(a)
TOPBAND = _topband()
def _rf(i): return _CUR.frame(i / FPS).tobytes()
