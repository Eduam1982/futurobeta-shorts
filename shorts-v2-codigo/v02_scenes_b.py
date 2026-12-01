"""Video 02 GPS v2 — escenas 13 a 23 + registro."""
from v02_scenes_a import *

# 13 ---------------------------------------------------------------------------------------------
def drone(lt, wob=0.0):
    im = Image.new("RGBA", (300, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((100, 60, 200, 110), 18, fill=(60, 66, 80))
    for x in (40, 260):
        d.line((150, 85, x, 50), fill=(60, 66, 80), width=10)
        r = 50 * abs(math.sin(lt * 30)); d.ellipse((x - r, 40, x + r, 60), fill=(200, 205, 215))
    d.line((150, 110, 150, 140), fill=(60, 66, 80), width=4)
    d.rectangle((115, 140, 185, 195), fill=(240, 150, 60))
    return im.rotate(wob, Image.BILINEAR, expand=True)

def tarde(lt, D, s):
    if lt < s[2]:
        fr = city_day(lt, (255, 200, 120), (255, 230, 190), (100, 90, 120), (220, 190, 190))
        v = vehicle("taxi", lt, col=(70, 140, 220))
        x = -300 + 260 * lt
        paste_base(fr, v, x % 2300 - 200, GND + 120)
        paste(fr, bubble("RECALCULANDO...", 34, WHITE, RED), x % 2300 - 200, GND - 210, clamp((lt - 1.5) * 3))
        dx = 900 + 300 * math.sin(lt * 0.9); dy = 300 + 80 * math.sin(lt * 2.3)
        paste(fr, drone(lt, 18 * math.sin(lt * 3)), dx, dy)
        if lt > s[1] + 2: paste(fr, bubble("?", 46, WHITE, RED), dx + 120, dy - 120)
        paste_base(fr, vehicle("camion", lt), 1550, GND + 140)
        chip_at(fr, "CAMIÓN AUTOMÁTICO: DETENIDO", RED, 38, 1550, GND - 330, lt, s[1] + 3.5)
        chip_at(fr, "CASI A CIEGAS", RED, 60, 960, 130, lt, s[1] + 4.5)
        return cam(fr, 1.0 + 0.04 * lt / D)
    if lt < s[3]:
        fr = room((40, 50, 86), (70, 60, 52))
        tt = lt - s[2]
        p = person(lt, 1, 2, 1, "short", "surprised", "phone", phone_state="ok", seed=1, scale=1.1)
        paste_base(fr, p, 460, 940)
        def cont(d, w, h):
            f = F(int(w * 0.13), "ExtraBold"); d.text((w * 0.14, h * 0.15), "LLAMANDO", font=f, fill=WHITE)
            d.text((w * 0.14, h * 0.27), "EMERGENCIAS", font=F(int(w * 0.11), "ExtraBold"), fill=RED)
        paste(fr, phone_screen(lt, 300, 560, "ok", cont), 1000, 480)
        # ubicación que viaja por satélite al centro de emergencias
        paste(fr, sat_mini(lt, 0.35), 1400, 150)
        signal_lines(fr, (1000, 300), (1400, 180), lt, GREEN, 3)
        signal_lines(fr, (1400, 180), (1700, 520), lt + 0.4, GREEN, 3)
        pin = Image.new("RGBA", (120, 160), (0, 0, 0, 0)); pd = ImageDraw.Draw(pin)
        pd.ellipse((10, 0, 110, 100), fill=RED); pd.polygon([(20, 70), (100, 70), (60, 160)], fill=RED); pd.ellipse((40, 30, 80, 70), fill=WHITE)
        paste(fr, pin, 1700, 560, clamp((tt - 2) * 3), pop(lt, s[2] + 2)[1])
        chip_at(fr, "TU UBICACIÓN SE ENVÍA SOLA (GPS)", GREEN, 42, 1000, 900 - 60, lt, s[2] + 3.0)
        return cam(fr, 1.0 + 0.04 * lt / D)
    # operadora preguntando dónde está usted
    fr = room((30, 40, 70), (50, 54, 70))
    tt = lt - s[3]
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((1000, 200, 1700, 600), 16, fill=(10, 16, 30), outline=(70, 90, 140), width=6)
    f = F(56, "ExtraBold"); d.text((1060, 260), "UBICACIÓN:", font=f, fill=WHITE); d.text((1060, 340), "DESCONOCIDA", font=f, fill=RED if int(lt * 3) % 2 else (140, 40, 40))
    op = person(lt, 3, 1, 2, "bun", "surprised", "stand", seed=3, scale=1.1, mouth=0.6 * max(0, math.sin(lt * 12)))
    fr.alpha_composite(op.crop((0, 0, op.width, int(op.height * 0.65))), (int(620 - op.width / 2), int(780 - op.height * 0.65)))
    d = ImageDraw.Draw(fr)
    d.arc((620 - 90, 780 - op.height * 0.65 + 30, 620 + 90, 780 - op.height * 0.65 + 200), 180, 360, fill=(30, 30, 36), width=12)
    d.rounded_rectangle((200, 760, 1800, 860), 20, fill=(60, 70, 100))
    paste(fr, bubble("¿DÓNDE ESTÁ USTED?", 46, WHITE), 620, 180, clamp((tt - 0.4) * 3))
    s_ = int(tt)
    paste(fr, digital(f"00:{s_:02d}", 70, RED), 1350, 720 - 40)
    chip_at(fr, "CADA SEGUNDO CUENTA", RED, 50, 1350, 120, lt, s[3] + 3.0)
    return cam(fr, 1.0 + 0.04 * lt / D)

# 14 ---------------------------------------------------------------------------------------------
def farm(lt, dev=0.0, aur=0.0):
    fr = grad((120, 170, 230) if aur == 0 else (30, 30, 70), (220, 230, 240) if aur == 0 else (90, 80, 130)); d = ImageDraw.Draw(fr)
    if aur > 0:
        ly, ld = layer()
        for i in range(4):
            pts = [(x, 140 + i * 50 + 50 * math.sin(x * 0.005 + lt * 1.3 + i)) for x in range(0, W + 40, 40)]
            ld.line(pts, fill=((60, 255, 150) if i % 2 == 0 else (150, 90, 255)) + (int(120 * aur),), width=30 - i * 5)
        fr.alpha_composite(ly); d = ImageDraw.Draw(fr)
    d.polygon([(0, 440), (W, 440), (W, H), (0, H)], fill=(110, 80, 50))
    for i in range(-6, 14):
        x0 = 960 + (i - 4) * 40; x1 = 960 + (i - 4) * 260
        d.line((x0, 440, x1, H), fill=(90, 160, 70), width=10)
    return fr

def tractor(lt, size=1.0):
    im = Image.new("RGBA", (420, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((60, 120, 330, 210), fill=(60, 160, 80)); d.rectangle((200, 40, 320, 130), fill=(60, 160, 80))
    d.rectangle((220, 55, 305, 115), fill=(150, 200, 230))
    r = 85; d.ellipse((60 - 10, 300 - 2 * r, 60 + 2 * r - 10, 300), fill=(30, 30, 36)); d.ellipse((90, 300 - 2 * r + 30, 90 + 2 * r - 60, 300 - 30), fill=(200, 180, 60))
    d.ellipse((290, 210, 380, 300), fill=(30, 30, 36))
    return im.resize((int(420 * size), int(300 * size)), Image.LANCZOS)

def campo(lt, D, s):
    if lt < s[1]:
        fr = farm(lt)
        x = 300 + 120 * lt
        paste(fr, tractor(lt, 1.0), x, 640)
        chip_at(fr, "ESTO YA LE PASÓ AL CAMPO", YEL, 56, 960, 140, lt, 0.2)
        return cam(fr, 1.0 + 0.05 * lt / D)
    if lt < s[2]:
        fr = farm(lt, aur=clamp((lt - s[1]) / 1.0))
        fr.alpha_composite(radial(900, (255, 150, 30), 200, 1.6), (-450 + 200, -450 + 150))
        paste(fr, sun_img(lt, 560, angry=1.0), 200, 150)
        fr.alpha_composite(flare(lt - s[1], 260, 220, 1500, 600, n=90, spread=200, seed=3))
        chip_at(fr, "10 DE MAYO DE 2024", YEL, 46, 1300, 120, lt, s[1] + 0.3)
        chip_at(fr, "LA TORMENTA SOLAR MÁS FUERTE EN 20 AÑOS", RED, 44, 1150, 220, lt, s[1] + 2.5)
        paste(fr, tractor(lt, 0.8), 960, 640 + 6 * math.sin(lt * 9))
        return cam(fr, 1.0 + 0.04 * lt / D, *shake(lt, s[1] + 0.5, 0.5, 18))
    if lt < s[3]:
        fr = farm(lt, aur=0.5)
        tt = lt - s[2]
        d = ImageDraw.Draw(fr)
        pts = []
        for i in range(60):
            q = i / 59 * clamp(tt / 5)
            pts.append((200 + 1500 * q, 720 + (120 * math.sin(q * 9) * clamp(tt / 2))))
        if len(pts) > 1: d.line(pts, fill=YEL, width=12)
        d.line((200, 720, 1700, 720), fill=WHITE, width=4)
        x, y = pts[-1]
        paste(fr, tractor(lt, 0.7), x, y - 80, 1, 1, rot=10 * math.sin(tt * 3))
        big_text(fr, "CENTÍMETROS → 3 METROS", 84, RED, 960, 300, lt, s[2] + 2.5)
        chip_at(fr, "EE. UU.", WHITE, 40, 200, 300, lt, s[2] + 0.3)
        return cam(fr, 1.0 + 0.04 * lt / D)
    fr = farm(lt)
    tt = lt - s[3]
    stopped = lt > s[4]
    if not stopped:
        paste(fr, tractor(lt, 0.9), 700, 640)
        f = person(lt, 4, 3, 3, "cap", "angry", "arms_up", seed=7, scale=0.95)
        paste_base(fr, f, 1250, 960)
        chip_at(fr, "PARAR EN PLENA SIEMBRA", RED, 54, 960, 150, lt, s[3] + 0.3)
    else:
        for i in range(4):
            paste(fr, tractor(lt, 0.55), 300 + i * 330, 560)
        f = person(lt, 4, 3, 3, "cap", "sad", "shrug", seed=7, scale=1.0)
        paste_base(fr, f, 1600, 980)
        chip_at(fr, "NEBRASKA: TODOS LOS TRACTORES DETENIDOS", YEL, 46, 960, 150, lt, s[4] + 0.3)
    return cam(fr, 1.0 + 0.04 * lt / D)

# 15 ---------------------------------------------------------------------------------------------
def giro(lt, D, s):
    fr = space_bg(lt)
    fr.alpha_composite(radial(1100, (80, 140, 255), 140, 1.5), (960 - 550 - 400, 540 - 550))
    k, sc = pop(lt, 0.0, 0.4)
    hm = host(lt, max(0, 0.5 + 0.5 * math.sin(lt * 15)), "surprised", scale=1.1, point=True)
    paste(fr, hm, 520, 600, 1, sc)
    big_text(fr, "LO QUE CASI", 120, WHITE, 1300, 420, lt, 0.1)
    big_text(fr, "NADIE SABE", 140, YEL, 1300, 580, lt, 0.4)
    return cam(fr, 1.0 + 0.08 * lt / D)

# 16 ---------------------------------------------------------------------------------------------
def einstein(lt, D, s):
    fr = space_bg(lt + 2)
    if lt < s[2]:
        big_text(fr, "EINSTEIN", 150, YEL, 960, 200, lt, 0.1)
        big_text(fr, "TEORÍA DE LA RELATIVIDAD", 60, CYAN, 960, 330, lt, 0.6)
        paste(fr, globe(lt, 520, 0.7).convert("RGBA"), 600, 780)
        a = lt * 0.8
        sx = 600 + 520 * math.cos(a); sy = 780 - 420 * abs(math.sin(a)) - 60
        if lt > s[1]:
            for k in range(6):
                q = k / 6; aa = a - q * 0.5
                ly, ld = layer(); x = 600 + 520 * math.cos(aa); y = 780 - 420 * abs(math.sin(aa)) - 60
                ld.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(120, 220, 255, int(200 * (1 - q)))); fr.alpha_composite(ly)
            paste(fr, sat_mini(lt, 0.3), sx, sy)
            paste(fr, clock_face(lt, 3, 0, 170, rim=YEL, spin=3), 1350, 580)
            paste(fr, text_img("arriba", 38, YEL), 1350, 820)
            paste(fr, clock_face(lt, 3, 0, 170, rim=CYAN, spin=2), 1700, 580)
            paste(fr, text_img("en la Tierra", 38, CYAN), 1700, 820)
            chip_at(fr, "EL TIEMPO PASA DISTINTO", WHITE, 44, 1520, 940 - 60, lt, s[1] + 1.0)
        return cam(fr, 1.0 + 0.04 * lt / D)
    if lt < s[3]:
        tt = lt - s[2]
        paste(fr, sat_mini(lt, 0.5), 520, 400)
        paste(fr, clock_face(lt, 3, 0, 260, rim=YEL, spin=6), 520, 700)
        n = int(38 * ease_out(clamp((tt - 0.5) / 1.6)))
        big_text(fr, f"+{n} MILLONÉSIMAS", 100, YEL, 1300, 460, lt, s[2] + 0.5, wob=False)
        paste(fr, text_img("de segundo cada día", 52, WHITE), 1300, 580, clamp((tt - 0.6) * 3))
        return cam(fr, 1.0 + 0.04 * lt / D)
    if lt < s[4]:
        fr = Image.new("RGBA", (W, H), (225, 232, 220, 255)); d = ImageDraw.Draw(fr)
        for i in range(12): d.line((0, i * 100, W, i * 100 - 60), fill=WHITE, width=24)
        for i in range(10): d.line((i * 220, 0, i * 200 - 100, H), fill=WHITE, width=20)
        tt = lt - s[3]
        p = person(lt, 1, 2, 1, "short", "surprised" if tt > 1.5 else "neutral", "phone", phone_state="ok", seed=1, scale=0.85)
        paste_base(fr, p, 400, 900)
        pin = Image.new("RGBA", (140, 190), (0, 0, 0, 0)); pd = ImageDraw.Draw(pin)
        pd.ellipse((10, 0, 130, 120), fill=(40, 110, 255)); pd.polygon([(20, 80), (120, 80), (70, 190)], fill=(40, 110, 255)); pd.ellipse((45, 35, 95, 85), fill=WHITE)
        k = ease_in_out(clamp((tt - 0.8) / 3.0))
        px = 400 + 1250 * k; py = 400 - 120 * math.sin(k * 3.14)
        paste(fr, pin, px, py)
        ImageDraw.Draw(fr).line((400, 520, px, py + 80), fill=RED, width=6)
        big_text(fr, f"{int(10 * k)} KM DE ERROR POR DÍA", 84, RED, 1100, 160, lt, s[3] + 0.8, wob=False)
        return cam(fr, 1.0 + 0.04 * lt / D)
    tt = lt - s[4]
    ph = phone_screen(lt, 340, 620, "map", map_content(lt, 0))
    paste(fr, ph, 600, 520, 1, pop(lt, s[4])[1])
    rings(fr, 600, 520, lt, YEL, 3, 400, 0.6, 6)
    big_text(fr, "RELATIVIDAD", 120, YEL, 1350, 440, lt, s[4] + 0.3)
    paste(fr, text_img("en tu bolsillo", 60, WHITE), 1350, 570, clamp((tt - 0.6) * 3))
    return cam(fr, 1.0 + 0.04 * lt / D)

# 17 ---------------------------------------------------------------------------------------------
def galileo(lt, D, s):
    if lt < s[2]:
        fr = control_room(lt, alarm=lt > s[1] + 3)
        tt = lt - s[1]
        big_text(fr, "¿UN APAGÓN LARGO YA OCURRIÓ?", 80, WHITE, 960, 520, lt, 0.1, t1=s[1])
        if lt > s[1]:
            chip_at(fr, "JULIO DE 2019 · GALILEO (EUROPA)", YEL, 46, 960, 480, lt, s[1] + 0.3)
            for i in range(3):
                fr.alpha_composite(sparks((tt - 3 - i * 0.4) % 1.2, 400 + i * 560, 300, 18, 0.7, 30 + i))
            if tt > 3:
                n = min(6, 1 + int((tt - 3) / 0.8))
                paste(fr, digital(f"DÍA {n}", 90, RED), 960, 610, 1, pop(lt, s[1] + 3)[1])
        eng = person(lt, 2, 0, 0, "short", "surprised" if lt > s[1] + 3 else "neutral", "arms_up" if lt > s[1] + 3 else "stand", seed=2, scale=0.9, coat=True)
        fr.alpha_composite(eng.crop((0, 0, eng.width, int(eng.height * 0.68))), (int(1600 - eng.width / 2), int(720 - eng.height * 0.68)))
        d = ImageDraw.Draw(fr); d.rounded_rectangle((100, 640, 1820, 780), 20, fill=(50, 60, 96))
        return cam(fr, 1.0 + 0.04 * lt / D)
    if lt < s[3]:
        fr = grad((60, 110, 170), (140, 180, 220)); d = ImageDraw.Draw(fr)
        d.polygon([(0, 700), (500, 420), (900, 650), (1300, 380), (1920, 700), (1920, H), (0, H)], fill=(80, 110, 90))
        hk = person(lt, 3, 2, 3, "cap", "sad", "wave", seed=5, scale=0.9)
        paste_base(fr, hk, 900, 880)
        rings(fr, 960, 420, lt, GREEN, 3, 300, 0.8, 6)
        chip_at(fr, "BÚSQUEDA Y RESCATE: SIGUIÓ FUNCIONANDO", GREEN, 46, 960, 140, lt, s[2] + 0.3)
        return cam(fr, 1.0 + 0.04 * lt / D)
    if lt < s[4]:
        fr = city_day(lt)
        tt = lt - s[3]
        p = person(lt, 1, 2, 1, "short", "happy", "phone", phone_state="ok", seed=1, scale=1.0)
        paste_base(fr, p, 500, GND + 30)
        sw = tt > 2.0
        chip_at(fr, "GALILEO", RED if sw else GREEN, 50, 1200, 320, lt, s[3] + 0.2)
        if sw:
            chip_at(fr, "→ GPS", GREEN, 50, 1500, 320, lt, s[3] + 2.0)
            chip_at(fr, "CASI NADIE LO NOTÓ", YEL, 56, 1350, 480, lt, s[3] + 3.2)
        return cam(fr, 1.0 + 0.04 * lt / D)
    fr = space_bg(lt)
    paste(fr, globe(lt, 520, 0.4).convert("RGBA"), 960, 560)
    tt = lt - s[4]
    for i, (n, col) in enumerate(SYS):
        bad = tt > 0.5 + i * 0.4
        chip_at(fr, n, RED if bad else col, 42, 360 + i * 400, 900 - 60, lt, 0)
        for k in range(3):
            a = lt * 0.3 + k * 2.1 + i
            x = 960 + (330 + i * 30) * math.cos(a); y = 560 + (330 + i * 30) * 0.45 * math.sin(a)
            paste(fr, sat_mini(lt + k, 0.2, bad), x, y)
    big_text(fr, "EL PROBLEMA: QUE FALLEN TODOS", 76, RED, 960, 140, lt, s[4] + 2.0)
    return cam(fr, 1.0 + 0.04 * lt / D)

# 18 ---------------------------------------------------------------------------------------------
def bills_pile(fr, x, y, n, lt):
    for i in range(n):
        paste(fr, bill(160, rot=(i * 37) % 30 - 15), x + ((i * 53) % 120) - 60, y - i * 22)

def costo(lt, D, s):
    fr = Image.new("RGBA", (W, H), (12, 20, 46, 255))
    if lt < s[1]:
        big_text(fr, "¿CUÁNTO COSTARÍA?", 130, YEL, 960, 480, lt, 0.05)
        return cam(fr, 1.0 + 0.08 * lt / D)
    tt = lt - s[1]
    chip_at(fr, "ESTUDIO PARA EL NIST (EE. UU.)", YEL, 42, 960, 110, lt, s[1] + 0.2)
    if lt < s[1] + 7.5:
        v = 1000 * ease_out(clamp((tt - 1.5) / 2.5))
        big_text(fr, f"US${int(v):,} MILLONES".replace(",", "."), 110, GREEN, 960, 300, lt, s[1] + 1.5, wob=False)
        paste(fr, text_img("por día", 56, WHITE), 960, 410, clamp((tt - 1.6) * 3))
        bills_pile(fr, 960, 860, int(clamp((tt - 1.5) / 4) * 18), lt)
    else:
        v = 45000 * ease_out(clamp((tt - 8.0) / 2.5))
        big_text(fr, f"US${int(v):,} MILLONES".replace(",", "."), 110, RED, 960, 300, lt, s[1] + 8.0, wob=False)
        paste(fr, text_img("en un mes, en temporada de siembra", 50, WHITE), 960, 410, clamp((tt - 8.2) * 3))
        paste(fr, tractor(lt, 0.8), 500, 760)
        bills_pile(fr, 1300, 900, int(clamp((tt - 8) / 3) * 26), lt)
    if lt > s[2]:
        ly, ld = layer(); ld.rectangle((0, 0, W, H), fill=(12, 20, 46, 252)); fr.alpha_composite(ly)
        chip_at(fr, "REINO UNIDO", WHITE, 50, 960, 200, lt, s[2] + 0.2)
        v = 1400 * ease_out(clamp((lt - s[2] - 0.8) / 2.0))
        big_text(fr, f"£{int(v):,} MILLONES".replace(",", "."), 120, YEL, 960, 440, lt, s[2] + 0.8, wob=False)
        paste(fr, text_img("en un solo día", 56, WHITE), 960, 560, clamp((lt - s[2] - 1) * 3))
    return cam(fr, 1.0 + 0.04 * lt / D)

# 19 ---------------------------------------------------------------------------------------------
def seistarde(lt, D, s):
    fr = city_day(lt, (255, 140, 90), (255, 200, 150), (90, 60, 100), (200, 150, 170))
    if lt < s[2]:
        big_text(fr, "VOLVAMOS A NUESTRAS 24 HORAS", 76, WHITE, 960, 300, lt, 0.1, t1=s[1])
        if lt > s[1]: paste(fr, clock_face(lt, 6, 0, 300, ring=True), 960, 420, 1, pop(lt, s[1])[1])
        return cam(fr, 1.0 + 0.05 * lt / D)
    if lt < s[3]:
        tt = lt - s[2]
        ven = person(lt, 4, 3, 0, "cap", "happy", "wave" if tt > 1 else "stand", seed=6, scale=1.0)
        paste_base(fr, ven, 1200, GND + 30)
        p, x = walker(lt, -100, 900, s[2], 1.6, GND + 30, skin=2, hair=1, shirt=4, hair_style="long", mood="neutral", seed=4, scale=1.0)
        paste_base(fr, p, x, GND + 30)
        paste(fr, bubble("¿CÓMO LLEGO A...?", 38), 900, 300, clamp((tt - 1.2) * 3))
        chip_at(fr, "PREGUNTANDO DIRECCIONES, COMO ANTES", YEL, 44, 960, 130, lt, s[2] + 0.3)
        return cam(fr, 1.0 + 0.04 * lt / D)
    if lt < s[4]:
        tt = lt - s[3]
        d = ImageDraw.Draw(fr)
        house = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); hd = ImageDraw.Draw(house)
        hd.polygon([(0, 120), (150, 0), (300, 120)], fill=(200, 60, 60)); hd.rectangle((30, 120, 270, 300), fill=(240, 220, 180)); hd.rectangle((120, 190, 180, 300), fill=(120, 80, 50))
        paste_base(fr, house, 1700, GND + 10)
        p1, x1 = walker(lt, 100, 1500, s[3], 3.0, GND + 30, skin=1, hair=2, shirt=2, hair_style="short", mood="happy", seed=1, scale=0.95)
        paste_base(fr, p1, x1, GND + 30)
        chip_at(fr, "SE SABE LA RUTA: LLEGA", GREEN, 40, 900, 140, lt, s[3] + 0.4)
        lx = 500 + 200 * math.sin(tt * 1.6)
        p2 = person(lt, 3, 0, 4, "long", "sad", "phone", phone_state="error", seed=4, scale=0.95, walk=lt * 9)
        if math.cos(tt * 1.6) < 0: p2 = p2.transpose(Image.FLIP_LEFT_RIGHT)
        paste_base(fr, p2, lx, GND + 60)
        paste(fr, bubble("?", 46, WHITE, RED), lx, 420, clamp((tt - 1.5) * 3))
        chip_at(fr, "SIGUE AL CELULAR: NO TANTO", RED, 40, 900, 230, lt, s[3] + 2.6)
        return cam(fr, 1.0 + 0.04 * lt / D)
    tt = lt - s[4]
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((1150, 420, 1800, GND), 10, fill=(60, 120, 200))
    d.rectangle((1150, 420, 1800, 500), fill=WHITE); d.text((1260, 432), "MAPAS DE PAPEL", font=F(46, "ExtraBold"), fill=(60, 120, 200))
    for k in range(3):
        mp = Image.new("RGBA", (150, 110), (0, 0, 0, 0)); md = ImageDraw.Draw(mp)
        md.rectangle((0, 0, 149, 109), fill=(240, 225, 180)); md.line([(10, 90), (60, 40), (100, 70), (140, 20)], fill=RED, width=5)
        paste(fr, mp, 1260 + k * 200, 620)
    for k in range(3):
        p = person(lt + k, k + 1, k, k + 2, ["short", "bun", "cap"][k], "happy", "stand", seed=k, scale=0.85)
        paste_base(fr, p, 1000 - k * 160, GND + 30)
    mx = -200 + 250 * tt
    paste_base(fr, vehicle("moto", lt), mx, GND + 110)
    paste(fr, clock_face(lt, 7, 30, 120, rim=RED, spin=5), mx, GND - 200, clamp(tt * 3))
    chip_at(fr, "DOMICILIOS TARDE", RED, 40, 400, 150, lt, s[4] + 0.4)
    return cam(fr, 1.0 + 0.04 * lt / D)

# 20 ---------------------------------------------------------------------------------------------
def medianoche(lt, D, s):
    back = lt > s[1]
    fr = city_night(lt, -5 if back else 5, aur=0)
    d = ImageDraw.Draw(fr); d.ellipse((1600, 90, 1760, 250), fill=(240, 240, 220)); d.ellipse((1560, 70, 1700, 210), fill=(14, 20, 50))
    if lt < s[2]:
        paste(fr, clock_face(lt, 0, 0, 260), 300, 260, 1, pop(lt, 0.0)[1])
        if back:
            k, sc = pop(lt, s[1], 0.45)
            paste(fr, wifi_icon(320, GREEN, crossed=False), 960, 380, clamp(k * 3), sc)
            big_text(fr, "LA SEÑAL VUELVE", 90, GREEN, 960, 640, lt, s[1] + 0.2)
        for k2, x in enumerate((700, 1250)):
            p = person(lt + k2, k2 + 1, k2, k2 + 3, ["short", "long"][k2], "happy" if back else "sad", "arms_up" if back else "stand", seed=k2, scale=0.9)
            paste_base(fr, p, x, GND + 40)
        fr = cam(fr, 1.0 + 0.04 * lt / D)
        if s[1] < lt < s[1] + 0.2: fr = flash(fr, 200 * (1 - (lt - s[1]) / 0.2))
        return fr
    if lt < s[3]:
        fr = Image.new("RGBA", (W, H), (12, 20, 46, 255)); d = ImageDraw.Draw(fr)
        tt = lt - s[2]
        rows = [("Equipos sincronizándose", 0.0), ("Vuelos retrasados", 3.0), ("Barcos en espera", 5.5), ("Empresas revisando qué falló", 8.0)]
        for i, (n, t0) in enumerate(rows):
            if tt < t0: continue
            y = 220 + i * 170
            paste(fr, text_img(n, 48, WHITE), 520, y)
            prog = clamp((tt - t0) / 6)
            d = ImageDraw.Draw(fr)
            d.rounded_rectangle((900, y - 26, 1700, y + 26), 20, fill=(40, 50, 80))
            d.rounded_rectangle((900, y - 26, 900 + 800 * prog, y + 26), 20, fill=YEL if prog < 1 else GREEN)
            paste(fr, text_img(f"{int(prog * 100)} %", 40, WHITE), 1790, y)
        return cam(fr, 1.0 + 0.04 * lt / D)
    fr = Image.new("RGBA", (W, H), (12, 20, 46, 255))
    tt = lt - s[3]
    cal = Image.new("RGBA", (380, 420), (0, 0, 0, 0)); cd = ImageDraw.Draw(cal)
    cd.rounded_rectangle((0, 0, 379, 419), 30, fill=WHITE); cd.rectangle((0, 0, 379, 110), fill=RED)
    day = 1 + int(tt * 2.5)
    f = F(200, "ExtraBold"); cd.text((190 - f.getlength(str(day)) / 2, 150), str(day), font=f, fill=(20, 24, 40))
    paste(fr, cal, 560, 520, 1, 1 + 0.04 * math.sin(tt * 15))
    big_text(fr, "SE NOTA", 120, WHITE, 1300, 440, lt, s[3] + 0.2)
    big_text(fr, "DURANTE DÍAS", 120, YEL, 1300, 590, lt, s[3] + 0.6)
    return cam(fr, 1.0 + 0.05 * lt / D)

# 21 ---------------------------------------------------------------------------------------------
def respaldo(lt, D, s):
    fr = city_day(lt, (90, 150, 220), (190, 220, 250))
    if lt < s[1]:
        big_text(fr, "EL PLAN B", 130, YEL, 960, 140, lt, 0.1)
        items = [(1.5, "RADIO DESDE TIERRA (eLORAN)", 380), (5.0, "RELOJES ATÓMICOS EN TIERRA", 960), (7.5, "EQUIPOS ANTI-INTERFERENCIA", 1540)]
        for t0, n, x in items:
            if lt < t0: continue
            k, sc = pop(lt, t0)
            if x == 380:
                tw = tower_cell(lt, True, 0.9); paste_base(fr, tw, x, GND); rings(fr, x, GND - 480, lt, GREEN, 3, 300, 0.7, 6)
            elif x == 960:
                paste(fr, clock_face(lt, 10, 10, 260, rim=CYAN, spin=1), x, 560, clamp(k * 3), sc)
            else:
                sh = Image.new("RGBA", (300, 340), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
                sd.polygon([(150, 0), (300, 60), (280, 220), (150, 340), (20, 220), (0, 60)], fill=(60, 140, 220), outline=WHITE)
                paste(fr, sh, x, 560, clamp(k * 3), sc)
                rings(fr, x + 300, 560, lt, RED, 2, 200, 1.0, 5)
            c = chip(n, WHITE, 34); paste(fr, c, x, 820, clamp(k * 3))
        return cam(fr, 1.0 + 0.04 * lt / D)
    fr = Image.new("RGBA", (W, H), (12, 20, 46, 255)); d = ImageDraw.Draw(fr)
    tt = lt - s[1]
    chip_at(fr, "REINO UNIDO · LISTA DE RIESGOS NACIONALES", YEL, 44, 960, 140, lt, s[1] + 0.2)
    d.rounded_rectangle((560, 230, 1360, 960), 20, fill=(245, 245, 240))
    for i in range(8):
        y = 300 + i * 82
        hl = i == 3 and tt > 1.5
        d.rectangle((600, y, 1320, y + 52), fill=(255, 220, 80) if hl else (220, 222, 228))
        if i == 3: d.text((620, y + 4), "PÉRDIDA DEL GPS", font=F(40, "ExtraBold"), fill=(150, 20, 20) if hl else (90, 90, 100))
    if tt > 1.8: paste(fr, check_mark(90), 1400, 300 + 3 * 82 + 26, 1, pop(lt, s[1] + 1.8)[1])
    return cam(fr, 1.0 + 0.04 * lt / D)

# 22 ---------------------------------------------------------------------------------------------
def consejos(lt, D, s):
    fr = Image.new("RGBA", (W, H), (12, 20, 46, 255))
    if lt < s[1]:
        hm = host(lt, max(0, 0.5 + 0.5 * math.sin(lt * 15)), "happy", scale=0.95, point=True)
        paste(fr, hm, 600, 600, 1, pop(lt, 0.0)[1])
        big_text(fr, "¿QUÉ APRENDEMOS?", 110, YEL, 1250, 460, lt, 0.2)
        return cam(fr, 1.0 + 0.06 * lt / D)
    txt = "Tres cosas sencillas: apréndete de memoria cómo llegar a tu casa, a tu trabajo y al hospital más cercano; ten un mapa de papel de tu ciudad en la casa o en el carro; y si trabajas con GPS, en domicilios, transporte o el campo, pregunta qué plan hay si la señal falla."
    seg = 18.5 - s[1]
    wt = lambda w: s[1] + seg * txt.find(w) / len(txt)
    t1, t2, t3 = wt("apréndete"), wt("ten un mapa"), wt("y si trabajas")
    rows = [(t1, "APRÉNDETE EL CAMINO A CASA, TRABAJO Y HOSPITAL"), (t2, "TEN UN MAPA DE PAPEL EN CASA O EN EL CARRO"), (t3, "SI TRABAJAS CON GPS: PREGUNTA POR EL PLAN B")]
    for i, (t0, n) in enumerate(rows):
        if lt < t0: continue
        k, sc = pop(lt, t0); y = 110 + i * 100
        paste(fr, chip(str(i + 1), YEL, 50), 90, y, clamp(k * 3), sc)
        im = text_img(n, 42, WHITE); paste(fr, im, 140 + im.width / 2, y, clamp(k * 3), sc)
        if lt > t0 + 1.2: paste(fr, check_mark(70), 1830, y, 1, pop(lt, t0 + 1.2)[1])
    d = ImageDraw.Draw(fr); d.rectangle((0, 860, W, H), fill=(40, 46, 66))
    if t1 <= lt < t2:
        tt = lt - t1
        for k, (x, n, col) in enumerate([(500, "CASA", (200, 60, 60)), (1050, "TRABAJO", (60, 120, 200)), (1600, "HOSPITAL", WHITE)]):
            b = Image.new("RGBA", (300, 320), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
            bd.rectangle((0, 60, 299, 319), fill=col); bd.text((20, 0), n, font=F(44, "ExtraBold"), fill=WHITE)
            if n == "HOSPITAL": bd.rectangle((120, 120, 180, 260), fill=RED); bd.rectangle((80, 160, 220, 220), fill=RED)
            paste_base(fr, b, x, 870)
        p, x = walker(lt, 150, 1450, t1, 5.0, 900, skin=1, hair=2, shirt=1, hair_style="short", mood="happy", seed=1, scale=0.9)
        paste_base(fr, p, x, 900)
    elif t2 <= lt < t3:
        paste_base(fr, car(lt, 0, True), 700, 900)
        mp = Image.new("RGBA", (360, 260), (0, 0, 0, 0)); md = ImageDraw.Draw(mp)
        md.rectangle((0, 0, 359, 259), fill=(240, 225, 180)); md.line([(30, 200), (120, 120), (200, 150), (320, 60)], fill=RED, width=6)
        paste(fr, mp, 1300, 650, 1, pop(lt, t2 + 0.4)[1], rot=-8)
        p = person(lt, 3, 0, 4, "long", "happy", "wave", seed=4, scale=0.9); paste_base(fr, p, 1650, 900)
    elif lt >= t3:
        paste_base(fr, vehicle("moto", lt), 450, 900)
        w1 = person(lt, 1, 0, 3, "cap", "neutral", "stand", seed=1, scale=0.9); paste_base(fr, w1, 800, 900)
        paste(fr, bubble("¿Y SI FALLA LA SEÑAL?", 38), 800, 380, clamp((lt - t3 - 1.0) * 3))
        boss = person(lt, 4, 4, 5, "short", "neutral", "stand", seed=9, scale=0.95); paste_base(fr, boss, 1300, 900)
        if lt > t3 + 3.0: paste(fr, bubble("PLAN B", 40, GREEN, NAVY2), 1300, 380, 1, pop(lt, t3 + 3.0)[1])
    return cam(fr, 1.0 + 0.03 * lt / D)

# 23 ---------------------------------------------------------------------------------------------
def pregunta(lt, D, s):
    if lt < s[1]:
        fr = city_night(lt, -5, 0.3)
        p = person(lt, 1, 2, 1, "short", "neutral" if lt < 2.5 else "surprised", "phone", phone_state="off", seed=1, scale=1.1)
        paste_base(fr, p, 960, GND + 40)
        for k, (ang, n) in enumerate([(-30, "?"), (30, "?"), (90, "?")]):
            ar = Image.new("RGBA", (260, 90), (0, 0, 0, 0)); ad = ImageDraw.Draw(ar)
            ad.polygon([(0, 25), (190, 25), (190, 0), (260, 45), (190, 90), (190, 65), (0, 65)], fill=YEL)
            paste(fr, ar, 960 + [-420, 420, 0][k], [520, 520, 250][k], clamp((lt - 0.5 - k * 0.3) * 3), 1, rot=[180, 0, 90][k])
        big_text(fr, "¿PODRÍAS LLEGAR A TU CASA", 72, WHITE, 960, 110, lt, 2.0)
        big_text(fr, "SIN EL CELULAR?", 96, YEL, 960, 210, lt, 2.6)
        return cam(fr, 1.0 + 0.05 * lt / D)
    fr = space_bg(lt)
    k, sc = pop(lt, s[1], 0.45)
    bub = Image.new("RGBA", (760, 380), (0, 0, 0, 0)); bd = ImageDraw.Draw(bub)
    bd.rounded_rectangle((0, 0, 759, 320), 60, fill=WHITE); bd.polygon([(120, 300), (260, 300), (110, 380)], fill=WHITE)
    for i in range(3):
        on = int(lt * 4) % 3 == i
        bd.ellipse((240 + i * 110, 120, 320 + i * 110, 200), fill=(40, 50, 80) if on else (170, 175, 190))
    paste(fr, bub, 1250, 360, clamp(k * 3), sc)
    chip_at(fr, "DÉJALO EN LOS COMENTARIOS", CYAN, 50, 1250, 640, lt, s[1] + 0.2)
    hm = host(lt, max(0, 0.5 + 0.5 * math.sin(lt * 15)), "happy", wave=True, scale=0.95)
    paste(fr, hm, 500, 600)
    if lt > s[2]: big_text(fr, "¿QUÉ PASARÍA SI...?", 90, YEL, 1250, 800, lt, s[2])
    return cam(fr, 1.0 + 0.04 * lt / D)


SUB = {"veinticuatro horas": "24 horas", "treinta y un": "31", "veinte mil": "20.000", "mil novecientos ochenta y tres": "1983",
       "doscientas sesenta y nueve": "269", "año dos mil": "año 2000", "ochenta y ocho por ciento": "88 %", "siete días": "7 días",
       "veintiséis de enero de dos mil dieciséis": "26 de enero de 2016", "SVN veintitrés": "SVN 23", "Quince": "15",
       "trece millonésimas": "13 millonésimas", "doce horas": "12 horas", "dos mil veinticuatro": "2024", "mil quinientos": "1.500",
       "diez de mayo": "10 de mayo", "veinte años": "20 años", "tres metros": "3 metros", "treinta y ocho": "38",
       "diez kilómetros": "10 km", "julio de dos mil diecinueve": "julio de 2019", "seis días": "6 días",
       "mil millones de dólares": "1.000 millones de dólares", "cuarenta y cinco mil millones": "45.000 millones",
       "mil cuatrocientos millones": "1.400 millones"}

SCENES = dict(SCENES_A)
SCENES.update({
    "tarde": (tarde, dict(chip="3:00 P. M.")),
    "campo": (campo, dict(chip="CASO REAL · MAYO DE 2024", src="NOAA (vía Fox Weather); 404 Media; Space.com (mayo de 2024)")),
    "giro": (giro, dict(beta=False, glitch=[(0, 0.3, 0.9)])),
    "einstein": (einstein, dict(mood="happy")),
    "galileo": (galileo, dict(chip="CASO REAL · JULIO DE 2019", src="Agencia GSA / DLR (julio de 2019)")),
    "costo": (costo, dict(src="RTI International para el NIST (2019); London Economics para el gobierno del Reino Unido (2023)")),
    "seistarde": (seistarde, dict(chip="6:00 P. M.")),
    "medianoche": (medianoche, dict(chip="12:00 A. M.", online=True, mood="happy")),
    "respaldo": (respaldo, dict(src="Gobierno del Reino Unido, National Risk Register 2023", online=True, mood="happy")),
    "consejos": (consejos, dict(beta=False)),
    "pregunta": (pregunta, dict(beta=False)),
})

if __name__ == "__main__":
    V = "/home/claude/video02/"
    args = sys.argv[1:]
    frames = None; only = None
    if args and args[0] == "frames":
        frames = [0.15, 0.5, 0.85]; only = args[1:] or None
    elif args:
        only = args
    run(V + "timeline.json", "v02_scenes_b", V + "voz_fran.wav", V + "music.wav", "/home/claude/video02/FuturoBeta_V02_GPS_v2.mp4",
        outdir="/home/claude/video02/scenes_v2", only=only, frames=frames)
