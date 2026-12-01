"""Video 02 GPS v2 — escenas 1 a 12."""
from kit_long import *
from kit_long import _glitch_fn

def walker(lt, x0, x1, t0, dur, by, **kw):
    k = ease_in_out(clamp((lt - t0) / dur))
    walking = t0 < lt < t0 + dur
    p = person(lt, walk=(lt * 9) if walking else None, **kw)
    if x1 < x0: p = p.transpose(Image.FLIP_LEFT_RIGHT)
    return p, x0 + (x1 - x0) * k

# 1 ---------------------------------------------------------------------------------------------
def gancho(lt, D, s):
    hora = s[1] + 2.0  # cuando dice "la hora"
    fr = city_day(lt, (255, 170, 110), (255, 220, 170), (90, 70, 110), (200, 170, 190))
    d = ImageDraw.Draw(fr)
    # reloj de la calle (banco) y pantallas que se dañan cuando dice "la hora"
    broke = lt > hora
    paste(fr, bank(0.9, bad=broke, t=lt), 1720, GND - 170)
    txt = "--:--" if broke and int(lt * 6) % 2 else ("06:00" if not broke else "88:88")
    paste(fr, digital(txt, 80, RED if broke else GREEN), 1720, 330)
    paste(fr, tower_cell(lt, ok=not broke, size=0.8), 120, GND - 220)
    # persona caminando con el mapa, el punto da vueltas
    p, x = walker(lt, -150, 330, 0.0, 2.4, GND + 10, skin=1, hair=2, shirt=1, hair_style="short",
                  mood="surprised" if lt > 2.2 else "neutral", pose="stand" if lt < 3.0 else "phone",
                  phone_state="error" if lt > 2.2 else "ok", seed=1, scale=0.85)
    paste_base(fr, p, x, GND + 10)
    # taxi que pasa y frena
    cx = 2200 - 1200 * ease_out(clamp((lt - 0.4) / 2.2))
    paste_base(fr, vehicle("taxi", lt).transpose(Image.FLIP_LEFT_RIGHT), cx, GND + 120)
    # celular gigante con el mapa loco
    lost = clamp((lt - 1.0) / 1.5)
    ph = phone_screen(lt, 300, 560, "map", map_content(lt, lost))
    paste(fr, ph, 1300, 430, 1, pop(lt, 0.2, 0.4)[1], rot=4 * math.sin(lt * 3))
    if lt > 1.6: paste(fr, bubble("BUSCANDO GPS...", 34, WHITE), 1300, 105, clamp((lt - 1.6) * 3))
    if broke:
        k, sc = pop(lt, hora, 0.45)
        paste(fr, clock_face(lt, 6, 0, 330, ring=True, spin=-8), 1300, 470, clamp(k * 3), sc)
        big_text(fr, "LA HORA", 190, RED, 680, 430, lt, hora + 0.1)
    # texto del gancho
    if lt < hora - 0.2:
        a = clamp((hora - 0.2 - lt) / 0.3)
        big_text(fr, "¿Y SI EL GPS", 110, WHITE, 680, 180, lt, 0.1)
        big_text(fr, "SE APAGA?", 150, YEL, 680, 320, lt, 0.35)
    ox, oy = shake(lt, 0.3, 0.5, 26)
    ox2, oy2 = shake(lt, hora, 0.6, 32)
    fr = cam(fr, 1.0 + 0.06 * lt / D, ox + ox2, oy + oy2)
    if 0.25 < lt < 0.55: fr = flash(fr, 230 * (1 - (lt - 0.25) / 0.3))
    if hora < lt < hora + 0.3: fr = flash(fr, 200 * (1 - (lt - hora) / 0.3), (255, 80, 80))
    return fr

# 2 ---------------------------------------------------------------------------------------------
SYS = [("GPS", (70, 140, 255)), ("GALILEO", (80, 200, 255)), ("GLONASS", (240, 80, 80)), ("BEIDOU", (250, 200, 50))]
def plantea(lt, D, s):
    fr = space_bg(lt)
    ex, ey = 960, 470
    paste(fr, globe(lt, 420, 0.7).convert("RGBA"), ex, ey)
    for i, (n, col) in enumerate(SYS):
        if lt < s[1] - 0.2 + i * 0.6: continue
        r = 300 + i * 34
        off_t = s[1] + 4.5 + i * 0.5  # se apagan uno por uno
        bad = lt > off_t
        ly, ld = layer(); ld.ellipse((ex - r, ey - r * 0.42, ex + r, ey + r * 0.42), outline=(col if not bad else (120, 50, 60)) + (150,), width=4); fr.alpha_composite(ly)
        for k in range(4):
            a = lt * (0.35 + i * 0.07) + k * 1.57 + i
            x = ex + r * math.cos(a); y = ey + r * 0.42 * math.sin(a)
            paste(fr, sat_mini(lt + k, 0.22, bad), x, y)
        chip_at(fr, n, RED if bad else col, 40, 360 + i * 400, 860 - 60, lt, s[1] + i * 0.6)
    # reloj de 24 horas
    if lt < s[3]:
        n = int(24 * ease_out(clamp((lt - 0.3) / 2.0)))
        paste(fr, digital(f"{n:02d} HORAS", 70, YEL), 330, 200, clamp(lt * 3))
    if s[2] <= lt < s[3]:
        p = person(lt, 3, 0, 4, "long", "neutral", "shrug", seed=4, scale=0.9)
        paste_base(fr, p, 1650, 900)
        chip_at(fr, "MUY POCO PROBABLE", WHITE, 46, 1650, 330, lt, s[2] + 0.3)
    if lt >= s[3]:
        ly, ld = layer(); ld.rectangle((0, 0, W, H), fill=(0, 0, 0, 120)); fr.alpha_composite(ly)
        k, sc = pop(lt, s[3], 0.3)
        st = chip("ESCENARIO HIPOTÉTICO", YEL, 90)
        paste(fr, st, 960, 380, clamp(k * 3), (2.2 - 1.2 * ease_out(k)) if k < 1 else 1, rot=-4)
        if lt > s[4]:
            chip_at(fr, "DATOS Y CASOS: REALES", GREEN, 50, 960, 580, lt, s[4] + 0.2)
            chip_at(fr, "HORA POR HORA: SIMULACIÓN", CYAN, 50, 960, 690, lt, s[4] + 2.6)
    ox, oy = shake(lt, s[3], 0.4, 20)
    return cam(fr, 1.02 + 0.04 * lt / D, ox, oy)

# 3 ---------------------------------------------------------------------------------------------
def como(lt, D, s):
    fr = space_bg(lt + 7)
    ex, ey = 520, 1180
    paste(fr, globe(lt, 1300, 0.8).convert("RGBA"), ex, ey)
    sats = []
    for k in range(6):
        a = math.radians(-160 + k * 25) + lt * 0.05
        x = ex + 980 * math.cos(a) + 200; y = ey + 980 * math.sin(a) * 0.95
        sats.append((x, y))
        paste(fr, sat_mini(lt + k, 0.32), x, y)
        if lt > s[2]:
            rings(fr, x, y, lt + k * 0.3, CYAN, 2, 120, 0.8, 4)
            paste(fr, clock_face(lt, 3, k * 10, 70, rim=CYAN), x + 70, y - 60, clamp((lt - s[2] - k * 0.15) * 3))
    if s[1] <= lt < s[3]:
        n = int(31 * ease_out(clamp((lt - s[1]) / 1.4)))
        big_text(fr, f"{n} SATÉLITES", 90, YEL, 1450, 520, lt, s[1], wob=False)
        km = int(20200 * ease_out(clamp((lt - s[1] - 1.2) / 1.6)))
        if lt > s[1] + 1.2: big_text(fr, f"{km:,} KM DE ALTURA".replace(",", "."), 64, CYAN, 1450, 640, lt, s[1] + 1.2, wob=False)
    if lt > s[2]: chip_at(fr, "RELOJES ATÓMICOS A BORDO", YEL, 42, 1450, 760 if lt < s[3] else 160, lt, s[2] + 0.4)
    if lt > s[3]:  # persona con el celular escuchando a varios satélites
        px, py = 760, 820
        p = person(lt, 2, 1, 2, "bun", "happy", "phone", phone_state="ok", seed=3, scale=0.85)
        paste_base(fr, p, px, py + 40)
        for k, (x, y) in enumerate(sats[1:5]):
            signal_lines(fr, (x, y), (px + 40, py - 260), lt + k * 0.2, [CYAN, GREEN, YEL, ORANGE][k], 3)
            if lt > s[3] + 1.5 + k * 0.3:
                paste(fr, chip(f"{0.067 + k * 0.004:.3f} s".replace(".", ","), WHITE, 28), (x + px) / 2, (y + py - 260) / 2)
    if lt > s[4]:
        k, sc = pop(lt, s[4], 0.45)
        paste(fr, clock_face(lt, 10, 10, 360, rim=YEL, spin=1), 1450, 470, clamp(k * 3), sc)
        big_text(fr, "UN RELOJ GIGANTE EN EL ESPACIO", 66, YEL, 1350, 780, lt, s[4] + 0.3)
    return cam(fr, 1.0 + 0.05 * lt / D)

# 4 ---------------------------------------------------------------------------------------------
def historia(lt, D, s):
    der = s[1] + 7.2  # "fue derribado"
    if lt < s[3]:
        fr = Image.new("RGBA", (W, H), (14, 26, 50, 255)); d = ImageDraw.Draw(fr)
        for i in range(14): d.line((i * 150, 0, i * 150, H), fill=(24, 40, 70), width=2)
        for i in range(8): d.line((0, i * 150, W, i * 150), fill=(24, 40, 70), width=2)
        if lt < s[1]:  # origen militar: antena de radar
            dish = Image.new("RGBA", (400, 400), (0, 0, 0, 0)); dd = ImageDraw.Draw(dish)
            dd.pieslice((40, 40, 360, 360), 200, 340, fill=(200, 205, 220)); dd.rectangle((190, 200, 210, 380), fill=(150, 160, 175))
            paste(fr, dish, 600, 520, 1, pop(lt, 0.1)[1], rot=10 * math.sin(lt))
            rings(fr, 600, 420, lt, GREEN, 3, 300, 0.6, 5)
            chip_at(fr, "SISTEMA MILITAR DE EE. UU.", GREEN, 48, 1300, 420, lt, 0.6)
        else:
            ly, ld = layer(); ld.rectangle((1150, 80, 1900, 760), fill=(240, 64, 64, 50)); ld.rectangle((1150, 80, 1900, 760), outline=(240, 64, 64, 200), width=5); fr.alpha_composite(ly)
            paste(fr, text_img("ESPACIO AÉREO SOVIÉTICO", 36, RED), 1520, 130)
            d = ImageDraw.Draw(fr)
            for x in range(80, 1150, 40): d.line((x, 620, x + 20, 620), fill=(150, 160, 185), width=4)
            paste(fr, text_img("Ruta prevista", 30, GREY), 260, 660)
            k = clamp((lt - s[1]) / 7.0)
            path = lambda q: (100 + 1300 * q, 620 - 420 * q * q)
            pts = [path(q * k) for q in [i / 30 for i in range(31)]]
            ImageDraw.Draw(fr).line(pts, fill=YEL, width=6)
            x, y = path(k)
            if lt < der:
                ang = math.degrees(math.atan2(-840 * k, 1300)) + 90
                paste(fr, plane(150, WHITE, ang), x, y)
            else:
                paste(fr, cross_mark(140), x, y, 1, pop(lt, der)[1])
                ly, ld = layer()
                for i in range(5):
                    q = clamp((lt - der) / 2) ; r = 40 + 80 * q + i * 10
                    ld.ellipse((x - r, y - r - 60 * q * i / 5, x + r, y + r - 60 * q * i / 5), fill=(90, 90, 100, int(110 * (1 - q))))
                fr.alpha_composite(ly)
            chip_at(fr, "1983 · KOREAN AIR · VUELO 007", WHITE, 44, 560, 160, lt, s[1] + 0.3)
            if lt > s[2]:
                ly, ld = layer(); ld.rectangle((0, 0, W, H), fill=(0, 0, 0, 120)); fr.alpha_composite(ly)
                n = int(269 * ease_out(clamp((lt - s[2]) / 1.4)))
                big_text(fr, f"{n} PERSONAS", 140, RED, 960, 460, lt, s[2], wob=False)
                paste(fr, text_img("murieron", 54, WHITE), 960, 580, clamp((lt - s[2]) * 2))
        fr = cam(fr, 1.0 + 0.05 * lt / D, *shake(lt, der, 0.4, 16))
        return fr
    # anuncio civil y año 2000
    fr = city_day(lt, (110, 170, 235), (190, 220, 250))
    d = ImageDraw.Draw(fr)
    if lt < s[4]:
        d.rounded_rectangle((760, 470, 1160, 860), 18, fill=(60, 70, 110))
        d.rectangle((840, 440, 1080, 480), fill=(40, 50, 90))
        sp = person(lt, 0, 4, 5, "short", "neutral", "wave", seed=2, scale=0.75, mouth=0.5 * max(0, math.sin(lt * 12)))
        fr.alpha_composite(sp.crop((0, 0, sp.width, int(sp.height * 0.55))), (int(960 - sp.width / 2), int(470 - sp.height * 0.55)))
        for k, x in enumerate((220, 420, 1480, 1700)):
            p = person(lt + k, k % 5, k, (k + 2) % 6, ["short", "long", "cap", "bun"][k], "happy" if lt > s[3] + 2.5 else "neutral",
                       "phone" if lt > s[3] + 2.5 else "stand", phone_state="ok", seed=k, scale=0.85)
            paste_base(fr, p, x, GND + 40)
        chip_at(fr, "EE. UU. ANUNCIA: GPS PARA USO CIVIL", GREEN, 52, 960, 260, lt, s[3] + 0.8)
    else:
        tt = lt - s[4]
        chip_at(fr, "AÑO 2000", YEL, 60, 960, 180, lt, s[4] + 0.1)
        err = 100 - 95 * ease_out(clamp((tt - 1.5) / 3.0))
        ph = phone_screen(lt, 340, 620, "map", None)
        def cont(dd, w, h):
            map_content(lt, 0)(dd, w, h)
            r = err * 1.2
            dd.ellipse((w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r), outline=(40, 110, 255), width=6)
        ph = phone_screen(lt, 340, 620, "map", cont)
        paste(fr, ph, 960, 520)
        big_text(fr, f"{int(err)} M", 120, YEL if err < 20 else RED, 1450, 460, lt, s[4] + 1.0, wob=False)
        paste(fr, text_img("de error", 44, WHITE), 1450, 560, clamp((tt - 1.0) * 3))
        p, x = walker(lt, -100, 450, s[4] + 2.5, 3.0, GND + 40, skin=2, hair=1, shirt=4, hair_style="long", mood="happy", pose="phone" if tt > 5.5 else "stand", phone_state="ok", seed=5, scale=0.9)
        paste_base(fr, p, x, GND + 40)
    return cam(fr, 1.0 + 0.04 * lt / D)

# 5 ---------------------------------------------------------------------------------------------
def bed(lt, wake_t, state):
    im = Image.new("RGBA", (1000, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 320, 960, 450), 30, fill=(70, 80, 130))
    d.rounded_rectangle((40, 250, 110, 520), 18, fill=(110, 80, 60)); d.rounded_rectangle((900, 320, 970, 520), 18, fill=(110, 80, 60))
    d.rounded_rectangle((110, 270, 320, 336), 26, fill=(235, 235, 245))
    up = clamp((lt - wake_t) / 0.8)
    if up < 1:
        p = person(lt, 1, 0, 1, "short", "neutral", "sleep", scale=0.9).rotate(80 * (1 - up), expand=True, resample=Image.BICUBIC)
        im.alpha_composite(p, (150 - int(40 * up), 170 - int(130 * up)))
    else:
        p = person(lt, 1, 0, 1, "short", "surprised" if state == "error" else "neutral", "phone", phone_state=state, scale=0.9, sitting=True)
        im.alpha_composite(p, (150, 20))
    d.rounded_rectangle((290, 340, 940, 430), 30, fill=(120, 140, 210))
    return im

def seis(lt, D, s):
    if lt < s[3]:
        fr = room((44, 52, 92), (80, 62, 50), win=(255, 190, 120))
        paste(fr, bed(lt, s[1] - 0.3, "ok" if lt < s[2] else "error"), 560, 600)
        d = ImageDraw.Draw(fr); d.rounded_rectangle((1060, 560, 1260, 790), 10, fill=(110, 80, 60))
        paste(fr, clock_face(lt, 6, 0, 150, ring=lt < s[1]), 1160, 470)
        if lt < s[1]: big_text(fr, "6:00 A. M.", 90, YEL, 1460, 680, lt, 0.1)
        if s[1] <= lt < s[2]: chip_at(fr, "TODO NORMAL", GREEN, 50, 1470, 680, lt, s[1] + 0.3)
        if lt >= s[2]:
            lost = clamp((lt - s[2]) / 1.5)
            paste(fr, phone_screen(lt, 330, 620, "map", map_content(lt, lost)), 1470, 480, 1, pop(lt, s[2])[1])
            chip_at(fr, "¿DÓNDE ESTOY?", RED, 46, 1470, 110, lt, s[2] + 1.6)
        return cam(fr, 1.0 + 0.05 * lt / D)
    fr = city_day(lt, (255, 180, 120), (255, 225, 180), (90, 80, 120), (210, 180, 190))
    # taxi que da vueltas a la cuadra; pasajero esperando
    k = (lt - s[3]) / 3.2
    cx = -300 + ((k % 1.0) * 2500)
    flip = int(k) % 2 == 1
    v = vehicle("taxi", lt)
    paste_base(fr, v.transpose(Image.FLIP_LEFT_RIGHT) if flip else v, (2200 - cx) if flip else cx, GND + 120)
    p = person(lt, 1, 0, 1, "short", "angry" if lt > s[3] + 2 else "neutral", "phone", phone_state="error", seed=1, scale=1.0, head_shake=0.8 if lt > s[3] + 2.5 else 0)
    paste_base(fr, p, 1500, GND + 20)
    chip_at(fr, "CONDUCTOR: “NO TE ENCUENTRO”", RED, 44, 900, 160, lt, s[3] + 0.6)
    if lt > s[4]:
        ly, ld = layer(); ld.rectangle((0, 0, W, H), fill=(0, 0, 0, int(140 * clamp((lt - s[4]) / 0.6)))); fr.alpha_composite(ly)
        big_text(fr, "...Y ESTO APENAS EMPIEZA", 96, YEL, 960, 460, lt, s[4] + 0.3)
    return cam(fr, 1.0 + 0.05 * lt / D)

# 6 ---------------------------------------------------------------------------------------------
def reparto(lt, D, s):
    if lt < s[3]:
        fr = city_day(lt, (130, 185, 240), (205, 228, 250))
        if lt < s[2]:
            # repartidor, camión y bus perdidos (van y vuelven)
            for k, (kind, y, sp) in enumerate([("moto", GND + 110, 260), ("camion", GND + 140, 200), ("bus", GND + 130, 170)]):
                t0 = s[1] + k * 1.2
                if lt < t0: continue
                tt = lt - t0
                x = -400 + sp * tt * 2.2
                back = tt > 2.6
                if back: x = -400 + sp * 2.6 * 2.2 - sp * (tt - 2.6) * 2.2
                v = vehicle(kind, lt)
                if back: v = v.transpose(Image.FLIP_LEFT_RIGHT)
                paste_base(fr, v, x + k * 120, y - k * 20)
                if tt > 1.6: paste(fr, bubble("?", 50, WHITE, RED), x + k * 120, y - 340 - k * 20, clamp((tt - 1.6) * 3))
            chip_at(fr, "REPARTIDORES · CAMIONES · BUSES: PERDIDOS", RED, 44, 960, 170, lt, s[1] + 0.8)
        else:
            # ambulancia y bomberos atascados
            tt = lt - s[2]
            x = -500 + 900 * ease_out(clamp(tt / 1.5)) + 40 * math.sin(lt * 2)
            paste_base(fr, vehicle("ambulancia", lt, siren=True), x, GND + 130)
            paste_base(fr, vehicle("bomberos", lt, siren=True), x + 650, GND + 130)
            ly, ld = layer()
            if int(lt * 6) % 2: ld.rectangle((0, 0, W, H), fill=(255, 40, 40, 26))
            else: ld.rectangle((0, 0, W, H), fill=(40, 80, 255, 26))
            fr.alpha_composite(ly)
            m = int(tt * 10)
            paste(fr, digital(f"00:{m:02d}", 70, RED), 1650, 190)
            chip_at(fr, "CADA MINUTO CUENTA", RED, 56, 900, 190, lt, s[2] + 0.8)
        return cam(fr, 1.0 + 0.04 * lt / D)
    fr = Image.new("RGBA", (W, H), (12, 20, 46, 255))
    tt = lt - s[3]
    chip_at(fr, "ESTUDIO PARA EL GOBIERNO DEL REINO UNIDO", YEL, 42, 960, 140, lt, s[3] + 0.1)
    # dona que se llena hasta 87,6 %
    v = 87.6 * ease_out(clamp((tt - 0.6) / 2.4))
    ly, ld = layer()
    ld.ellipse((300, 260, 840, 800), fill=(40, 50, 80))
    ld.pieslice((300, 260, 840, 800), -90, -90 + 360 * v / 100, fill=YEL)
    ld.ellipse((430, 390, 710, 670), fill=(12, 20, 46))
    fr.alpha_composite(ly)
    paste(fr, text_img(f"{v:.1f} %".replace(".", ","), 84, YEL), 570, 530)
    paste(fr, text_img("de las pérdidas de 7 días sin GPS", 38, WHITE), 570, 860)
    items = [("EMERGENCIAS", "ambulancia"), ("TRANSPORTE MARÍTIMO", None), ("CARRETERAS", "camion")]
    for i, (n, kind) in enumerate(items):
        t0 = s[3] + 3.0 + i * 1.6
        if lt < t0: continue
        k, sc = pop(lt, t0)
        y = 320 + i * 190
        paste(fr, chip(n, RED, 46, WHITE), 1180 + chip(n, RED, 46).width / 2, y, clamp(k * 3), sc)
        if kind:
            ic = vehicle(kind, lt); paste(fr, ic, 1700, y, clamp(k * 3), 0.32)
        else:
            sh = Image.new("RGBA", (300, 120), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
            sd.polygon([(0, 40), (300, 40), (260, 110), (30, 110)], fill=(220, 60, 60)); sd.rectangle((180, 0, 230, 40), fill=WHITE)
            paste(fr, sh, 1700, y, clamp(k * 3), 0.6)
    return cam(fr, 1.0 + 0.04 * lt / D)

# 7 ---------------------------------------------------------------------------------------------
def hora(lt, D, s):
    fr = Image.new("RGBA", (W, H), (12, 20, 46, 255))
    if lt < s[2]:
        # mapa arrugado que sale volando, reloj gigante entra
        if lt < s[1] + 0.2:
            ph = phone_screen(lt, 320, 600, "map", map_content(lt, 0.3))
            paste(fr, ph, 960, 470, 1, 1)
            chip_at(fr, "NO ES EL MAPA", WHITE, 56, 960, 120, lt, 0.4)
        else:
            tt = lt - s[1] - 0.2
            ph = phone_screen(lt, 320, 600, "map", map_content(lt, 0.3))
            paste(fr, ph, 960 - 1400 * tt, 470 - 300 * tt, 1, max(0.2, 1 - tt), rot=tt * 400)
            k, sc = pop(lt, s[1] + 0.2, 0.45)
            paste(fr, clock_face(lt, 10, 10, 460, rim=YEL, spin=2), 960, 480, clamp(k * 3), sc)
            big_text(fr, "ES EL RELOJ", 120, YEL, 960, 860, lt, s[1] + 0.3)
        return cam(fr, 1.0 + 0.05 * lt / D, *shake(lt, s[1] + 0.2, 0.4, 22))
    if lt < s[3]:
        fr = city_day(lt, (20, 30, 70), (60, 70, 120), (40, 50, 90), (60, 70, 110))
        sx, sy = 960, 130
        paste(fr, sat_mini(lt, 0.45), sx, sy)
        nodes = [(330, "ANTENAS", tower_cell(lt, True, 0.75)), (960, "REDES ELÉCTRICAS", pylon(0.75)), (1590, "BANCOS", bank(0.8))]
        for i, (x, n, im) in enumerate(nodes):
            t0 = s[2] + 0.4 + i * 1.6
            if lt < t0: continue
            k, sc = pop(lt, t0)
            paste_base(fr, im, x, GND + 10)
            signal_lines(fr, (sx, sy + 60), (x, GND - im.height + 20), lt + i * 0.3, CYAN, 4)
            paste(fr, clock_face(lt, 10, 10 + int(lt) % 2, 110, rim=CYAN), x + 150, GND - im.height + 60, clamp(k * 3), sc)
            paste(fr, chip(n, CYAN, 36), x, GND + 70, clamp(k * 3))
        chip_at(fr, "SINCRONIZADOS EN MILLONÉSIMAS DE SEGUNDO", YEL, 44, 960, 330, lt, s[2] + 5.5)
        return cam(fr, 1.0 + 0.04 * lt / D)
    # 1 millonésima = 300 metros
    tt = lt - s[3]
    d = ImageDraw.Draw(fr)
    d.rectangle((0, 700, W, H), fill=(40, 70, 50))
    d.rectangle((150, 690, 1770, 710), fill=WHITE)
    for i in range(7):
        x = 150 + i * 270; d.line((x, 670, x, 730), fill=WHITE, width=6)
        paste(fr, text_img(f"{i * 50} m", 30, WHITE), x, 760)
    k = clamp((tt - 1.0) / 2.0)
    ly, ld = layer(); ld.line((150, 640, 150 + 1620 * k, 640), fill=(120, 240, 255, 255), width=14); fr.alpha_composite(ly)
    paste(fr, text_img("1 MILLONÉSIMA DE SEGUNDO", 64, CYAN), 960, 170, clamp(tt * 3))
    p1 = person(lt, 1, 2, 1, "short", "happy", "stand", seed=1, scale=0.75); paste_base(fr, p1, 150, 690)
    p2 = person(lt, 3, 0, 4, "long", "surprised" if k > 0.95 else "neutral", "wave" if k > 0.95 else "stand", seed=4, scale=0.75); paste_base(fr, p2, 1770, 690)
    if tt > 3.4:
        big_text(fr, "= 300 METROS DE ERROR", 96, RED, 960, 320, lt, s[3] + 3.4)
    return cam(fr, 1.0 + 0.04 * lt / D, *shake(lt, s[3] + 3.4, 0.35, 16))

# 8 ---------------------------------------------------------------------------------------------
def control_room(lt, alarm=False):
    fr = Image.new("RGBA", (W, H), (20, 26, 48, 255)); d = ImageDraw.Draw(fr)
    for i in range(4):
        x = 140 + i * 430
        d.rounded_rectangle((x, 120, x + 380, 380), 14, fill=(10, 16, 30), outline=(70, 90, 140), width=6)
        for k in range(5):
            y = 160 + k * 40
            col = RED if alarm and (int(lt * 4) + i + k) % 3 == 0 else GREEN
            d.rectangle((x + 30, y, x + 30 + 60 + ((i * 37 + k * 53) % 260), y + 18), fill=col)
    d.rectangle((0, 760, W, H), fill=(34, 40, 62))
    d.rounded_rectangle((100, 640, 1820, 780), 20, fill=(50, 60, 96))
    return fr

def caso2016(lt, D, s):
    if lt < s[2]:
        fr = space_bg(lt)
        k, sc = pop(lt, 0.1, 0.4)
        hm = host(lt, max(0, 0.5 + 0.5 * math.sin(lt * 14)), "surprised", scale=0.95, point=True)
        paste(fr, hm, 600, 560, 1, sc)
        big_text(fr, "¿YA PASÓ?", 120, WHITE, 1300, 400, lt, 0.2)
        if lt > s[1]:
            k2, sc2 = pop(lt, s[1], 0.3)
            paste(fr, chip("SÍ", RED, 140, WHITE), 1300, 640, clamp(k2 * 3), (2 - ease_out(k2)) if k2 < 1 else 1, rot=-6)
        return cam(fr, 1.0 + 0.05 * lt / D, *shake(lt, s[1], 0.3, 18))
    if lt < s[3]:
        fr = control_room(lt)
        tt = lt - s[2]
        for k, x in enumerate((420, 1000, 1500)):
            p = person(lt + k, k + 1, k, 2 + k, ["short", "bun", "cap"][k], "neutral", "stand", seed=k, scale=0.85, coat=True)
            fr.alpha_composite(p.crop((0, 0, p.width, int(p.height * 0.7))), (int(x - p.width / 2), int(700 - p.height * 0.7)))
        d = ImageDraw.Draw(fr); d.rounded_rectangle((100, 640, 1820, 780), 20, fill=(50, 60, 96))
        # satélite viejo que se retira
        sx = 960 + 160 * tt; sy = 250 - 40 * tt
        paste(fr, sat_mini(lt, 0.4, rot=tt * 20), sx, sy, max(0, 1 - tt / 6))
        paste(fr, chip("SVN 23", WHITE, 34), sx, sy - 90, max(0, 1 - tt / 6))
        # barra de carga del software con un bicho
        prog = clamp((tt - 2.5) / 4)
        d.rounded_rectangle((560, 470, 1360, 530), 20, fill=(10, 16, 30), outline=WHITE, width=4)
        d.rounded_rectangle((566, 476, 566 + 788 * prog, 524), 16, fill=YEL)
        paste(fr, text_img("Cargando software...", 34, WHITE), 960, 440)
        if prog > 0.6:
            bug = Image.new("RGBA", (120, 120), (0, 0, 0, 0)); bd = ImageDraw.Draw(bug)
            bd.ellipse((20, 20, 100, 100), fill=RED)
            for a in range(6): bd.line((60, 60, 60 + 55 * math.cos(a), 60 + 55 * math.sin(a)), fill=RED, width=8)
            paste(fr, bug, 566 + 788 * prog, 500, 1, pop(lt, s[2] + 2.5 + 2.4)[1])
            chip_at(fr, "UN ERROR", RED, 50, 960, 590, lt, s[2] + 5.0)
        chip_at(fr, "26 DE ENERO DE 2016", YEL, 44, 1600, 440, lt, s[2] + 0.5)
        return cam(fr, 1.0 + 0.04 * lt / D)
    if lt < s[4]:
        fr = space_bg(lt + 3)
        tt = lt - s[3]
        for i in range(15):
            x = 260 + (i % 5) * 350; y = 220 + (i // 5) * 190
            bad = tt > 0.4 + i * 0.12
            paste(fr, sat_mini(lt + i, 0.3, bad), x, y)
            if bad: paste(fr, clock_face(lt, 3, 0, 60, rim=RED, spin=4), x + 90, y - 40)
        n = int(13 * ease_out(clamp((tt - 1.0) / 1.4)))
        big_text(fr, f"+{n} MILLONÉSIMAS DE SEGUNDO", 80, RED, 960, 860 - 40, lt, s[3] + 1.0, wob=False)
        return cam(fr, 1.0 + 0.04 * lt / D)
    fr = control_room(lt, alarm=True)
    tt = lt - s[4]
    # radio con estática y operador desesperado
    rad = Image.new("RGBA", (380, 260), (0, 0, 0, 0)); rd = ImageDraw.Draw(rad)
    rd.rounded_rectangle((0, 40, 379, 259), 30, fill=(150, 90, 60)); rd.line((60, 40, 120, 0), fill=(60, 60, 60), width=8)
    rd.ellipse((30, 80, 190, 240), fill=(70, 50, 40))
    rg = random.Random(int(lt * 15))
    for _ in range(40): rd.point((rg.randint(40, 180), rg.randint(90, 230)), fill=WHITE)
    rd.rounded_rectangle((220, 100, 350, 160), 10, fill=(10, 30, 20) if int(lt * 5) % 2 else (60, 20, 20))
    paste(fr, rad, 460, 560, 1, 1 + 0.03 * math.sin(lt * 40))
    chip_at(fr, "RADIO DIGITAL BBC: FALLAS", RED, 44, 460, 380, lt, s[4] + 0.6)
    op = person(lt, 0, 1, 1, "short", "angry" if tt > 3 else "surprised", "arms_up", seed=3, scale=0.95, head_shake=0.7 if tt > 4 else 0)
    fr.alpha_composite(op.crop((0, 0, op.width, int(op.height * 0.72))), (int(1350 - op.width / 2), int(720 - op.height * 0.72)))
    d = ImageDraw.Draw(fr); d.rounded_rectangle((100, 640, 1820, 780), 20, fill=(50, 60, 96))
    if tt > 3.5:
        paste(fr, clock_face(lt, 0, 0, 160, rim=YEL, spin=40), 1700, 470, 1, pop(lt, s[4] + 3.5)[1])
        chip_at(fr, "CERCA DE 12 HORAS DE ALARMAS", YEL, 44, 1350, 160, lt, s[4] + 4.0)
    ly, ld = layer()
    if int(lt * 3) % 2: ld.rectangle((0, 0, W, H), outline=(240, 64, 64, 200), width=20)
    fr.alpha_composite(ly)
    return cam(fr, 1.0 + 0.04 * lt / D)

# 9 ---------------------------------------------------------------------------------------------
def aeropuerto(lt, top=(110, 170, 235), bot=(200, 225, 250)):
    fr = grad(top, bot); d = ImageDraw.Draw(fr)
    d.rectangle((0, 700, W, H), fill=(60, 70, 60))
    d.polygon([(860, 700), (1060, 700), (1500, H), (420, H)], fill=(50, 52, 60))
    for i in range(6):
        y = 720 + i * 60; w = 6 + i * 3
        d.rectangle((958 - w / 2 + (i * 10) * 0, y, 962 + w / 2, y + 30), fill=WHITE)
    d.rectangle((1600, 330, 1660, 700), fill=(200, 205, 215)); d.polygon([(1560, 330), (1700, 330), (1680, 250), (1580, 250)], fill=(120, 170, 220))
    return fr

def aviones(lt, D, s):
    if lt < s[4]:
        fr = aeropuerto(lt)
        k = clamp(lt / 9.0)
        px = 300 + 660 * k; py = 200 + 420 * k
        sc = 0.45 + 0.6 * k
        paste(fr, plane_side(lt, sc), px, py, 1, 1, rot=-12)
        if lt > s[2]:
            chip_at(fr, "LOS AVIONES NO SE CAEN SIN GPS", GREEN, 46, 640, 150, lt, s[2] + 0.2)
        if lt > s[3]:
            ly, ld = layer()
            for i in range(10):
                q = i / 10
                ld.ellipse((300 + 660 * q - 8, 200 + 420 * q - 8, 300 + 660 * q + 8, 200 + 420 * q + 8), fill=(255, 210, 60, 230))
            fr.alpha_composite(ly)
            chip_at(fr, "MUCHOS ATERRIZAJES SE GUÍAN CON GPS", YEL, 42, 1250, 260, lt, s[3] + 0.3)
        return cam(fr, 1.0 + 0.05 * lt / D)
    # Finnair Helsinki - Tartu
    fr = Image.new("RGBA", (W, H), (20, 50, 90, 255)); d = ImageDraw.Draw(fr)
    d.polygon([(0, 0), (900, 0), (980, 220), (820, 380), (0, 420)], fill=(60, 110, 80))  # Finlandia (esquemático)
    d.polygon([(700, 640), (1300, 600), (1420, 900), (760, 980)], fill=(60, 110, 80))  # Estonia
    for (x, y, n) in ((640, 330, "HELSINKI"), (1150, 820, "TARTU")):
        d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=YEL); paste(fr, text_img(n, 36, WHITE), x, y - 50)
    tt = lt - s[4]
    rings(fr, 1500, 500, lt, RED, 4, 420, 0.5, 8)
    paste(fr, text_img("INTERFERENCIA GPS", 40, RED), 1550, 180)
    k = clamp(tt / 4.0)
    x = 640 + (1150 - 640) * k; y = 330 + (820 - 330) * k
    ImageDraw.Draw(fr).line((640, 330, x, y), fill=WHITE, width=6)
    paste(fr, plane(120, WHITE, 135), x + 20 * math.sin(lt * 9) * k, y)
    if tt > 4.5:
        ImageDraw.Draw(fr).line((640, 330, 1150, 820), fill=RED, width=14)
        chip_at(fr, "FINNAIR: VUELOS SUSPENDIDOS 1 MES", RED, 50, 960, 120, lt, s[4] + 4.5)
    # pasajeros con la pantalla de cancelado
    if tt > 6.5:
        d = ImageDraw.Draw(fr)
        d.rounded_rectangle((120, 520, 620, 700), 16, fill=(10, 14, 24))
        f = F(46, "ExtraBold"); d.text((150, 545), "TARTU", font=f, fill=WHITE); d.text((150, 615), "CANCELADO", font=f, fill=RED)
        for k2, x2 in enumerate((180, 420)):
            p = person(lt + k2, k2 + 1, k2 * 2, k2 + 3, ["cap", "long"][k2], "sad", "shrug", seed=k2, scale=0.6)
            paste_base(fr, p, x2, 1040)
    chip_at(fr, "2024", YEL, 50, 1760, 260, lt, s[4] + 0.3)
    return cam(fr, 1.0 + 0.04 * lt / D)

# 10 ---------------------------------------------------------------------------------------------
def spoofing(lt, D, s):
    if lt < s[2]:
        fr = Image.new("RGBA", (W, H), (14, 22, 44, 255)); d = ImageDraw.Draw(fr)
        for i in range(14): d.line((i * 150, 0, i * 150, H), fill=(26, 40, 70), width=2)
        for i in range(8): d.line((0, i * 150, W, i * 150), fill=(26, 40, 70), width=2)
        x = 300 + 120 * lt; y = 520
        paste(fr, plane(140, WHITE, 90), x, y)
        paste(fr, text_img("posición real", 30, GREEN), x, y + 100)
        if lt > 1.0:
            gx = x + 300 + 120 * math.sin(lt * 2); gy = y - 200 - 60 * math.cos(lt * 3)
            paste(fr, plane(140, (255, 120, 120), 60), gx, gy, 0.75)
            paste(fr, text_img("lo que cree el GPS", 30, RED), gx, gy - 100)
            ImageDraw.Draw(fr).line((x, y, gx, gy), fill=RED, width=4)
            rings(fr, 1600, 300, lt, RED, 3, 260, 0.7, 6)
        if lt > s[1]:
            big_text(fr, "SPOOFING", 170, RED, 960, 860 - 40, lt, s[1])
        fr = cam(fr, 1.0 + 0.05 * lt / D)
        if s[1] <= lt < s[1] + 0.5: fr = _glitch_fn(fr.convert("RGB"), 0.8, int(lt * 30)).convert("RGBA")
        return fr
    if lt < s[3]:
        fr = Image.new("RGBA", (W, H), (14, 22, 44, 255))
        paste(fr, globe(lt, 800, 0.6).convert("RGBA"), 960, 560)
        tt = lt - s[2]
        rg = random.Random(5)
        for i in range(40):
            if tt < i * 0.08: continue
            a = rg.uniform(0, 6.28); r = rg.uniform(150, 380)
            x = 960 + r * math.cos(a + lt * 0.1); y = 560 + r * 0.8 * math.sin(a + lt * 0.1)
            bad = rg.random() < 0.6
            paste(fr, plane(46, (255, 110, 110) if bad else WHITE, math.degrees(a) + 90), x, y)
        n = int(1500 * ease_out(clamp((tt - 1) / 2.5)))
        big_text(fr, f"{n:,} VUELOS AL DÍA".replace(",", "."), 90, RED, 960, 120, lt, s[2] + 1.0, wob=False)
        chip_at(fr, "OPSGROUP · AGOSTO DE 2024", YEL, 40, 400, 900, lt, s[2] + 0.4)
        chip_at(fr, "SEÑALES FALSAS", RED, 40, 1500, 900, lt, s[2] + 3.0)
        return cam(fr, 1.0 + 0.04 * lt / D)
    # cabina: el reloj corre hacia atrás
    fr = grad((60, 120, 200), (150, 200, 240)); d = ImageDraw.Draw(fr)
    ly, ld = layer(); ld.polygon([(0, 0), (W, 0), (W, 160), (1500, 520), (420, 520), (0, 160)], fill=(30, 34, 46, 255)); fr.alpha_composite(ly)
    d = ImageDraw.Draw(fr); d.rectangle((0, 520, W, H), fill=(40, 44, 58))
    pil = person(lt, 2, 0, 5, "short", "surprised", "stand", seed=2, scale=1.0, head_shake=0.4)
    fr.alpha_composite(pil.crop((0, 0, pil.width, int(pil.height * 0.6))), (int(560 - pil.width / 2), int(700 - pil.height * 0.6)))
    d = ImageDraw.Draw(fr); d.rounded_rectangle((200, 620, 1720, 900), 30, fill=(30, 34, 46))
    paste(fr, clock_face(lt, 3, 0, 260, rim=RED, spin=-30), 1250, 640)
    chip_at(fr, "EL RELOJ CORRE HACIA ATRÁS", RED, 50, 1250, 290, lt, s[3] + 0.6)
    return cam(fr, 1.0 + 0.05 * (lt - s[3]) / max(1, D - s[3]))

# 11 ---------------------------------------------------------------------------------------------
def barcos(lt, D, s):
    fr = grad((120, 180, 235), (190, 220, 245)); d = ImageDraw.Draw(fr)
    d.rectangle((0, 620, W, H), fill=(30, 90, 150))
    for i in range(12):
        y = 650 + i * 36
        d.line([(x, y + 8 * math.sin(x * 0.02 + lt * 2 + i)) for x in range(0, W + 20, 20)], fill=(60, 130, 190), width=4)
    slow = lt > s[3]
    # puerto con grúa
    d.rectangle((1380, 560, W, 640), fill=(90, 90, 100))
    d.rectangle((1600, 160, 1630, 560), fill=YEL); d.rectangle((1400, 160, 1900, 190), fill=YEL)
    hx = 1500 + 200 * math.sin(lt * (0.6 if not slow else 0.25)); hy = 330 + 60 * math.sin(lt * 0.9)
    d.line((hx, 190, hx, hy), fill=(40, 40, 40), width=6)
    d.rectangle((hx - 60, hy, hx + 60, hy + 60), fill=[RED, CYAN, GREEN][int(lt / 3) % 3])
    if lt > s[2]: chip_at(fr, "GRÚAS Y CONTENEDORES CON GPS", YEL, 40, 1420, 240, lt, s[2] + 0.3, t1=s[3])
    # barco que avanza (más lento al final)
    bx = -200 + (130 if not slow else 30) * lt + (0 if not slow else 100 * s[3])
    ship = Image.new("RGBA", (760, 300), (0, 0, 0, 0)); sd = ImageDraw.Draw(ship)
    sd.polygon([(0, 170), (760, 170), (690, 300), (60, 300)], fill=(200, 60, 60))
    for i in range(6):
        for j in range(2):
            sd.rectangle((70 + i * 90, 100 - j * 60, 150 + i * 90, 160 - j * 60), fill=[CYAN, YEL, GREEN, RED, ORANGE, WHITE][(i + j) % 6])
    sd.rectangle((620, 40, 700, 170), fill=WHITE)
    paste(fr, ship, bx, 610 + 8 * math.sin(lt * 1.5))
    if lt > s[1] and not slow: chip_at(fr, "MILES DE BARCOS NAVEGAN CON GPS", CYAN, 44, 640, 210, lt, s[1] + 0.3)
    if slow:
        tt = lt - s[3]
        cap = person(lt, 4, 0, 5, "cap", "neutral", "stand", seed=6, scale=0.9)
        paste_base(fr, cap, 360, 1000)
        mp = Image.new("RGBA", (360, 260), (0, 0, 0, 0)); md = ImageDraw.Draw(mp)
        md.rounded_rectangle((0, 0, 359, 259), 10, fill=(240, 225, 180))
        md.line([(30, 200), (120, 120), (200, 150), (320, 60)], fill=RED, width=6)
        paste(fr, mp, 640, 820, 1, pop(lt, s[3] + 0.5)[1], rot=-6)
        chip_at(fr, "CARTAS DE PAPEL", WHITE, 40, 640, 650, lt, s[3] + 0.8)
        for i, (n, col) in enumerate([("MÁS DEMORAS", RED), ("MÁS COSTOS", RED), ("MÁS RIESGO", RED)]):
            chip_at(fr, n, col, 46, 1150 + i * 0, 260 + i * 100, lt, s[3] + 4.0 + i * 1.0)
    return cam(fr, 1.0 + 0.04 * lt / D)

# 12 ---------------------------------------------------------------------------------------------
def mediodia(lt, D, s):
    fr = city_day(lt, (100, 170, 240), (200, 228, 252))
    d = ImageDraw.Draw(fr)
    d.ellipse((1650, 60, 1800, 210), fill=(255, 230, 120))
    if lt < s[3]:
        # antena con batería de respaldo que se gasta
        tw = tower_cell(lt, ok=lt < s[2] + 3, size=1.0)
        paste_base(fr, tw, 400, GND)
        lvl = 1 - clamp((lt - s[1]) / 10)
        d = ImageDraw.Draw(fr)
        d.rounded_rectangle((560, 520, 660, 760), 14, outline=WHITE, width=8); d.rectangle((590, 500, 630, 520), fill=WHITE)
        d.rectangle((572, 748 - 216 * lvl, 648, 748), fill=GREEN if lvl > 0.4 else (YEL if lvl > 0.2 else RED))
        chip_at(fr, "RELOJ DE RESPALDO", YEL, 40, 610, 450, lt, s[1] + 0.4)
        if lt > s[2]:
            items = ["LLAMADAS QUE SE CORTAN", "DATOS MÁS LENTOS", "ANTENAS QUE FALLAN"]
            for i, n in enumerate(items):
                chip_at(fr, n, RED, 42, 1300, 220 + i * 90, lt, s[2] + 1.2 + i * 1.4)
            for k, x in enumerate((1000, 1250, 1500)):
                st = "ok" if lt < s[2] + 1.0 + k * 0.8 else "error"
                p = person(lt + k, k + 1, k, k + 2, ["short", "long", "bun"][k], "surprised" if st == "error" else "neutral", "phone", phone_state=st, seed=k, scale=0.85)
                paste_base(fr, p, x, GND + 40)
        return cam(fr, 1.0 + 0.04 * lt / D)
    # red eléctrica y bancos
    tt = lt - s[3]
    for i, x in enumerate((220, 640)):
        paste_base(fr, pylon(0.9), x, GND)
    ImageDraw.Draw(fr).line((220, 420, 640, 420), fill=(30, 30, 36), width=5)
    paste_base(fr, bank(1.1, bad=tt > 2, t=lt), 1350, GND)
    atm = Image.new("RGBA", (200, 320), (0, 0, 0, 0)); ad = ImageDraw.Draw(atm)
    ad.rounded_rectangle((0, 0, 199, 319), 16, fill=(90, 100, 130)); ad.rectangle((30, 40, 170, 140), fill=(90, 20, 26) if tt > 3 else (20, 60, 40))
    paste_base(fr, atm, 1700, GND)
    if tt > 3:
        p = person(lt, 2, 3, 0, "short", "angry", "shrug", seed=8, scale=0.85); paste_base(fr, p, 1700 - 200, GND + 40)
    chip_at(fr, "TIENEN RESPALDOS...", GREEN, 46, 960, 140, lt, s[3] + 0.3, t1=s[3] + 4.0)
    chip_at(fr, "...PENSADOS PARA UN GPS QUE SIEMPRE ESTÁ", RED, 46, 960, 140, lt, s[3] + 4.3)
    return cam(fr, 1.0 + 0.04 * lt / D)

SCENES_A = {
    "gancho": (gancho, dict(first=True, glitch=[(5.9 + 2.0, 6.3 + 2.0, 0.9)], mood="surprised")),
    "plantea": (plantea, dict()),
    "como": (como, dict(src="GPS.gov (segmento espacial)", mood="happy")),
    "historia": (historia, dict(src="Historia del GPS (GPS.gov; Departamento de Estado de EE. UU.)")),
    "seis": (seis, dict(chip="6:00 A. M.")),
    "reparto": (reparto, dict(chip="7:00 A. M.", src="London Economics para el gobierno del Reino Unido (2023)")),
    "hora": (hora, dict()),
    "caso2016": (caso2016, dict(chip="CASO REAL · 2016", src="Inside GNSS; The Register; BBC (febrero de 2016)")),
    "aviones": (aviones, dict(chip="8:00 A. M.", src="Finnair (abril de 2024)")),
    "spoofing": (spoofing, dict(src="OPSGROUP, GPS Spoofing Workgroup 2024 (datos SkAI / ZHAW)")),
    "barcos": (barcos, dict(chip="10:00 A. M.")),
    "mediodia": (mediodia, dict(chip="12:00 M.")),
}
