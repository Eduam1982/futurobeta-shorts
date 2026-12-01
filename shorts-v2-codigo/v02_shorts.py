"""Video 02 GPS · 7 Shorts en formato v2 (vertical a pantalla completa).
Uso: python3 v02_shorts.py N [t1 t2 ...]   (N = 1..7; con tiempos solo saca cuadros de revisión)"""
import sys, copy
import kit_parts as KP
_V = dict(VW=KP.VW, VH=KP.VH, GROUND=KP.GROUND, BUILD=copy.deepcopy(KP.BUILD), STARS=list(KP.STARS))
from kit import *
import kit_long as KL   # piezas (vehículos, relojes, satélites...); cambia los globales de kit_parts
for k_, v_ in _V.items(): setattr(KP, k_, v_)   # volver a vertical
from kit_long import (phone_screen, map_content, clock_face, digital, vehicle, plane, plane_side, tower_cell, bank, pylon,
                      bubble, sat_mini, bill)
from v02_scenes_b import tractor, drone
from engine import cross_mark, check_mark, glitch as _gl

V = "/home/claude/video02/"
TL = V + "timeline.json"
G = 1450  # suelo vertical
SUB = {"veinticuatro horas": "24 horas", "treinta y un": "31", "veinte mil": "20.000", "mil novecientos ochenta y tres": "1983",
       "doscientas sesenta y nueve": "269", "año dos mil": "año 2000", "veintiséis de enero de dos mil dieciséis": "26 de enero de 2016",
       "SVN veintitrés": "SVN 23", "Quince": "15", "trece millonésimas": "13 millonésimas", "doce horas": "12 horas",
       "dos mil veinticuatro": "2024", "mil quinientos": "1.500", "diez de mayo": "10 de mayo", "veinte años": "20 años",
       "tres metros": "3 metros", "treinta y ocho": "38", "diez kilómetros": "10 km"}

def S(ids, skip=0):
    segs, dur, sents = sents_from(TL, ids, skip=skip)
    for s in sents:
        for a, b in SUB.items(): s["text"] = s["text"].replace(a, b)
    return segs, dur, sents

# ---------- utilidades verticales ----------
def pop(lt, t0, d=0.35):
    k = clamp((lt - t0) / d)
    return k, (0.3 + 0.7 * ease_back(k, 2.2) if k < 1 else 1.0)

def cchip(fr, txt, col, size, y, lt, t0, x=None, fg=None, t1=None):
    if lt < t0 or (t1 is not None and lt > t1): return
    k, sc = pop(lt, t0)
    im = chip(txt, col, size, fg if fg else (WHITE if col == RED else NAVY2))
    if im.width > VW - 60: sc *= (VW - 60) / im.width
    paste(fr, im, VW / 2 if x is None else x, y, clamp(k * 3), sc)

def btext(fr, txt, size, col, y, lt, t0, x=None, t1=None):
    if lt < t0 or (t1 is not None and lt > t1): return
    k, sc = pop(lt, t0, 0.4)
    im = text_img(txt, size, col)
    if im.width * sc > VW - 60: sc *= (VW - 60) / (im.width * sc)
    paste(fr, im, VW / 2 if x is None else x, y, clamp(k * 3), sc * (1 + (0.015 * math.sin(lt * 8) if k >= 1 else 0)))

def vgrad(top, bot):
    fr = Image.new("RGBA", (VW, VH), (0, 0, 0, 255)); d = ImageDraw.Draw(fr)
    for y in range(0, VH, 6):
        k = y / VH
        d.rectangle((0, y, VW, y + 6), fill=tuple(int(top[i] * (1 - k) + bot[i] * k) for i in range(3)))
    return fr

def vcity(top=(120, 180, 240), bot=(200, 225, 250), bcol=(70, 90, 130), win=(170, 200, 235)):
    fr = vgrad(top, bot); d = ImageDraw.Draw(fr)
    for x, w, h, off, wins, col in KP.BUILD:
        c = tuple(int(bcol[i] * (0.85 + 0.15 * ((x // 7) % 3) / 2)) for i in range(3))
        d.rectangle((x, G - h, x + w, G), fill=c)
        for wx, wy, on in wins:
            d.rectangle((x + wx, G - h + wy, x + wx + 30, G - h + wy + 38), fill=win)
    d.rectangle((0, G, VW, VH), fill=(52, 54, 66)); d.rectangle((0, G + 30, VW, G + 40), fill=(90, 92, 104))
    return fr

def dark(fr, a=120):
    ly, ld = layer(); ld.rectangle((0, 0, VW, VH), fill=(0, 0, 0, a)); fr.alpha_composite(ly)

def ctrl_room(lt, alarm=False):
    fr = Image.new("RGBA", (VW, VH), (20, 26, 48, 255)); d = ImageDraw.Draw(fr)
    for i in range(2):
        for j in range(2):
            x = 80 + i * 480; y = 200 + j * 330
            d.rounded_rectangle((x, y, x + 440, y + 280), 14, fill=(10, 16, 30), outline=(70, 90, 140), width=6)
            for k in range(5):
                col = RED if alarm and (int(lt * 4) + i + j + k) % 3 == 0 else GREEN
                d.rectangle((x + 30, y + 40 + k * 44, x + 30 + 80 + ((i * 37 + j * 71 + k * 53) % 280), y + 60 + k * 44), fill=col)
    d.rectangle((0, 1300, VW, VH), fill=(34, 40, 62))
    return fr

def desk(fr):
    ImageDraw.Draw(fr).rounded_rectangle((40, 1200, 1040, 1330), 20, fill=(50, 60, 96))

def upper(fr, p, x, base, frac=0.68):
    fr.alpha_composite(p.crop((0, 0, p.width, int(p.height * frac))), (int(x - p.width / 2), int(base - p.height * frac)))

def walker(lt, x0, x1, t0, dur, **kw):
    k = ease_in_out(clamp((lt - t0) / dur))
    p = person(lt, walk=(lt * 9) if t0 < lt < t0 + dur else None, **kw)
    if x1 < x0: p = p.transpose(Image.FLIP_LEFT_RIGHT)
    return p, x0 + (x1 - x0) * k

def vplane_route(fr, lt, t0, dur, der=None):
    """mapa vertical con ruta que se desvía hacia zona roja; der = momento del derribo (tiempo local)"""
    d = ImageDraw.Draw(fr)
    for i in range(9): d.line((i * 135, 0, i * 135, VH), fill=(24, 40, 70), width=2)
    for i in range(15): d.line((0, i * 135, VW, i * 135), fill=(24, 40, 70), width=2)
    ly, ld = layer(); ld.rectangle((520, 150, 1060, 760), fill=(240, 64, 64, 50)); ld.rectangle((520, 150, 1060, 760), outline=(240, 64, 64, 200), width=5); fr.alpha_composite(ly)
    paste(fr, text_img("ESPACIO AÉREO", 36, RED), 790, 200); paste(fr, text_img("SOVIÉTICO", 36, RED), 790, 245)
    d = ImageDraw.Draw(fr)
    for y in range(1450, 300, -40): d.line((300, y, 300, y - 20), fill=(150, 160, 185), width=4)
    paste(fr, text_img("Ruta prevista", 30, GREY), 300, 1490)
    k = clamp((lt - t0) / dur)
    path = lambda q: (300 + 500 * q * q, 1450 - 1050 * q)
    pts = [path(q * k) for q in [i / 30 for i in range(31)]]
    ImageDraw.Draw(fr).line(pts, fill=YEL, width=8)
    x, y = path(k)
    if der is None or lt < der:
        paste(fr, plane(160, WHITE, 25 * k), x, y)
    else:
        paste(fr, cross_mark(150), x, y, 1, pop(lt, der)[1])

def earth_sats(fr, lt, n=7, bad_t=None, clocks=False, y=1350, size=1100):
    paste(fr, globe(lt, size, 0.8).convert("RGBA"), VW / 2, y + size * 0.3)
    pts = []
    for k in range(n):
        a = math.radians(-165 + k * (150 / (n - 1))) + lt * 0.05
        x = VW / 2 + 620 * math.cos(a); yy = y + size * 0.3 + 900 * math.sin(a)
        pts.append((x, yy))
        bad = bad_t is not None and lt > bad_t + k * 0.12
        paste(fr, sat_mini(lt + k, 0.3, bad), x, yy)
        if clocks: paste(fr, clock_face(lt, 3, k * 10, 70, rim=RED if bad else CYAN, spin=4 if bad else 0), x + 70, yy - 70)
    return pts

def rings_v(fr, x, y, t, col=CYAN, n=3, maxr=160, speed=1.0, width=6):
    ly, d = layer()
    for k in range(n):
        q = (t * speed + k / n) % 1; r = maxr * q
        d.ellipse((x - r, y - r, x + r, y + r), outline=col + (int(230 * (1 - q)),), width=width)
    fr.alpha_composite(ly)

def sig(fr, a, b, t, col=CYAN, n=4):
    ly, d = layer()
    d.line((a, b), fill=col + (110,), width=4)
    for k in range(n):
        q = (t * 0.9 + k / n) % 1
        x = a[0] + (b[0] - a[0]) * q; y = a[1] + (b[1] - a[1]) * q
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=col + (230,))
    fr.alpha_composite(ly)

def beta_big(fr, lt, x, y, sc=1.0, mood="surprised", point=True, wave=False):
    hm = host(lt, max(0, 0.5 + 0.5 * math.sin(lt * 15)), mood, scale=sc, point=point, wave=wave)
    paste(fr, hm, x, y, 1, pop(lt, 0.0, 0.4)[1])

def farm_v(lt, aur=0.0):
    fr = vgrad((120, 170, 230) if aur == 0 else (30, 30, 70), (220, 230, 240) if aur == 0 else (90, 80, 130)); d = ImageDraw.Draw(fr)
    if aur > 0:
        ly, ld = layer()
        for i in range(4):
            pts = [(x, 300 + i * 60 + 50 * math.sin(x * 0.008 + lt * 1.3 + i)) for x in range(0, VW + 40, 40)]
            ld.line(pts, fill=((60, 255, 150) if i % 2 == 0 else (150, 90, 255)) + (int(120 * aur),), width=30 - i * 5)
        fr.alpha_composite(ly); d = ImageDraw.Draw(fr)
    d.rectangle((0, 900, VW, VH), fill=(110, 80, 50))
    for i in range(-8, 16):
        d.line((540 + (i - 4) * 30, 900, 540 + (i - 4) * 200, VH), fill=(90, 160, 70), width=10)
    return fr

# ======================= SHORT 1: el GPS es un reloj ======================
def s1():
    segs, dur, sents = S(["gancho", "como"]); st = [s["start"] for s in sents]
    hora = st[1] + 2.0
    def b_mapa(lt, L):
        fr = vcity((255, 170, 110), (255, 220, 170), (90, 70, 110), (200, 170, 190))
        p, x = walker(lt, -150, 300, 0.0, 2.0, skin=1, hair=2, shirt=1, hair_style="short", mood="surprised" if lt > 2.0 else "neutral",
                      pose="stand" if lt < 2.0 else "phone", phone_state="error" if lt > 2.0 else "ok", seed=1, scale=1.15)
        paste_base(fr, p, x, G + 20)
        cx = 1400 - 900 * ease_out(clamp((lt - 0.5) / 2.0))
        paste_base(fr, vehicle("taxi", lt).transpose(Image.FLIP_LEFT_RIGHT), cx + 200, G + 140)
        lost = clamp((lt - 1.0) / 1.5)
        paste(fr, phone_screen(lt, 420, 780, "map", map_content(lt, lost)), 700, 800, 1, pop(lt, 0.2, 0.4)[1], rot=4 * math.sin(lt * 3))
        if lt > 1.6: paste(fr, bubble("BUSCANDO GPS...", 40), 700, 330, clamp((lt - 1.6) * 3))
        fr = cam(fr, 1.0 + 0.06 * lt / L, *shake(lt, 0.3, 0.5, 26))
        if 0.25 < lt < 0.55: fr = flash(fr, 230 * (1 - (lt - 0.25) / 0.3))
        return fr
    def b_hora(lt, L):
        fr = vcity((60, 30, 60), (120, 60, 90), (60, 40, 80), (90, 60, 90))
        tt = lt; hh = hora - st[1] + 0.15
        broke = tt > hh
        paste_base(fr, bank(1.0, bad=broke, t=lt), 760, G)
        paste_base(fr, tower_cell(lt, ok=not broke, size=0.9), 200, G)
        txt = "--:--" if broke and int(lt * 6) % 2 else ("06:00" if not broke else "88:88")
        paste(fr, digital(txt, 110, RED if broke else GREEN), VW / 2, 300)
        if broke:
            k, sc = pop(tt, hh, 0.45)
            paste(fr, clock_face(lt, 6, 0, 520, ring=True, spin=-8), VW / 2, 780, clamp(k * 3), sc)
        fr = cam(fr, 1.0 + 0.05 * lt / L, *shake(tt, hh, 0.6, 34))
        if hh < tt < hh + 0.3: fr = flash(fr, 200 * (1 - (tt - hh) / 0.3), (255, 80, 80))
        if broke: btext(fr, "LA HORA", 200, RED, 1250, tt, hh + 0.1)
        return fr
    def b_que(lt, L):
        fr = space_bg(lt)
        beta_big(fr, lt, VW / 2, 1300, 1.2)
        btext(fr, "¿QUÉ ES", 150, WHITE, 380, lt, 0.05); btext(fr, "EL GPS?", 180, YEL, 560, lt, 0.3)
        return cam(fr, 1.0 + 0.06 * lt / L)
    def b_31(lt, L):
        fr = space_bg(lt + 3)
        earth_sats(fr, lt, 7)
        n = int(31 * ease_out(clamp(lt / 1.4)))
        btext(fr, f"{n} SATÉLITES", 120, YEL, 300, lt, 0.0)
        km = int(20200 * ease_out(clamp((lt - 1.2) / 1.6)))
        if lt > 1.2: btext(fr, f"{km:,} KM DE ALTURA".replace(",", "."), 76, CYAN, 440, lt, 1.2)
        return cam(fr, 1.0 + 0.05 * lt / L)
    def b_relojes(lt, L):
        fr = space_bg(lt + 6)
        pts = earth_sats(fr, lt, 7, clocks=True)
        for k, (x, y) in enumerate(pts): rings_v(fr, x, y, lt + k * 0.3, CYAN, 2, 130, 0.8, 4)
        cchip(fr, "RELOJES ATÓMICOS A BORDO", YEL, 56, 300, lt, 0.3)
        cchip(fr, "TRANSMITEN: DÓNDE ESTÁN Y QUÉ HORA ES", CYAN, 42, 410, lt, 2.4)
        return cam(fr, 1.0 + 0.05 * lt / L)
    def b_celular(lt, L):
        fr = space_bg(lt + 9)
        sats = [(160, 300), (420, 200), (700, 230), (950, 330)]
        px, py = VW / 2, 1450
        for k, (x, y) in enumerate(sats):
            paste(fr, sat_mini(lt + k, 0.3), x, y)
            sig(fr, (x, y + 40), (px + 60, py - 560), lt + k * 0.2, [CYAN, GREEN, YEL, ORANGE][k], 3)
            if lt > 1.5 + k * 0.4:
                paste(fr, chip(f"0,0{67 + k * 4} s", WHITE, 32), (x + px) / 2, (y + py - 560) / 2)
        ImageDraw.Draw(fr).rectangle((0, G + 20, VW, VH), fill=(30, 40, 60))
        p = person(lt, 2, 1, 2, "bun", "happy", "phone", phone_state="ok", seed=3, scale=1.25)
        paste_base(fr, p, px, py + 60)
        cchip(fr, "TU CELULAR CALCULA DÓNDE ESTÁS", GREEN, 48, 600, lt, 3.0)
        return cam(fr, 1.0 + 0.05 * lt / L)
    def b_gigante(lt, L):
        fr = space_bg(lt + 12)
        earth_sats(fr, lt, 7, clocks=True)
        k, sc = pop(lt, 0.0, 0.45)
        paste(fr, clock_face(lt, 10, 10, 560, rim=YEL, spin=1), VW / 2, 650, clamp(k * 3), sc)
        btext(fr, "UN RELOJ GIGANTE", 100, YEL, 260, lt, 0.4)
        btext(fr, "EN EL ESPACIO", 100, WHITE, 380, lt, 0.7)
        return cam(fr, 1.0 + 0.06 * lt / L)
    beats = [(0, b_mapa), (st[1] - 0.15, b_hora), (st[2] - 0.15, b_que), (st[3] - 0.15, b_31), (st[4] - 0.15, b_relojes),
             (st[5] - 0.15, b_celular), (st[6] - 0.15, b_gigante)]
    return dict(out="V02S1_gps_reloj_v2.mp4", segs=segs, dur=dur, sents=sents, beats=beats, title="EL GPS ES UN RELOJ EN EL ESPACIO",
                parte="PARTE 1 DE 7", hook=[("SI EL GPS FALLA", WHITE, 100), ("LO PRIMERO", YEL, 140), ("ES LA HORA", RED, 160)],
                next_txt="SIGUE LA PARTE 2")

# ======================= SHORT 2: tragedia ======================
def s2():
    segs, dur, sents = S(["historia"]); st = [s["start"] for s in sents]
    def b_militar(lt, L):
        fr = Image.new("RGBA", (VW, VH), (14, 26, 50, 255))
        dish = Image.new("RGBA", (500, 500), (0, 0, 0, 0)); dd = ImageDraw.Draw(dish)
        dd.pieslice((40, 40, 460, 460), 200, 340, fill=(200, 205, 220)); dd.rectangle((240, 250, 260, 480), fill=(150, 160, 175))
        paste(fr, dish, VW / 2, 1000, 1, pop(lt, 0.1)[1], rot=10 * math.sin(lt))
        rings_v(fr, VW / 2, 850, lt, GREEN, 3, 420, 0.6, 6)
        paste(fr, sat_mini(lt, 0.45), 800, 380)
        sig(fr, (800, 420), (VW / 2, 860), lt, GREEN, 3)
        cchip(fr, "NACIÓ COMO SISTEMA MILITAR", GREEN, 52, 1380, lt, 0.6)
        cchip(fr, "DE ESTADOS UNIDOS", WHITE, 46, 1480, lt, 1.4)
        fr = cam(fr, 1.0 + 0.05 * lt / L, *shake(lt, 0.25, 0.4, 22))
        if 0.2 < lt < 0.5: fr = flash(fr, 220 * (1 - (lt - 0.2) / 0.3))
        return fr
    def b_ruta(lt, L):
        fr = Image.new("RGBA", (VW, VH), (14, 26, 50, 255))
        der = (st[1] + 8.0) - (st[1] - 0.15)
        vplane_route(fr, lt, 0.3, der - 0.3, der)
        cchip(fr, "1983 · KOREAN AIR · VUELO 007", WHITE, 46, 1600 - 60, lt, 0.3)
        if lt > der:
            ly, ld = layer()
            q = clamp((lt - der) / 2)
            for i in range(5):
                r = 50 + 100 * q + i * 12
                ld.ellipse((800 - r, 400 - r - 70 * q * i / 5, 800 + r, 400 + r - 70 * q * i / 5), fill=(90, 90, 100, int(110 * (1 - q))))
            fr.alpha_composite(ly)
            cchip(fr, "FUE DERRIBADO", RED, 60, 900, lt, der + 0.2)
        return cam(fr, 1.0 + 0.05 * lt / L, *shake(lt, der, 0.4, 18))
    def b_269(lt, L):
        fr = Image.new("RGBA", (VW, VH), (10, 14, 30, 255))
        n = int(269 * ease_out(clamp(lt / 1.6)))
        btext(fr, str(n), 300, RED, 700, lt, 0.0)
        btext(fr, "PERSONAS", 110, WHITE, 900, lt, 0.2)
        btext(fr, "MURIERON", 90, GREY, 1030, lt, 0.5)
        rg = random.Random(1); d = ImageDraw.Draw(fr)
        for i in range(int(clamp(lt / 2.5) * 60)):
            x = 120 + (i % 12) * 76; y = 1200 + (i // 12) * 70
            d.ellipse((x, y, x + 20, y + 20), fill=(240, 220, 160)); d.rounded_rectangle((x - 6, y + 24, x + 26, y + 60), 8, fill=(240, 220, 160))
        return cam(fr, 1.0 + 0.04 * lt / L)
    def b_civil(lt, L):
        fr = vcity()
        d = ImageDraw.Draw(fr); d.rounded_rectangle((340, 900, 740, 1300), 18, fill=(60, 70, 110)); d.rectangle((420, 870, 660, 910), fill=(40, 50, 90))
        sp = person(lt, 0, 4, 5, "short", "neutral", "wave", seed=2, scale=0.85, mouth=0.5 * max(0, math.sin(lt * 12)))
        upper(fr, sp, 540, 900, 0.55)
        for k, x in enumerate((140, 940)):
            on = lt > 2.6
            p = person(lt + k, k + 1, k, k + 3, ["long", "cap"][k], "happy" if on else "neutral", "phone" if on else "stand", phone_state="ok", seed=k, scale=1.0)
            paste_base(fr, p, x, G + 40)
        cchip(fr, "EE. UU. ABRE EL GPS AL USO CIVIL", GREEN, 52, 380, lt, 0.8)
        return cam(fr, 1.0 + 0.05 * lt / L)
    def b_2000(lt, L):
        fr = vcity((110, 170, 235), (190, 220, 250))
        cchip(fr, "AÑO 2000", YEL, 70, 260, lt, 0.1)
        err = 100 - 95 * ease_out(clamp((lt - 2.0) / 4.0))
        def cont(dd, w, h):
            map_content(lt, 0)(dd, w, h)
            r = err * 1.6
            dd.ellipse((w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r), outline=(40, 110, 255), width=8)
        paste(fr, phone_screen(lt, 440, 800, "map", cont), VW / 2, 830)
        btext(fr, f"{int(err)} M DE ERROR", 100, YEL if err < 20 else RED, 400, lt, 1.0)
        p, x = walker(lt, -150, 220, 5.0, 2.5, skin=2, hair=1, shirt=4, hair_style="long", mood="happy", pose="phone" if lt > 7.5 else "stand", phone_state="ok", seed=5, scale=1.0)
        paste_base(fr, p, x, G + 40)
        return cam(fr, 1.0 + 0.04 * lt / L)
    beats = [(0, b_militar), (st[1] - 0.15, b_ruta), (st[2] - 0.15, b_269), (st[3] - 0.15, b_civil), (st[4] - 0.15, b_2000)]
    return dict(out="V02S2_gps_tragedia_v2.mp4", segs=segs, dur=dur, sents=sents, beats=beats, title="EL GPS ES GRATIS POR UNA TRAGEDIA",
                parte="PARTE 2 DE 7", hook=[("EL GPS GRATIS", WHITE, 110), ("NACIÓ DE UNA", WHITE, 100), ("TRAGEDIA", RED, 180)],
                next_txt="SIGUE LA PARTE 3")

# ======================= SHORT 3: 13 millonésimas ======================
def s3():
    segs, dur, sents = S(["hora", "caso2016"]); st = [s["start"] for s in sents]
    def b_mapa(lt, L):
        fr = Image.new("RGBA", (VW, VH), (12, 20, 46, 255))
        ph = phone_screen(lt, 440, 800, "map", map_content(lt, 0.3))
        paste(fr, ph, VW / 2, 820, 1, pop(lt, 0.0)[1])
        cchip(fr, "NO ES EL MAPA", WHITE, 70, 1350, lt, 0.3)
        fr = cam(fr, 1.0 + 0.05 * lt / L, *shake(lt, 0.2, 0.4, 24))
        if 0.15 < lt < 0.45: fr = flash(fr, 220 * (1 - (lt - 0.15) / 0.3))
        return fr
    def b_reloj(lt, L):
        fr = Image.new("RGBA", (VW, VH), (12, 20, 46, 255))
        ph = phone_screen(lt, 440, 800, "map", map_content(lt, 0.3))
        paste(fr, ph, VW / 2 - 1500 * lt, 820 - 400 * lt, 1, max(0.2, 1 - lt), rot=lt * 400)
        k, sc = pop(lt, 0.1, 0.45)
        paste(fr, clock_face(lt, 10, 10, 600, rim=YEL, spin=2), VW / 2, 800, clamp(k * 3), sc)
        btext(fr, "ES EL RELOJ", 140, YEL, 1300, lt, 0.2)
        return cam(fr, 1.0 + 0.05 * lt / L, *shake(lt, 0.1, 0.4, 22))
    def b_sync(lt, L):
        fr = vcity((20, 30, 70), (60, 70, 120), (40, 50, 90), (60, 70, 110))
        sx, sy = VW / 2, 230
        paste(fr, sat_mini(lt, 0.5), sx, sy)
        nodes = [(190, "ANTENAS", tower_cell(lt, True, 0.75)), (540, "LUZ", pylon(0.75)), (890, "BANCOS", bank(0.7))]
        for i, (x, n, im) in enumerate(nodes):
            t0 = 0.4 + i * 1.6
            if lt < t0: continue
            k, sc = pop(lt, t0)
            paste_base(fr, im, x, G + 10)
            sig(fr, (sx, sy + 60), (x, G - im.height + 20), lt + i * 0.3, CYAN, 4)
            paste(fr, clock_face(lt, 10, 10 + int(lt) % 2, 120, rim=CYAN), x, G - im.height - 70, clamp(k * 3), sc)
            paste(fr, chip(n, CYAN, 40), x, G + 80, clamp(k * 3))
        cchip(fr, "SINCRONIZADOS EN MILLONÉSIMAS", YEL, 50, 480, lt, 5.2)
        cchip(fr, "DE SEGUNDO", YEL, 50, 570, lt, 5.6)
        return cam(fr, 1.0 + 0.04 * lt / L)
    def b_300(lt, L):
        fr = Image.new("RGBA", (VW, VH), (12, 20, 46, 255)); d = ImageDraw.Draw(fr)
        d.rectangle((0, 1150, VW, VH), fill=(40, 70, 50))
        d.rectangle((80, 1140, 1000, 1160), fill=WHITE)
        for i in range(7):
            x = 80 + i * 153; d.line((x, 1120, x, 1180), fill=WHITE, width=6)
            paste(fr, text_img(f"{i * 50}", 30, WHITE), x, 1210)
        k = clamp((lt - 1.0) / 2.0)
        ly, ld = layer(); ld.line((80, 1090, 80 + 920 * k, 1090), fill=(120, 240, 255, 255), width=16); fr.alpha_composite(ly)
        paste(fr, text_img("1 MILLONÉSIMA", 90, CYAN), VW / 2, 300, clamp(lt * 3))
        paste(fr, text_img("DE SEGUNDO", 80, CYAN), VW / 2, 410, clamp(lt * 3))
        p1 = person(lt, 1, 2, 1, "short", "happy", "stand", seed=1, scale=0.8); paste_base(fr, p1, 120, 1140)
        p2 = person(lt, 3, 0, 4, "long", "surprised" if k > 0.95 else "neutral", "wave" if k > 0.95 else "stand", seed=4, scale=0.8); paste_base(fr, p2, 960, 1140)
        if lt > 3.4: btext(fr, "= 300 METROS", 140, RED, 620, lt, 3.4)
        if lt > 3.8: btext(fr, "DE ERROR", 90, RED, 760, lt, 3.8)
        return cam(fr, 1.0 + 0.04 * lt / L, *shake(lt, 3.4, 0.35, 18))
    def b_paso(lt, L):
        fr = space_bg(lt)
        beta_big(fr, lt, VW / 2, 1400, 1.15)
        btext(fr, "¿YA PASÓ?", 150, WHITE, 400, lt, 0.1)
        si = st[5] - st[4]
        if lt > si:
            k, sc = pop(lt, si, 0.3)
            paste(fr, chip("SÍ", RED, 200, WHITE), VW / 2, 700, clamp(k * 3), (2 - ease_out(k)) if k < 1 else 1, rot=-6)
        return cam(fr, 1.0 + 0.05 * lt / L, *shake(lt, si, 0.3, 20))
    def b_svn(lt, L):
        fr = ctrl_room(lt)
        for k, x in enumerate((200, 540, 880)):
            p = person(lt + k, k + 1, k, 2 + k, ["short", "bun", "cap"][k], "surprised" if lt > 6 else "neutral", "stand", seed=k, scale=0.9, coat=True)
            upper(fr, p, x, 1230, 0.7)
        desk(fr)
        sx = 540 + 120 * lt; sy = 300 - 30 * lt
        paste(fr, sat_mini(lt, 0.45, rot=lt * 20), sx, sy, max(0, 1 - lt / 7))
        paste(fr, chip("SVN 23", WHITE, 40), sx, sy - 110, max(0, 1 - lt / 7))
        prog = clamp((lt - 2.5) / 4); d = ImageDraw.Draw(fr)
        d.rounded_rectangle((140, 760, 940, 820), 20, fill=(10, 16, 30), outline=WHITE, width=4)
        d.rounded_rectangle((146, 766, 146 + 788 * prog, 814), 16, fill=YEL)
        paste(fr, text_img("Cargando software...", 40, WHITE), 540, 720)
        if prog > 0.6:
            bug = Image.new("RGBA", (130, 130), (0, 0, 0, 0)); bd = ImageDraw.Draw(bug)
            bd.ellipse((25, 25, 105, 105), fill=RED)
            for a in range(6): bd.line((65, 65, 65 + 60 * math.cos(a), 65 + 60 * math.sin(a)), fill=RED, width=8)
            paste(fr, bug, 146 + 788 * prog, 790, 1, pop(lt, 4.9)[1])
            cchip(fr, "UN ERROR", RED, 60, 900, lt, 5.0)
        cchip(fr, "26 DE ENERO DE 2016", YEL, 50, 140, lt, 0.4)
        return cam(fr, 1.0 + 0.04 * lt / L)
    def b_15(lt, L):
        fr = space_bg(lt + 3)
        for i in range(15):
            x = 180 + (i % 3) * 360; y = 260 + (i // 3) * 190
            bad = lt > 0.4 + i * 0.12
            paste(fr, sat_mini(lt + i, 0.3, bad), x, y)
            if bad: paste(fr, clock_face(lt, 3, 0, 60, rim=RED, spin=4), x + 90, y - 40)
        n = int(13 * ease_out(clamp((lt - 1.0) / 1.4)))
        btext(fr, f"+{n}", 220, RED, 1330, lt, 1.0)
        paste(fr, text_img("millonésimas de segundo", 60, WHITE), VW / 2, 1490, clamp((lt - 1.2) * 3))
        return cam(fr, 1.0 + 0.04 * lt / L)
    def b_bbc(lt, L):
        fr = ctrl_room(lt, alarm=True)
        rad = Image.new("RGBA", (420, 290), (0, 0, 0, 0)); rd = ImageDraw.Draw(rad)
        rd.rounded_rectangle((0, 40, 419, 289), 30, fill=(150, 90, 60)); rd.line((60, 40, 120, 0), fill=(60, 60, 60), width=8)
        rd.ellipse((30, 80, 200, 250), fill=(70, 50, 40))
        rg = random.Random(int(lt * 15))
        for _ in range(50): rd.point((rg.randint(40, 190), rg.randint(90, 240)), fill=WHITE)
        rd.rounded_rectangle((240, 110, 390, 170), 10, fill=(60, 20, 20) if int(lt * 5) % 2 else (10, 30, 20))
        paste(fr, rad, VW / 2, 360, 1, 1 + 0.03 * math.sin(lt * 40))
        cchip(fr, "RADIO DIGITAL BBC: FALLAS", RED, 50, 590, lt, 0.6)
        op = person(lt, 0, 1, 1, "short", "angry" if lt > 3 else "surprised", "arms_up", seed=3, scale=1.0, head_shake=0.7 if lt > 4 else 0)
        upper(fr, op, VW / 2, 1240, 0.72); desk(fr)
        if lt > 3.5:
            paste(fr, clock_face(lt, 0, 0, 180, rim=YEL, spin=40), 900, 900, 1, pop(lt, 3.5)[1])
            cchip(fr, "CERCA DE 12 HORAS DE ALARMAS", YEL, 48, 700, lt, 4.0)
        ly, ld = layer()
        if int(lt * 3) % 2: ld.rectangle((0, 0, VW, VH), outline=(240, 64, 64, 200), width=22)
        fr.alpha_composite(ly)
        return cam(fr, 1.0 + 0.04 * lt / L)
    beats = [(0, b_mapa), (st[1] - 0.15, b_reloj), (st[2] - 0.15, b_sync), (st[3] - 0.15, b_300), (st[4] - 0.15, b_paso),
             (st[6] - 0.15, b_svn), (st[7] - 0.15, b_15), (st[8] - 0.15, b_bbc)]
    return dict(out="V02S3_13_microsegundos_v2.mp4", segs=segs, dur=dur, sents=sents, beats=beats, title="13 MILLONÉSIMAS QUE CAUSARON FALLAS",
                parte="PARTE 3 DE 7", hook=[("13 MILLONÉSIMAS", RED, 120), ("DE SEGUNDO", WHITE, 110), ("CAUSARON FALLAS", YEL, 110)],
                next_txt="SIGUE LA PARTE 4")

# ======================= SHORT 4: aviones y GPS falso ======================
def airport_v(lt):
    fr = vgrad((110, 170, 235), (200, 225, 250)); d = ImageDraw.Draw(fr)
    d.rectangle((0, 1100, VW, VH), fill=(60, 70, 60))
    d.polygon([(470, 1100), (610, 1100), (980, VH), (100, VH)], fill=(50, 52, 60))
    for i in range(8): d.rectangle((536, 1120 + i * 90, 544 + i * 2, 1160 + i * 90), fill=WHITE)
    d.rectangle((880, 700, 930, 1100), fill=(200, 205, 215)); d.polygon([(840, 700), (970, 700), (950, 620), (860, 620)], fill=(120, 170, 220))
    return fr

def s4():
    segs, dur, sents = S(["aviones", "spoofing"]); st = [s["start"] for s in sents]
    def b_aero(lt, L):
        fr = airport_v(lt)
        k = clamp(lt / 9.0)
        paste(fr, plane_side(lt, 0.5 + 0.5 * k), 150 + 400 * k, 400 + 520 * k, 1, 1, rot=-12)
        paste(fr, clock_face(lt, 8, 0, 200, ring=lt < 1.2), 840, 300, 1, pop(lt, 0.0)[1])
        cchip(fr, "AEROPUERTOS", YEL, 64, 560, lt, st[1] - st[0] - 0.1, t1=st[2] - 0.3)
        cchip(fr, "NO SE CAEN SIN GPS", GREEN, 60, 560, lt, st[2] - st[0] + 0.1, t1=st[3] - 0.3)
        cchip(fr, "PERO MUCHOS ATERRIZAJES", YEL, 52, 560, lt, st[3] - st[0])
        cchip(fr, "SE GUÍAN CON GPS", YEL, 52, 650, lt, st[3] - st[0] + 0.4)
        if lt > st[3] - st[0]:
            ly, ld = layer()
            for i in range(10):
                q = i / 10; ld.ellipse((150 + 400 * q - 9, 400 + 520 * q - 9, 150 + 400 * q + 9, 400 + 520 * q + 9), fill=(255, 210, 60, 230))
            fr.alpha_composite(ly)
        fr = cam(fr, 1.0 + 0.05 * lt / L, *shake(lt, 0.25, 0.4, 20))
        if 0.2 < lt < 0.5: fr = flash(fr, 220 * (1 - (lt - 0.2) / 0.3))
        return fr
    def b_finnair(lt, L):
        fr = Image.new("RGBA", (VW, VH), (20, 50, 90, 255)); d = ImageDraw.Draw(fr)
        d.polygon([(0, 0), (900, 0), (980, 300), (700, 520), (0, 560)], fill=(60, 110, 80))
        d.polygon([(200, 900), (900, 850), (1000, 1250), (260, 1300)], fill=(60, 110, 80))
        for (x, y, n) in ((420, 420, "HELSINKI"), (620, 1120, "TARTU")):
            d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=YEL); paste(fr, text_img(n, 40, WHITE), x, y - 55)
        rings_v(fr, 950, 760, lt, RED, 4, 420, 0.5, 8)
        paste(fr, text_img("INTERFERENCIA GPS", 44, RED), 760, 620)
        k = clamp(lt / 4.0)
        x = 420 + 200 * k; y = 420 + 700 * k
        ImageDraw.Draw(fr).line((420, 420, x, y), fill=WHITE, width=6)
        paste(fr, plane(130, WHITE, 165), x + 24 * math.sin(lt * 9) * k, y)
        if lt > 4.5:
            ImageDraw.Draw(fr).line((420, 420, 620, 1120), fill=RED, width=14)
            cchip(fr, "FINNAIR SUSPENDIÓ LOS VUELOS", RED, 50, 140, lt, 4.5)
            cchip(fr, "DURANTE 1 MES · 2024", YEL, 48, 240, lt, 5.0)
        if lt > 7.0:
            d = ImageDraw.Draw(fr); d.rounded_rectangle((540, 1330, 1040, 1500), 16, fill=(10, 14, 24))
            f = F(50, "ExtraBold"); d.text((570, 1345), "TARTU", font=f, fill=WHITE); d.text((570, 1420), "CANCELADO", font=f, fill=RED)
            for k2, x2 in enumerate((140, 360)):
                p = person(lt + k2, k2 + 1, k2 * 2, k2 + 3, ["cap", "long"][k2], "sad", "shrug", seed=k2, scale=0.75)
                paste_base(fr, p, x2, 1560)
        return cam(fr, 1.0 + 0.04 * lt / L)
    def b_falsa(lt, L):
        fr = Image.new("RGBA", (VW, VH), (14, 22, 44, 255)); d = ImageDraw.Draw(fr)
        for i in range(9): d.line((i * 135, 0, i * 135, VH), fill=(26, 40, 70), width=2)
        for i in range(15): d.line((0, i * 135, VW, i * 135), fill=(26, 40, 70), width=2)
        x = 300; y = 1200 - 100 * lt
        paste(fr, plane(170, WHITE, 0), x, y); paste(fr, text_img("posición real", 36, GREEN), x, y + 120)
        if lt > 1.0:
            gx = 750 + 80 * math.sin(lt * 2); gy = y - 400 - 60 * math.cos(lt * 3)
            paste(fr, plane(170, (255, 120, 120), 30), gx, gy, 0.8); paste(fr, text_img("lo que cree el GPS", 36, RED), gx, gy - 120)
            ImageDraw.Draw(fr).line((x, y, gx, gy), fill=RED, width=5)
            rings_v(fr, 900, 300, lt, RED, 3, 260, 0.7, 6)
        sp = st[6] - st[5] + 0.15
        if lt > sp: btext(fr, "SPOOFING", 190, RED, 1450, lt, sp)
        fr = cam(fr, 1.0 + 0.05 * lt / L)
        if sp <= lt < sp + 0.5: fr = _gl(fr.convert("RGB"), 0.8, int(lt * 30)).convert("RGBA")
        return fr
    def b_1500(lt, L):
        fr = Image.new("RGBA", (VW, VH), (14, 22, 44, 255))
        paste(fr, globe(lt, 900, 0.6).convert("RGBA"), VW / 2, 900)
        rg = random.Random(5)
        for i in range(44):
            if lt < i * 0.08: continue
            a = rg.uniform(0, 6.28); r = rg.uniform(150, 420)
            px = VW / 2 + r * math.cos(a + lt * 0.1); py = 900 + r * math.sin(a + lt * 0.1)
            bad = rg.random() < 0.6
            paste(fr, plane(50, (255, 110, 110) if bad else WHITE, math.degrees(a) + 90), px, py)
        n = int(1500 * ease_out(clamp((lt - 1) / 2.5)))
        btext(fr, f"{n:,}".replace(",", "."), 200, RED, 260, lt, 1.0)
        paste(fr, text_img("VUELOS AL DÍA CON GPS FALSO", 56, WHITE), VW / 2, 400, clamp((lt - 1.2) * 3))
        cchip(fr, "OPSGROUP · AGOSTO DE 2024", YEL, 44, 1480, lt, 0.4)
        return cam(fr, 1.0 + 0.04 * lt / L)
    def b_cabina(lt, L):
        fr = vgrad((60, 120, 200), (150, 200, 240))
        ly, ld = layer(); ld.polygon([(0, 0), (VW, 0), (VW, 400), (880, 800), (200, 800), (0, 400)], fill=(30, 34, 46, 255)); fr.alpha_composite(ly)
        ImageDraw.Draw(fr).rectangle((0, 800, VW, VH), fill=(40, 44, 58))
        pil = person(lt, 2, 0, 5, "short", "surprised", "stand", seed=2, scale=1.1, head_shake=0.4)
        upper(fr, pil, 300, 1100, 0.6)
        ImageDraw.Draw(fr).rounded_rectangle((40, 1050, 1040, 1400), 30, fill=(30, 34, 46))
        paste(fr, clock_face(lt, 3, 0, 380, rim=RED, spin=-30), 760, 900)
        cchip(fr, "EL RELOJ CORRE HACIA ATRÁS", RED, 54, 420, lt, 0.6)
        return cam(fr, 1.0 + 0.05 * lt / L)
    beats = [(0, b_aero), (st[4] - 0.15, b_finnair), (st[5] - 0.15, b_falsa), (st[7] - 0.15, b_1500), (st[8] - 0.15, b_cabina)]
    return dict(out="V02S4_aviones_gps_falso_v2.mp4", segs=segs, dur=dur, sents=sents, beats=beats, title="1.500 VUELOS AL DÍA CON GPS FALSO",
                parte="PARTE 4 DE 7", hook=[("1.500 VUELOS", RED, 140), ("AL DÍA CON", WHITE, 100), ("GPS FALSO", YEL, 160)],
                next_txt="SIGUE LA PARTE 5")

# ======================= SHORT 5: tormenta solar y tractores ======================
def s5():
    segs, dur, sents = S(["campo"]); st = [s["start"] for s in sents]
    def b_campo(lt, L):
        fr = farm_v(lt)
        paste(fr, tractor(lt, 1.3), 200 + 150 * lt, 1150)
        f = person(lt, 4, 3, 3, "cap", "happy", "wave", seed=7, scale=1.0); paste_base(fr, f, 860, 1500)
        fr = cam(fr, 1.0 + 0.05 * lt / L, *shake(lt, 0.25, 0.4, 20))
        if 0.2 < lt < 0.5: fr = flash(fr, 220 * (1 - (lt - 0.2) / 0.3))
        return fr
    def b_tormenta(lt, L):
        fr = farm_v(lt, aur=clamp(lt / 1.0))
        fr.alpha_composite(radial(900, (255, 150, 30), 200, 1.6), (-450 + 250, -450 + 250))
        paste(fr, sun_img(lt, 620, angry=1.0), 250, 250)
        fr.alpha_composite(flare(lt, 300, 330, 800, 1100, n=100, spread=200, seed=3))
        paste(fr, tractor(lt, 1.1), 600, 1150 + 8 * math.sin(lt * 9))
        cchip(fr, "10 DE MAYO DE 2024", YEL, 54, 620, lt, 0.3)
        cchip(fr, "LA TORMENTA SOLAR MÁS FUERTE", RED, 46, 720, lt, 2.5)
        cchip(fr, "EN 20 AÑOS", RED, 46, 810, lt, 3.0)
        return cam(fr, 1.0 + 0.04 * lt / L, *shake(lt, 0.5, 0.5, 18))
    def b_desvio(lt, L):
        fr = farm_v(lt, aur=0.5); d = ImageDraw.Draw(fr)
        pts = [(540 + 160 * math.sin(q * 9) * clamp(lt / 2), 1700 - 750 * q) for q in [i / 59 * clamp(lt / 5) for i in range(60)]]
        d.line((540, 1700, 540, 950), fill=WHITE, width=5)
        if len(pts) > 1: d.line(pts, fill=YEL, width=14)
        x, y = pts[-1]
        paste(fr, tractor(lt, 0.9), x, y - 80, 1, 1, rot=10 * math.sin(lt * 3))
        btext(fr, "CENTÍMETROS", 110, WHITE, 420, lt, 0.5)
        btext(fr, "→ 3 METROS", 140, RED, 560, lt, 2.5)
        cchip(fr, "ESTADOS UNIDOS", WHITE, 44, 260, lt, 0.2)
        return cam(fr, 1.0 + 0.04 * lt / L)
    def b_parar(lt, L):
        fr = farm_v(lt)
        paste(fr, tractor(lt, 1.1), 330, 1120)
        f = person(lt, 4, 3, 3, "cap", "angry", "arms_up", seed=7, scale=1.15); paste_base(fr, f, 800, 1560)
        cchip(fr, "PARAR EN PLENA SIEMBRA", RED, 58, 460, lt, 0.3)
        return cam(fr, 1.0 + 0.04 * lt / L)
    def b_nebraska(lt, L):
        fr = farm_v(lt)
        for i in range(4): paste(fr, tractor(lt, 0.6), 160 + i * 250, 1000 + (i % 2) * 40)
        f = person(lt, 4, 3, 3, "cap", "sad", "shrug", seed=7, scale=1.2); paste_base(fr, f, VW / 2, 1600)
        cchip(fr, "NEBRASKA", YEL, 60, 420, lt, 0.3)
        cchip(fr, "TODOS LOS TRACTORES DETENIDOS", WHITE, 46, 520, lt, 1.0)
        return cam(fr, 1.0 + 0.04 * lt / L)
    beats = [(0, b_campo), (st[1] - 0.15, b_tormenta), (st[2] - 0.15, b_desvio), (st[3] - 0.15, b_parar), (st[4] - 0.15, b_nebraska)]
    return dict(out="V02S5_sol_tractores_v2.mp4", segs=segs, dur=dur, sents=sents, beats=beats, title="LA TORMENTA SOLAR QUE PARÓ TRACTORES",
                parte="PARTE 5 DE 7", hook=[("EL SOL", YEL, 160), ("FRENÓ LOS", WHITE, 120), ("TRACTORES", RED, 160)],
                next_txt="SIGUE LA PARTE 6")

# ======================= SHORT 6: Einstein ======================
def s6():
    segs, dur, sents = S(["giro", "einstein"]); st = [s["start"] for s in sents]
    def b_giro(lt, L):
        fr = space_bg(lt)
        fr.alpha_composite(radial(1100, (80, 140, 255), 140, 1.5), (VW // 2 - 550, 1200 - 550))
        beta_big(fr, lt, VW / 2, 1450, 1.2)
        fr = cam(fr, 1.0 + 0.08 * lt / L)
        if lt < 0.35: fr = _gl(fr.convert("RGB"), 0.9, int(lt * 30)).convert("RGBA")
        return fr
    def b_einstein(lt, L):
        fr = space_bg(lt + 2)
        btext(fr, "EINSTEIN", 180, YEL, 420, lt, 0.1)
        btext(fr, "TEORÍA DE LA RELATIVIDAD", 66, CYAN, 570, lt, 0.6)
        ph = phone_screen(lt, 380, 700, "map", map_content(lt, 0))
        paste(fr, ph, VW / 2, 1100, 1, pop(lt, 0.5)[1])
        rings_v(fr, VW / 2, 1100, lt, YEL, 3, 420, 0.6, 6)
        return cam(fr, 1.0 + 0.05 * lt / L)
    def b_tiempo(lt, L):
        fr = space_bg(lt + 4)
        paste(fr, globe(lt, 700, 0.7).convert("RGBA"), VW / 2, 1550)
        a = lt * 0.9
        sx = VW / 2 + 430 * math.cos(a); sy = 1550 - 650 * abs(math.sin(a)) - 80
        paste(fr, sat_mini(lt, 0.35), sx, sy)
        paste(fr, clock_face(lt, 3, 0, 260, rim=YEL, spin=3), 290, 520); paste(fr, text_img("ARRIBA", 46, YEL), 290, 760)
        paste(fr, clock_face(lt, 3, 0, 260, rim=CYAN, spin=2), 790, 520); paste(fr, text_img("EN LA TIERRA", 46, CYAN), 790, 760)
        cchip(fr, "EL TIEMPO PASA DISTINTO", WHITE, 54, 230, lt, 0.8)
        return cam(fr, 1.0 + 0.04 * lt / L)
    def b_38(lt, L):
        fr = space_bg(lt + 6)
        paste(fr, sat_mini(lt, 0.55), VW / 2, 340)
        paste(fr, clock_face(lt, 3, 0, 420, rim=YEL, spin=6), VW / 2, 760)
        n = int(38 * ease_out(clamp((lt - 0.4) / 1.6)))
        btext(fr, f"+{n}", 240, YEL, 1200, lt, 0.4)
        paste(fr, text_img("millonésimas de segundo", 60, WHITE), VW / 2, 1360, clamp((lt - 0.6) * 3))
        paste(fr, text_img("cada día", 60, WHITE), VW / 2, 1440, clamp((lt - 0.8) * 3))
        return cam(fr, 1.0 + 0.04 * lt / L)
    def b_10km(lt, L):
        fr = Image.new("RGBA", (VW, VH), (225, 232, 220, 255)); d = ImageDraw.Draw(fr)
        for i in range(20): d.line((0, i * 100, VW, i * 100 - 60), fill=WHITE, width=24)
        for i in range(7): d.line((i * 180, 0, i * 160 - 100, VH), fill=WHITE, width=20)
        p = person(lt, 1, 2, 1, "short", "surprised" if lt > 1.5 else "neutral", "phone", phone_state="ok", seed=1, scale=1.1)
        paste_base(fr, p, 300, 1550)
        pin = Image.new("RGBA", (160, 220), (0, 0, 0, 0)); pd = ImageDraw.Draw(pin)
        pd.ellipse((10, 0, 150, 140), fill=(40, 110, 255)); pd.polygon([(20, 95), (140, 95), (80, 220)], fill=(40, 110, 255)); pd.ellipse((50, 40, 110, 100), fill=WHITE)
        k = ease_in_out(clamp((lt - 0.8) / 3.0))
        px = 300 + 520 * k; py = 1000 - 600 * k
        paste(fr, pin, px, py)
        ImageDraw.Draw(fr).line((300, 1100, px, py + 100), fill=RED, width=7)
        btext(fr, f"{int(10 * k)} KM", 200, RED, 260, lt, 0.8)
        paste(fr, text_img("de error por día", 60, (40, 40, 60)), 760, 400, clamp((lt - 1.0) * 3))
        return cam(fr, 1.0 + 0.04 * lt / L)
    def b_rel(lt, L):
        fr = space_bg(lt + 8)
        ph = phone_screen(lt, 420, 780, "map", map_content(lt, 0))
        paste(fr, ph, VW / 2, 950, 1, pop(lt, 0.0)[1])
        rings_v(fr, VW / 2, 950, lt, YEL, 3, 480, 0.6, 6)
        btext(fr, "RELATIVIDAD", 150, YEL, 300, lt, 0.3)
        btext(fr, "EN TU BOLSILLO", 90, WHITE, 1480, lt, 0.8)
        return cam(fr, 1.0 + 0.04 * lt / L)
    beats = [(0, b_giro), (st[1] - 0.15, b_einstein), (st[2] - 0.15, b_tiempo), (st[3] - 0.15, b_38), (st[4] - 0.15, b_10km), (st[5] - 0.15, b_rel)]
    return dict(out="V02S6_einstein_celular_v2.mp4", segs=segs, dur=dur, sents=sents, beats=beats, title="TU GPS FUNCIONA GRACIAS A EINSTEIN",
                parte="PARTE 6 DE 7", hook=[("SIN EINSTEIN", WHITE, 120), ("TU GPS FALLARÍA", YEL, 100), ("10 KM AL DÍA", RED, 150)],
                next_txt="SIGUE LA PARTE 7")

# ======================= SHORT 7: consejos y pregunta ======================
def s7():
    segs, dur, sents = S(["consejos", "pregunta"]); st = [s["start"] for s in sents]
    txt = sents[1]["text"]
    wt = lambda w: st[1] + (sents[1]["end"] - st[1]) * txt.find(w) / len(txt)
    t1, t2, t3 = wt("apréndete"), wt("ten un mapa"), wt("y si trabajas")
    def b_aprendemos(lt, L):
        fr = vcity((40, 30, 80), (90, 60, 120), (50, 40, 90), (80, 60, 110))
        p = person(lt, 1, 2, 1, "short", "surprised", "phone", phone_state="off", seed=1, scale=1.25)
        paste_base(fr, p, VW / 2, G + 40)
        for k in range(3):
            ar = Image.new("RGBA", (260, 90), (0, 0, 0, 0)); ad = ImageDraw.Draw(ar)
            ad.polygon([(0, 25), (190, 25), (190, 0), (260, 45), (190, 90), (190, 65), (0, 65)], fill=YEL)
            paste(fr, ar, VW / 2 + [-330, 330, 0][k], [900, 900, 560][k], clamp((lt - 0.2 - k * 0.2) * 3), 1, rot=[180, 0, 90][k])
        cchip(fr, "¿QUÉ APRENDEMOS?", YEL, 70, 1250, lt, 0.2)
        fr = cam(fr, 1.0 + 0.05 * lt / L, *shake(lt, 0.25, 0.4, 20))
        if 0.2 < lt < 0.5: fr = flash(fr, 220 * (1 - (lt - 0.2) / 0.3))
        return fr
    def b_tres(lt, L):
        T = st[1] - 0.15
        fr = Image.new("RGBA", (VW, VH), (12, 20, 46, 255))
        rows = [(t1, "APRÉNDETE EL CAMINO", "a casa, al trabajo y al hospital"), (t2, "TEN UN MAPA DE PAPEL", "en la casa o en el carro"), (t3, "SI TRABAJAS CON GPS", "pregunta por el plan B")]
        for i, (t0, a, b) in enumerate(rows):
            if lt + T < t0: continue
            k, sc = pop(lt + T, t0); y = 210 + i * 150
            paste(fr, chip(str(i + 1), YEL, 56), 80, y, clamp(k * 3), sc)
            im = text_img(a, 54, WHITE); paste(fr, im, 130 + im.width / 2 - 10, y - 20, clamp(k * 3), sc)
            im2 = text_img(b, 36, GREY, "Bold"); paste(fr, im2, 130 + im2.width / 2 - 10, y + 40, clamp(k * 3))
            if lt + T > t0 + 1.2: paste(fr, check_mark(70), 1010, y, 1, pop(lt + T, t0 + 1.2)[1])
        ImageDraw.Draw(fr).rectangle((0, 1520, VW, VH), fill=(40, 46, 66))
        tt = lt + T
        if tt < t2:
            for k, (x, n, col) in enumerate([(180, "CASA", (200, 60, 60)), (540, "TRABAJO", (60, 120, 200)), (900, "HOSPITAL", WHITE)]):
                b = Image.new("RGBA", (280, 330), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
                bd.rectangle((0, 60, 279, 329), fill=col); bd.text((10, 0), n, font=F(44, "ExtraBold"), fill=WHITE)
                if n == "HOSPITAL": bd.rectangle((110, 130, 170, 270), fill=RED); bd.rectangle((70, 170, 210, 230), fill=RED)
                paste_base(fr, b, x, 1300)
            p, x = walker(tt, 60, 1000, t1, 5.0, skin=1, hair=2, shirt=1, hair_style="short", mood="happy", seed=1, scale=0.85)
            paste_base(fr, p, x, 1560)
        elif tt < t3:
            paste_base(fr, car(tt, 0, True), 330, 1560)
            mp = Image.new("RGBA", (440, 320), (0, 0, 0, 0)); md = ImageDraw.Draw(mp)
            md.rectangle((0, 0, 439, 319), fill=(240, 225, 180)); md.line([(30, 260), (150, 150), (260, 190), (400, 60)], fill=RED, width=8)
            paste(fr, mp, 600, 950, 1, pop(tt, t2 + 0.4)[1], rot=-8)
            p = person(tt, 3, 0, 4, "long", "happy", "wave", seed=4, scale=1.0); paste_base(fr, p, 880, 1560)
        else:
            paste_base(fr, vehicle("moto", tt), 200, 1560)
            w1 = person(tt, 1, 0, 3, "cap", "neutral", "stand", seed=1, scale=1.0); paste_base(fr, w1, 420, 1560)
            paste(fr, bubble("¿Y SI FALLA LA SEÑAL?", 40), 420, 900, clamp((tt - t3 - 1.0) * 3))
            boss = person(tt, 4, 4, 5, "short", "neutral", "stand", seed=9, scale=1.05); paste_base(fr, boss, 820, 1560)
            if tt > t3 + 3.0: paste(fr, bubble("PLAN B", 46, GREEN, NAVY2), 820, 860, 1, pop(tt, t3 + 3.0)[1])
        return cam(fr, 1.0 + 0.03 * lt / L)
    def b_pregunta(lt, L):
        fr = vcity((20, 20, 50), (60, 40, 90), (40, 30, 70), (60, 50, 90))
        p = person(lt, 1, 2, 1, "short", "neutral" if lt < 2.5 else "surprised", "phone", phone_state="off", seed=1, scale=1.25)
        paste_base(fr, p, VW / 2, G + 40)
        btext(fr, "¿PODRÍAS LLEGAR", 100, WHITE, 300, lt, 1.0)
        btext(fr, "A TU CASA", 120, YEL, 430, lt, 1.4)
        btext(fr, "SIN EL CELULAR?", 110, RED, 560, lt, 2.2)
        return cam(fr, 1.0 + 0.05 * lt / L)
    def b_comenta(lt, L):
        fr = space_bg(lt)
        k, sc = pop(lt, 0.0, 0.45)
        bub = Image.new("RGBA", (760, 380), (0, 0, 0, 0)); bd = ImageDraw.Draw(bub)
        bd.rounded_rectangle((0, 0, 759, 320), 60, fill=WHITE); bd.polygon([(120, 300), (260, 300), (110, 380)], fill=WHITE)
        for i in range(3):
            on = int(lt * 4) % 3 == i
            bd.ellipse((240 + i * 110, 120, 320 + i * 110, 200), fill=(40, 50, 80) if on else (170, 175, 190))
        paste(fr, bub, VW / 2, 520, clamp(k * 3), sc)
        cchip(fr, "DÉJALO EN LOS COMENTARIOS", CYAN, 54, 860, lt, 0.2)
        hm = host(lt, max(0, 0.5 + 0.5 * math.sin(lt * 15)), "happy", wave=True, scale=0.9); paste(fr, hm, VW / 2, 1300)
        if lt > 1.5: btext(fr, "¿QUÉ PASARÍA SI...?", 80, YEL, 1080, lt, 1.5)
        return cam(fr, 1.0 + 0.05 * lt / L)
    beats = [(0, b_aprendemos), (st[1] - 0.15, b_tres), (st[2] - 0.15, b_pregunta), (st[3] - 0.15, b_comenta)]
    return dict(out="V02S7_llegar_sin_gps_v2.mp4", segs=segs, dur=dur, sents=sents, beats=beats, title="¿LLEGARÍAS A CASA SIN GPS?",
                parte="PARTE 7 DE 7", hook=[("¿LLEGARÍAS", WHITE, 130), ("A CASA", YEL, 160), ("SIN GPS?", RED, 170)],
                next_txt="VIDEO COMPLETO EN EL CANAL")

BUILDERS = {1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7}

if __name__ == "__main__":
    n = int(sys.argv[1])
    spec = BUILDERS[n]()
    spec.update(voz=V + "voz_fran.wav", music=V + "music.wav", cta="/home/claude/video01/fran/cta.wav")
    spec["out"] = "/home/claude/video02/" + spec["out"]
    if len(sys.argv) > 2:
        spec["frames"] = [float(x) for x in sys.argv[2:]]
        import os; os.chdir("/tmp")
        os.makedirs(f"/tmp/s{n}", exist_ok=True); os.chdir(f"/tmp/s{n}")
    render(spec)
