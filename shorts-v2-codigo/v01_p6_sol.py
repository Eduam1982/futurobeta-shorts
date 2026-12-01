"""Video 01 · Short Parte 6: ¿El SOL puede apagar internet? (formato v2)"""
import sys
from kit import *

V = "/home/claude/video01/"
segs, dur, sents = sents_from(V + "timeline.json", ["solar"])
SUB = {"dos mil veintiuno": "2021", "cincuenta a ciento cincuenta": "50 a 150",
       "mil ochocientos cincuenta y nueve": "1859", "mil novecientos veintiuno": "1921"}
for s in sents:
    for a, b in SUB.items(): s["text"] = s["text"].replace(a, b)

# ---------- piezas propias ----------
CITIES = [(-0.55, -0.25), (-0.2, -0.5), (0.3, -0.35), (0.55, 0.1), (0.15, 0.3), (-0.4, 0.35), (-0.05, -0.05), (0.35, 0.55), (-0.6, 0.05)]
def earth_net(t, size, off_k):
    """Tierra con red de internet encendida; off_k 0..1 = fracción de ciudades apagadas"""
    e = globe(t, size=size).convert("RGBA")
    d = ImageDraw.Draw(e, "RGBA"); c = size / 2; r = size * 0.42
    P = [(c + x * r, c + y * r) for x, y in CITIES]
    n_off = int(off_k * len(P) + 0.001)
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            if (i * 3 + j) % 4: continue
            on = i >= n_off and j >= n_off
            d.line((P[i], P[j]), fill=(90, 220, 255, 230) if on else (60, 60, 80, 160), width=5)
            if on:
                k = (t * 0.8 + i * 0.2) % 1
                d.ellipse((P[i][0] + (P[j][0] - P[i][0]) * k - 7, P[i][1] + (P[j][1] - P[i][1]) * k - 7,
                           P[i][0] + (P[j][0] - P[i][0]) * k + 7, P[i][1] + (P[j][1] - P[i][1]) * k + 7), fill=WHITE)
    for i, (x, y) in enumerate(P):
        on = i >= n_off
        rr = 14 + (4 * math.sin(t * 6 + i) if on else 0)
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=YEL if on else (70, 70, 90))
    return e

def fish(t, col=(255, 150, 60), flip=False, scared=False):
    im = Image.new("RGBA", (180, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    wag = 12 * math.sin(t * (18 if scared else 8))
    d.polygon([(40, 55), (0, 25 + wag), (0, 85 + wag)], fill=col)
    d.ellipse((30, 20, 170, 90), fill=col)
    d.ellipse((132, 38, 150, 56), fill=WHITE); d.ellipse((138, 42 + (4 if scared else 0), 148, 52 + (4 if scared else 0)), fill=(20, 20, 30))
    if scared: d.ellipse((150, 62, 166, 80), fill=(120, 40, 50))
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im

def telegraph_desk(t, spark_t):
    im = Image.new("RGBA", (700, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 120, 700, 200), 16, fill=(120, 80, 50))
    d.rectangle((40, 200, 80, 330), fill=(95, 62, 40)); d.rectangle((620, 200, 660, 330), fill=(95, 62, 40))
    d.rounded_rectangle((330, 70, 520, 125), 10, fill=(70, 60, 50))
    d.rectangle((360, 50, 490, 70), fill=(180, 150, 80)); d.ellipse((470, 30, 510, 70), fill=(40, 40, 40))
    for k in range(3):
        d.line((520, 95, 700, 20 + k * 20), fill=(30, 30, 30), width=5)
    if spark_t >= 0 and int(t * 20) % 2:
        d.rectangle((330, 70, 520, 125), outline=YEL, width=6)
    return im

def scene_base(t, bg=(8, 14, 34)):
    return Image.new("RGBA", (VW, VH), bg + (255,))

# ---------- escenas (lt = tiempo local, L = duración) ----------
def b_hook(lt, L):  # "¿Y qué podría apagarlo de verdad en todo el planeta?"
    fr = space_bg(lt)
    fr.alpha_composite(radial(1300, (255, 150, 30), 200, 1.6), (-650 + 120, -650 + 300))
    paste(fr, sun_img(lt, 900, angry=1.0), 120, 300, sc=1 + 0.05 * math.sin(lt * 9))
    off = clamp((lt - 1.0) / 1.8)
    paste(fr, earth_net(lt, 760, off), 640, 1150)
    if lt > 0.3:
        fr.alpha_composite(flare(lt - 0.3, 180, 360, 600, 1100, n=120, spread=220, seed=2))
    if lt > 1.0:
        b = chip("RED APAGÁNDOSE", RED, 48, WHITE); paste(fr, b, 640, 650, clamp((lt - 1.0) * 4), 0.6 + 0.4 * ease_back(clamp((lt - 1.0) * 3)))
    ox, oy = shake(lt, 0.85, 0.7, 34)
    fr = cam(fr, 1.0 + 0.12 * ease_out(clamp(lt / L)), ox, oy)
    if 0.85 < lt < 1.25:
        fr = flash(fr, 255 * (1 - (lt - 0.85) / 0.4))
    return fr

def b_candidato(lt, L):  # "Los científicos tienen un candidato: el Sol."
    fr = space_bg(lt + 4)
    # cielo con el sol enorme por la ventana del observatorio
    fr.alpha_composite(radial(1400, (255, 150, 30), 210, 1.6), (VW // 2 - 700, 520 - 700))
    paste(fr, sun_img(lt + 4, 1000, angry=0.6), VW / 2, 520, sc=0.9 + 0.1 * ease_out(clamp(lt / 0.8)))
    d = ImageDraw.Draw(fr, "RGBA")
    d.rectangle((0, 1050, VW, VH), fill=(24, 30, 56))
    d.rectangle((0, 1040, VW, 1060), fill=(60, 70, 110))
    # telescopio que gira hacia el sol
    ang = -35 - 10 * ease_out(clamp(lt / 1.0))
    tel = Image.new("RGBA", (520, 120), (0, 0, 0, 0)); td = ImageDraw.Draw(tel)
    td.rounded_rectangle((0, 25, 460, 95), 30, fill=(200, 205, 220)); td.rectangle((440, 10, 520, 110), fill=(150, 160, 180))
    tel = tel.rotate(-ang, Image.BILINEAR, expand=True)
    fr.alpha_composite(tel, (250 - 60, 1180 - tel.height // 2 - 60))
    d.polygon([(330, 1200), (260, 1450), (400, 1450)], fill=(90, 100, 130))
    sc1 = person(lt, 0, 1, 1, "short", "surprised" if lt > 1.2 else "neutral", "stand", seed=2, scale=1.15, coat=True)
    paste_base(fr, sc1, 230, 1460)
    sc2 = person(lt, 3, 0, 4, "bun", "surprised", "wave", seed=5, scale=1.15, coat=True)
    paste_base(fr, sc2, 800, 1460)
    if lt > 1.3:
        paste(fr, chip("CANDIDATO: EL SOL", YEL, 64), VW / 2, 740, 1, 0.5 + 0.5 * ease_back(clamp((lt - 1.3) * 3)))
    return cam(fr, 1.0 + 0.06 * lt / L)

def b_estudio(lt, L):  # investigadora publica un estudio (2021, UC Irvine)
    fr = scene_base(lt, (12, 20, 46)); d = ImageDraw.Draw(fr, "RGBA")
    d.rectangle((0, 1350, VW, VH), fill=(28, 34, 62))
    # pizarra con gráfico de tormenta
    d.rounded_rectangle((70, 300, 1010, 900), 26, fill=(20, 40, 36), outline=(150, 120, 80), width=12)
    pts = [(120 + i * 40, 780 - 300 * max(0, math.sin(i * 0.45)) * (0.4 + 0.6 * (i == 15)) - (420 if i == 15 else 0) * 0.5) for i in range(22)]
    n = int(len(pts) * clamp(lt / 2.0)) + 1
    if n > 1: d.line(pts[:n], fill=(255, 220, 120), width=8)
    d.text((120, 330), "TORMENTAS SOLARES", font=F(48, "ExtraBold"), fill=WHITE)
    if lt > 1.8: paste(fr, chip("¡EXTREMA!", RED, 44, WHITE), 740, 470, 1, 0.6 + 0.4 * ease_back(clamp((lt - 1.8) * 3)))
    # el estudio entra volando y se abre
    k = ease_back(clamp((lt - 0.5) / 0.6))
    paper = Image.new("RGBA", (420, 540), (0, 0, 0, 0)); pd = ImageDraw.Draw(paper)
    pd.rounded_rectangle((0, 0, 419, 539), 14, fill=(248, 248, 240))
    pd.text((30, 30), "ESTUDIO 2021", font=F(44, "ExtraBold"), fill=(20, 30, 60))
    for i in range(9): pd.rectangle((30, 110 + i * 42, 30 + (360 if i % 3 else 250), 124 + i * 42), fill=(170, 175, 190))
    if lt > 0.5: paste(fr, paper, 760, 1150 + 300 * (1 - k), clamp((lt - 0.5) * 3), 1.0, rot=8 * (1 - k) - 4)
    inv = person(lt, 2, 0, 4, "long", "happy", "wave" if lt < 2.5 else "stand", seed=3, scale=1.3, coat=True, mouth=0.5 * max(0, math.sin(lt * 12)))
    paste_base(fr, inv, 300, 1500)
    if lt > 1.0: paste(fr, chip("UNIVERSIDAD DE CALIFORNIA, IRVINE", CYAN, 40), VW / 2, 200, clamp((lt - 1.0) * 3))
    return cam(fr, 1.0 + 0.05 * lt / L)

def b_tormenta(lt, L):  # la tormenta golpea satélites y la Tierra
    fr = space_bg(lt + 3)
    fr.alpha_composite(radial(1000, (255, 150, 30), 170, 1.6), (-500 + 40, -500 + 330))
    paste(fr, sun_img(lt + 3, 820, angry=0.8), 40, 330)
    ex, ey = 840, 1240
    ly, d = layer()
    for i in range(4):
        rr = 330 + i * 45 + 14 * math.sin(lt * 5 + i)
        d.arc((ex - rr, ey - rr, ex + rr, ey + rr), 190, 290, fill=(80, 200, 255, 150 - i * 30), width=8)
    fr.alpha_composite(ly)
    paste(fr, earth_net(lt, 580, clamp((lt - 1.4) / 2.0)), ex, ey)
    fr.alpha_composite(flare(lt, 120, 380, ex - 140, ey - 140, n=130, spread=170, seed=7))
    hit = 0.9
    for k, (bx, by, sz) in enumerate([(520, 760, 0.85), (300, 1050, 0.6)]):
        h = hit + k * 0.6
        sx, sy = bx, by
        rot = 0 if lt < h else (lt - h) * 170
        if lt > h: sx += (lt - h) * 110; sy += (lt - h) * 80
        paste(fr, satellite(lt, hit=lt > h, size=sz), sx, sy, rot=rot)
        fr.alpha_composite(sparks(lt - h, sx, sy, 26, sz, 9 + k))
    if lt > hit + 0.2:
        paste(fr, chip("SATÉLITES DAÑADOS", RED, 48, WHITE), VW / 2, 560, 1, 0.6 + 0.4 * ease_back(clamp((lt - hit - 0.2) * 3)))
    beta(fr, lt, 150, 1540 + 14 * math.sin(lt * 2), 0.5, "surprised" if lt > hit else "worried", point=True)
    ox, oy = shake(lt, hit, 0.45, 22)
    return cam(fr, 1.08 - 0.06 * lt / L, ox, oy)

def b_cable(lt, L):  # fibra resiste, repetidores cada 50 a 150 km se pueden dañar
    fr = Image.new("RGBA", (VW, VH), (0, 0, 0, 255)); d = ImageDraw.Draw(fr, "RGBA")
    for y in range(0, VH, 6):
        k = y / VH
        d.rectangle((0, y, VW, y + 6), fill=(int(10 + 10 * (1 - k)), int(60 - 30 * k), int(120 - 60 * k)))
    ly, ld = layer()
    for i in range(7):  # rayos de luz del agua
        x = (i * 190 + lt * 30) % (VW + 200) - 100
        ld.polygon([(x, 0), (x + 50, 0), (x + 170, 1000), (x + 100, 1000)], fill=(140, 220, 255, 22))
    fr.alpha_composite(ly); d = ImageDraw.Draw(fr)
    d.rectangle((0, 1380, VW, VH), fill=(70, 62, 50))
    for i in range(30):
        x = i * 40 + 10; d.ellipse((x, 1370 + (i * 37) % 30, x + 50, 1400 + (i * 37) % 30), fill=(90, 80, 64))
    hit = 6.6  # "y esos sí se pueden dañar"
    broken = lt > hit
    cy = 1300
    d.line((0, cy, VW, cy), fill=(30, 30, 36), width=34)
    d.line((0, cy, VW, cy), fill=(70, 70, 80), width=10)
    reps = [200, 540, 880]
    for i, rx in enumerate(reps):
        bad = broken and lt > hit + i * 0.25
        d.rounded_rectangle((rx - 70, cy - 55, rx + 70, cy + 55), 22, fill=(170, 175, 190), outline=RED if bad else (220, 225, 235), width=6)
        led = RED if (bad and int(lt * 8) % 2) else (GREEN if not bad else (90, 30, 30))
        d.ellipse((rx - 16, cy - 16, rx + 16, cy + 16), fill=led)
        if bad:
            fr.alpha_composite(sparks(lt - hit - i * 0.25, rx, cy - 40, 22, 0.7, 20 + i))
    # pulsos de luz por la fibra (se detienen al dañarse)
    if not broken or lt < hit + 0.3:
        for k in range(8):
            x = ((lt * 520 + k * 150) % (VW + 100)) - 50
            d.ellipse((x - 14, cy - 14, x + 14, cy + 14), fill=(120, 240, 255))
    # chips según la frase
    if lt < 2.6:
        paste(fr, chip("FIBRA ÓPTICA: RESISTE", GREEN, 52, NAVY2), VW / 2, 360, clamp(lt * 3), 0.6 + 0.4 * ease_back(clamp(lt * 2.5)))
    elif lt < hit:
        paste(fr, chip("REPETIDORES ELECTRÓNICOS", YEL, 52), VW / 2, 360, clamp((lt - 2.6) * 3), 0.6 + 0.4 * ease_back(clamp((lt - 2.6) * 2.5)))
        if lt > 3.6:
            d = ImageDraw.Draw(fr, "RGBA")
            d.line((200, cy - 120, 540, cy - 120), fill=WHITE, width=5)
            for x in (200, 540): d.line((x, cy - 140, x, cy - 100), fill=WHITE, width=5)
            paste(fr, chip("CADA 50 A 150 KM", WHITE, 42), 370, cy - 190, clamp((lt - 3.6) * 3))
    else:
        paste(fr, chip("SE PUEDEN DAÑAR", RED, 60, WHITE), VW / 2, 360, 1, 0.6 + 0.4 * ease_back(clamp((lt - hit) * 3)))
    # ola de la tormenta desde arriba
    if hit - 0.6 < lt < hit + 0.6:
        k = (lt - hit + 0.6) / 1.2
        ly, ld = layer(); ld.rectangle((0, -300 + 1700 * k, VW, -100 + 1700 * k), fill=(80, 255, 160, int(110 * (1 - k)))); fr.alpha_composite(ly)
    # peces que pasan y huyen
    for k, (y, col, sp) in enumerate([(700, (255, 150, 60), 160), (960, (250, 210, 70), 120), (1120, (120, 200, 255), 200)]):
        scared = lt > hit
        x = -200 + sp * lt + k * 300
        if scared: x -= (lt - hit) * sp * 3.2
        fl = scared
        paste(fr, fish(lt + k, col, flip=fl, scared=scared), x % (VW + 400) - 200, y + 20 * math.sin(lt * 2 + k))
    beta(fr, lt, VW - 120, 1560, 0.4, "surprised" if broken else "neutral")
    ox, oy = shake(lt, hit, 0.5, 24)
    return cam(fr, 1.0 + 0.06 * lt / L, ox, oy)

def b_historia(lt, L):  # solo 2 veces: 1859 y 1921
    fr = scene_base(lt, (14, 16, 30)); d = ImageDraw.Draw(fr, "RGBA")
    y21 = 4.7  # momento en que dice 1921
    # mitad superior: 1859 telégrafo que echa chispas
    d.rectangle((0, 0, VW, 780), fill=(46, 34, 26))
    for i in range(6): d.rectangle((0, 120 + i * 110, VW, 126 + i * 110), fill=(56, 42, 32))
    desk = telegraph_desk(lt, lt - 0.8)
    fr.alpha_composite(desk, (300, 780 - desk.height))
    jump = -60 * math.sin(clamp((lt - 0.8) / 0.4) * math.pi) if lt > 0.8 else 0
    op = person(lt, 1, 4, 3, "short", "surprised" if lt > 0.8 else "neutral", "arms_up" if lt > 0.8 else "stand", seed=6, scale=1.0, head_shake=0.6 if lt > 1.3 else 0)
    paste_base(fr, op, 200 - (40 if lt > 0.8 else 0), 790 + jump)
    fr.alpha_composite(sparks((lt - 0.8) % 1.0 if lt > 0.8 else -1, 700, 470, 26, 0.9, 31))
    paste(fr, chip("1859", YEL, 96), 820, 140, clamp(lt * 3), 0.5 + 0.5 * ease_back(clamp(lt * 2.5)))
    # mitad inferior: 1921 postes y líneas que se queman
    d = ImageDraw.Draw(fr, "RGBA")
    d.rectangle((0, 800, VW, 1560), fill=(10, 16, 40))
    if lt > y21 - 0.6:
        ly, ld = layer()
        for i in range(3):
            pts = [(xx, 900 + i * 50 + 50 * math.sin(xx * 0.008 + lt * 1.5 + i)) for xx in range(0, VW + 40, 40)]
            ld.line(pts, fill=((60, 255, 150) if i % 2 == 0 else (150, 90, 255)) + (110,), width=28 - i * 6)
        fr.alpha_composite(ly); d = ImageDraw.Draw(fr)
    d.rectangle((0, 1440, VW, 1560), fill=(30, 34, 48))
    for px in (180, 540, 900):
        d.rectangle((px - 12, 1080, px + 12, 1450), fill=(100, 76, 52))
        d.rectangle((px - 90, 1100, px + 90, 1116), fill=(100, 76, 52))
    for k in range(3): d.line((0, 1105 + k * 8, VW, 1105 + k * 8), fill=(20, 20, 26), width=4)
    if lt > y21:
        for i, px in enumerate((180, 540, 900)):
            fr.alpha_composite(sparks((lt - y21 - i * 0.2) % 1.1, px, 1105, 20, 0.8, 40 + i))
        op2 = person(lt, 4, 2, 2, "cap", "surprised", "shrug", seed=7, scale=0.95)
        paste_base(fr, op2, 720, 1450)
    if lt > y21 - 0.6:
        paste(fr, chip("1921", YEL, 96), 820, 930, clamp((lt - y21 + 0.6) * 3), 0.5 + 0.5 * ease_back(clamp((lt - y21 + 0.6) * 2.5)))
    if lt < y21 - 0.6:
        paste(fr, chip("SOLO 2 VECES EN LA HISTORIA", RED, 50, WHITE), VW / 2, 1150, clamp((lt - 0.4) * 3))
    return cam(fr, 1.0 + 0.04 * lt / L, *shake(lt, 0.8, 0.4, 20))

def b_final(lt, L):  # "En esa época no existía internet." -> ¿Y HOY?
    fr = city(lt, -5, aur=0.6)
    d = ImageDraw.Draw(fr, "RGBA")
    ppl = [(170, 1, 2, 1, "short"), (430, 3, 0, 4, "long"), (690, 4, 3, 3, "cap"), (930, 2, 1, 0, "bun")]
    for k, (x, sk, hr, sh, st) in enumerate(ppl):
        p = person(lt + k, sk, hr, sh, st, "neutral", "phone", seed=k, scale=0.95, phone_state="ok")
        paste_base(fr, p, x, GROUND + 60)
    # cientos de íconos de mensajes flotando (todo depende de internet)
    rg = random.Random(4)
    for i in range(18):
        x = rg.uniform(60, VW - 60); sp = rg.uniform(60, 140)
        y = 1250 - ((lt * sp + rg.uniform(0, 900)) % 900)
        b = Image.new("RGBA", (70, 56), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
        bd.rounded_rectangle((0, 0, 69, 44), 12, fill=[CYAN, GREEN, YEL][i % 3]); bd.polygon([(14, 42), (30, 42), (12, 56)], fill=[CYAN, GREEN, YEL][i % 3])
        paste(fr, b, x, y, 0.85)
    paste(fr, chip("HOY TODO DEPENDE DE INTERNET", CYAN, 46), VW / 2, 380, clamp(lt * 3))
    k = clamp((lt - 0.6) / 0.4)
    if lt > 0.6:
        paste(fr, text_img("¿Y HOY?", 200, RED), VW / 2, 640, clamp(k * 3), 0.3 + 0.7 * ease_back(k, 2.4) if k < 1 else 1 + 0.03 * math.sin(lt * 10))
    return cam(fr, 1.0 + 0.08 * ease_out(clamp(lt / L)))

st = [s["start"] for s in sents]
BEATS = [(0.0, b_hook), (st[1] - 0.15, b_candidato), (st[2] - 0.15, b_estudio), (st[2] + 4.6, b_tormenta),
         (st[3] - 0.15, b_cable), (st[4] - 0.15, b_historia), (st[5] - 0.15, b_final)]

SPEC = dict(out="Short06_sol_apaga_internet_p6.mp4", voz=V + "voz_fran.wav", music=V + "music.wav", cta=V + "fran/cta.wav",
            segs=segs, dur=dur, sents=sents, beats=BEATS, title="¿EL SOL PUEDE APAGAR INTERNET?", parte="PARTE 6 DE 7",
            hook=[("EL SOL PUEDE", WHITE, 110), ("APAGAR", RED, 190), ("INTERNET", YEL, 140)], next_txt="SIGUE LA PARTE 7")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        SPEC["frames"] = [float(x) for x in sys.argv[1:]]
    render(SPEC)
