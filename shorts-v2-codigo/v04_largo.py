"""Video 04 largo · ¿Qué pasaría si desaparece el dinero en EFECTIVO? (1920x1080, voz Francisco 1 ene 2027).
Estilo aprobado (regla 18): personaje v2 + acabado, sobre el motor de videos largos kit_long.
Tiempos: /home/claude/v04/frases.json (alinear.py sobre la voz de vidIQ).
Uso: python3 v04_largo.py timeline [hasta_seg] · frames [ids…] · render [ids…]"""
import sys, json, os, math
from kit_long import *
import kit_long
from kit_long import _glitch_fn
from v03_scenes import shelves, atm, bank_card, walker
import characters_v2, acabado
characters_v2.activar(); kit_long.person = characters_v2.person
acabado.set_size(1920, 1080)
person = characters_v2.person

V = "/home/claude/v04/"
P = dict(skin=1, hair=2, shirt=2)      # protagonista, siempre igual

# escenas del video: (id, primera frase, última frase)
PLAN = [("gancho", 0, 1), ("alreves", 2, 2), ("titulo", 3, 3), ("mexico", 4, 6), ("compras", 7, 7),
        ("digital", 8, 8), ("sintarjeta", 9, 11),
        ("pregunta2", 12, 12), ("india1", 13, 14), ("india2", 15, 15), ("india3", 16, 17), ("india4", 18, 19),
        ("quedate", 20, 20), ("filas", 21, 22), ("nigeria1", 23, 24), ("nigeria2", 25, 26), ("leccion", 27, 27),
        ("giro", 28, 29), ("espana", 30, 32), ("visa", 33, 33), ("acapulco", 34, 36), ("suecia1", 37, 40),
        ("suecia2", 41, 43), ("resumen", 44, 46), ("tres", 47, 50), ("cierre", 51, 53)]


def build_timeline(hasta=None):
    fr = json.load(open(V + "frases.json")); tl = []
    for sid, a, b in PLAN:
        st, en = fr[a]["start"], fr[b]["end"]
        if hasta and st >= hasta: break
        sents = [dict(text=f["text"], start=round(f["start"] - st, 3), end=round(f["end"] - st, 3)) for f in fr[a:b + 1]]
        n = int(round((en - st) * FPS))
        tl.append(dict(id=sid, start=st, dur=n / FPS, frames=n, sents=sents))
    json.dump(tl, open(V + "timeline.json", "w"), ensure_ascii=False, indent=1)
    return tl


# ---------------- piezas ----------------
def counter(fr, x=1300, y=GND):
    d = ImageDraw.Draw(fr)
    d.rectangle((x - 360, y - 250, x + 360, y), fill=(150, 96, 60)); d.rectangle((x - 380, y - 270, x + 380, y - 240), fill=(120, 74, 46))

def register(fr, x, y, msg=None, bad=False):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((x - 120, y - 150, x + 120, y), 16, fill=(60, 66, 86))
    d.rounded_rectangle((x - 100, y - 135, x + 100, y - 70), 10, fill=(255, 90, 80) if bad else (120, 220, 150))
    if msg:
        f = F(30, "ExtraBold"); d.text((x - f.getlength(msg) / 2, y - 120), msg, font=f, fill=WHITE)

def people_grid(fr, x0, y0, n, hot, lt, t0, cols=10, size=70, gap=16, hot_col=YEL, cold=(90, 100, 130)):
    """n figuritas; las primeras `hot` se encienden una por una."""
    d = ImageDraw.Draw(fr)
    for i in range(n):
        cx = x0 + (i % cols) * (size + gap); cy = y0 + (i // cols) * (size + gap + 20)
        on = i < hot and lt > t0 + i * (1.6 / max(hot, 1))
        c = hot_col if on else cold
        d.ellipse((cx - size * 0.22, cy - size * 0.55, cx + size * 0.22, cy - size * 0.11), fill=c)
        d.rounded_rectangle((cx - size * 0.32, cy - size * 0.05, cx + size * 0.32, cy + size * 0.55), int(size * 0.2), fill=c)

def terminal(fr, x, y, ok=True, lt=0, s=1.0):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((x - 90 * s, y - 170 * s, x + 90 * s, y + 170 * s), int(24 * s), fill=(40, 44, 58))
    d.rounded_rectangle((x - 70 * s, y - 150 * s, x + 70 * s, y - 40 * s), int(12 * s), fill=(120, 220, 150) if ok else (30, 30, 36))
    for r in range(3):
        for c in range(3):
            d.rounded_rectangle((x - 60 * s + c * 44 * s, y - 20 * s + r * 50 * s, x - 26 * s + c * 44 * s, y + 18 * s + r * 50 * s), 6, fill=(90, 96, 120))
    if not ok:
        f = F(int(30 * s), "ExtraBold"); d.text((x - f.getlength("SIN SEÑAL") / 2, y - 110 * s), "SIN SEÑAL", font=f, fill=RED)

def top_shade(fr, h=420, a=150):
    """Banda oscura suave arriba para que los textos blancos se lean sobre fondos claros."""
    ly, ld = layer()
    for y in range(0, h, 6): ld.rectangle((0, y, W, y + 6), fill=(10, 8, 20, int(a * (1 - y / h))))
    fr.alpha_composite(ly)

def moon_clock(fr, lt, x, y, size=300):
    paste(fr, radial(size * 2, (255, 240, 200), 120, 2.0), x, y)
    paste(fr, clock_face(lt, 0, 0, size, ring=True), x, y)


# ---------------- escenas ----------------
def gancho(lt, D, s):
    # 0: Vas a la tienda, sacas un billete… ya no vale nada. 1: le pasó a todo un país en una noche.
    if lt < s[1]:
        fr = room((236, 214, 170), (150, 110, 80)); shelves(fr, 980, 150, empty=0.0, w=820)
        counter(fr, 1350)
        p, x = walker(lt, -200, 560, 0.0, 1.8, **P, mood="happy" if lt < 2.6 else "surprised", pose="stand" if lt < 1.8 else ("card" if False else "phone"), seed=1)
        paste_base(fr, p, x, GND + 40)
        clerk = person(lt, skin=0, hair=0, shirt=4, mood="worried", pose="shrug" if lt > 2.8 else "stand", head_shake=1.0 if lt > 2.8 else 0.0, seed=3)
        paste_base(fr, clerk, 1640, GND - 150)
        register(fr, 1180, GND - 270, "NO VALE" if lt > 2.8 else "$", bad=lt > 2.8)
        if 1.8 < lt:
            k = clamp((lt - 1.8) / 0.5); bx = 700 + 300 * ease_out(k)
            paste(fr, bill(230, -8), bx, GND - 330, 1.0, 1.0, rot=-8)
            if lt > 2.8:
                paste(fr, cross_mark(170), bx, GND - 330)
        top_shade(fr)
        if lt < 2.6:
            big_text(fr, "¿Y SI TU BILLETE", 100, WHITE, 960, 170, lt, 0.05)
            big_text(fr, "YA NO VALE NADA?", 130, YEL, 960, 300, lt, 0.3)
        else:
            chip_at(fr, "YA NO VALE NADA", RED, 70, 960, 190, lt, 2.8)
        fr = cam(fr, 1.0 + 0.04 * lt / s[1], *shake(lt, 2.8, 0.4, 18))
    else:
        tt = lt - s[1]
        fr = city_night(lt, -5); moon_clock(fr, tt, 1480, 300, 240)
        for i in range(6):
            p = person(lt, skin=i % 3, hair=i % 4, shirt=(i * 2) % 6, mood="surprised", pose="arms_up" if i % 2 else "shrug", seed=10 + i, scale=0.7)
            paste_base(fr, p, 180 + i * 250, GND + 60)
        big_text(fr, "EN UNA SOLA NOCHE", 110, YEL, 760, 220, lt, s[1] + 0.2)
        chip_at(fr, "TODO UN PAÍS", WHITE, 56, 760, 380, lt, s[1] + 0.9)
        fr = cam(fr, 1.03 + 0.04 * tt / (D - s[1]))
    return fr

def alreves(lt, D, s):
    # Y en otros lugares pasó al revés: el efectivo fue lo único que funcionó.
    fr = room((40, 44, 70), (60, 50, 44)); d = ImageDraw.Draw(fr)
    ly, ld = layer(); ld.rectangle((0, 0, W, H), fill=(0, 0, 20, 90)); fr.alpha_composite(ly)
    counter(fr, 1250)
    terminal(fr, 1120, GND - 420, ok=False, lt=lt, s=0.9)
    if lt > 1.2: paste(fr, cross_mark(150), 1120, GND - 560)
    paste(fr, bank_card(300), 1420, GND - 360, 0.9, 1.0, rot=10)
    if lt > 1.2: paste(fr, cross_mark(130), 1420, GND - 360)
    p = person(lt, **P, mood="happy" if lt > 2.2 else "worried", pose="stand", seed=1)
    paste_base(fr, p, 520, GND + 40)
    if lt > 2.2:
        k = clamp((lt - 2.2) / 0.4); paste(fr, bill(240), 760 + 160 * ease_out(k), GND - 340, 1, 1, rot=-6)
        paste(fr, check_mark(140), 920, GND - 470)
        paste(fr, radial(500, (120, 255, 160), 110), 920, GND - 340)
    chip_at(fr, "SIN LUZ, SIN SEÑAL", RED, 46, 960, 80, lt, 0.2)
    big_text(fr, "SOLO FUNCIONÓ EL EFECTIVO", 84, GREEN, 960, 185, lt, 2.4)
    return cam(fr, 1.02 + 0.04 * lt / D)

def titulo(lt, D, s):
    # Hoy vas a ver qué pasaría si el dinero en efectivo desapareciera, con casos que ya ocurrieron.
    fr = space_bg(lt)
    for i in range(14):
        a = i * 0.45 + lt * 0.6; r = 330 + 60 * math.sin(i)
        x = 960 + r * math.cos(a) * 1.5; y = 560 + r * math.sin(a) * 0.55
        k = clamp(1 - (lt - 1.5 - i * 0.12) / 0.6) if lt > 1.5 else 1.0
        if k > 0: paste(fr, bill(150), x, y, k, 0.6 + 0.4 * k, rot=i * 25 + lt * 40)
    big_text(fr, "¿QUÉ PASARÍA SI", 100, WHITE, 960, 430, lt, 0.1)
    big_text(fr, "DESAPARECE EL EFECTIVO?", 120, YEL, 960, 570, lt, 0.5)
    chip_at(fr, "CASOS QUE YA PASARON", GREEN, 52, 960, 760, lt, 2.2)
    return cam(fr, 1.0 + 0.05 * lt / D)

def mexico(lt, D, s):
    # 4 Primero, una pregunta: 5 ¿cuánto dependes del efectivo? 6 México: 91 de cada 100 usan efectivo a diario.
    fr = city_day(lt, (255, 196, 120), (255, 230, 190), (150, 100, 80), (255, 225, 170)); top_shade(fr)
    if lt < s[2]:
        p = person(lt, **P, mood="worried", pose="shrug" if lt > s[1] else "stand", seed=1, scale=1.1)
        paste_base(fr, p, 960, GND + 60)
        big_text(fr, "¿CUÁNTO DEPENDES", 100, WHITE, 960, 170, lt, s[1])
        big_text(fr, "DEL EFECTIVO?", 130, YEL, 960, 300, lt, s[1] + 0.25)
        chip_at(fr, "UNA PREGUNTA", CYAN, 56, 960, 160, lt, 0.2, t1=s[1])
    else:
        ly, ld = layer(); ld.rectangle((0, 0, W, H), fill=(20, 16, 30, 150)); fr.alpha_composite(ly)
        chip_at(fr, "MÉXICO", GREEN, 60, 960, 110, lt, s[2] + 0.1)
        people_grid(fr, 430, 230, 100, 91, lt, s[2] + 0.6, cols=20, size=46, gap=10)
        big_text(fr, "91 DE CADA 100", 120, YEL, 960, 700, lt, s[2] + 2.4)
        chip_at(fr, "USAN EFECTIVO A DIARIO", WHITE, 50, 960, 830, lt, s[2] + 3.2)
    return cam(fr, 1.02 + 0.03 * lt / D)

def compras(lt, D, s):
    # compras de menos de 500 pesos: 85 de cada 100 prefieren billetes y monedas.
    fr = city_day(lt, (130, 200, 230), (210, 236, 246)); top_shade(fr, 380, 130)
    d = ImageDraw.Draw(fr)
    d.rectangle((1050, GND - 420, 1800, GND), fill=(235, 210, 160)); d.rectangle((1030, GND - 460, 1820, GND - 400), fill=(220, 70, 60))
    paste(fr, text_img("TIENDITA", 44, WHITE), 1425, GND - 430)
    for i in range(5):
        d.rectangle((1100 + i * 140, GND - 340, 1200 + i * 140, GND - 200), fill=[(240, 190, 60), (200, 90, 80), (90, 160, 220), (120, 190, 110), (240, 140, 60)][i])
    p = person(lt, **P, mood="happy", pose="stand", seed=1); paste_base(fr, p, 700, GND + 40)
    if lt > 0.8:
        k = clamp((lt - 0.8) / 0.5); paste(fr, bill(200), 860 + 120 * ease_out(k), GND - 330, 1, 1, rot=-5)
    chip_at(fr, "MENOS DE $500", ORANGE, 56, 420, 110, lt, 0.2)
    big_text(fr, "85 DE CADA 100", 120, YEL, 1250, 210, lt, 2.4)
    chip_at(fr, "PAGAN CON BILLETES", WHITE, 50, 1250, 330, lt, 3.2)
    return cam(fr, 1.02 + 0.03 * lt / D)

def digital(lt, D, s):
    # hace diez años el efectivo era 3/4 de lo pagado en tiendas; hoy, un tercio.
    fr = grad((40, 50, 90), (20, 24, 44)); d = ImageDraw.Draw(fr)
    base = 800
    d.line((300, base, 1620, base), fill=(200, 205, 220), width=6)
    k1 = ease_out(clamp((lt - 1.5) / 1.0)); k2 = ease_out(clamp((lt - 4.2) / 1.0))
    h1 = 560 * 0.75 * k1; h2 = 560 * 0.33 * k2
    d.rounded_rectangle((520, base - h1, 820, base), 18, fill=GREEN)
    d.rounded_rectangle((1100, base - max(h2, 1), 1400, base), 18, fill=GREEN)
    paste(fr, text_img("HACE 10 AÑOS", 48, WHITE), 670, base + 60)
    paste(fr, text_img("HOY", 48, WHITE), 1250, base + 60)
    if k1 > 0.9: big_text(fr, "3 DE 4", 90, YEL, 670, base - h1 - 70, lt, 2.5)
    if k2 > 0.9: big_text(fr, "1 DE 3", 90, YEL, 1250, base - h2 - 70, lt, 5.2)
    # tarjeta y celular que crecen
    if lt > 4.2:
        paste(fr, bank_card(220), 1640, 360, clamp((lt - 4.2) * 2), 1.0, rot=-10)
    chip_at(fr, "LOS PAGOS DIGITALES CRECEN", CYAN, 50, 960, 110, lt, 0.2)
    chip_at(fr, "PAGOS EN TIENDAS CON EFECTIVO", WHITE, 40, 960, 200, lt, 1.2)
    return cam(fr, 1.0 + 0.03 * lt / D)

def sintarjeta(lt, D, s):
    # 9 casi 6 de cada 10 sin tarjeta de crédito. 10 no es costumbre. 11 es la única opción.
    fr = city_day(lt, (255, 200, 150), (255, 232, 205), (160, 110, 90), (255, 225, 180)); top_shade(fr)
    if lt < s[1]:
        for i in range(10):
            p = person(lt, skin=i % 3, hair=i % 4, shirt=i % 6, mood="worried" if i < 6 else "neutral", seed=20 + i, scale=0.55)
            x = 160 + i * 178; paste_base(fr, p, x, GND + 40)
            if i < 6 and lt > 0.6 + i * 0.2:
                paste(fr, bank_card(110), x, GND - 380); paste(fr, cross_mark(90), x, GND - 380)
        big_text(fr, "6 DE CADA 10", 120, YEL, 960, 180, lt, 0.3)
        chip_at(fr, "SIN TARJETA DE CRÉDITO", WHITE, 50, 960, 300, lt, 1.0)
    else:
        p = person(lt, **P, mood="neutral", pose="stand", seed=1, scale=1.1); paste_base(fr, p, 640, GND + 60)
        paste(fr, bill(300), 1250, 600, 1, 1 + 0.03 * math.sin(lt * 4), rot=-6)
        paste(fr, radial(600, (255, 230, 120), 90), 1250, 600)
        big_text(fr, "NO ES COSTUMBRE", 80, WHITE, 1250, 150, lt, s[1] + 0.1)
        big_text(fr, "ES LA ÚNICA OPCIÓN", 96, YEL, 1250, 280, lt, s[2])
    return cam(fr, 1.02 + 0.03 * lt / D)


# ---------------- minuto 1 en adelante ----------------
def tv(fr, x, y, lt, content=None, w=520, h=330):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((x - w / 2 - 18, y - h / 2 - 18, x + w / 2 + 18, y + h / 2 + 18), 20, fill=(30, 32, 44))
    d.rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=(40, 70, 130))
    d.rectangle((x - 30, y + h / 2 + 18, x + 30, y + h / 2 + 70), fill=(30, 32, 44)); d.rectangle((x - 110, y + h / 2 + 70, x + 110, y + h / 2 + 86), fill=(30, 32, 44))
    if content: content(fr, x, y, w, h)

def bills_grid(fr, x0, y0, n, bad, lt, t0, cols=20, w=70):
    for i in range(n):
        x = x0 + (i % cols) * (w + 10); y = y0 + (i // cols) * (w * 0.5 + 14)
        paste(fr, bill(w), x, y)
        if i < bad and lt > t0 + i * (1.4 / bad):
            paste(fr, cross_mark(int(w * 0.5)), x, y)

def queue(fr, lt, x0, n, base=GND + 40, scale=0.62, moving=True):
    for i in range(n):
        bob = 4 * math.sin(lt * 3 + i) if moving else 0
        p = person(lt, skin=i % 3, hair=(i + 1) % 4, shirt=(i * 3) % 6, mood="sad" if i % 3 == 0 else "worried", seed=40 + i, scale=scale)
        paste_base(fr, p, x0 + i * 150 * scale / 0.62, base + bob)

def stall(fr, x, lt, label="EFECTIVO", fee=None):
    d = ImageDraw.Draw(fr)
    d.rectangle((x - 230, GND - 260, x + 230, GND), fill=(190, 120, 60))
    d.polygon([(x - 280, GND - 260), (x + 280, GND - 260), (x + 230, GND - 360), (x - 230, GND - 360)], fill=(230, 80, 60))
    paste(fr, text_img(label, 40, WHITE), x, GND - 310)
    for i in range(3): paste(fr, bill(110), x - 120 + i * 120, GND - 200, 1, 1, rot=-8 + i * 8)
    if fee: chip_at(fr, fee, RED, 48, x, GND - 430, lt, 0.5)

def server_rack(fr, x, y, lt, broken=False, s=1.0):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((x - 110 * s, y - 300 * s, x + 110 * s, y + 300 * s), 14, fill=(36, 40, 56))
    for i in range(10):
        yy = y - 270 * s + i * 56 * s
        d.rectangle((x - 90 * s, yy, x + 90 * s, yy + 40 * s), fill=(54, 60, 84))
        on = (int(lt * 6 + i) % 3) != 0
        col = RED if broken else (GREEN if on else (40, 90, 60))
        d.ellipse((x + 50 * s, yy + 12 * s, x + 66 * s, yy + 28 * s), fill=col)

def pregunta2(lt, D, s):
    fr = grad((50, 30, 60), (20, 14, 30)); ly, ld = layer()
    for i in range(18):
        a = i * 0.35; y = (lt * 160 + i * 90) % 1300 - 100
        paste(fr, bill(150), 160 + (i * 233) % 1700, y, 0.7, 1, rot=i * 40 + lt * 60)
    big_text(fr, "¿QUÉ PASA EL DÍA QUE", 96, WHITE, 960, 420, lt, 0.1)
    big_text(fr, "EL EFECTIVO DEJA DE SERVIR?", 100, YEL, 960, 560, lt, 0.5)
    return cam(fr, 1.0 + 0.05 * lt / D)

def india1(lt, D, s):
    fr = room((60, 50, 80), (70, 56, 46))
    def news(fr, x, y, w, h):
        paste(fr, text_img("ÚLTIMA HORA", 40, WHITE), x, y - h / 2 + 40)
        paste(fr, text_img("500 Y 1000 RUPIAS", 44, YEL), x, y + 10)
        paste(fr, text_img("DEJAN DE VALER", 40, RED), x, y + 70)
    tv(fr, 1250, 400, lt, news if lt > s[1] + 0.5 else None)
    p = person(lt, skin=2, hair=3, shirt=3, mood="surprised" if lt > s[1] + 1 else "neutral", pose="arms_up" if lt > s[1] + 2.5 else "stand", seed=5)
    paste_base(fr, p, 480, GND + 60)
    if lt > s[1] + 3: moon_clock(fr, lt, 1700, 180, 170)
    chip_at(fr, "INDIA", ORANGE, 70, 420, 110, lt, 0.2)
    chip_at(fr, "8 NOV 2016", WHITE, 50, 420, 210, lt, s[1] + 0.3)
    chip_at(fr, "A LA MEDIANOCHE", RED, 54, 1250, 700, lt, s[1] + 4.5)
    return cam(fr, 1.02 + 0.03 * lt / D)

def india2(lt, D, s):
    fr = grad((30, 40, 70), (16, 20, 36))
    bills_grid(fr, 250, 200, 100, 86, lt, 0.3, cols=20, w=70)
    big_text(fr, "86 DE CADA 100", 120, YEL, 960, 760, lt, 1.6)
    chip_at(fr, "BILLETES DEL PAÍS", WHITE, 48, 960, 880, lt, 2.2)
    return cam(fr, 1.0 + 0.04 * lt / D)

def india3(lt, D, s):
    if lt < s[1]:
        fr = city_night(lt, -5)
        for i in range(8):
            paste(fr, bill(140), 300 + i * 190, 600 + 40 * math.sin(i), 1, 1, rot=i * 20)
        paste(fr, radial(900, (255, 200, 80), 60), 960, 600)
        big_text(fr, "CONTRA EL DINERO ESCONDIDO", 80, WHITE, 960, 220, lt, 0.2)
        chip_at(fr, "Y LA CORRUPCIÓN", YEL, 54, 960, 340, lt, 1.2)
    else:
        fr = room((200, 200, 210), (120, 120, 130)); d = ImageDraw.Draw(fr)
        d.rounded_rectangle((1000, 380, 1600, GND), 20, fill=(90, 100, 120))
        d.rectangle((1060, 430, 1540, 520), fill=(30, 34, 46))
        paste(fr, text_img("IMPRENTA", 40, WHITE), 1300, 475)
        d.rectangle((1100, GND - 160, 1500, GND - 20), outline=(60, 50, 40), width=8)
        if lt > s[1] + 1: chip_at(fr, "CAJA VACÍA", RED, 50, 1300, 620, lt, s[1] + 1)
        p = person(lt, skin=2, hair=1, shirt=5, mood="worried", pose="shrug", seed=6); paste_base(fr, p, 600, GND + 60)
        big_text(fr, "LOS NUEVOS NO ESTABAN LISTOS", 74, YEL, 960, 180, lt, s[1] + 0.2)
    return cam(fr, 1.02 + 0.03 * lt / D)

def india4(lt, D, s):
    fr = grad((40, 30, 50), (18, 14, 26)); d = ImageDraw.Draw(fr)
    if lt < s[1]:
        paste(fr, atm(lt, "AJUSTANDO", True), 1300, 520, 1, 0.9)
        p = person(lt, skin=2, hair=2, shirt=1, mood="worried", seed=7); paste_base(fr, p, 620, GND + 60)
        chip_at(fr, "HARVARD", CYAN, 56, 620, 120, lt, 0.2)
        big_text(fr, "SOLO UNA PEQUEÑA PARTE", 80, WHITE, 960, 250, lt, 1.0)
    else:
        tt = lt - s[1]; base = 840
        k = ease_in_out(clamp((tt - 0.6) / 1.6)); h = 560 * (1 - 0.75 * k)
        d.rounded_rectangle((760, base - h, 1160, base), 20, fill=GREEN if k < 0.5 else ORANGE)
        d.line((500, base, 1420, base), fill=WHITE, width=6)
        paste(fr, text_img("EFECTIVO EN LA CALLE", 44, WHITE), 960, base + 60)
        if k > 0.95: big_text(fr, "-75 %", 150, RED, 960, base - h - 110, lt, s[1] + 2.3)
        if tt > 0.6 and k < 1: fr.alpha_composite(sparks(tt - 0.6, 960, base - h, 10, 0.5, 3, RED))
    return cam(fr, 1.02 + 0.04 * lt / D, *shake(lt, s[1] + 2.2, 0.4, 14))

def quedate(lt, D, s):
    fr = space_bg(lt)
    big_text(fr, "QUÉDATE HASTA EL FINAL", 100, WHITE, 960, 260, lt, 0.1)
    for i in range(3):
        k, sc = pop(lt, 0.8 + i * 0.4)
        if k > 0:
            ly, ld = layer(); x = 560 + i * 400
            ld.rounded_rectangle((x - 150, 420, x + 150, 720), 30, fill=(255, 210, 60, int(255 * clamp(k * 3))))
            fr.alpha_composite(ly); paste(fr, text_img(str(i + 1), 160, NAVY2), x, 570, clamp(k * 3), sc)
    chip_at(fr, "3 COSAS PARA HACER HOY", GREEN, 56, 960, 830, lt, 2.2)
    return cam(fr, 1.0 + 0.05 * lt / D)

def filas(lt, D, s):
    fr = city_day(lt, (190, 190, 200), (225, 225, 230), (110, 110, 130), (190, 195, 210)); top_shade(fr, 360, 120)
    paste_base(fr, bank(1.2, True, lt), 1560, GND + 10)
    queue(fr, lt, 180, 9, scale=0.6)
    if lt > s[1]:
        tt = lt - s[1]
        if tt > 3.5:
            ly, ld = layer(); ld.rectangle((0, 0, W, H), fill=(0, 0, 0, 90)); fr.alpha_composite(ly)
            big_text(fr, "VOLVIÓ EL TRUEQUE", 96, YEL, 960, 480, lt, s[1] + 3.5)
        chip_at(fr, "NO ACEPTAN BILLETES VIEJOS", RED, 48, 960, 300, lt, s[1] + 1.5, t1=s[1] + 3.5)
    big_text(fr, "HORAS DE FILA", 100, WHITE, 960, 170, lt, 0.2)
    return cam(fr, 1.02 + 0.03 * lt / D)

def nigeria1(lt, D, s):
    fr = grad((30, 90, 60), (14, 40, 30))
    chip_at(fr, "NIGERIA", GREEN, 70, 960, 110, lt, 0.2)
    chip_at(fr, "2023", WHITE, 50, 960, 210, lt, 0.6)
    if lt < s[1]:
        paste(fr, bill(420), 960, 560, 1, 1 + 0.02 * math.sin(lt * 4), rot=-4); paste(fr, radial(800, (255, 230, 120), 70), 960, 560)
    if lt > s[1]:
        tt = lt - s[1]
        paste(fr, bill(360), 620, 560, 1, 1, rot=-6)
        paste(fr, text_img("DISEÑO NUEVO", 46, WHITE), 620, 760)
        paste(fr, bill(360), 1300, 560, 1, 1, rot=6)
        if tt > 2.0:
            ly, ld = layer(); ld.rounded_rectangle((1100, 440, 1500, 680), 20, fill=(0, 0, 0, 170)); fr.alpha_composite(ly)
            paste(fr, text_img("NO LLEGARON", 48, RED), 1300, 560)
    return cam(fr, 1.02 + 0.03 * lt / D)

def nigeria2(lt, D, s):
    fr = city_day(lt, (240, 200, 130), (250, 230, 190), (140, 110, 80), (250, 225, 180)); top_shade(fr, 360, 120)
    if lt < s[1]:
        for i in range(3): paste_base(fr, atm(lt, "SIN EFECTIVO", True).resize((210, 320)), 260 + i * 240, GND)
        stall(fr, 1400, lt, "VENDO EFECTIVO")
        big_text(fr, "CAJEROS VACÍOS", 96, WHITE, 960, 170, lt, 0.2)
    else:
        stall(fr, 1300, lt, "VENDO EFECTIVO")
        p = person(lt, **P, mood="angry", pose="shrug", seed=1); paste_base(fr, p, 560, GND + 60)
        big_text(fr, "15 DE CADA 100", 120, YEL, 960, 170, lt, s[1] + 0.2)
        chip_at(fr, "POR SACAR TU PROPIO DINERO", WHITE, 46, 960, 290, lt, s[1] + 1.0)
    return cam(fr, 1.02 + 0.03 * lt / D)

def leccion(lt, D, s):
    fr = room((70, 90, 130), (60, 50, 44))
    def bal(fr2, x, y, w, h): pass
    paste(fr, phone_screen(lt, 300, 540, "ok"), 1250, 480)
    paste(fr, text_img("$ 5,000", 56, GREEN), 1250, 440)
    paste(fr, text_img("EN TU CUENTA", 30, WHITE), 1250, 510)
    p = person(lt, **P, mood="sad", pose="shrug" if lt > 2.5 else "stand", seed=1); paste_base(fr, p, 560, GND + 60)
    if lt > 2.5:
        chip_at(fr, "PERO NO LO PUEDES USAR", RED, 54, 960, 150, lt, 2.5)
    # llamado visual a suscribirse a la mitad del video (regla 15)
    if 1.0 < lt < 4.5:
        k = clamp((lt - 1.0) / 0.4) * clamp((4.5 - lt) / 0.4)
        paste(fr, chip("¿TE ESTÁ GUSTANDO? SUSCRÍBETE", RED, 40), 330, 990 - 60, k)
    return cam(fr, 1.02 + 0.03 * lt / D)

def giro(lt, D, s):
    fr = city_night(lt, lt - s[1] - 0.3 if lt > s[1] else -5)
    big_text(fr, "EL GIRO", 150, YEL, 960, 300, lt, 0.05, t1=s[1])
    if lt > s[1]:
        big_text(fr, "¿Y SI FALLA", 100, WHITE, 960, 300, lt, s[1] + 0.1)
        big_text(fr, "TODO LO DIGITAL?", 120, RED, 960, 440, lt, s[1] + 0.5)
    return cam(fr, 1.02 + 0.03 * lt / D, *shake(lt, s[1] + 0.3, 0.4, 20))

def espana(lt, D, s):
    fr = city_night(lt, lt - 0.8)
    chip_at(fr, "ESPAÑA · 28 ABR 2025", ORANGE, 54, 960, 100, lt, 0.2)
    if lt < s[1]:
        big_text(fr, "SE FUE LA LUZ", 110, WHITE, 960, 260, lt, 0.8)
    elif lt < s[2]:
        terminal(fr, 380, 540, ok=False, lt=lt); paste(fr, atm(lt, "SIN SERVICIO", True).resize((300, 460)), 760, 560)
        big_text(fr, "GASTO -34 %", 120, RED, 1420, 440, lt, s[1] + 2.5)
    else:
        room_fr = room((60, 50, 60), (60, 50, 44)); fr = room_fr
        ly, ld = layer(); ld.rectangle((0, 0, W, H), fill=(0, 0, 20, 110)); fr.alpha_composite(ly)
        counter(fr, 1300)
        p = person(lt, **P, mood="happy", seed=1); paste_base(fr, p, 560, GND + 60)
        paste(fr, bill(220), 860, GND - 330, 1, 1, rot=-6); paste(fr, check_mark(120), 860, GND - 450)
        p2 = person(lt, skin=0, hair=1, shirt=4, mood="sad", pose="phone", seed=9, scale=0.85); paste_base(fr, p2, 1650, GND + 60)
        big_text(fr, "SOLO COMPRABA QUIEN TRAÍA BILLETES", 66, YEL, 960, 160, lt, s[2] + 0.2)
    return cam(fr, 1.02 + 0.03 * lt / D)

def visa(lt, D, s):
    fr = grad((20, 26, 48), (10, 12, 24))
    for i in range(5): server_rack(fr, 300 + i * 330, 520, lt, broken=(i == 2 and lt > 1.5), s=0.9)
    if lt > 1.5:
        fr.alpha_composite(sparks(lt - 1.5, 960, 420, 16, 0.6, 7, RED))
        chip_at(fr, "UNA PIEZA DAÑADA", RED, 50, 960, 120, lt, 1.5)
    if lt > 3.5:
        ly, ld = layer(); ld.rectangle((0, 0, W, H), fill=(0, 0, 0, 120)); fr.alpha_composite(ly)
        big_text(fr, "5.2 MILLONES", 130, YEL, 960, 440, lt, 3.5)
        chip_at(fr, "DE PAGOS FALLIDOS · 10 HORAS", WHITE, 50, 960, 590, lt, 4.3)
    chip_at(fr, "EUROPA · 2018", CYAN, 44, 260, 60, lt, 0.2)
    return cam(fr, 1.02 + 0.03 * lt / D, *shake(lt, 1.5, 0.4, 16))

def acapulco(lt, D, s):
    if lt < s[2]:
        fr = grad((60, 70, 90), (30, 34, 44)); d = ImageDraw.Draw(fr)
        for i in range(40):
            x = (i * 97 + lt * 900) % 2100 - 100; y = (i * 53 + lt * 1300) % 1100
            d.line((x, y, x - 40, y + 70), fill=(170, 190, 220), width=3)
        paste_base(fr, bank(1.1, True, lt), 1350, GND + 10)
        for i in range(12):
            a = lt * 3 + i; paste(fr, bill(80), 400 + 300 * math.cos(a), 450 + 200 * math.sin(a * 1.3), 0.8, 1, rot=a * 60)
        chip_at(fr, "ACAPULCO · HURACÁN OTIS", ORANGE, 52, 700, 110, lt, 0.2)
        chip_at(fr, "OCT 2023", WHITE, 44, 700, 210, lt, 0.6)
        if lt > s[1]: big_text(fr, "SUCURSALES Y CAJEROS SIN SERVICIO", 64, RED, 960, 330, lt, s[1] + 0.5)
    else:
        fr = city_day(lt, (130, 200, 240), (210, 236, 250)); top_shade(fr, 360, 120); d = ImageDraw.Draw(fr)
        d.polygon([(1100, GND - 320), (1500, GND - 420), (1900, GND - 320)], fill=(230, 235, 240))
        d.rectangle((1150, GND - 320, 1850, GND), fill=(240, 244, 248))
        paste(fr, text_img("MÓDULO DE EFECTIVO", 38, (40, 60, 100)), 1500, GND - 260)
        queue(fr, lt, 180, 6, scale=0.6)
        paste(fr, bill(160), 1500, GND - 150, 1, 1, rot=-5)
        big_text(fr, "PLAN BILLETES", 110, YEL, 960, 170, lt, s[2] + 0.2)
        chip_at(fr, "RETIROS SIN COMISIÓN", GREEN, 48, 960, 290, lt, s[2] + 1.5)
    return cam(fr, 1.02 + 0.03 * lt / D)

def suecia1(lt, D, s):
    fr = city_day(lt, (160, 200, 240), (225, 238, 250), (90, 110, 150), (200, 220, 240)); top_shade(fr, 360, 120)
    chip_at(fr, "SUECIA", CYAN, 70, 960, 110, lt, s[1] - 0.2)
    if lt > s[2]:
        d = ImageDraw.Draw(fr)
        d.rectangle((1150, GND - 380, 1800, GND), fill=(240, 240, 245)); d.rectangle((1130, GND - 420, 1820, GND - 360), fill=(40, 60, 120))
        paste(fr, text_img("TIENDA", 40, WHITE), 1475, GND - 390)
        paste(fr, chip("NO EFECTIVO", RED, 44), 1475, GND - 250)
        p = person(lt, **P, mood="worried", seed=1); paste_base(fr, p, 700, GND + 60)
        paste(fr, bill(170), 860, GND - 320, 1, 1, rot=-5)
        if lt > s[3]:
            big_text(fr, "1 DE CADA 10", 110, YEL, 960, 240, lt, s[3] + 0.3)
            chip_at(fr, "COMPRAS CON BILLETES", WHITE, 46, 960, 360, lt, s[3] + 1.0)
    else:
        big_text(fr, "EL CASO MÁS CURIOSO", 100, WHITE, 960, 260, lt, 0.1)
    return cam(fr, 1.02 + 0.03 * lt / D)

def suecia2(lt, D, s):
    if lt < s[1]:
        fr = grad((20, 24, 40), (8, 10, 18)); d = ImageDraw.Draw(fr)
        for i in range(30):
            x = (i * 131) % 1900; y = (lt * 300 + i * 70) % 1080
            d.text((x, y), "01"[i % 2] * 6, font=F(34, "ExtraBold"), fill=(40, 200, 90))
        terminal(fr, 760, 560, ok=False, lt=lt); terminal(fr, 1160, 560, ok=False, lt=lt)
        big_text(fr, "CIBERATAQUE", 120, RED, 960, 190, lt, 0.3)
        chip_at(fr, "ENERO 2024 · TIENDAS SIN COBRAR", WHITE, 44, 960, 310, lt, 1.2)
        fr = _glitch_fn(fr.convert("RGB"), 0.6, int(lt * 30)).convert("RGBA") if 0.2 < lt < 0.5 else fr
    else:
        fr = room((220, 225, 235), (140, 120, 100)); d = ImageDraw.Draw(fr)
        d.rounded_rectangle((1150, 330, 1650, 700), 20, fill=(250, 240, 200), outline=(120, 100, 60), width=6)
        paste(fr, text_img("LEY", 60, (120, 40, 40)), 1400, 400)
        paste(fr, text_img("ACEPTAR BILLETES", 36, (40, 40, 60)), 1400, 480)
        p = person(lt, **P, mood="happy", seed=1); paste_base(fr, p, 560, GND + 60)
        paste(fr, bill(200), 720, GND - 320, 1, 1, rot=-6)
        big_text(fr, "GUARDA EFECTIVO EN CASA", 80, (40, 60, 120), 960, 150, lt, 0.2 + s[1])
        if lt > s[2]: big_text(fr, "NO SOLTÓ EL PAPEL", 100, (200, 60, 40), 960, 270, lt, s[2] + 0.1)
    return cam(fr, 1.02 + 0.03 * lt / D)

def resumen(lt, D, s):
    fr = city_day(lt, (250, 190, 130), (255, 228, 190), (150, 100, 80), (255, 225, 170)); top_shade(fr)
    if lt < s[1]:
        big_text(fr, "ENTONCES…", 130, WHITE, 960, 220, lt, 0.1)
    elif lt < s[2]:
        items = [("SIN CUENTA", None), ("TIENDITAS", None), ("MERCADOS", None), ("TRANSPORTE", "bus")]
        for i, (lab, veh) in enumerate(items):
            x = 280 + i * 450
            if veh: paste_base(fr, vehicle("bus", lt, False).resize((360, 190)), x, GND)
            else:
                p = person(lt, skin=i % 3, hair=i, shirt=i + 1, mood="worried", seed=60 + i, scale=0.7); paste_base(fr, p, x, GND + 40)
            chip_at(fr, lab, RED, 42, x, GND - 470, lt, s[1] + 0.6 + i * 1.2)
        big_text(fr, "LOS PRIMEROS EN SUFRIR", 90, WHITE, 960, 170, lt, s[1] + 0.2)
    else:
        p = person(lt, **P, mood="happy", seed=1, scale=1.05); paste_base(fr, p, 640, GND + 60)
        paste(fr, bill(300), 1250, 560, 1, 1, rot=-6); paste(fr, radial(600, (120, 255, 160), 100), 1250, 560)
        big_text(fr, "EL EFECTIVO ES EL PLAN B", 96, YEL, 960, 180, lt, s[2] + 0.2)
    return cam(fr, 1.02 + 0.03 * lt / D)

def tres(lt, D, s):
    fr = room((60, 110, 100), (70, 56, 46)); top_shade(fr, 300, 100)
    labs = ["EFECTIVO EN CASA", "DOS FORMAS DE PAGO", "TELÉFONO DEL BANCO EN PAPEL"]
    big_text(fr, "3 COSAS PARA HOY", 96, WHITE, 960, 140, lt, 0.1)
    for i in range(3):
        y = 330 + i * 190; on = lt > s[1 + i]
        ly, ld = layer(); ld.rounded_rectangle((330, y - 70, 1590, y + 70), 30, fill=(255, 255, 255, 235 if on else 70)); fr.alpha_composite(ly)
        paste(fr, text_img(f"{i + 1}. {labs[i]}", 56, NAVY2 if on else (200, 205, 220)), 960, y)
        if on: paste(fr, check_mark(100), 1530, y)
    return cam(fr, 1.0 + 0.03 * lt / D)

def cierre(lt, D, s):
    fr = space_bg(lt)
    if lt < s[1]:
        big_text(fr, "¿QUÉ SERÍA LO PRIMERO", 90, WHITE, 960, 360, lt, 0.1)
        big_text(fr, "QUE NO PODRÍAS PAGAR?", 100, YEL, 960, 490, lt, 0.5)
    elif lt < s[2]:
        big_text(fr, "DÉJALO EN LOS COMENTARIOS", 90, WHITE, 960, 420, lt, s[1] + 0.1)
    else:
        hm = host(lt, 0.4 + 0.3 * math.sin(lt * 9), "happy", wave=True, scale=0.9)
        paste(fr, hm, 700, 560)
        k, sc = pop(lt, s[2] + 0.3)
        paste(fr, chip("SUSCRÍBETE", RED, 90), 1300, 540, clamp(k * 3), sc * (0.92 if int(lt * 3) % 2 else 1.0))
        big_text(fr, "FUTURO BETA", 80, YEL, 1300, 700, lt, s[2] + 0.6)
    return cam(fr, 1.0 + 0.03 * lt / D)


def _g(fn):
    def w(lt, D, s): return acabado.grade(fn(lt, D, s), lt)
    return w

SCENES = {
    "gancho": (_g(gancho), dict(first=True, mood="surprised")),
    "alreves": (_g(alreves), dict(src="CaixaBank Research; Banco de España (apagón del 28 abr 2025)")),
    "titulo": (_g(titulo), dict(beta=False)),
    "mexico": (_g(mexico), dict(src="Banco de México, encuesta de medios de pago")),
    "compras": (_g(compras), dict(src="Banco de México")),
    "digital": (_g(digital), dict(src="Banco de México")),
    "sintarjeta": (_g(sintarjeta), dict(src="Banco de México / CNBV")),
    "pregunta2": (_g(pregunta2), dict(beta=False)),
    "india1": (_g(india1), dict(src="Reserve Bank of India; BBC (nov 2016)")),
    "india2": (_g(india2), dict(chip="INDIA", src="Reserve Bank of India")),
    "india3": (_g(india3), dict(chip="INDIA")),
    "india4": (_g(india4), dict(chip="INDIA", src="Chodorow-Reich, Gopinath, Mishra y Narayanan (Harvard), Cash and the Economy")),
    "quedate": (_g(quedate), dict(beta=False)),
    "filas": (_g(filas), dict(chip="INDIA")),
    "nigeria1": (_g(nigeria1), dict(src="Banco Central de Nigeria; The Guardian Nigeria (2023)")),
    "nigeria2": (_g(nigeria2), dict(chip="NIGERIA", src="The Guardian Nigeria; TechCabal (2023)")),
    "leccion": (_g(leccion), dict(mood="worried")),
    "giro": (_g(giro), dict(beta=False, glitch=[(0, 0.3, 0.9)])),
    "espana": (_g(espana), dict(src="CaixaBank Research; Banco de España (28 abr 2025)")),
    "visa": (_g(visa), dict(src="Visa Europe vía AFP/Phys.org; Computer Weekly (1 jun 2018)")),
    "acapulco": (_g(acapulco), dict(src="Banco de México (Plan Billetes, 2023); El Financiero")),
    "suecia1": (_g(suecia1), dict(src="Riksbank, informe de pagos")),
    "suecia2": (_g(suecia2), dict(chip="SUECIA", src="Riksbank; Ara; EFE / Semanario Universidad")),
    "resumen": (_g(resumen), dict()),
    "tres": (_g(tres), dict(mood="happy", online=True)),
    "cierre": (_g(cierre), dict(beta=False)),
}

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "timeline":
        tl = build_timeline(float(a[1]) if len(a) > 1 else None); print(len(tl), "escenas", round(sum(x["dur"] for x in tl), 1), "s")
    elif a[0] == "frames":
        run(V + "timeline.json", "v04_largo", V + "voz_fran.wav", V + "music.wav", V + "out.mp4", outdir=V + "scenes", only=a[1:] or None, frames=[0.15, 0.5, 0.85])
    elif a[0] == "render":
        run(V + "timeline.json", "v04_largo", V + "voz_fran.wav", V + "music.wav", V + "FuturoBeta_V04_efectivo.mp4", outdir=V + "scenes", only=a[1:] or None)
