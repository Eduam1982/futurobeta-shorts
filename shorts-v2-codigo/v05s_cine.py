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

# ================= SHORT 2 (20 dic 2026): tu primera hora — estructura "momento normal → de repente → qué hacer" =================
# Fuentes: Ready.gov / Cruz Roja (desconectar aparatos, linterna no velas), USDA (refrigerador 4 h cerrado),
# FCC/FEMA (mensajes de texto pasan cuando las llamadas no), CDC (monóxido de carbono: sin olor, mortal).
def hanging_lamp(fr, x, y, on=1.0):
    d = ImageDraw.Draw(fr)
    d.line([(x, 0), (x, y - 60)], fill=(40, 40, 48), width=8)
    d.pieslice((x - 150, y - 110, x + 150, y + 110), 180, 360, fill=(170, 120, 50))
    d.ellipse((x - 46, y - 30, x + 46, y + 46), fill=lerpc((90, 90, 96), (255, 244, 200), on))
    if on > 0.05: glow(fr, x, y + 120, 1100, (255, 225, 160), 120 * on)

def table(fr, x, y, w=760):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((x - w / 2, y, x + w / 2, y + 46), 14, fill=(130, 84, 50))
    for k in (-1, 1): d.rectangle((x + k * (w / 2 - 60) - 18, y + 46, x + k * (w / 2 - 60) + 18, y + 380), fill=(105, 66, 40))
    d.ellipse((x - 150, y - 34, x + 150, y + 16), fill=(245, 245, 240)); d.ellipse((x - 100, y - 26, x + 100, y + 6), fill=(196, 110, 60))
    d.rectangle((x + 220, y - 90, x + 270, y), fill=(200, 225, 240))

def outlet(fr, lt, x, y, pulled=0.0):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((x - 90, y - 120, x + 90, y + 120), 22, fill=(238, 238, 232), outline=(170, 170, 160), width=5)
    for dy in (-45, 45):
        d.ellipse((x - 32, y + dy - 32, x + 32, y + dy + 32), fill=(215, 215, 208))
        d.rectangle((x - 18, y + dy - 12, x - 10, y + dy + 12), fill=(40, 40, 40)); d.rectangle((x + 10, y + dy - 12, x + 18, y + dy + 12), fill=(40, 40, 40))
    px = x + 260 * ease_out(pulled)
    d.line([(px + 70, y - 45), (px + 420, y + 60), (px + 640, y + 40)], fill=(30, 30, 34), width=20)
    d.rounded_rectangle((px - 40, y - 95, px + 90, y + 5), 18, fill=(30, 30, 34))

def flashlight(fr, lt, x, y, on=1.0, ang=-0.35):
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    if on > 0:
        ex, ey = x + math.cos(ang) * 1400, y + math.sin(ang) * 1400
        nx, ny = -math.sin(ang), math.cos(ang)
        dl.polygon([(x, y), (ex + nx * 420, ey + ny * 420), (ex - nx * 420, ey - ny * 420)], fill=(255, 245, 190, int(90 * on)))
        L = L.filter(ImageFilter.GaussianBlur(20))
    fr.alpha_composite(L); d = ImageDraw.Draw(fr)
    bx, by = x - math.cos(ang) * 170, y - math.sin(ang) * 170
    d.line([(bx, by), (x, y)], fill=(40, 44, 56), width=56); d.ellipse((x - 40, y - 40, x + 40, y + 40), fill=(255, 250, 220) if on else (80, 80, 80))

def candle(fr, lt, x, y, s=1.0, fire=0.0):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((x - 40 * s, y - 180 * s, x + 40 * s, y), 10, fill=(245, 236, 210))
    fl = 1 + 0.1 * math.sin(lt * 17)
    d.ellipse((x - 22 * s, y - 260 * s * fl, x + 22 * s, y - 180 * s), fill=(255, 190, 60)); d.ellipse((x - 10 * s, y - 230 * s, x + 10 * s, y - 186 * s), fill=(255, 245, 200))
    glow(fr, x, y - 210 * s, 380 * s, (255, 180, 80), 120)
    if fire > 0:
        L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        for i in range(7):
            fx = x - 260 + i * 90; h = (260 + 120 * math.sin(lt * 9 + i)) * fire
            dl.polygon([(fx - 60, y), (fx + 60, y), (fx + 10 * math.sin(lt * 7 + i), y - h)], fill=(255, 120 + i * 15, 40, 230))
        fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(4))); glow(fr, x, y - 200, 1200 * fire, (255, 110, 30), 160 * fire)

def big_x(fr, x, y, s, k):
    if k <= 0: return
    d = ImageDraw.Draw(fr); r = s * ease_back(clamp(k))
    d.line([(x - r, y - r), (x + r, y + r)], fill=RED, width=int(s * 0.16)); d.line([(x + r, y - r), (x - r, y + r)], fill=RED, width=int(s * 0.16))

def generator(fr, lt, x, y, s=1.0, run=1.0):
    d = ImageDraw.Draw(fr); w, h = 420 * s, 300 * s; j = 4 * math.sin(lt * 40) * run
    d.rectangle((x - w / 2 - 20, y - h / 2 - 20 + j, x + w / 2 + 20, y + h / 2 + j), outline=(40, 40, 40), width=int(16 * s))
    d.rounded_rectangle((x - w / 2 + 20, y - h / 2 + 10 + j, x + w / 2 - 20, y + h / 2 - 20 + j), 20, fill=(235, 170, 40))
    d.rectangle((x - w * 0.3, y - h * 0.25 + j, x + w * 0.05, y + h * 0.15 + j), fill=(50, 50, 56))
    d.rectangle((x + w / 2 + 10, y - h * 0.2 + j, x + w / 2 + 70, y - h * 0.05 + j), fill=(70, 70, 76))

def smoke(fr, lt, x, y, k):
    if k <= 0: return
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    for i in range(14):
        r = (120 + i * 26) * (0.4 + k); a = (lt * 0.5 + i * 0.37) % 1.0
        cx = x + 240 * math.sin(i * 1.7 + lt) * k; cy = y - 900 * a * k - i * 10
        dl.ellipse((cx - r, cy - r * 0.7, cx + r, cy + r * 0.7), fill=(150, 150, 158, int(95 * k * (1 - a * 0.5))))
    fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(18)))

def msg_content(state):
    def c(d, w, h):
        f = F(int(w * 0.1), "Black")
        if state == "call":
            d.ellipse((w * 0.32, h * 0.18, w * 0.68, h * 0.36), fill=(90, 100, 130)); d.text((w * 0.42, h * 0.22), "M", font=F(int(w * 0.14), "Black"), fill=WHITE)
            t = "LLAMADA FALLIDA"; f2 = F(int(w * 0.075), "Black"); d.text((w / 2 - f2.getlength(t) / 2, h * 0.44), t, font=f2, fill=(255, 120, 120))
            d.ellipse((w * 0.4, h * 0.72, w * 0.6, h * 0.83), fill=RED)
        else:
            d.rounded_rectangle((w * 0.14, h * 0.3, w * 0.9, h * 0.44), 24, fill=(60, 170, 90))
            d.text((w * 0.2, h * 0.335), "ESTOY BIEN", font=f, fill=WHITE)
            t = "ENVIADO ✓"; d.text((w * 0.4, h * 0.47), t, font=F(int(w * 0.09), "Black"), fill=(150, 255, 170))
    return c

ROOM = ((70, 80, 120), (110, 90, 70))
def u1(lt, D):  # Estás cenando tranquilo... y de repente, se va la luz.
    off = seg(lt, 2.7, 3.0)
    fr = bg_room(*ROOM, (255, 210, 150)); hanging_lamp(fr, 540, 820, 1 - off)
    hero(fr, lt, 540, 1520, 1.1, P, mood="surprised" if off > 0.5 else "happy", sitting=True)
    table(fr, 540, 1380)
    dark(fr, 430 * off)
    if off > 0.5: big_text(fr, "¡DE REPENTE!", 1540, 130, YEL, ease_back(seg(lt, 2.75, 3.1)))
    beta_corner(fr, lt, k=seg(lt, 0.0, 0.4))
    hook_card(fr, lt, "¿Y SI TODO EL PLANETA", "SE QUEDA SIN LUZ?")
    return fr
def u2(lt, D):  # No solo en tu cuadra: en todo el planeta.
    fr = bg_space(lt); off = seg(lt, 0.2, 1.8)
    paste_c(fr, V.globe(lt, 760, 1 - off, 0.25 + lt * 0.02), 540, 1080)
    tag(fr, lt, 0.0, 540, 650, "NO SOLO TU CUADRA", WHITE)
    if lt > 1.2: big_text(fr, "TODO EL PLANETA", 1540, 104, YEL, ease_back(seg(lt, 1.2, 1.6)))
    return fr
def u3(lt, D):  # Esto es lo que haces en la primera hora.
    fr = bg_room(*ROOM); dark(fr, 430)
    glow(fr, 600, 1120, 900, (140, 200, 255), 110)
    hero(fr, lt, 540, 1820, 1.6, P, mood="angry", pose="phone", phone=True, phone_state="ok")
    big_text(fr, "TU PRIMERA HORA", 700, 118, YEL, ease_back(seg(lt, 0.2, 0.6)))
    return fr
def u4(lt, D):  # Uno: desconecta tus aparatos.
    fr = bg_room(*ROOM); dark(fr, 360)
    tv(fr, lt, 720, 900, 520, 0.0)
    outlet(fr, lt, 300, 1300, seg(lt, 0.3, 1.0))
    hero(fr, lt, 800, 1830, 1.3, P, mood="neutral")
    big_text(fr, "1. DESCONECTA", 1540, 110, YEL, ease_back(seg(lt, 0.1, 0.5)))
    return fr
def u5(lt, D):  # Cuando la luz regrese, el golpe de corriente los puede quemar.
    fr = bg_room(*ROOM, (255, 210, 150)); back = seg(lt, 0.4, 0.7)
    dark(fr, 360 * (1 - back))
    tv(fr, lt, 540, 1000, 640, back)
    if lt > 1.4:
        fr.alpha_composite(V.sparks(seg(lt, 1.4, 2.6) * 0.9, 540, 1000, 40, 1.4))
        glow(fr, 540, 1000, 900, (255, 230, 120), 200 * (1 - seg(lt, 1.4, 2.4)))
        big_text(fr, "¡PUM!", 760, 150, RED, ease_back(seg(lt, 1.4, 1.7)))
    tag(fr, lt, 0.5, 540, 1400, "GOLPE DE CORRIENTE", YEL)
    big_text(fr, "SE PUEDEN QUEMAR", 1540, 96, RED, seg(lt, 1.8, 2.2))
    return fr
def u6(lt, D):  # Dos: no abras el refrigerador.
    fr = bg_room(*ROOM); dark(fr, 360)
    fridge(fr, lt, 360, 1150, 380, 0.0)
    hero(fr, lt, 800, 1830, 1.3, P, mood="angry", pose="shrug")
    big_x(fr, 360, 1150, 170, seg(lt, 0.3, 0.6))
    big_text(fr, "2. NO LO ABRAS", 1540, 110, YEL, ease_back(seg(lt, 0.1, 0.5)))
    return fr
def u7(lt, D):  # Cerrado, mantiene la comida segura hasta cuatro horas.
    fr = bg_room(*ROOM); dark(fr, 360)
    fridge(fr, lt, 330, 1180, 380, 0.0)
    paste_c(fr, V.clock_face(lt, 4, 0, 300, ring=True), 790, 1100)
    big_text(fr, "HASTA 4 HORAS", 700, 130, YEL, ease_back(seg(lt, 0.2, 0.6)))
    big_text(fr, "COMIDA SEGURA", 1540, 100, GREEN, seg(lt, 1.0, 1.4))
    return fr
def u8(lt, D):  # Tres: usa linterna, no velas.
    fr = bg_room(*ROOM); dark(fr, 440)
    flashlight(fr, lt, 640, 1150, 1.0, -0.45)
    hero(fr, lt, 640, 1830, 1.3, P, mood="happy")
    candle(fr, lt, 250, 1500, 1.0)
    big_x(fr, 250, 1380, 120, seg(lt, 0.5, 0.8))
    big_text(fr, "3. LINTERNA, NO VELAS", 1540, 92, YEL, ease_back(seg(lt, 0.1, 0.5)))
    return fr
def u9(lt, D):  # Las velas pueden causar un incendio.
    fr = bg_room(*ROOM); dark(fr, 420)
    d = ImageDraw.Draw(fr)
    d.rectangle((560, 420, 980, 1480), fill=(90, 110, 160))
    candle(fr, lt, 620, 1480, 1.1, fire=seg(lt, 0.5, 1.8))
    big_text(fr, "¡INCENDIO!", 760, 150, RED, ease_back(seg(lt, 1.0, 1.4)))
    return fr
def u10(lt, D):  # Cuatro: no llames, manda mensajes.
    fr = bg_room(*ROOM); dark(fr, 380)
    paste_c(fr, V.phone_screen(lt, 500, 900, "ok", msg_content("call")), 540, 1060)
    tag(fr, lt, 0.6, 540, 1380, "NO ENTRA", RED, WHITE)
    big_text(fr, "4. NO LLAMES", 1540, 110, YEL, ease_back(seg(lt, 0.1, 0.5)))
    return fr
def u11(lt, D):  # Los mensajes pasan cuando las llamadas no entran.
    fr = bg_room(*ROOM); dark(fr, 380)
    paste_c(fr, V.phone_screen(lt, 500, 900, "ok", msg_content("msg")), 540, 1060)
    big_text(fr, "MANDA MENSAJES", 1540, 104, GREEN, ease_back(seg(lt, 0.3, 0.7)))
    return fr
def u12(lt, D):  # Y cinco: nunca prendas un generador o un asador dentro de casa.
    fr = bg_room(*ROOM); dark(fr, 300)
    generator(fr, lt, 540, 1250, 1.2)
    smoke(fr, lt, 640, 1150, seg(lt, 0.4, 2.0) * 0.6)
    big_x(fr, 540, 1250, 260, seg(lt, 1.2, 1.5))
    big_text(fr, "5. NUNCA ADENTRO", 1540, 104, YEL, ease_back(seg(lt, 0.1, 0.5)))
    return fr
def u13(lt, D):  # Su gas no huele, y puede matarte.
    fr = bg_room(*ROOM); dark(fr, 300)
    generator(fr, lt, 300, 1400, 0.8)
    smoke(fr, lt, 540, 1300, 0.6 + 0.4 * seg(lt, 0.0, 1.5))
    hero(fr, lt, 760, 1830, 1.3, P, mood="worried")
    tag(fr, lt, 0.2, 540, 700, "NO HUELE · NO SE VE", WHITE)
    big_text(fr, "PUEDE MATARTE", 1540, 110, RED, ease_back(seg(lt, 1.0, 1.4)))
    return fr
def u14(lt, D):  # ¿Cuál de estas no sabías?
    fr = bg_room(*ROOM); dark(fr, 300)
    hero(fr, lt, 540, 1850, 1.55, P, mood="surprised", pose="shrug")
    punch(fr, lt, ["¿CUÁL DE ESTAS", "NO SABÍAS?"], 660, cols=(WHITE, YEL))
    return fr

def hud_s2(p, t, sh=None):
    i = max(j for j in range(len(sh.scenes)) if sh.starts[j] <= t) if sh else 0
    n = [0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 5][min(i, 13)]
    return ("PRIMERA HORA", f"{n} DE 5", YEL if n < 5 else GREEN)

def beta_corner(fr, lt, x=830, base=1230, h=230, k=1.0):
    """Beta (robot del canal) pequeño a la derecha, lejos de los títulos (pedido de Alexander, 20 dic 2026)."""
    from characters import host
    b = host(lt, 0.0, "worried" if lt > 2.8 else "happy", wave=lt < 2.6, scale=1.0)
    s = h / b.height * ease_back(clamp(k)); b = b.resize((max(1, int(b.width * s)), max(1, int(b.height * s))))
    fr.alpha_composite(b, (int(x - b.width / 2), int(base - b.height)))

def portada_s2(sh, out):
    kit_cine._CUR = sh
    fr = sh.scenes[0](3.4, sh.starts[1]).convert("RGBA")
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    for y in range(0, 900, 6): dl.rectangle((0, y, VW, y + 6), fill=(0, 0, 0, int(170 * (1 - y / 900))))
    fr.alpha_composite(L)
    big_text(fr, "¿TODO EL PLANETA", 300, 112, WHITE, 1.0)
    big_text(fr, "SIN LUZ?", 450, 150, WHITE, 1.0)
    big_text(fr, "TU PRIMERA HORA", 640, 120, YEL, 1.0)
    fr.alpha_composite(VIG); fr.convert("RGB").save(out, quality=90); return out

# ---------- subtítulos GIGANTES al centro (20 dic 2026, idea del referente: 1-2 palabras grandes) ----------
def chunks_big(sents, lines):
    out = []
    for txt, (st, du) in zip(sents, lines):
        words = txt.split(); groups, cur = [], []
        for w in words:
            if cur and (len(" ".join(cur + [w])) > 13 or len(cur) >= 2):
                groups.append(cur); cur = []
            cur.append(w)
        if cur: groups.append(cur)
        tot = sum(len(" ".join(g)) + 1 for g in groups); acc = 0
        for g in groups:
            l = len(" ".join(g)) + 1; a = st + du * acc / tot; acc += l; b = st + du * acc / tot
            out.append((a + kit_cine.LEAD, b + kit_cine.LEAD, g))
    return out

def big_caps(fr, t, chunks, y=1000):
    for i, (a, b, words) in enumerate(chunks):
        nb = chunks[i + 1][0] if i + 1 < len(chunks) else b + 0.6
        if not (a <= t < max(b, min(nb, b + 0.4))): continue
        txt = " ".join(words).upper().strip(".,:;")
        size = 150; f = F(size, "Black")
        while f.getlength(txt) > VW - 70 and size > 70: size -= 6; f = F(size, "Black")
        k = ease_back(seg(t, a, a + 0.18)); s = 0.75 + 0.25 * k
        L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        fs = F(int(size * s), "Black"); w = fs.getlength(txt)
        hi = any(c.isdigit() for c in txt) or len(words) == 1
        dl.text((VW / 2 - w / 2, y - size * s / 2), txt, font=fs, fill=YEL if hi else WHITE, stroke_width=int(12 * s), stroke_fill=(10, 10, 14))
        sh = L.filter(ImageFilter.GaussianBlur(10)); sh = Image.merge("RGBA", (*Image.new("RGB", L.size, (0, 0, 0)).split(), sh.getchannel("A")))
        fr.alpha_composite(sh); fr.alpha_composite(L)
        return

# ---------- MEJORAS 20 dic 2026 (guías Motion Skills / short-form-video, aplicadas a nuestro motor) ----------
# 1) Zona segura 9:16: nada importante en los 320 px de abajo (y > 1600), 120 px arriba ni 120 px a la derecha.
# 2) "Golpe" visual cada 2-4 s: zoom de golpe al entrar a cada escena y otro a mitad de las escenas largas (intervalos desiguales).
# 3) Final que empata con el inicio: el cierre se funde al primer cuadro para que el Short se repita sin corte.
# 4) Recordatorio de suscripción a la mitad, sin voz (regla 15 del formato).
class ShortV5(ShortHUD):
    def scene_at(self, i, t):
        a, b = self.starts[i], self.starts[i + 1]; D = b - a; lt = t - a
        fr = self.scenes[i](lt, D)
        z = 1.0 + 0.03 * clamp(lt / max(D, 0.1)) + 0.09 * (1 - ease_out(clamp(lt / 0.28)))
        if D > 3.2:  # segundo golpe en un punto desigual de la escena
            m = D * (0.52 if i % 2 else 0.61); z += 0.06 * (1 - ease_out(clamp((lt - m) / 0.25))) * (lt >= m)
        if z > 1.001:
            cw, ch = VW / z, VH / z; x0, y0 = (VW - cw) / 2, (VH - ch) * 0.45
            fr = fr.resize((VW, VH), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
        return fr
    def frame(self, t):
        fr = super().frame(t)
        # recordatorio a la mitad (2.2 s): Beta + botón SUSCRÍBETE + "¿TE ESTÁ GUSTANDO?"
        m0 = getattr(self, "mid_t", self.vend * 0.5)   # se puede mover para no tapar lo importante
        if m0 <= t < m0 + 2.2:
            im = fr.convert("RGBA"); lt = t - m0; k = ease_back(seg(lt, 0, 0.3)) * (1 - seg(lt, 1.9, 2.2))
            from characters import host
            b = host(lt, 0.0, "happy", wave=True, scale=1.0); sc = 270 / b.height * max(k, 0.01)
            b = b.resize((max(1, int(b.width * sc)), max(1, int(b.height * sc))))
            im.alpha_composite(b, (180 - b.width // 2, 1450 - b.height))
            pressed = lt > 1.1
            btn = Image.new("RGBA", (480, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(btn)
            d.rounded_rectangle((0, 0, 479, 119), 60, fill=(90, 96, 112) if pressed else (230, 40, 40))
            f = F(54, "ExtraBold"); tx = "SUSCRITO" if pressed else "SUSCRÍBETE"; d.text((240 - f.getlength(tx) / 2, 28), tx, font=f, fill=WHITE)
            paste_c(im, img_scale(btn, max(k, 0.01) * (0.92 if 1.1 < lt < 1.22 else 1.0)), 620, 1300)
            f2 = F(66, "Black"); tx = "¿TE ESTÁ GUSTANDO?"
            L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
            dl.text((540 - f2.getlength(tx) / 2, 1040), tx, font=f2, fill=(255, 255, 255, int(255 * k)), stroke_width=9, stroke_fill=(0, 0, 0, int(255 * k)))
            im.alpha_composite(L); fr = im.convert("RGB")
        # final que empata con el inicio (últimos 0.4 s del cierre)
        if t > self.T - 0.4:
            f0 = self.frame_first()
            fr = Image.blend(fr.convert("RGB"), f0, ease_in_out(seg(t, self.T - 0.4, self.T)))
        return fr
    def frame_first(self):
        if not hasattr(self, "_f0"): self._f0 = super().frame(0.0).convert("RGB")
        return self._f0

SHORTS5 = {
    1: ([s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11], 30.0, "V05S1_si_el_planeta_se_queda_sin_luz_cine.mp4", "QUIEN NUNCA TIENE LINTERNA", hud_v2),
    2: ([u1, u2, u3, u4, u5, u6, u7, u8, u9, u10, u11, u12, u13, u14], 30.0, "V05S2_tu_primera_hora_sin_luz_cine.mp4", "QUIEN SIEMPRE PRENDE VELAS", hud_s2),
}

if __name__ == "__main__":
    n = int(sys.argv[1]); scenes, mo, name, share, hud = SHORTS5[n]
    sh = (ShortV5 if n >= 2 else ShortHUD)(n, scenes, mo, base=BASE, share=share, hud=hud)
    # (20 dic 2026) Alexander eligió el estilo actual: subtítulos normales arriba (chunks_big/big_caps quedan sin usar)
    if len(sys.argv) > 2 and sys.argv[2] == "portada":
        os.makedirs(BASE + "/portadas", exist_ok=True)
        out = BASE + "/portadas/" + name.replace("_cine.mp4", "_portada.jpg")
        print(portada_s2(sh, out) if n == 2 else sh.portada(out, 1.0))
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
