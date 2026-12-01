"""Video 01 · Short Parte 7: 3 cosas para HOY si cae internet (formato v2)"""
import sys
from kit import *
from engine import wifi_icon, card_icon, cross_mark, check_mark

V = "/home/claude/video01/"
segs, dur, sents = sents_from(V + "timeline.json", ["seistarde", "medianoche", "consejos", "pregunta"], skip=1)
for s in sents:
    s["text"] = s["text"].replace("catorce por ciento", "14 %").replace("dos o tres", "2 o 3")
ST = [s["start"] for s in sents]

# ---------- piezas ----------
def sky(t, top, bot):
    fr = Image.new("RGBA", (VW, VH), (0, 0, 0, 255)); d = ImageDraw.Draw(fr)
    for y in range(0, VH, 6):
        k = y / VH
        d.rectangle((0, y, VW, y + 6), fill=tuple(int(top[i] * (1 - k) + bot[i] * k) for i in range(3)))
    return fr

def clock(t, hh, mm, size=300, ring=False):
    S = size
    im = Image.new("RGBA", (S + 80, S + 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = (S + 80) / 2, S / 2 + 70
    wob = 6 * math.sin(t * 40) if ring else 0
    for sx in (-1, 1):  # campanas
        bx = cx + sx * S * 0.33 + wob
        d.ellipse((bx - 48, 10, bx + 48, 100), fill=YEL)
    d.ellipse((cx - S / 2 + wob, cy - S / 2, cx + S / 2 + wob, cy + S / 2), fill=WHITE, outline=RED, width=16)
    for i in range(12):
        a = math.radians(i * 30)
        d.line((cx + wob + math.sin(a) * S * 0.38, cy - math.cos(a) * S * 0.38, cx + wob + math.sin(a) * S * 0.44, cy - math.cos(a) * S * 0.44), fill=(30, 30, 40), width=8)
    am = math.radians(mm * 6); ah = math.radians((hh % 12) * 30 + mm * 0.5)
    d.line((cx + wob, cy, cx + wob + math.sin(ah) * S * 0.25, cy - math.cos(ah) * S * 0.25), fill=(30, 30, 40), width=16)
    d.line((cx + wob, cy, cx + wob + math.sin(am) * S * 0.36, cy - math.cos(am) * S * 0.36), fill=RED, width=10)
    d.ellipse((cx - 14 + wob, cy - 14, cx + 14 + wob, cy + 14), fill=(30, 30, 40))
    return im

def bill(w=170, rot=0):
    im = Image.new("RGBA", (w, int(w * 0.5)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, int(w * 0.5) - 1), 10, fill=(90, 190, 110), outline=(40, 120, 60), width=5)
    d.ellipse((w / 2 - 24, w * 0.25 - 24, w / 2 + 24, w * 0.25 + 24), outline=(40, 120, 60), width=5)
    d.text((w / 2 - 10, w * 0.25 - 22), "$", font=F(36, "ExtraBold"), fill=(40, 120, 60))
    return im.rotate(rot, Image.BILINEAR, expand=True) if rot else im

def phone_big(t, state="ok", w=300, h=560, content=None):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 44, fill=(25, 28, 36))
    col = {"ok": (20, 40, 80), "error": (90, 20, 26), "off": (14, 16, 22)}[state]
    d.rounded_rectangle((16, 30, w - 17, h - 31), 30, fill=col)
    if state == "error":
        d.line((w / 2 - 60, h / 2 - 60, w / 2 + 60, h / 2 + 60), fill=RED, width=22)
        d.line((w / 2 + 60, h / 2 - 60, w / 2 - 60, h / 2 + 60), fill=RED, width=22)
    if content: content(d, w, h)
    return im

def notif(col, txt):
    im = Image.new("RGBA", (360, 92), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 359, 91), 24, fill=(245, 247, 252))
    d.rounded_rectangle((14, 14, 78, 78), 16, fill=col)
    d.rectangle((96, 22, 96 + 22 * len(txt), 38), fill=(60, 70, 90)); d.rectangle((96, 52, 300, 64), fill=(170, 175, 190))
    return im

def pop(lt, t0, d=0.35):
    k = clamp((lt - t0) / d)
    return k, (0.3 + 0.7 * ease_back(k, 2.2) if k < 1 else 1.0)

def big_chip(fr, txt, col, size, y, lt, t0, fg=None):
    if lt < t0: return
    k, sc = pop(lt, t0)
    paste(fr, chip(txt, col, size, fg if fg else (WHITE if col == RED else NAVY2)), VW / 2, y, clamp(k * 3), sc)

def ground(fr, y=1450, col=(30, 32, 46)):
    ImageDraw.Draw(fr).rectangle((0, y, VW, VH), fill=col)

# ---------- escenas (lt local, L duración) ----------
def b_seis(lt, L):  # "Seis de la tarde." (gancho)
    fr = sky(lt, (255, 120, 60), (60, 30, 90))
    d = ImageDraw.Draw(fr)
    d.ellipse((VW / 2 - 260, 1050, VW / 2 + 260, 1570), fill=(255, 200, 90))
    for x, w, h, off, wins, col in BUILD:
        d.rectangle((x, 1450 - h * 0.6, x + w, 1450), fill=(40, 26, 60))
    ground(fr)
    k, sc = pop(lt, 0.0, 0.4)
    paste(fr, clock(lt, 6, 0, 360, ring=True), VW / 2, 1290, 1, sc)
    # celulares que salen volando con X
    for i in range(5):
        tt = lt - 0.3 - i * 0.12
        if tt < 0: continue
        x = VW / 2 + (i - 2) * 200 + (i - 2) * 160 * tt; y = 1500 - 1100 * tt + 900 * tt * tt
        paste(fr, phone_big(lt, "error", 120, 220), x, y, 1, 1, rot=(i - 2) * 40 * tt)
    ox, oy = shake(lt, 0.1, 0.6, 30)
    return cam(fr, 1.0 + 0.1 * lt, ox, oy)

def b_trabajos(lt, L):  # domicilios, transporte por app, vende por redes: hoy no ganaste nada
    fr = sky(lt, (70, 40, 90), (30, 20, 50)); ground(fr)
    d = ImageDraw.Draw(fr)
    # 1) repartidor con caja
    if lt > 0.3:
        x = -200 + 400 * ease_out(clamp((lt - 0.3) / 1.0))
        p = person(lt, 1, 0, 3, "cap", "sad" if lt > 4.5 else "neutral", "stand" if lt < 1.3 else "shrug", seed=1, scale=1.0, walk=(lt * 9) if lt < 1.3 else None)
        paste_base(fr, p, x, 1460)
        box = Image.new("RGBA", (150, 130), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
        bd.rectangle((0, 0, 149, 129), fill=(240, 150, 60), outline=(150, 80, 20), width=6); bd.line((75, 0, 75, 129), fill=(150, 80, 20), width=5)
        paste(fr, box, x - 90, 1000 + 6 * math.sin(lt * 9))
        if lt > 1.0: paste(fr, chip("DOMICILIOS", YEL, 38), max(x, 170), 640, clamp((lt - 1.0) * 3))
    # 2) conductor en carro con la app en error
    if lt > 1.6:
        cx = VW + 300 - 500 * ease_out(clamp((lt - 1.6) / 1.0))
        paste_base(fr, car(lt if lt < 2.6 else 2.6, cx, lights=True), cx, 1480)
        ph = phone_big(lt, "error", 110, 200)
        paste(fr, ph, cx + 60, 1190, 1, 1 + 0.08 * math.sin(lt * 10))
        if lt > 2.4: paste(fr, chip("APPS DE TRANSPORTE", CYAN, 38), min(cx, VW - 230), 1060, clamp((lt - 2.4) * 3))
    # 3) vendedora por redes con el celular apagado
    if lt > 3.2:
        p = person(lt, 3, 2, 4, "long", "angry" if lt > 4.6 else "neutral", "phone", seed=4, scale=1.0, phone_state="error", head_shake=1.0 if lt > 4.6 else 0)
        k, sc = pop(lt, 3.2)
        paste_base(fr, p, 560, 1460 + 300 * (1 - k))
        paste(fr, chip("VENTAS POR REDES", GREEN, 38), 600, 790, clamp((lt - 3.6) * 3))
    if lt > 5.0:
        k, sc = pop(lt, 5.0, 0.4)
        paste(fr, text_img("$0", 260, RED), VW / 2, 420, clamp(k * 3), sc)
    return cam(fr, 1.0 + 0.05 * lt / L, *shake(lt, 5.0, 0.4, 24))

def b_pagos(lt, L):  # negocio que solo recibe pagos digitales: tampoco
    fr = Image.new("RGBA", (VW, VH), (22, 30, 58, 255)); d = ImageDraw.Draw(fr)
    for i in range(3):
        x = 80 + i * 330
        d.rounded_rectangle((x, 260, x + 280, 760), 14, outline=(70, 90, 140), width=6)
        for k in range(3):
            for j in range(4):
                c = [YEL, CYAN, RED, GREEN][(i + j + k) % 4]
                d.rounded_rectangle((x + 22 + j * 62, 300 + k * 150, x + 70 + j * 62, 370 + k * 150), 8, fill=c)
    keeper = person(lt, 4, 3, 2, "short", "sad" if lt > 1.2 else "neutral", "shrug" if lt > 1.2 else "stand", seed=2, scale=1.1)
    fr.alpha_composite(keeper.crop((0, 0, keeper.width, int(keeper.height * 0.7))), (int(330 - keeper.width / 2), 1030 - int(keeper.height * 0.7) + 40))
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((40, 1030, 1040, 1450), 24, fill=(46, 62, 110), outline=(80, 105, 160), width=6)
    # datáfono y QR tachado
    d.rounded_rectangle((560, 820, 780, 1040), 22, fill=(40, 46, 64), outline=GREY, width=5)
    d.rectangle((585, 845, 755, 920), fill=(10, 16, 30))
    msg = "SIN CONEXIÓN" if lt > 0.6 else "Procesando..."
    f = F(26, "Bold"); d.text((670 - f.getlength(msg) / 2, 868), msg, font=f, fill=RED if lt > 0.6 else CYAN)
    d.rounded_rectangle((820, 760, 1000, 1000), 14, fill=WHITE)
    for i in range(6):
        for j in range(6):
            if (i * 7 + j * 3) % 3: d.rectangle((840 + i * 24, 790 + j * 24, 860 + i * 24, 810 + j * 24), fill=(20, 20, 30))
    if lt > 0.8: paste(fr, cross_mark(200), 910, 880, 1, pop(lt, 0.8)[1])
    # cliente que se va
    cx = 700 + 600 * ease_in_out(clamp((lt - 1.4) / 1.4))
    cl = person(lt, 0, 1, 1, "bun", "sad", "stand", seed=6, scale=1.15, walk=(lt * 9) if lt > 1.4 else None)
    paste_base(fr, cl, cx, 1560)
    big_chip(fr, "SOLO PAGOS DIGITALES = $0", RED, 50, 160, lt, 0.4)
    return cam(fr, 1.0 + 0.05 * lt / L)

def b_rico(lt, L):  # el que tenía efectivo, el más rico de la cuadra
    fr = sky(lt, (60, 40, 90), (25, 20, 50)); ground(fr)
    rico = person(lt, 1, 2, 3, "short", "happy", "arms_up" if lt > 2.2 else "stand", seed=1, scale=1.3)
    paste_base(fr, rico, VW / 2, 1470)
    # billetera que se abre y billetes que vuelan
    if lt > 0.6:
        for i in range(14):
            tt = (lt - 0.6 - i * 0.12)
            if tt < 0: continue
            tt = tt % 2.2
            a = -1.2 + (i % 7) * 0.4
            x = VW / 2 + math.sin(a) * 520 * tt; y = 900 - 700 * tt + 380 * tt * tt
            paste(fr, bill(150, rot=int(lt * 200 + i * 40) % 360), x, y)
    if lt > 2.2:  # corona
        k, sc = pop(lt, 2.2)
        cr = Image.new("RGBA", (200, 130), (0, 0, 0, 0)); cd = ImageDraw.Draw(cr)
        cd.polygon([(10, 120), (10, 30), (55, 75), (100, 10), (145, 75), (190, 30), (190, 120)], fill=YEL, outline=(200, 140, 0))
        paste(fr, cr, VW / 2, 720 - 200 * (1 - k), clamp(k * 3), 1)
    # vecinos asombrados
    for k2, (x, sk, hr, sh, st, sd) in enumerate([(150, 3, 0, 4, "long", 4), (930, 4, 1, 0, "cap", 7)]):
        p = person(lt + k2, sk, hr, sh, st, "surprised" if lt > 1.0 else "neutral", "wave" if lt > 1.2 else "stand", seed=sd, scale=1.0)
        paste_base(fr, p, x, 1470)
    big_chip(fr, "EL MÁS RICO DE LA CUADRA", YEL, 56, 300, lt, 2.5)
    return cam(fr, 1.0 + 0.06 * lt / L)

def b_medianoche(lt, L):  # "Medianoche." + "Internet vuelve."
    vuelve = lt > ST[5] - ST[4] - 0.1
    fr = city(lt, -5 if vuelve else 5, aur=0.0)
    k, sc = pop(lt, 0.0)
    paste(fr, clock(lt, 0, 0, 300, ring=not vuelve), 260, 330, 1, sc)
    d = ImageDraw.Draw(fr); d.ellipse((780, 160, 960, 340), fill=(240, 240, 220)); d.ellipse((740, 140, 900, 300), fill=(14, 20, 50))
    if vuelve:
        tt = lt - (ST[5] - ST[4] - 0.1)
        k2, sc2 = pop(tt, 0.0, 0.45)
        paste(fr, wifi_icon(380, GREEN, crossed=False), VW / 2, 580, clamp(k2 * 3), sc2)
        big_chip(fr, "INTERNET VUELVE", GREEN, 64, 830, tt, 0.2)
        if tt < 0.15: fr = flash(fr, 200 * (1 - tt / 0.15))
    p = person(lt, 2, 1, 5, "short", "happy" if vuelve else "sad", "arms_up" if vuelve else "stand", seed=3, scale=1.1)
    paste_base(fr, p, 300, GROUND + 70)
    return cam(fr, 1.0 + 0.05 * lt / L)

def b_notif(lt, L):  # cientos de notificaciones de golpe
    fr = Image.new("RGBA", (VW, VH), (14, 20, 46, 255))
    p = person(lt, 0, 3, 1, "short", "surprised", "stand", seed=2, scale=1.25, head_shake=0.4)
    paste_base(fr, p, 260, 1520)
    def cont(d, w, h):
        for i in range(min(6, int(lt * 5))):
            d.rounded_rectangle((32, 60 + i * 80, w - 33, 128 + i * 80), 16, fill=(240, 244, 250))
            d.rounded_rectangle((44, 70 + i * 80, 92, 118 + i * 80), 10, fill=[GREEN, CYAN, RED, YEL][i % 4])
    vib = 10 * math.sin(lt * 70)
    paste(fr, phone_big(lt, "ok", 360, 680, cont), 700 + vib, 1000)
    rg = random.Random(2)
    for i in range(16):  # notificaciones que salen disparadas
        tt = lt - i * 0.12
        if tt < 0: continue
        a = rg.uniform(-2.6, -0.5); v = rg.uniform(500, 800)
        x = 700 + math.cos(a) * v * tt; y = 800 + math.sin(a) * v * tt
        paste(fr, notif([GREEN, CYAN, RED, YEL][i % 4], "x" * rg.randint(3, 8)), x, y, clamp(1.6 - tt), 0.8)
    n = int(347 * ease_out(clamp(lt / 1.8)))
    paste(fr, text_img(f"+{n}", 150, RED), VW / 2, 260)
    return cam(fr, 1.0 + 0.05 * lt / L)

def b_espana(lt, L):  # España: al día siguiente se gastó más con tarjeta
    fr = Image.new("RGBA", (VW, VH), (12, 20, 46, 255)); d = ImageDraw.Draw(fr)
    big_chip(fr, "ESPAÑA · DÍA DESPUÉS DEL APAGÓN", YEL, 46, 220, lt, 0.2)
    # datáfono con tarjetas que pasan una tras otra
    d.rounded_rectangle((330, 520, 750, 1000), 40, fill=(40, 46, 64), outline=GREY, width=6)
    d.rectangle((370, 560, 710, 700), fill=(10, 30, 20))
    f = F(46, "ExtraBold"); d.text((540 - f.getlength("APROBADO") / 2, 605), "APROBADO", font=f, fill=GREEN)
    for r in range(3):
        for c in range(3):
            d.rounded_rectangle((390 + c * 110, 730 + r * 85, 470 + c * 110, 795 + r * 85), 10, fill=(70, 80, 105))
    for i in range(6):
        tt = (lt - 0.5 - i * 0.6)
        if not 0 < tt < 0.8: continue
        cardi = card_icon(220)
        paste(fr, cardi, 540, 500 - 260 * math.sin(tt / 0.8 * math.pi), 1, 1)
        fr.alpha_composite(sparks(tt, 540, 640, 12, 0.5, i, GREEN))
    # gente con bolsas haciendo fila
    for k, (x, sk, sh) in enumerate([(160, 3, 4), (920, 1, 2)]):
        p = person(lt + k, sk, k, sh, "long" if k == 0 else "short", "happy", "stand", seed=k + 3, scale=1.0)
        paste_base(fr, p, x, 1480)
    big_chip(fr, "GASTO CON TARJETA: MÁS DE LO NORMAL", GREEN, 42, 1180, lt, 3.2)
    return cam(fr, 1.0 + 0.05 * lt / L)

def b_14(lt, L):  # BBVA Research: +14 % vs un martes cualquiera
    fr = Image.new("RGBA", (VW, VH), (12, 20, 46, 255)); d = ImageDraw.Draw(fr)
    base = 1300
    h1 = 500 * ease_out(clamp((lt - 0.2) / 0.8)); h2 = 570 * ease_out(clamp((lt - 0.8) / 1.0))
    d.rounded_rectangle((180, base - h1, 460, base), 20, fill=(90, 100, 130))
    d.rounded_rectangle((620, base - h2, 900, base), 20, fill=GREEN)
    d.line((120, base - 500, 960, base - 500), fill=WHITE, width=4)
    for x, t in ((320, "MARTES NORMAL"), (760, "DÍA DESPUÉS")):
        im = text_img(t, 40, WHITE); paste(fr, im, x, base + 60)
    if lt > 1.6:
        k, sc = pop(lt, 1.6, 0.4)
        paste(fr, text_img("+14 %", 200, YEL), VW / 2, 420, clamp(k * 3), sc)
    big_chip(fr, "FUENTE: BBVA RESEARCH", CYAN, 38, 1480, lt, 0.4)
    return cam(fr, 1.0 + 0.05 * lt / L, *shake(lt, 1.6, 0.35, 18))

def b_compras(lt, L):  # compró lo que no pudo el día anterior
    fr = city(lt, -5, aur=0.0)
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((640, 900, 1060, 1450), 10, fill=(200, 60, 60))
    d.rectangle((640, 900, 1060, 990), fill=(240, 240, 240)); d.text((690, 915), "TIENDA", font=F(54, "ExtraBold"), fill=(200, 60, 60))
    d.rectangle((720, 1060, 980, 1450), fill=(255, 220, 140))
    for k, (sk, hr, sh, st) in enumerate([(1, 2, 1, "short"), (3, 0, 4, "long"), (4, 3, 3, "cap")]):
        tt = lt - k * 0.7
        if tt < 0: continue
        x = 850 - 900 * ease_in_out(clamp(tt / 2.2))
        p = person(lt, sk, hr, sh, st, "happy", "stand", seed=k, scale=1.05, walk=lt * 9)
        paste_base(fr, p, x, GROUND + 70)
        bag = Image.new("RGBA", (90, 110), (0, 0, 0, 0)); bd = ImageDraw.Draw(bag)
        bd.rectangle((0, 25, 89, 109), fill=[YEL, CYAN, GREEN][k]); bd.arc((20, 0, 70, 50), 180, 360, fill=(40, 40, 40), width=6)
        paste(fr, bag, x - 70, GROUND - 160)
    big_chip(fr, "LO QUE NO PUDO COMPRAR AYER", YEL, 46, 460, lt, 0.3)
    return cam(fr, 1.0 + 0.05 * lt / L)

def b_aplaza(lt, L):  # la economía no se pierde: se aplaza
    fr = Image.new("RGBA", (VW, VH), (12, 20, 46, 255)); d = ImageDraw.Draw(fr)
    k, sc = pop(lt, 0.1, 0.4)
    btn = Image.new("RGBA", (420, 420), (0, 0, 0, 0)); bd = ImageDraw.Draw(btn)
    bd.ellipse((0, 0, 419, 419), fill=YEL)
    if lt < 1.6:
        bd.rectangle((130, 110, 180, 310), fill=NAVY2); bd.rectangle((240, 110, 290, 310), fill=NAVY2)
    else:
        bd.polygon([(150, 100), (150, 320), (330, 210)], fill=NAVY2)
    paste(fr, btn, VW / 2, 760, clamp(k * 3), sc * (1.08 if 1.55 < lt < 1.75 else 1))
    for i in range(10):  # billetes que se detienen y luego siguen
        ph = (i / 10)
        tt = lt * 0.5 + ph if lt > 1.6 else 0.15 + ph * 0.3
        x = -100 + ((tt % 1.0) * (VW + 200)); y = 1200 + 40 * math.sin(i)
        paste(fr, bill(130), x, y)
    big_chip(fr, "NO SE PIERDE", RED, 60, 280, lt, 0.4)
    big_chip(fr, "SOLO SE APLAZA", GREEN, 60, 400, lt, 1.6)
    return cam(fr, 1.0 + 0.05 * lt / L)

def b_aprendemos(lt, L):  # "Entonces, ¿qué aprendemos?"
    fr = space_bg(lt)
    fr.alpha_composite(radial(1100, (255, 210, 80), 120, 1.5), (VW // 2 - 550, 800 - 550))
    k, sc = pop(lt, 0.0, 0.45)
    hm = host(lt, max(0, 0.5 + 0.5 * math.sin(lt * 15)), "happy", scale=1.1, point=True)
    paste(fr, hm, VW / 2, 1050, 1, sc)
    bulb = Image.new("RGBA", (200, 260), (0, 0, 0, 0)); bd = ImageDraw.Draw(bulb)
    bd.ellipse((20, 0, 180, 160), fill=YEL); bd.rectangle((65, 150, 135, 220), fill=(180, 180, 190))
    paste(fr, bulb, VW / 2 + 260, 520 + 10 * math.sin(lt * 4), clamp((lt - 0.3) * 3), pop(lt, 0.3)[1])
    big_chip(fr, "¿QUÉ APRENDEMOS?", YEL, 70, 260, lt, 0.2)
    return cam(fr, 1.0 + 0.06 * lt / L)

def b_tres(lt, L):  # efectivo, números en papel, mapas sin conexión
    fr = Image.new("RGBA", (VW, VH), (12, 20, 46, 255)); d = ImageDraw.Draw(fr)
    s0 = ST[12]
    def wt(word):  # momento en que se dice una palabra de la frase 12
        txt = sents[12]["text"]; i = txt.find(word)
        return (sents[12]["end"] - s0) * i / len(txt)
    t1, t2, t3 = wt("ten algo"), wt("anota"), wt("descarga")
    rows = [(t1, "TEN EFECTIVO EN CASA", 1), (t2, "ANOTA 2 O 3 NÚMEROS EN PAPEL", 2), (t3, "DESCARGA MAPAS SIN CONEXIÓN", 3)]
    for tt, txt, n in rows:
        if lt < tt: continue
        k, sc = pop(lt, tt)
        y = 260 + (n - 1) * 150
        d = ImageDraw.Draw(fr)
        num = chip(str(n), YEL, 60); paste(fr, num, 110, y, clamp(k * 3), sc)
        im = text_img(txt, 50, WHITE); paste(fr, im, 110 + 60 + im.width / 2, y, clamp(k * 3), sc * min(1, 700 / im.width))
        if lt > tt + 1.2: paste(fr, check_mark(80), 1025, y, 1, pop(lt, tt + 1.2)[1])
    # ilustración que cambia según el consejo
    cy = 1150
    if t1 <= lt < t2:  # frasco con billetes
        d = ImageDraw.Draw(fr)
        d.rounded_rectangle((380, 850, 700, 1350), 50, fill=(160, 210, 230), outline=WHITE, width=8)
        for i in range(int(clamp((lt - t1) / 1.5) * 6)):
            paste(fr, bill(200, rot=(i * 23) % 40 - 20), 540, 1280 - i * 70)
    elif t2 <= lt < t3:  # libreta escribiendo números
        d = ImageDraw.Draw(fr)
        d.rounded_rectangle((300, 820, 780, 1420), 20, fill=(250, 245, 220))
        for i in range(8): d.line((330, 900 + i * 62, 750, 900 + i * 62), fill=(170, 190, 230), width=3)
        prog = clamp((lt - t2) / 2.5)
        lines = ["Mamá  310 ...", "Trabajo 601 ...", "Vecino 315 ..."]
        for i, l in enumerate(lines):
            n = int(len(l) * clamp(prog * 3 - i))
            d.text((340, 900 + i * 124 - 50), l[:n], font=F(50, "Bold"), fill=(30, 40, 90))
        px = 340 + 30 * (int(lt * 10) % 10); py = 900 + int(prog * 3) * 124 - 60
        pen = Image.new("RGBA", (40, 240), (0, 0, 0, 0)); pdd = ImageDraw.Draw(pen)
        pdd.rectangle((8, 0, 32, 200), fill=YEL); pdd.polygon([(8, 200), (32, 200), (20, 238)], fill=(240, 200, 160))
        paste(fr, pen, px + 120, py, 1, 1, rot=-30)
    elif lt >= t3:  # celular descargando el mapa
        prog = clamp((lt - t3) / 2.6)
        def cont(dd, w, h):
            for i in range(8):
                dd.line((16, 60 + i * 60, w - 16, 30 + i * 70), fill=(200, 210, 230), width=6)
            dd.ellipse((w / 2 - 22, h / 2 - 60, w / 2 + 22, h / 2 - 16), fill=RED)
            dd.rounded_rectangle((40, h - 110, w - 40, h - 80), 14, fill=(60, 70, 90))
            dd.rounded_rectangle((40, h - 110, 40 + (w - 80) * prog, h - 80), 14, fill=GREEN)
        ph = phone_big(lt, "ok", 340, 620, cont)
        paste(fr, ph, 540, 1130)
        p = person(lt, 3, 1, 2, "bun", "happy", "stand", seed=4, scale=0.95)
        paste_base(fr, p, 180, 1500)
    return cam(fr, 1.0 + 0.04 * lt / L)

def b_pregunta(lt, L):  # ¿qué extrañarías primero?
    fr = Image.new("RGBA", (VW, VH), (12, 20, 46, 255))
    p = person(lt, 1, 2, 1, "short", "neutral", "stand", seed=1, scale=1.35)
    paste_base(fr, p, VW / 2, 1520)
    icons = [("CHAT", GREEN), ("MÚSICA", RED), ("MAPAS", CYAN), ("VIDEOS", YEL), ("PAGOS", (150, 90, 200))]
    for i, (txt, col) in enumerate(icons):
        a = lt * 0.9 + i * (2 * math.pi / len(icons))
        x = VW / 2 + math.cos(a) * 400; y = 650 + math.sin(a) * 200
        k, sc = pop(lt, 0.3 + i * 0.25)
        b = Image.new("RGBA", (240, 240), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
        bd.rounded_rectangle((0, 0, 239, 239), 54, fill=col)
        f = F(42, "ExtraBold"); bd.text((120 - f.getlength(txt) / 2, 96), txt, font=f, fill=WHITE)
        paste(fr, b, x, y, clamp(k * 3), sc * (0.9 + 0.1 * math.sin(a)))
    k, sc = pop(lt, 1.0)
    paste(fr, text_img("?", 260, YEL), VW / 2 + 230, 900 + 12 * math.sin(lt * 5), clamp(k * 3), sc)
    big_chip(fr, "¿QUÉ EXTRAÑARÍAS PRIMERO?", YEL, 54, 230, lt, 1.6)
    return cam(fr, 1.0 + 0.05 * lt / L)

def b_comenta(lt, L):  # "Déjalo en los comentarios." + despedida
    fr = space_bg(lt)
    k, sc = pop(lt, 0.0, 0.45)
    bub = Image.new("RGBA", (760, 380), (0, 0, 0, 0)); bd = ImageDraw.Draw(bub)
    bd.rounded_rectangle((0, 0, 759, 320), 60, fill=WHITE); bd.polygon([(120, 300), (260, 300), (110, 380)], fill=WHITE)
    for i in range(3):
        on = int(lt * 4) % 3 == i
        bd.ellipse((240 + i * 110, 120, 320 + i * 110, 200), fill=(40, 50, 80) if on else (170, 175, 190))
    paste(fr, bub, VW / 2, 520, clamp(k * 3), sc)
    big_chip(fr, "DÉJALO EN LOS COMENTARIOS", CYAN, 54, 860, lt, 0.2)
    hm = host(lt, max(0, 0.5 + 0.5 * math.sin(lt * 15)), "happy", wave=True, scale=0.9)
    paste(fr, hm, VW / 2, 1300)
    if lt > 1.6:
        big_chip(fr, "¿QUÉ PASARÍA SI...?", YEL, 64, 1560 - 120, lt, 1.6)
    return cam(fr, 1.0 + 0.05 * lt / L)

BEATS = [(0.0, b_seis), (ST[1] - 0.15, b_trabajos), (ST[2] - 0.15, b_pagos), (ST[3] - 0.15, b_rico),
         (ST[4] - 0.15, b_medianoche), (ST[6] - 0.15, b_notif), (ST[7] - 0.15, b_espana), (ST[8] - 0.15, b_14),
         (ST[9] - 0.15, b_compras), (ST[10] - 0.15, b_aplaza), (ST[11] - 0.15, b_aprendemos), (ST[12] - 0.15, b_tres),
         (ST[13] - 0.15, b_pregunta), (ST[14] - 0.15, b_comenta)]

SPEC = dict(out="Short07_tres_consejos_p7.mp4", voz=V + "voz_fran.wav", music=V + "music.wav", cta=V + "fran/cta.wav",
            segs=segs, dur=dur, sents=sents, beats=BEATS, title="3 COSAS PARA HOY SI CAE INTERNET", parte="PARTE 7 DE 7",
            hook=[("SIN INTERNET", WHITE, 110), ("EL EFECTIVO", YEL, 160), ("ES REY", RED, 190)], next_txt="VIDEO COMPLETO EN EL CANAL")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        SPEC["frames"] = [float(x) for x in sys.argv[1:]]
    render(SPEC)
