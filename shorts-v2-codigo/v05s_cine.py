"""Video 05 (¿qué pasaría si todo el planeta se queda sin luz?) — Shorts (18 dic 2026).
Gancho planetario + lo que pasa en TU casa hora por hora (datos reales: USDA/CDC nevera 4 h,
congelador 24-48 h; antenas con baterías de 2 a 4 h). Voz Francisco (vidIQ EK54is7sa3aPFLD9BwCC).
Uso: python3 v05s_cine.py N [grid|portada]"""
import sys, os, math, random
from v04s2_cine import *
from v03s_cine import pos_terminal
import kit_cine

BASE = os.environ.get("V05BASE", "/home/claude/v05s")
P = dict(skin=1, hair=2, shirt=5)          # protagonista: el mismo en todo el Short

# ---------------- piezas de la casa ----------------
def fridge(fr, lt, x, y, w=380, open_=0.0, temp=None, drip=0.0, frost=0.0, label=None):
    """Nevera de dos puertas. y = centro. open_ 0..1 abre la puerta de abajo."""
    d = ImageDraw.Draw(fr); h = w * 1.9; x0, y0 = x - w / 2, y - h / 2
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 26, fill=(236, 240, 246), outline=(150, 160, 175), width=6)
    d.line([(x0 + 8, y0 + h * 0.34), (x0 + w - 8, y0 + h * 0.34)], fill=(150, 160, 175), width=6)
    for yy in (y0 + h * 0.12, y0 + h * 0.48):
        d.rounded_rectangle((x0 + w - 46, yy, x0 + w - 28, yy + h * 0.16), 8, fill=(170, 178, 192))
    if frost > 0:  # congelador: hielo que se derrite
        L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        dl.rounded_rectangle((x0 + 20, y0 + 20, x0 + w - 60, y0 + h * 0.32), 16, fill=(180, 220, 255, int(160 * frost)))
        fr.alpha_composite(L)
    if open_ > 0:  # interior visible
        ix0, iy0, ix1, iy1 = x0 + 14, y0 + h * 0.36, x0 + w - 14, y0 + h - 14
        d.rectangle((ix0, iy0, ix1, iy1), fill=lerpc((236, 240, 246), (250, 246, 225), open_))
        glow(fr, x, (iy0 + iy1) / 2, w * 1.3 * open_, (255, 245, 200), 90 * open_)
        for k, (cx, cy, c) in enumerate([(0.25, 0.25, (230, 80, 70)), (0.6, 0.25, (255, 210, 80)), (0.35, 0.6, (90, 170, 90)), (0.72, 0.62, (250, 250, 250))]):
            px, py = ix0 + (ix1 - ix0) * cx, iy0 + (iy1 - iy0) * cy
            d.rounded_rectangle((px - 40, py - 30, px + 40, py + 30), 10, fill=c)
        for k in range(3):
            yy = iy0 + (iy1 - iy0) * (0.42 + k * 0.28); d.line([(ix0, yy), (ix1, yy)], fill=(190, 200, 210), width=5)
    if drip > 0:  # gotas y charco
        L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        pw = w * 1.3 * min(1, drip * 1.2)
        dl.ellipse((x - pw / 2, y0 + h - 10, x + pw / 2, y0 + h + 50), fill=(110, 170, 230, 170))
        for i in range(4):
            gx = x0 + w * (0.2 + 0.2 * i); gy = y0 + h * 0.34 + ((lt * 260 + i * 90) % (h * 0.66))
            dl.ellipse((gx - 9, gy - 14, gx + 9, gy + 14), fill=(120, 180, 240, int(220 * drip)))
        fr.alpha_composite(L)
    if temp is not None:
        tag(fr, lt, 0.0, x, y0 - 50, temp, RED if "°" in temp and temp[0] != "-" else CYAN, WHITE)
    if label: big_text(fr, label, y0 + h + 120, 84, YEL, 1.0)

def router(fr, lt, x, y, on=1.0, s=1.0):
    d = ImageDraw.Draw(fr); w, h = 300 * s, 90 * s
    for k in (-1, 1):
        d.line([(x + k * w * 0.3, y - h / 2), (x + k * w * 0.36, y - h / 2 - 120 * s)], fill=(40, 44, 56), width=int(12 * s))
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 18, fill=(40, 44, 56))
    for i in range(4):
        col = lerpc((60, 60, 70), (70, 230, 120), on) if i < 3 else lerpc((60, 60, 70), (70, 230, 120), on)
        cx = x - w * 0.3 + i * w * 0.2; d.ellipse((cx - 10 * s, y - 10 * s, cx + 10 * s, y + 10 * s), fill=col)
        if on > 0.5: glow(fr, cx, y, 50 * s, (70, 230, 120), 90 * on)

def battery(fr, lt, x, y, level, w=170, col=None):
    d = ImageDraw.Draw(fr); h = w * 0.5
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 14, outline=WHITE, width=8)
    d.rectangle((x + w / 2, y - h * 0.2, x + w / 2 + 14, y + h * 0.2), fill=WHITE)
    c = col or (GREEN if level > 0.5 else YEL if level > 0.2 else RED)
    d.rounded_rectangle((x - w / 2 + 12, y - h / 2 + 12, x - w / 2 + 12 + (w - 24) * max(0.02, level), y + h / 2 - 12), 8, fill=c)

def lamp_off(fr, k):
    """La casa se oscurece (sin luz) pero sigue legible en TV."""
    dark(fr, 420 * k)

# ---------------- escenas (una por frase) ----------------
def h1(lt, D):  # ¿Qué pasaría si todo el planeta se queda sin luz?
    fr = bg_space(lt); off = seg(lt, 0.3, 2.0)
    paste_c(fr, V.globe(lt, 860, 1 - off, 0.25 + lt * 0.02), 540, 1200)
    hero(fr, lt, 840, 1820, 0.95, P, mood="surprised", pose="arms_up")
    hook_card(fr, lt, "¿Y SI TODO EL PLANETA", "SE QUEDA SIN LUZ?")
    return fr

def h2(lt, D):  # En tu casa, lo primero que muere es el wifi.
    fr = bg_room((70, 80, 120), (110, 90, 70), (255, 210, 150)); off = seg(lt, 0.5, 1.1)
    lamp_off(fr, off)
    router(fr, lt, 300, 1050, 1 - off, 1.1)
    if off > 0.6: paste_c(fr, V.wifi_icon(220, (245, 247, 252), True), 300, 820, seg(lt, 0.9, 1.3))
    hero(fr, lt, 720, 1640, 1.2, P, mood="angry" if off > 0.8 else "neutral", phone=True, phone_state="error" if off > 0.8 else "ok")
    big_text(fr, "SIN WIFI", 1760, 110, RED, seg(lt, 1.0, 1.4))
    return fr

def h3(lt, D):  # Tu celular sigue... las antenas solo tienen baterías para unas horas.
    fr = bg_day(lt, D); k = seg(lt, 0.6, D - 0.4)
    paste_c(fr, img_scale(V.tower_cell(lt, k < 0.85, 1.0), 1.1), 300, 1050)
    battery(fr, lt, 300, 1520, 1 - k, 200)
    tag(fr, lt, 0.8, 400, 1660, "BATERÍA: 2 A 4 HORAS", YEL)
    paste_c(fr, img_scale(V.phone_screen(lt, 300, 560, "ok" if k < 0.85 else "error"), 0.85), 780, 1150)
    bars = 4 - int(4 * k); d = ImageDraw.Draw(fr)
    for i in range(4):
        c = WHITE if i < bars else (90, 90, 100)
        d.rectangle((700 + i * 42, 1560 - i * 34, 728 + i * 42, 1600), fill=c)
    return fr

def h4(lt, D):  # A las cuatro horas, la comida de tu nevera ya no es segura.
    fr = bg_room((70, 80, 120), (110, 90, 70)); lamp_off(fr, 1.0)
    t = int(lerp(3, 9, seg(lt, 0.3, D - 0.3)))
    fridge(fr, lt, 330, 1200, 380, seg(lt, 0.1, 0.6), f"{t} °C")
    hero(fr, lt, 800, 1640, 1.15, P, mood="sad")
    big_text(fr, "4 HORAS", 640, 150, YEL, ease_back(seg(lt, 0.2, 0.6)))
    big_text(fr, "COMIDA EN RIESGO", 1760, 84, RED, seg(lt, 0.8, 1.2))
    return fr

def h5(lt, D):  # Y al día siguiente, el congelador se descongela.
    fr = bg_room((70, 80, 120), (110, 90, 70)); lamp_off(fr, 0.8)
    fridge(fr, lt, 540, 1120, 400, 0.0, None, drip=seg(lt, 0.2, 1.6), frost=1 - seg(lt, 0.0, 1.4))
    big_text(fr, "24 A 48 HORAS", 680, 112, YEL, ease_back(seg(lt, 0.1, 0.5)))
    big_text(fr, "SE DESCONGELA", 1760, 96, CYAN, seg(lt, 0.6, 1.0))
    return fr

def h6(lt, D):  # Si te pasa: no abras la nevera y guarda la batería del celular.
    fr = bg_room((70, 80, 120), (110, 90, 70)); lamp_off(fr, 0.7)
    close = 1 - seg(lt, 0.2, 0.9)
    fridge(fr, lt, 300, 1150, 360, close)
    hero(fr, lt, 680, 1700, 1.15, P, mood="happy" if lt > 1.2 else "neutral", phone=True, phone_state="ok")
    battery(fr, lt, 860, 1000, 0.6 + 0.1 * math.sin(lt * 3), 190, GREEN)
    tag(fr, lt, 0.4, 540, 700, "NO ABRAS LA NEVERA", RED, WHITE)
    tag(fr, lt, 1.6, 700, 1760, "GUARDA LA BATERÍA", GREEN, WHITE)
    return fr

def h7(lt, D):  # ¿Cuánto aguantaría tu casa?
    fr = bg_room((70, 80, 120), (110, 90, 70)); lamp_off(fr, 0.6)
    hero(fr, lt, 540, 1760, 1.1, P, mood="surprised", pose="shrug")
    punch(fr, lt, ["SIN WIFI", "SIN SEÑAL", "SIN NEVERA"], 650)
    return fr


# ---------- piezas nuevas v2 (18 dic 2026: muchas cosas que se apagan) ----------
def city_vert(lt, out_t=-5):
    im = V.city_night(lt, out_t).convert("RGBA")
    k = VH / im.height; im = im.resize((int(im.width * k), VH))
    x0 = (im.width - VW) // 2; return im.crop((x0, 0, x0 + VW, VH))

def traffic_light(fr, lt, x, y, on=1.0, s=1.0):
    d = ImageDraw.Draw(fr); w, h = 150 * s, 400 * s
    d.rectangle((x - 12 * s, y + h / 2, x + 12 * s, y + h / 2 + 420 * s), fill=(50, 54, 62))
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 24, fill=(30, 32, 38))
    cols = [(230, 60, 60), (250, 200, 60), (70, 220, 110)]
    for i, c in enumerate(cols):
        cy = y - h / 2 + h * (0.18 + 0.32 * i); lit = on if i == int(lt * 1.5) % 3 else 0
        d.ellipse((x - w * 0.32, cy - w * 0.32, x + w * 0.32, cy + w * 0.32), fill=lerpc((55, 55, 60), c, lit))
        if lit > 0.5: glow(fr, x, cy, 160 * s, c, 120 * lit)

def train(fr, lt, x, y, w=900, lit=1.0):
    d = ImageDraw.Draw(fr); h = w * 0.32
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 40, fill=(200, 205, 215))
    d.rectangle((x - w / 2, y + h * 0.18, x + w / 2, y + h * 0.3), fill=(220, 70, 60))
    for i in range(5):
        wx = x - w / 2 + 50 + i * (w - 100) / 5
        d.rounded_rectangle((wx, y - h * 0.32, wx + (w - 100) / 5 - 24, y + h * 0.05), 10, fill=lerpc((30, 34, 48), (255, 235, 170), lit))
    d.rectangle((x - w / 2 - 100, y + h / 2 + 10, x + w / 2 + 100, y + h / 2 + 24), fill=(70, 70, 80))

def elevator(fr, lt, x, y, w=420, stuck=1.0):
    d = ImageDraw.Draw(fr); h = w * 1.45
    d.rectangle((x - w / 2 - 30, y - h / 2 - 90, x + w / 2 + 30, y + h / 2), fill=(150, 155, 165))
    d.rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=(70, 74, 86))
    d.line([(x, y - h / 2), (x, y + h / 2)], fill=(40, 40, 50), width=8)
    f = F(56, "Black"); t = "ERR" if stuck > 0.5 else "5"
    d.rounded_rectangle((x - 90, y - h / 2 - 80, x + 90, y - h / 2 - 12), 12, fill=(20, 20, 24))
    d.text((x - f.getlength(t) / 2, y - h / 2 - 78), t, font=f, fill=RED if stuck > 0.5 else (90, 255, 140))

def gas_pump(fr, lt, x, y, s=1.0, dead=1.0):
    d = ImageDraw.Draw(fr); w, h = 260 * s, 520 * s
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 24, fill=(220, 60, 60))
    d.rectangle((x - w * 0.35, y - h * 0.38, x + w * 0.35, y - h * 0.12), fill=lerpc((120, 230, 160), (25, 28, 34), dead))
    f = F(int(48 * s), "Black"); t = "0.00" if dead > 0.5 else "18.40"
    d.text((x - f.getlength(t) / 2, y - h * 0.34), t, font=f, fill=(40, 40, 40) if dead > 0.5 else (20, 60, 30))
    d.line([(x + w / 2, y), (x + w / 2 + 90 * s, y + 40 * s), (x + w / 2 + 70 * s, y + 220 * s)], fill=(30, 30, 30), width=int(14 * s))
    d.rectangle((x - w / 2 - 20, y + h / 2, x + w / 2 + 20, y + h / 2 + 30), fill=(90, 90, 100))

def faucet(fr, lt, x, y, flow=1.0, s=1.0):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((x - 200 * s, y - 40 * s, x + 60 * s, y + 20 * s), 20, fill=(200, 205, 215))
    d.rounded_rectangle((x + 20 * s, y - 40 * s, x + 80 * s, y + 90 * s), 20, fill=(200, 205, 215))
    d.rounded_rectangle((x - 60 * s, y - 100 * s, x + 20 * s, y - 40 * s), 10, fill=(170, 175, 185))
    if flow > 0.05:
        L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        dl.rectangle((x + 32 * s, y + 90 * s, x + 32 * s + 36 * s * flow, y + 600 * s), fill=(110, 180, 245, int(220 * flow)))
        fr.alpha_composite(L)
    else:
        dd = (lt * 300) % 400; d.ellipse((x + 40 * s, y + 100 * s + dd, x + 60 * s, y + 130 * s + dd), fill=(110, 180, 245))
    d.rounded_rectangle((x - 260 * s, y + 600 * s, x + 300 * s, y + 700 * s), 30, fill=(235, 238, 244))

def building(fr, lt, x, base, w=380, h=900, lit=1.0):
    d = ImageDraw.Draw(fr)
    d.rectangle((x - w / 2, base - h, x + w / 2, base), fill=(90, 100, 130))
    for r in range(9):
        for c in range(3):
            wx = x - w / 2 + 40 + c * (w - 80) / 3; wy = base - h + 40 + r * (h - 80) / 9
            on = lit if (r * 3 + c) % 4 else lit * 0.6
            d.rectangle((wx, wy, wx + (w - 80) / 3 - 30, wy + (h - 80) / 9 - 30), fill=lerpc((40, 46, 66), (255, 220, 140), on))

# ---------------- escenas v2 (11 frases) ----------------
def s1(lt, D):
    fr = bg_space(lt); off = seg(lt, 0.3, 2.2)
    paste_c(fr, V.globe(lt, 860, 1 - off, 0.25 + lt * 0.02), 540, 1200)
    hero(fr, lt, 840, 1820, 0.95, P, mood="surprised", pose="arms_up")
    hook_card(fr, lt, "¿Y SI TODO EL PLANETA", "SE QUEDA SIN LUZ?")
    return fr
def s2(lt, D):  # semáforos
    fr = bg_street(lt, D); off = seg(lt, 0.4, 0.9); dark(fr, 300 * off)
    traffic_light(fr, lt, 230, 820, 1 - off, 1.0)
    for i, (kind, x0, sp) in enumerate([("taxi", -300, 520), ("bus", 1400, -420)]):
        x = x0 + sp * min(lt, 1.7)
        paste_c(fr, img_scale(V.vehicle(kind, lt, True), 0.9), x, 1500 + i * 120)
    if lt > 1.7: big_text(fr, "¡CRASH!", 1300, 140, RED, ease_back(seg(lt, 1.7, 2.0)))
    big_text(fr, "SEMÁFOROS APAGADOS", 1830, 78, YEL, seg(lt, 0.6, 1.0))
    return fr
def s3(lt, D):  # trenes y ascensores
    fr = bg_room((70, 80, 120), (110, 90, 70)); dark(fr, 260)
    if lt < D * 0.5:
        k = seg(lt, 0, D * 0.4); train(fr, lt, lerp(1300, 540, ease_out(k)), 1000, 900, 1 - seg(lt, 0.8, 1.2))
        big_text(fr, "TRENES DETENIDOS", 1500, 90, YEL, seg(lt, 0.3, 0.7))
    else:
        elevator(fr, lt, 540, 1050, 440, 1.0)
        hero(fr, lt, 540, 1350, 0.75, P, mood="surprised", pose="arms_up")
        big_text(fr, "ATRAPADOS", 1560, 110, RED, seg(lt, D * 0.5, D * 0.5 + 0.4))
    return fr
def s4(lt, D):  # luz, tele y wifi
    fr = bg_room((70, 80, 120), (110, 90, 70), (255, 210, 150)); off = seg(lt, 0.3, 1.0); dark(fr, 420 * off)
    tv(fr, lt, 620, 980, 560, 1 - off)
    router(fr, lt, 240, 1250, 1 - off, 0.9)
    hero(fr, lt, 300, 1760, 1.05, P, mood="angry" if off > 0.8 else "neutral")
    big_text(fr, "SIN TELE NI WIFI", 1820, 84, RED, seg(lt, 1.0, 1.4))
    return fr
def s5(lt, D):  # cajeros y tarjeta
    fr = bg_street(lt, D); dark(fr, 200)
    paste_c(fr, img_scale(V.atm(lt, "FUERA DE SERVICIO", True), 0.8), 300, 1060)
    paste_c(fr, img_scale(pos_terminal(lt, "bad" if lt > 0.6 else "wait"), 0.9), 790, 1150)
    hero(fr, lt, 560, 1800, 1.0, P, mood="sad", card=True)
    big_text(fr, "RECHAZADA", 760, 120, RED, ease_back(seg(lt, 0.6, 1.0)))
    return fr
def s6(lt, D):  # gasolineras
    fr = bg_day(lt, D); dark(fr, 150)
    gas_pump(fr, lt, 330, 1180, 1.2, seg(lt, 0.2, 0.8))
    paste_c(fr, img_scale(V.vehicle("taxi", lt, False), 0.8), 820, 1560)
    hero(fr, lt, 720, 1820, 0.9, P, mood="surprised", pose="shrug")
    big_text(fr, "SIN GASOLINA", 760, 120, RED, ease_back(seg(lt, 0.6, 1.0)))
    return fr
def s7(lt, D):  # agua en edificios
    fr = bg_day(lt, D)
    building(fr, lt, 800, 1500, 360, 1000, 0.3)
    faucet(fr, lt, 330, 820, 1 - seg(lt, 0.3, 1.1), 1.1)
    big_text(fr, "SIN AGUA", 1760, 130, CYAN, ease_back(seg(lt, 0.8, 1.2)))
    return fr
def s8(lt, D):  # celular y antenas
    fr = bg_day(lt, D); k = seg(lt, 0.4, D - 0.3)
    paste_c(fr, img_scale(V.tower_cell(lt, k < 0.85, 1.0), 1.1), 300, 1050)
    battery(fr, lt, 300, 1520, 1 - k, 200)
    tag(fr, lt, 0.6, 400, 1660, "BATERÍA: 2 A 4 HORAS", YEL)
    paste_c(fr, img_scale(V.phone_screen(lt, 300, 560, "ok" if k < 0.85 else "error"), 0.85), 780, 1150)
    bars = 4 - int(4 * k); d = ImageDraw.Draw(fr)
    for i in range(4):
        d.rectangle((700 + i * 42, 1560 - i * 34, 728 + i * 42, 1600), fill=WHITE if i < bars else (90, 90, 100))
    return fr
def s9(lt, D):  # nevera
    fr = bg_room((70, 80, 120), (110, 90, 70)); lamp_off(fr, 1.0)
    t = int(lerp(3, 9, seg(lt, 0.3, D - 0.3)))
    fridge(fr, lt, 330, 1200, 380, seg(lt, 0.1, 0.6), f"{t} °C")
    hero(fr, lt, 800, 1640, 1.15, P, mood="sad")
    big_text(fr, "4 HORAS", 640, 150, YEL, ease_back(seg(lt, 0.2, 0.6)))
    big_text(fr, "COMIDA EN RIESGO", 1760, 84, RED, seg(lt, 0.8, 1.2))
    return fr
def s10(lt, D):  # ciudad a oscuras
    fr = city_vert(lt, 0.2)
    big_text(fr, "TODO A OSCURAS", 1700, 110, YEL, seg(lt, 0.9, 1.3))
    return fr
def s11(lt, D):
    fr = bg_room((70, 80, 120), (110, 90, 70)); lamp_off(fr, 0.6)
    hero(fr, lt, 540, 1760, 1.1, P, mood="surprised", pose="shrug")
    punch(fr, lt, ["SIN AGUA", "SIN SEÑAL", "SIN GASOLINA"], 650)
    return fr

def hud_v2(p, t, sh=None):
    i = max(j for j in range(len(sh.scenes)) if sh.starts[j] <= t) if sh else 0
    lab = ["MIN 1", "MIN 1", "MIN 5", "MIN 10", "HORA 1", "HORA 1", "HORA 2", "HORA 3", "HORA 4", "NOCHE 1", "NOCHE 1"][min(i, 10)]
    return ("SIN LUZ", lab, YEL if i < 7 else RED)

def hud1(p, t, sh=None):
    i = max(j for j in range(len(sh.scenes)) if sh.starts[j] <= t) if sh else 0
    hora = {0: "0", 1: "0", 2: "2", 3: "4", 4: "24", 5: "24", 6: "24"}.get(i, "0")
    return ("SIN LUZ", f"HORA {hora}", YEL if hora in ("0", "2") else RED)

SHORTS5 = {
    1: ([s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11], 30.0, "V05S1_si_el_planeta_se_queda_sin_luz_cine.mp4", "QUIEN NUNCA TIENE LINTERNA", hud_v2),
}

if __name__ == "__main__":
    n = int(sys.argv[1]); scenes, mo, name, share, hud = SHORTS5[n]
    sh = ShortHUD(n, scenes, mo, base=BASE, share=share, hud=hud)
    if len(sys.argv) > 2 and sys.argv[2] == "portada":
        os.makedirs(BASE + "/portadas", exist_ok=True)
        print(sh.portada(BASE + "/portadas/" + name.replace("_cine.mp4", "_portada.jpg"), 1.0))
    elif len(sys.argv) > 2 and sys.argv[2] == "grid":
        kit_cine._CUR = sh
        ts = [0.9] + [round(sh.starts[i] + (sh.starts[i + 1] - sh.starts[i]) * 0.7, 2) for i in range(len(scenes))]
        ims = [sh.frame(t).resize((300, 533)) for t in ts]
        g = Image.new("RGB", (4 * 300, ((len(ims) + 3) // 4) * 533))
        for i, im in enumerate(ims): g.paste(im, ((i % 4) * 300, (i // 4) * 533))
        g.save(BASE + f"/grid_v05s_{n}.jpg", quality=80)
    else:
        os.makedirs(BASE + "/out", exist_ok=True)
        sh.render(BASE + "/out/" + name, procs=2)
