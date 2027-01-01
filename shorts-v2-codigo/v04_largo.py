"""Video 04 largo · ¿Qué pasaría si desaparece el dinero en EFECTIVO? (1920x1080, voz Francisco 1 ene 2027).
Estilo aprobado (regla 18): personaje v2 + acabado, sobre el motor de videos largos kit_long.
Tiempos: /home/claude/v04/frases.json (alinear.py sobre la voz de vidIQ).
Uso: python3 v04_largo.py timeline [hasta_seg] · frames [ids…] · render [ids…]"""
import sys, json, os, math
from kit_long import *
import kit_long
from v03_scenes import shelves, atm, bank_card, walker
import characters_v2, acabado
characters_v2.activar(); kit_long.person = characters_v2.person
acabado.set_size(1920, 1080)
person = characters_v2.person

V = "/home/claude/v04/"
P = dict(skin=1, hair=2, shirt=2)      # protagonista, siempre igual

# escenas del video: (id, primera frase, última frase)
PLAN = [("gancho", 0, 1), ("alreves", 2, 2), ("titulo", 3, 3), ("mexico", 4, 6), ("compras", 7, 7),
        ("digital", 8, 8), ("sintarjeta", 9, 11)]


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
}

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "timeline":
        tl = build_timeline(float(a[1]) if len(a) > 1 else None); print(len(tl), "escenas", round(sum(x["dur"] for x in tl), 1), "s")
    elif a[0] == "frames":
        run(V + "timeline.json", "v04_largo", V + "voz_fran.wav", V + "music.wav", V + "out.mp4", outdir=V + "scenes", only=a[1:] or None, frames=[0.15, 0.5, 0.85])
    elif a[0] == "render":
        run(V + "timeline.json", "v04_largo", V + "voz_fran.wav", V + "music.wav", V + "FuturoBeta_V04_efectivo.mp4", outdir=V + "scenes", only=a[1:] or None)
