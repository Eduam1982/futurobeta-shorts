"""Video 04 (¿qué pasaría si desaparece el dinero en efectivo?) — 7 Shorts v2 (10 dic 2026).
Estilo del reel de referencia "¿Qué hacer si te caes de un avión…?": habla en GENERAL y en segunda persona
(sin lugares ni fechas al centro), qué te pasa y qué hacer; UN SOLO protagonista en todo el Short
y un CONTADOR en pantalla que avanza todo el tiempo. Voz Puck gemini-3.8-flash-tts sin instrucciones.
Uso: python3 v04s2_cine.py N [tiempos...]"""
import sys, os, math, random
from v04s_cine import *
import kit_cine

BASE = os.environ.get("V04BASE", "/home/claude/v04s2")

# ---------- contador fijo (como la altura y el tiempo del reel de referencia) ----------
def hud_box(fr, label, value, col=YEL, y=475):
    d = ImageDraw.Draw(fr)
    fv = F(86, "Black"); fl = F(34, "Black")
    w = max(fv.getlength(value), fl.getlength(label)) + 90
    L = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    dl.rounded_rectangle((VW / 2 - w / 2, y - 70, VW / 2 + w / 2, y + 78), 30, fill=(14, 16, 28, 205), outline=(255, 255, 255, 60), width=3)
    fr.alpha_composite(L)
    d.text((VW / 2 - fl.getlength(label) / 2, y - 58), label, font=fl, fill=(220, 225, 240))
    d.text((VW / 2 - fv.getlength(value) / 2, y - 22), value, font=fv, fill=col)

class ShortHUD(Short):
    def __init__(self, *a, hud=None, **k):
        super().__init__(*a, **k); self.hud = hud
    def frame(self, t):
        fr = super().frame(t)
        if self.hud and 2.6 < t < self.vend:
            im = fr.convert("RGBA"); p = clamp((t - 2.6) / max(self.vend - 2.6, 0.1))
            try: lab, val, col = self.hud(p, t, self)
            except TypeError: lab, val, col = self.hud(p, t)
            a = clamp((t - 2.6) / 0.3)
            if a < 1:
                ov = im.copy(); hud_box(ov, lab, val, col); im = Image.blend(im, ov, a)
            else:
                hud_box(im, lab, val, col)
            fr = im.convert("RGB")
        return fr

def hero(fr, lt, x, base, s=1.25, P=None, **kw):
    P = P or {}
    man(fr, lt, x, base, s, **{**P, **kw})

# ======================= S1: si tu tarjeta deja de servir =======================
P1 = dict(skin=1, hair=2, shirt=2)
def a1(lt, D):
    fr = bg_street(lt, D)
    shop(fr, lt, 760, 1560, 520, "TIENDA", 1.0, (60, 120, 220))
    hero(fr, lt, 300, 1720, 1.35, P1, mood="surprised" if lt > 1.0 else "neutral", card=True, head_shake=seg(lt, 1.2, 2.4))
    paste_c(fr, img_scale(pos_terminal(lt, "bad" if lt > 1.0 else "wait"), 0.6), 590, 1500)
    hook_card(fr, lt, "¿Y SI TU TARJETA", "DEJA DE SERVIR?")
    return fr
def a2(lt, D):
    fr = bg_room((60, 70, 90), (60, 60, 70), (230, 240, 255))
    V.shelves(fr, 190, 560, 0.1, 700)
    d = ImageDraw.Draw(fr); d.rectangle((120, 1280, 960, 1360), fill=(110, 115, 130))
    paste_c(fr, img_scale(pos_terminal(lt, "bad"), 0.6), 820, 1190)
    hero(fr, lt, 420, 1720, 1.2, P1, mood="angry", card=True, head_shake=seg(lt, 0.4, 1.8))
    queue(fr, lt, 660 - 40 * seg(lt, 0, D), 1780, 3, 0.7, 140, ["angry", "sad", "neutral"], 2)
    big_text(fr, "RECHAZADA", 1830, 84, RED, seg(lt, 0.3, 0.7))
    return fr
def a3(lt, D):
    fr = bg_street(lt, D)
    off = seg(lt, 0.8, 1.4)
    shop(fr, lt, 300, 1500, 440, "CAFÉ", 1 - off); shop(fr, lt, 800, 1500, 440, "SÚPER", 1 - off, (220, 60, 60))
    walkers(fr, lt, 1580, 3, 5, 0.6)
    dark(fr, 420 * off)
    counter(fr, lt, 1.2, 2.6, 33, 760, "-{:,}", " %", 200, RED, label="GASTO EN UN SOLO DÍA")
    return fr
def a4(lt, D):
    fr = bg_room((70, 60, 90), (60, 50, 60), (255, 210, 150))
    hero(fr, lt, 330, 1700, 1.4, P1, mood="happy" if lt > 1.0 else "surprised", pose="arms_up" if lt > 1.0 else "stand")
    wallet(fr, lt, 760, 1250, seg(lt, 0.3, 1.0), 3, 1.0)
    glow(fr, 760, 1150, 600, (255, 220, 120), 120 * seg(lt, 0.6, 1.2))
    big_text(fr, "VALE ORO", 1760, 110, YEL, seg(lt, 0.8, 1.2))
    return fr
def a5(lt, D):
    fr = bg_day(lt, D)
    items = [("AGUA", (90, 170, 240)), ("COMIDA", (240, 150, 60)), ("TRANSPORTE", (240, 200, 60))]
    for i, (t_, c) in enumerate(items):
        k = ease_back(seg(lt, 0.2 + i * 0.45, 0.6 + i * 0.45))
        if k > 0:
            x = 200 + i * 340; d = ImageDraw.Draw(fr)
            d.rounded_rectangle((x - 140, 860 - 130 * k, x + 140, 860 + 130 * k), 30, fill=c)
            f = F(48, "Black"); d.text((x - f.getlength(t_) / 2, 840), t_, font=f, fill=WHITE)
    hero(fr, lt, 540, 1760, 1.15, P1, mood="neutral", walk=lt * 8)
    big_text(fr, "SOLO LO BÁSICO", 1240, 84, WHITE, seg(lt, 1.4, 1.8))
    return fr
def a6(lt, D):
    fr = bg_room((50, 60, 80), (50, 50, 60), (200, 220, 255))
    paste_c(fr, img_scale(V.phone_screen(lt, 300, 560, "error" if lt > 0.8 else "ok"), 1.0), 360, 1050)
    jar(fr, lt, 780, 1150, int(1 + 5 * seg(lt, 0.8, 1.8)), 1.0)
    hero(fr, lt, 560, 1780, 1.0, P1, mood="neutral")
    big_text(fr, "NO TODO EN EL CELULAR", 1830, 66, YEL, seg(lt, 0.5, 0.9))
    return fr
def a7(lt, D):
    fr = bg_street(lt, D)
    hero(fr, lt, 360, 1720, 1.35, P1, mood="surprised", pose="shrug")
    wallet(fr, lt, 790, 1300, seg(lt, 0.2, 0.7), 2, 0.9)
    punch(fr, lt, ["SIN TARJETA", "SIN CAJERO", "SOLO EFECTIVO"], 650)
    return fr
def hud1(p, t): return ("HORAS SIN TARJETA", f"{1 + int(23 * p)} H", YEL)

# ======================= S2: si se va la luz varios días =======================
P2 = dict(skin=2, hair=4, shirt=4)
def b1(lt, D):
    fr = bg_street(lt, D); off = seg(lt, 0.4, 1.0); dark(fr, 380 * off)
    shop(fr, lt, 760, 1540, 480, "TIENDA", 1 - off)
    hero(fr, lt, 320, 1740, 1.3, P2, mood="surprised", card=True)
    paste_c(fr, V.bank_card(260), 600, 1480)
    if lt > 0.9:
        d = ImageDraw.Draw(fr); s = 110 * ease_back(seg(lt, 0.9, 1.2)); x, y = 600, 1480
        d.line([(x - s, y - s), (x + s, y + s)], fill=RED, width=20); d.line([(x + s, y - s), (x - s, y + s)], fill=RED, width=20)
    hook_card(fr, lt, "¿Y SI SE VA LA LUZ", "VARIOS DÍAS?")
    return fr
def b2(lt, D):
    fr = bg_street(lt, D); dark(fr, 300)
    paste_c(fr, img_scale(V.phone_screen(lt, 300, 560, "error"), 0.9), 260, 1050)
    paste_c(fr, img_scale(V.atm(lt, "SIN SEÑAL", True), 0.75), 780, 1030)
    hero(fr, lt, 520, 1780, 1.0, P2, mood="sad", head_shake=seg(lt, 0.5, 1.8))
    big_text(fr, "SIN SEÑAL", 1830, 90, RED, seg(lt, 0.4, 0.8))
    return fr
def b3(lt, D):
    fr = bg_day(lt, D)
    paste_c(fr, V.bank(0.8, True, lt), 270, 820)
    shop(fr, lt, 760, 1500, 520, "SOLO EFECTIVO", 0.9, (60, 150, 90))
    hero(fr, lt, lerp(-120, 520, ease_out(seg(lt, 0, 1.4))), 1780, 1.1, P2, mood="neutral", walk=lt * 9 if lt < 1.4 else None)
    tag(fr, lt, 0.6, 270, 1060, "BANCO CERRADO", RED, WHITE)
    return fr
def b4(lt, D):
    fr = Image.new("RGBA", (VW, VH), (60, 75, 100, 255)); glow(fr, 540, 700, 1600, (120, 140, 180), 90)
    d = ImageDraw.Draw(fr); d.rectangle((0, 1450, VW, VH), fill=(40, 80, 110))
    hurricane(fr, lt, 560, 760, 520, seg(lt, 0, 0.8))
    for x in (180, 520, 880): palm(fr, lt, x, 1520, 0.6 + 0.1 * math.sin(lt * 5 + x), 0.8)
    rain(fr, lt, 0.9, 0.9)
    big_text(fr, "+ DE 1 SEMANA", 1640, 110, YEL, seg(lt, 0.8, 1.2))
    big_text(fr, "SIN SACAR DINERO", 1770, 70, WHITE, seg(lt, 1.0, 1.4))
    return fr
def b5(lt, D):
    fr = bg_room((70, 60, 90), (60, 50, 60), (255, 210, 150))
    jar(fr, lt, 760, 1150, int(1 + 5 * seg(lt, 0.2, 1.6)), 1.2)
    hero(fr, lt, 330, 1720, 1.35, P2, mood="happy")
    for i in range(3):
        k = seg(lt, 0.4 + i * 0.3, 0.8 + i * 0.3); paste_c(fr, V.bill(150, (i - 1) * 10), lerp(420, 740, k), lerp(1200, 1080, k), 1 - k)
    big_text(fr, "BILLETES PEQUEÑOS", 1800, 80, YEL, seg(lt, 0.5, 0.9))
    return fr
def b6(lt, D):
    fr = bg_day(lt, D)
    hero(fr, lt, 380, 1720, 1.35, P2, mood="neutral", pose="shrug")
    paste_c(fr, V.calendar(lt, int(1 + 7 * seg(lt, 0.2, 1.4)), "DÍAS", 300, RED), 800, 1250)
    punch(fr, lt, ["SIN LUZ", "SIN BANCO", "SOLO EFECTIVO"], 650)
    return fr
def hud2(p, t): return ("DÍAS SIN LUZ", f"DÍA {1 + int(7 * p)}", YEL)

# ======================= S3: si anuncian que tus billetes ya no sirven =======================
P3 = dict(skin=3, hair=1, shirt=1)
def c1(lt, D):
    fr = bg_room((50, 50, 80), (40, 36, 48), (120, 150, 255))
    def draw(d, x, y, w, h):
        f = F(int(w * 0.11), "Black"); t = "ÚLTIMA HORA"; d.text((x - f.getlength(t) / 2, y - h * 0.3), t, font=f, fill=WHITE)
    tv(fr, lt, 540, 960, 520, 1.0, draw)
    hero(fr, lt, 900, 1780, 0.95, P3, mood="surprised", pose="arms_up" if lt > 1.0 else "stand")
    for i in range(4): dead_bill(fr, 160 + i * 190, 1330 + (i % 2) * 40, 170, seg(lt, 1.2 + i * 0.2, 1.7 + i * 0.2), (i - 2) * 6)
    hook_card(fr, lt, "¿Y SI TUS BILLETES", "YA NO SIRVEN?")
    return fr
def c2(lt, D):
    fr = bg_room((40, 40, 70), (34, 30, 40), (110, 140, 255))
    paste_c(fr, V.digital("20:00", 130, WHITE), 540, 760)
    paste_c(fr, V.digital("00:00", 160, RED), 540, 1000)
    for i in range(5): dead_bill(fr, 140 + i * 200, 1300, 170, seg(lt, 1.0 + i * 0.25, 1.5 + i * 0.25), (i - 2) * 6)
    big_text(fr, "86 DE CADA 100", 1560, 110, YEL, seg(lt, 1.2, 1.6))
    big_text(fr, "BILLETES SIN VALOR", 1690, 64, WHITE, seg(lt, 1.4, 1.8))
    return fr
def c3(lt, D):
    fr = bg_street(lt, D)
    paste_c(fr, V.bank(1.0), 540, 760)
    queue(fr, lt, 60 + 30 * seg(lt, 0, D), 1500, 6, 0.75, 170, ["sad", "angry", "neutral"], 1)
    hero(fr, lt, 940, 1780, 1.0, P3, mood="sad")
    tag(fr, lt, 0.8, 540, 1680, "TODOS AL MISMO TIEMPO", RED, WHITE)
    return fr
def c4(lt, D):
    fr = bg_room((60, 70, 90), (60, 60, 70), (230, 240, 255))
    paste_c(fr, V.bank(0.8), 300, 760)
    k = seg(lt, 0.4, 1.6)
    for i in range(3): paste_c(fr, V.bill(160, (i - 1) * 8), lerp(760, 360, k) + i * 20, lerp(1250, 980, k) - i * 10, 1 - seg(lt, 1.5, 1.8))
    hero(fr, lt, 760, 1740, 1.2, P3, mood="happy")
    big_text(fr, "DEPOSÍTALOS", 1810, 100, GREEN, seg(lt, 0.6, 1.0))
    return fr
def c5(lt, D):
    fr = bg_day(lt, D)
    stall(fr, lt, 700, 1800, 460)
    hero(fr, lt, 280, 1760, 1.2, P3, mood="neutral", head_shake=seg(lt, 0.5, 1.8))
    dead_bill(fr, 560, 1300, 220, seg(lt, 0.3, 0.8))
    big_text(fr, "NO ACEPTES BILLETES VIEJOS", 1880, 56, YEL, seg(lt, 0.4, 0.8))
    return fr
def c6(lt, D):
    fr = bg_room((50, 50, 80), (40, 36, 48), (255, 210, 150))
    hero(fr, lt, 540, 1780, 1.25, P3, mood="surprised", pose="shrug")
    for i in range(3): dead_bill(fr, 260 + i * 280, 1050 + (i % 2) * 30, 200, seg(lt, 0.3 + i * 0.2, 0.8 + i * 0.2), (i - 1) * 10)
    punch(fr, lt, ["UNA NOCHE", "Y TU DINERO", "YA NO VALE"], 650)
    return fr
def hud3(p, t):
    if p < 0.35:
        s = int((1 - p / 0.35) * 4 * 3600); return ("FALTAN PARA LA MEDIANOCHE", f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}", RED)
    return ("BILLETES QUE VALEN", "14 DE 100", RED)

# ======================= S4: pagar por sacar tu dinero =======================
P4 = dict(skin=0, hair=3, shirt=4)
def d1(lt, D):
    fr = bg_street(lt, D)
    booth(fr, lt, 740, 1520, 500)
    hero(fr, lt, 300, 1720, 1.3, P4, mood="angry" if lt > 1.0 else "neutral")
    k = seg(lt, 0.5, 1.2); paste_c(fr, V.bill(200, -10), lerp(400, 660, k), lerp(1150, 1220, k), 1 - seg(lt, 1.2, 1.4))
    hook_card(fr, lt, "¿PAGARÍAS POR", "SACAR TU DINERO?")
    return fr
def d2(lt, D):
    fr = bg_street(lt, D)
    paste_c(fr, img_scale(V.atm(lt, "SIN EFECTIVO", True), 0.8), 230, 1000)
    booth(fr, lt, 760, 1480, 460)
    hero(fr, lt, lerp(260, 560, ease_out(seg(lt, 0.4, 1.6))), 1780, 1.05, P4, mood="sad", walk=lt * 9 if lt < 1.6 else None)
    big_text(fr, "SIN BILLETES", 1830, 90, RED, seg(lt, 0.3, 0.7))
    return fr
def d3(lt, D):
    fr = bg_day(lt, D)
    k = seg(lt, 0.3, 1.6); d = ImageDraw.Draw(fr); cx, cy, r = 540, 950, 300
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(80, 170, 100))
    d.pieslice((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * 0.15 * k, fill=RED)
    counter(fr, lt, 0.3, 1.6, 15, 1360, "{:,}", " DE CADA 100", 110, RED, label="SOLO POR SACAR SU DINERO")
    hero(fr, lt, 540, 1890, 0.75, P4, mood="angry")
    return fr
def d4(lt, D):
    fr = bg_street(lt, D)
    booth(fr, lt, 760, 1480, 460)
    hero(fr, lt, lerp(560, 200, ease_out(seg(lt, 0.4, 1.6))), 1760, 1.2, P4, mood="neutral", walk=lt * 9 if lt < 1.6 else None, head_shake=seg(lt, 0, 0.6))
    big_text(fr, "NO CORRAS", 1830, 100, YEL, seg(lt, 0.3, 0.7))
    return fr
def d5(lt, D):
    fr = bg_room((60, 70, 90), (60, 60, 70), (230, 240, 255))
    paste_c(fr, img_scale(V.phone_screen(lt, 260, 480, "ok"), 1.0), 300, 1000)
    wallet(fr, lt, 780, 1150, seg(lt, 0.8, 1.4), 2, 0.9)
    hero(fr, lt, 560, 1780, 1.0, P4, mood="happy")
    tag(fr, lt, 0.3, 300, 690, "TRANSFERENCIA", GREEN); tag(fr, lt, 1.0, 690, 960, "BILLETES GUARDADOS", YEL)
    return fr
def d6(lt, D):
    fr = bg_day(lt, D)
    hero(fr, lt, 380, 1720, 1.35, P4, mood="surprised", pose="shrug")
    paste_c(fr, V.bill(240, 10), 790, 1250)
    punch(fr, lt, ["TU DINERO", "PERO PAGAS", "PARA SACARLO"], 650)
    return fr
def hud4(p, t): return ("COMISIÓN POR TU DINERO", f"{int(15 * min(1, p * 1.6))} %", RED)

# ======================= S5: una sola pieza =======================
P5 = dict(skin=1, hair=0, shirt=0)
def e1(lt, D):
    fr = bg_room((60, 70, 90), (60, 60, 70), (230, 240, 255))
    hero(fr, lt, 320, 1740, 1.25, P5, mood="neutral", card=True)
    paste_c(fr, img_scale(pos_terminal(lt, "wait"), 0.7), 760, 1350)
    k = seg(lt, 0.5, 2.2); d = ImageDraw.Draw(fr)
    for i in range(6):
        x = lerp(760, 540, k); y = lerp(1150, 620, k) - i * 30 * k
        d.ellipse((x - 14 + i * 6, y - 14, x + 14 + i * 6, y + 14), fill=(120, 200, 255))
    hook_card(fr, lt, "¿A DÓNDE VA", "TU PAGO?")
    return fr
def e2(lt, D):
    fr = bg_room((30, 34, 50), (24, 26, 34), (90, 130, 220))
    for i, x in enumerate((180, 420, 660, 900)): rack(fr, lt + i, x, 900, bad=(i == 2 and lt > 1.0), s=0.85)
    if lt > 1.0:
        r = random.Random(int(lt * 15)); d = ImageDraw.Draw(fr)
        for i in range(8):
            a = r.random() * 6.28; L_ = r.uniform(60, 160); d.line([(660, 900), (660 + math.cos(a) * L_, 900 + math.sin(a) * L_)], fill=YEL, width=5)
    big_text(fr, "UNA SOLA PIEZA", 1600, 100, RED, seg(lt, 1.0, 1.4))
    return fr
def e3(lt, D):
    fr = bg_sunset(lt, D)
    k = ease_out(seg(lt, 0.3, 2.0))
    if lt > 0.3: big_text(fr, f"{5.2 * k:.1f} MILLONES", 900, 130, RED, seg(lt, 0.3, 0.6))
    big_text(fr, "DE PAGOS FALLARON", 1030, 70, WHITE, seg(lt, 0.5, 0.9))
    paste_c(fr, V.clock_face(lt, 10, 0, 280, spin=lt * 3), 540, 1400)
    tag(fr, lt, 0.8, 540, 1640, "DURANTE 10 HORAS", YEL)
    return fr
def e4(lt, D):
    fr = bg_room((60, 70, 90), (60, 60, 70), (230, 240, 255))
    for i in range(3):
        k = seg(lt, 0.2 + i * 0.4, 0.5 + i * 0.4)
        if k > 0: paste_c(fr, img_scale(pos_terminal(lt, "bad"), 0.45), 300 + i * 240, 900 - i * 20, k)
    hero(fr, lt, 540, 1760, 1.2, P5, mood="surprised", card=True, head_shake=seg(lt, 0.6, 1.8))
    big_text(fr, "NO LA INTENTES MIL VECES", 1830, 62, YEL, seg(lt, 0.6, 1.0))
    return fr
def e5(lt, D):
    fr = bg_day(lt, D)
    items = [(V.bank_card(300), 220), (V.phone_screen(lt, 180, 340, "ok"), 540), (V.bill(280), 860)]
    for i, (im, x) in enumerate(items):
        k = seg(lt, 0.2 + i * 0.35, 0.6 + i * 0.35)
        if k > 0: paste_c(fr, img_scale(im, 0.5 + 0.5 * ease_back(k)), x, 980)
    hero(fr, lt, 540, 1780, 1.1, P5, mood="happy")
    big_text(fr, "OTRA FORMA DE PAGO", 1330, 76, WHITE, seg(lt, 0.8, 1.2))
    return fr
def e6(lt, D):
    fr = bg_room((60, 70, 90), (60, 60, 70), (230, 240, 255))
    hero(fr, lt, 360, 1720, 1.35, P5, mood="surprised", pose="shrug", card=True)
    paste_c(fr, img_scale(pos_terminal(lt, "bad"), 0.7), 790, 1300)
    punch(fr, lt, ["UNA PIEZA", "10 HORAS", "5.2 MILLONES"], 650)
    return fr
def hud5(p, t): return ("PAGOS FALLIDOS", f"{5.2 * min(1, p * 1.5):.1f} M", RED)

# ======================= S6: el país que volvió al billete =======================
P6 = dict(skin=0, hair=1, shirt=3)
def f1(lt, D):
    fr = bg_street(lt, D)
    shop(fr, lt, 540, 1560, 700, "TIENDA", 0.9, (60, 120, 220))
    door_sign(fr, lt, 540, 960, 0.0)
    hero(fr, lt, lerp(1180, 820, ease_out(seg(lt, 0, 1.2))), 1760, 1.1, P6, mood="surprised" if lt > 1.2 else "neutral", walk=lt * 9 if lt < 1.2 else None)
    hook_card(fr, lt, "¿Y SI NADIE", "ACEPTA BILLETES?")
    return fr
def f2(lt, D):
    fr = bg_street(lt, D)
    icons_row(fr, lt, 900, 10, 1, seg(lt, 0.2, 1.4), 1.0)
    big_text(fr, "1 DE CADA 10 COMPRAS", 1100, 76, YEL, seg(lt, 0.8, 1.2))
    queue(fr, lt, 120, 1760, 5, 0.8, 200, ["neutral", "neutral", "happy"], 3)
    return fr
def f3(lt, D):
    fr = bg_room((60, 64, 90), (50, 50, 60), (230, 240, 255))
    paste_c(fr, V.bank(0.85), 300, 760)
    jar(fr, lt, 760, 1200, int(1 + 5 * seg(lt, 0.3, 1.5)), 1.1)
    hero(fr, lt, 330, 1780, 1.0, P6, mood="happy")
    tag(fr, lt, 0.4, 540, 1020, "TEN BILLETES EN CASA", YEL)
    return fr
def f4(lt, D):
    fr = bg_room((70, 60, 90), (60, 50, 60), (255, 210, 150))
    doc(fr, lt, 540, 930, "LEY", seg(lt, 1.4, 1.8), 420, "APROBADA", RED)
    shop(fr, lt, 260, 1640, 380, "SÚPER", 1.0, (220, 60, 60))
    d = ImageDraw.Draw(fr); x, y = 820, 1420
    d.rounded_rectangle((x - 190, y - 160, x + 190, y + 220), 16, fill=(230, 235, 240)); d.rectangle((x - 30, y - 110, x + 30, y + 50), fill=GREEN); d.rectangle((x - 80, y - 60, x + 80, y), fill=GREEN)
    tag(fr, lt, 0.8, 540, 1760, "DEBEN ACEPTAR BILLETES", YEL)
    return fr
def f5(lt, D):
    fr = bg_street(lt, D)
    shop(fr, lt, 540, 1560, 700, "TIENDA", 0.9, (60, 120, 220))
    door_sign(fr, lt, 540, 960, seg(lt, 0.2, 1.0))
    hero(fr, lt, 820, 1760, 1.1, P6, mood="happy", pose="arms_up" if lt > 1.0 else "stand")
    return fr
def f6(lt, D):
    fr = bg_day(lt, D)
    hero(fr, lt, 380, 1720, 1.35, P6, mood="neutral", pose="shrug")
    paste_c(fr, V.bill(260), 790, 1250)
    punch(fr, lt, ["EL PAÍS", "MÁS DIGITAL", "VOLVIÓ AL PAPEL"], 650)
    return fr
def hud6(p, t): return ("COMPRAS CON BILLETES", "1 DE 10", YEL)

# ======================= S7: tres cosas para hacer hoy =======================
P7 = dict(skin=2, hair=3, shirt=4)
def g1(lt, D):
    fr = bg_street(lt, D)
    shop(fr, lt, 300, 1480, 400, "TIENDITA", 1.0, (230, 70, 60)); stall(fr, lt, 800, 1500, 380, (230, 120, 60))
    paste_c(fr, img_scale(V.vehicle("bus", lt), 0.8), lerp(1300, 540, ease_out(seg(lt, 0.8, 2.0))), 1700)
    hero(fr, lt, 540, 1850, 0.9, P7, mood="surprised")
    hook_card(fr, lt, "¿Y SI EL EFECTIVO", "DESAPARECE MAÑANA?")
    return fr
def g2(lt, D):
    fr = bg_street(lt, D)
    paste_c(fr, img_scale(V.bank_card(300), 0.8), 540, 760)
    d = ImageDraw.Draw(fr); s = 160 * ease_back(seg(lt, 0.3, 0.6)); d.line([(540 - s, 760 - s * 0.6), (540 + s, 760 + s * 0.6)], fill=RED, width=20)
    hero(fr, lt, 540, 1760, 1.3, P7, mood="sad", pose="shrug")
    big_text(fr, "SE QUEDA FUERA", 1830, 96, RED, seg(lt, 0.4, 0.8))
    return fr
def g3(lt, D):
    fr = bg_sunset(lt, D)
    big_text(fr, "3", 900, 520, YEL, seg(lt, 0.0, 0.4))
    big_text(fr, "COSAS PARA HACER HOY", 1300, 80, WHITE, seg(lt, 0.3, 0.7))
    hero(fr, lt, 860, 1800, 0.9, P7, mood="happy")
    return fr
def g4(lt, D):
    fr = bg_room((70, 60, 90), (60, 50, 60), (255, 210, 150))
    jar(fr, lt, 720, 1100, int(1 + 6 * seg(lt, 0.2, 1.6)), 1.3)
    hero(fr, lt, 300, 1740, 1.2, P7, mood="happy")
    big_text(fr, "1. EFECTIVO PARA EMERGENCIAS", 1830, 60, YEL, seg(lt, 0.3, 0.7))
    return fr
def g5(lt, D):
    fr = bg_room((60, 70, 90), (60, 60, 70), (230, 240, 255))
    items = [(V.bank_card(300), 240), (V.bill(280), 820)]
    for i, (im, x) in enumerate(items):
        k = seg(lt, 0.2 + i * 0.4, 0.6 + i * 0.4)
        if k > 0: paste_c(fr, img_scale(im, 0.5 + 0.5 * ease_back(k)), x, 980)
    hero(fr, lt, 540, 1760, 1.2, P7, mood="happy")
    big_text(fr, "2. DOS FORMAS DE PAGO", 1830, 70, YEL, seg(lt, 0.3, 0.7))
    return fr
def g6(lt, D):
    fr = bg_room((50, 44, 64), (40, 34, 40), (255, 210, 160))
    d = ImageDraw.Draw(fr); x, y = 620, 1000
    d.rounded_rectangle((x - 260, y - 340, x + 260, y + 340), 18, fill=(250, 240, 180))
    for i in range(8): d.line([(x - 220, y - 240 + i * 80), (x + 220, y - 240 + i * 80)], fill=(150, 180, 220), width=4)
    k = seg(lt, 0.4, 1.8); txt = "TEL. DEL BANCO:"; f = F(52, "Black"); n = int(len(txt) * k)
    d.text((x - 220, y - 220), txt[:n], font=f, fill=(40, 50, 120))
    hero(fr, lt, 220, 1780, 1.0, P7, mood="neutral")
    big_text(fr, "3. TELÉFONO DEL BANCO EN PAPEL", 1830, 56, YEL, seg(lt, 0.3, 0.7))
    return fr
def g7(lt, D):
    fr = bg_day(lt, D)
    hero(fr, lt, 360, 1720, 1.35, P7, mood="happy")
    d = ImageDraw.Draw(fr)
    for i in range(3):
        y = 1150 + i * 140; d.rounded_rectangle((640, y - 50, 740, y + 50), 14, outline=WHITE, width=8)
        if lt > 0.3 + i * 0.3: d.line([(660, y), (685, y + 30), (725, y - 30)], fill=GREEN, width=14)
        d.rectangle((770, y - 12, 980, y + 12), fill=(240, 240, 250))
    punch(fr, lt, ["EFECTIVO", "DOS FORMAS", "TEL. EN PAPEL"], 650, cols=(WHITE, WHITE, WHITE))
    return fr
def hud7(p, t, sh=None):
    i = max(j for j in range(len(sh.scenes)) if sh.starts[j] <= t) if sh else 0
    n = 0 if i < 3 else min(3, i - 2) if t > sh.starts[i] + 0.6 or i >= 6 else min(3, i - 3)
    return ("TU PLAN", f"{max(0, n)} DE 3", GREEN)

SHORTS2 = {
    1: ([a1, a2, a3, a4, a5, a6, a7], 245.0, "V04S1_si_tu_tarjeta_deja_de_servir_cine.mp4", "QUIEN NUNCA CARGA EFECTIVO", hud1),
    2: ([b1, b2, b3, b4, b5, b6], 20.0, "V04S2_si_se_va_la_luz_varios_dias_cine.mp4", "QUIEN SOLO PAGA CON TARJETA", hud2),
    3: ([c1, c2, c3, c4, c5, c6], 65.0, "V04S3_si_tus_billetes_ya_no_sirven_cine.mp4", "QUIEN GUARDA BILLETES EN CASA", hud3),
    4: ([d1, d2, d3, d4, d5, d6], 110.0, "V04S4_pagar_por_sacar_tu_dinero_cine.mp4", "QUIEN SIEMPRE PAGA CON TRANSFERENCIA", hud4),
    5: ([e1, e2, e3, e4, e5, e6], 155.0, "V04S5_a_donde_va_tu_pago_cine.mp4", "QUIEN SOLO PAGA CON EL CELULAR", hud5),
    6: ([f1, f2, f3, f4, f5, f6], 200.0, "V04S6_si_nadie_acepta_billetes_cine.mp4", "QUIEN DICE QUE EL EFECTIVO YA FUE", hud6),
    7: ([g1, g2, g3, g4, g5, g6, g7], 290.0, "V04S7_tres_cosas_para_hacer_hoy_cine.mp4", "TU MAMÁ", hud7),
}

if __name__ == "__main__":
    n = int(sys.argv[1]); scenes, mo, name, share, hud = SHORTS2[n]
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
        g.save(f"grid_v04s2_{n}.jpg", quality=80)
    else:
        os.makedirs(BASE + "/out", exist_ok=True)
        sh.render(BASE + "/out/" + name, procs=2)
