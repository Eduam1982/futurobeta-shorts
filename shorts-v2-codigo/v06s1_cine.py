"""Short de prueba V06S1 (30 dic 2026): "¿Y si tu celular explota cargando?".
Primer Short con estilo_v6 (personaje v2 + acabado). Gancho de 4 s con clip realista de vidIQ (MiniMax H3);
en este archivo la escena 0 es la versión animada (respaldo y portada).
Fuentes: RACV (fuga térmica hasta 500 °C), PCWorld (colchones y cobijas aíslan y acumulan calor),
Sopitas / ADN40 (Tampico, joven se durmió con el celular cargando en la cama e incendió su casa),
Diario Uno (señales: olor a quemado, recalentamiento, batería hinchada).
Uso: python3 v06s1_cine.py [grid|portada|render]"""
import sys, os, math, random
from estilo_v6 import *
from v04s_cine import hook_card, punch
from v05s37_cine import subs_scene, hud_from
import kit_cine

BASE = os.environ.get("V06BASE", "/home/claude/v06s")
NIGHT = ((34, 40, 80), (40, 34, 52))
P6 = dict(skin=1, hair=2, shirt=2)   # protagonista: siempre el mismo


def cel(fr, x, y, s=1.0, ang=0.0, screen=(70, 140, 255), cable=True, heat=0.0):
    w, h = int(130 * s), int(250 * s)
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, w + 9, h + 9), int(24 * s), fill=lerpc((30, 32, 44), (190, 70, 30), heat), outline=(90, 96, 120), width=max(2, int(5 * s)))
    d.rounded_rectangle((10 + 10 * s, 10 + 18 * s, w - 1 - 10 * s + 10, h - 1 - 18 * s + 10), int(14 * s), fill=lerpc(screen, (255, 140, 60), heat))
    im = im.rotate(ang, expand=True, resample=Image.BICUBIC)
    fr.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
    if cable:
        dd = ImageDraw.Draw(fr); dd.line([(x, y + h * 0.5), (x + 30 * s, y + h * 0.9), (x + 260 * s, y + h * 1.1)], fill=(235, 235, 235), width=max(3, int(9 * s)))
    if heat > 0.05: glow(fr, x, y, 520 * s * (0.6 + heat), (255, 110, 30), 170 * heat)


def heat_waves(fr, lt, x, y, k, s=1.0):
    if k <= 0: return
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    for i in range(3):
        xx = x + (i - 1) * 60 * s; pts = []
        for j in range(12):
            yy = y - j * 18 * s - (lt * 80 % 40); pts.append((xx + 14 * s * math.sin(j * 0.9 + lt * 6 + i), yy))
        dl.line(pts, fill=(255, 140, 60, int(230 * k)), width=int(9 * s))
    fr.alpha_composite(L)


def bed(fr, x, base, w=900, pillow=True, cover=0.0):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((x - w / 2 - 20, base - 330, x - w / 2 + 40, base + 60), 18, fill=(110, 70, 46))
    d.rounded_rectangle((x - w / 2, base - 130, x + w / 2, base), 26, fill=(235, 238, 248), outline=(190, 196, 214), width=5)
    d.rounded_rectangle((x - w / 2 + 160, base - 150, x + w / 2, base - 40), 40, fill=(120, 150, 210))
    for k in (-1, 1): d.rectangle((x + k * (w / 2 - 50) - 16, base, x + k * (w / 2 - 50) + 16, base + 80), fill=(90, 56, 36))
    if pillow:
        d.rounded_rectangle((x - w / 2 + 20, base - 230, x - w / 2 + 300, base - 120), 50, fill=(250, 250, 255), outline=(205, 210, 225), width=5)


def nightstand(fr, x, base, w=360):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((x - w / 2, base - 300, x + w / 2, base), 18, fill=(140, 92, 56), outline=(100, 64, 40), width=5)
    d.rectangle((x - w / 2 + 30, base - 200, x + w / 2 - 30, base - 120), outline=(100, 64, 40), width=5)
    d.ellipse((x - 18, base - 170, x + 18, base - 150), fill=(220, 190, 120))


def flame(fr, lt, x, y, s=1.0, k=1.0):
    if k <= 0: return
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    for i in range(5):
        fx = x + (i - 2) * 50 * s; h = (220 + 80 * math.sin(lt * 11 + i * 1.3)) * s * k
        dl.polygon([(fx - 50 * s, y), (fx + 50 * s, y), (fx + 15 * s * math.sin(lt * 9 + i), y - h)], fill=(255, 110 + i * 25, 40, 235))
        dl.polygon([(fx - 22 * s, y), (fx + 22 * s, y), (fx, y - h * 0.55)], fill=(255, 235, 150, 235))
    fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(3))); glow(fr, x, y - 120 * s, 900 * s * k, (255, 110, 30), 170 * k)


def thermometer(fr, x, y, level, s=1.0):
    d = ImageDraw.Draw(fr); h = 520 * s
    d.rounded_rectangle((x - 40 * s, y - h, x + 40 * s, y), 40, fill=(240, 240, 245), outline=(160, 160, 175), width=6)
    d.ellipse((x - 75 * s, y - 40 * s, x + 75 * s, y + 110 * s), fill=RED)
    lv = (h - 40 * s) * clamp(level); d.rounded_rectangle((x - 20 * s, y - lv, x + 20 * s, y + 20 * s), 20, fill=RED)


def house(fr, lt, x, base, burn=0.0):
    d = ImageDraw.Draw(fr)
    d.rectangle((x - 330, base - 460, x + 330, base), fill=(214, 188, 150))
    d.polygon([(x - 390, base - 450), (x, base - 760), (x + 390, base - 450)], fill=(150, 70, 56))
    d.rectangle((x - 60, base - 230, x + 60, base), fill=(110, 72, 46))
    for wx in (-200, 200):
        col = lerpc((255, 230, 150), (255, 120, 40), burn)
        d.rectangle((x + wx - 80, base - 380, x + wx + 80, base - 250), fill=col, outline=(90, 60, 40), width=8)
    if burn > 0:
        flame(fr, lt, x + 200, base - 250, 0.7, burn); smoke(fr, lt, x + 200, base - 420, burn)


def nose_lines(fr, lt, x, y, k):
    if k <= 0: return
    d = ImageDraw.Draw(fr)
    for i in range(3):
        pts = [(x + (i - 1) * 60 + 18 * math.sin(j * 0.8 + lt * 5), y - j * 22) for j in range(9)]
        d.line(pts, fill=(140, 140, 150), width=12)


def swollen_battery(fr, x, y, k, s=1.0):
    """Batería de celular plana que se va inflando (vista de frente)."""
    d = ImageDraw.Draw(fr); b = 70 * s * clamp(k); w, h = 170 * s, 300 * s
    d.rounded_rectangle((x - w - b * 0.3, y - h, x + w + b * 0.3, y + h), 34, fill=(40, 44, 60), outline=(200, 205, 220), width=6)
    d.ellipse((x - w - b, y - h * 0.8, x + w + b, y + h * 0.8), fill=(52, 58, 80), outline=(200, 205, 220), width=5)
    f = F(int(80 * s), "Black"); d.text((x - f.getlength("+") / 2, y - h + 20 * s), "+", font=f, fill=GREEN)
    d.text((x - f.getlength("–") / 2, y + h - 120 * s), "–", font=f, fill=RED)
    if k > 0.5: glow(fr, x, y, 700 * s, (255, 90, 40), 120 * seg(k, 0.5, 1.0))


def icon_card(fr, x, y, label, k, col=YEL):
    if k <= 0: return
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    dl.rounded_rectangle((x - 160, y + 170, x + 160, y + 240), 30, fill=(14, 16, 28, int(220 * clamp(k))))
    f = F(40, "Black"); dl.text((x - f.getlength(label) / 2, y + 182), label, font=f, fill=col + (int(255 * clamp(k)),))
    fr.alpha_composite(L)


# ======================= escenas (una por frase) =======================
def f0(lt, D):  # Tu celular está cargando bajo la almohada… y empieza a salir humo.
    fr = bg_room(*NIGHT, (150, 170, 255)); dark(fr, 40)
    bed(fr, 540, 1560)
    k = seg(lt, 1.2, 3.6)
    cel(fr, 330, 1390, 0.9, -78, heat=k)
    smoke(fr, lt, 330, 1350, k)
    if lt > 3.4: flame(fr, lt, 330, 1420, 0.55, seg(lt, 3.4, 3.8))
    beta_corner(fr, lt, x=860, base=1180, k=seg(lt, 0.0, 0.4))
    hook_card(fr, lt, "¿Y SI TU CELULAR", "EXPLOTA CARGANDO?", t1=2.6)
    return fr

def f1(lt, D):  # La cama atrapa el calor, y la batería se calienta sola, sin parar.
    fr = bg_room(*NIGHT, (150, 170, 255)); dark(fr, 30)
    bed(fr, 540, 1620)
    k = seg(lt, 0, D)
    cel(fr, 330, 1450, 0.9, -78, heat=0.3 + 0.6 * k); heat_waves(fr, lt, 330, 1380, 0.4 + 0.6 * k)
    hero(fr, lt, 760, 1560, 1.05, P6, mood="worried" if lt < D * 0.5 else "surprised")
    big_text(fr, "SE CALIENTA SOLA", 760, 100, YEL, ease_back(seg(lt, 0.8, 1.2)))
    return fr

def f2(lt, D):  # Puede llegar a quinientos grados.
    fr = bg_room((120, 50, 40), (60, 28, 24), (255, 140, 60))
    thermometer(fr, 250, 1500, seg(lt, 0, D * 0.8), 1.2)
    cel(fr, 700, 1220, 1.3, 0, cable=False, heat=1.0); flame(fr, lt, 700, 1120, 0.9, seg(lt, 0.2, 0.6))
    big_text(fr, "500 °C", 760, 210, YEL, ease_back(seg(lt, 0.1, 0.5)))
    return fr

def f3(lt, D):  # Ya pasó: un joven se durmió con el celular cargando en la cama, y se le incendió la casa.
    fr = bg_room((60, 70, 110), (44, 40, 52), (255, 190, 140))
    house(fr, lt, 540, 1500, seg(lt, D * 0.35, D * 0.7))
    if lt > D * 0.55:
        x = 540 - 900 * seg(lt, D * 0.55, D) + 200
        hero(fr, lt, x, 1660, 1.0, P6, mood="surprised", walk=lt * 14)
    tag(fr, lt, 0.2, 540, 660, "YA PASÓ", YEL)
    big_text(fr, "SE INCENDIÓ LA CASA", 1540, 92, WHITE, ease_back(seg(lt, D * 0.5, D * 0.5 + 0.4)))
    return fr

def f4(lt, D):  # Si huele a quemado, se calienta de más o la batería se infla: desconéctalo ya.
    fr = bg_room((50, 110, 130), (30, 60, 72), (220, 250, 255))
    u = D / 4.0
    i = 0 if lt < u else (1 if lt < 2 * u else 2)
    labels = ["HUELE A QUEMADO", "QUEMA AL TOCARLO", "LA BATERÍA SE INFLA"]
    if lt < u * 3:
        k = seg(lt - i * u, 0, 0.3)
        if i == 0: cel(fr, 540, 1180, 1.3, 0, cable=False, heat=0.2); nose_lines(fr, lt, 540, 960, k); smoke(fr, lt, 540, 1000, 0.5 * k)
        if i == 1: cel(fr, 420, 1180, 1.3, 0, cable=False, heat=0.8); heat_waves(fr, lt, 420, 960, k, 1.4); thermometer(fr, 800, 1400, 0.9, 0.8)
        if i == 2: swollen_battery(fr, 540, 1150, seg(lt - 2 * u, 0, 0.8), 1.3)
        tag(fr, lt, i * u, 540, 700, f"{i + 1} DE 3", YEL)
        big_text(fr, labels[i], 1540, 92, WHITE, ease_back(seg(lt - i * u, 0.05, 0.4)))
    else:
        v = lt - 3 * u
        outlet(fr, lt, 300, 1150, seg(v, 0.1, 0.6))
        big_text(fr, "¡DESCONÉCTALO YA!", 1540, 100, RED, ease_back(seg(v, 0.0, 0.4)))
    return fr

def f5(lt, D):  # Cárgalo sobre algo duro, nunca bajo la almohada.
    fr = bg_room((70, 120, 90), (44, 70, 52), (255, 240, 200))
    nightstand(fr, 300, 1500); cel(fr, 300, 1100, 0.8, 0, heat=0.0)
    d = ImageDraw.Draw(fr); d.rounded_rectangle((640, 1100, 960, 1220), 50, fill=(250, 250, 255), outline=(205, 210, 225), width=5)
    cel(fr, 800, 1150, 0.6, -80, cable=False)
    big_x(fr, 800, 1160, 150, seg(lt, 0.8, 1.2))
    tag(fr, lt, 0.3, 300, 860, "✓ ALGO DURO", GREEN)
    big_text(fr, "NUNCA BAJO LA ALMOHADA", 1540, 76, YEL, ease_back(seg(lt, 1.0, 1.4)))
    return fr

def f6(lt, D):  # ¿Tú dónde lo cargas?
    fr = bg_room(*NIGHT); hero(fr, lt, 540, 1830, 1.5, P6, mood="surprised", pose="shrug")
    punch(fr, lt, ["¿TÚ DÓNDE", "LO CARGAS?"], 680, cols=(WHITE, YEL))
    return fr

f7 = subs_scene(((70, 120, 90), (44, 70, 52)), lambda fr, lt: [cel(fr, 180, 1600, 0.6, 0, cable=False), cel(fr, 900, 1600, 0.6, 0, cable=False)])

SCENES = [f0, f1, f2, f3, f4, f5, f6, f7]
HUD = hud_from("TEMPERATURA", ["35 °C", "60 °C", "500 °C", "YA PASÓ", "3 SEÑALES", "✓ SEGURO", "¿Y TÚ?", "✓"])
SHARE = "QUIEN DUERME CON EL CELULAR"
NAME = "V06S1_si_tu_celular_explota_cargando_cine.mp4"

if __name__ == "__main__":
    sh = ShortV6(1, SCENES, 3.0, base=BASE, share=SHARE, hud=HUD); sh.mid_t = 12.0; kit_cine._CUR = sh
    mode = sys.argv[1] if len(sys.argv) > 1 else "grid"
    if mode == "grid":
        ts = [0.9, 13.0, 14.8] + [round(sh.starts[i] + (sh.starts[i + 1] - sh.starts[i]) * 0.75, 2) for i in range(1, len(SCENES))] + [sh.vend * 0.5 + 1.0]
        ims = [sh.frame(t).resize((270, 480)) for t in ts]
        g = Image.new("RGB", (5 * 270, ((len(ims) + 4) // 5) * 480))
        for i, im in enumerate(ims): g.paste(im, ((i % 5) * 270, (i // 5) * 480))
        g.save(BASE + "/grid.jpg", quality=82); print(ts)
    elif mode == "portada":
        sh.portada(BASE + "/portada.jpg", 1.0)
    else:
        os.makedirs(BASE + "/out", exist_ok=True); sh.render(BASE + "/out/" + NAME, procs=2)
