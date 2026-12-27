"""Personajes v2 de Futuro Beta (26 dic 2026). Mismo estilo plano del canal (el que eligió Alexander el 20 dic),
pero con más trabajo en el personaje:
  - proporciones de caricatura cuidada: hombros más anchos que la cintura, cuello, cabeza un poco más grande
  - sombreado en dos tonos (lado de sombra en cara, torso, brazos y piernas), mejillas
  - ojos con blanco, iris, pupila y brillo; párpados; cejas siempre visibles y expresivas; nariz y orejas
  - boca con dientes cuando está feliz o sorprendido
  - pelo con volumen y mechón de luz (corto, rizado, largo, moño, gorra)
  - sudadera con capucha, cierre y bolsillo; pantalón con pliegue; tenis con suela
  - brazos con codo (dos segmentos) y manos con pulgar
Misma firma que characters.person(), así que todas las escenas funcionan sin cambios."""
import math
from PIL import Image, ImageDraw
from characters import SKINS, HAIRS, SHIRTS, YEL, RED, CYAN, WHITE

def _mix(c, k):  # k<1 oscurece, k>1 aclara
    if k < 1: return tuple(int(v * k) for v in c)
    return tuple(int(v + (255 - v) * (k - 1)) for v in c)

def _cap(d, a, b, w, col):
    d.line((a, b), fill=col, width=int(w))
    for p in (a, b): d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col)

def _arm(d, sh, ang, L, w, sleeve, sleeve_d, skin, bend=25, S=3):
    """brazo con codo: ang = dirección del brazo (grados), bend = cuánto se dobla el antebrazo."""
    a = math.radians(ang); L1, L2 = L * 0.52, L * 0.5
    el = (sh[0] + L1 * math.cos(a), sh[1] + L1 * math.sin(a))
    a2 = math.radians(ang + bend)
    hd = (el[0] + L2 * math.cos(a2), el[1] + L2 * math.sin(a2))
    _cap(d, sh, el, w * 1.06, sleeve_d); _cap(d, sh, el, w * 0.86, sleeve)
    _cap(d, el, hd, w * 0.98, sleeve_d); _cap(d, el, hd, w * 0.8, sleeve)
    d.ellipse((hd[0] - w * 0.48, hd[1] - w * 0.4, hd[0] + w * 0.48, hd[1] + w * 0.56), fill=skin)          # mano
    tx, ty = hd[0] + w * 0.36 * math.cos(a2 - 1.2), hd[1] + w * 0.36 * math.sin(a2 - 1.2)
    d.ellipse((tx - w * 0.2, ty - w * 0.2, tx + w * 0.2, ty + w * 0.2), fill=_mix(skin, 0.9))            # pulgar
    return hd

def person(t, skin=0, hair=0, shirt=0, hair_style="short", mood="neutral", pose="stand", phone=False,
           phone_state="off", seed=0, scale=1.0, sitting=False, mouth=0.0, walk=None, head_shake=0.0, card=False, coat=False):
    S = 3
    w, h = 380 * S, 560 * S   # más ancho que v1 para que las manos no se corten al abrir los brazos
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sk = SKINS[skin % len(SKINS)]; skd = _mix(sk, 0.82)
    hc = HAIRS[hair % len(HAIRS)]; hcl = _mix(hc, 1.35)
    sc = SHIRTS[shirt % len(SHIRTS)]; scd = _mix(sc, 0.78); scl = _mix(sc, 1.15)
    if coat: sc, scd, scl = (236, 240, 246), (200, 206, 216), (250, 252, 255)
    pants, pantsd = (44, 56, 92), (32, 40, 68)
    if hair_style == "short" and hair % 2 == 1: hair_style = "curly"
    cx = w / 2
    breathe = 3 * math.sin(t * 2 + seed) * S
    bob = 0
    # ---------- piernas y tenis ----------
    def leg(x, top, bot, lift=0):
        d.rounded_rectangle((x - 21 * S, top, x + 21 * S, bot - lift), 18 * S, fill=pants)
        d.rounded_rectangle((x + 4 * S, top + 10 * S, x + 21 * S, bot - lift - 6 * S), 12 * S, fill=pantsd)
        d.line((x - 4 * S, top + 30 * S, x - 4 * S, bot - lift - 20 * S), fill=pantsd, width=2 * S)
        d.rounded_rectangle((x - 28 * S, bot - lift - 24 * S, x + 32 * S, bot - lift + 12 * S), 14 * S, fill=(245, 245, 248))
        d.rounded_rectangle((x - 28 * S, bot - lift + 2 * S, x + 32 * S, bot - lift + 14 * S), 6 * S, fill=(60, 62, 72))
        d.line((x - 12 * S, bot - lift - 14 * S, x + 14 * S, bot - lift - 14 * S), fill=(200, 60, 60), width=4 * S)
    if walk is not None:
        bob = -abs(math.sin(walk)) * 10 * S
        for sx in (-1, 1):
            leg(cx + sx * 27 * S, 360 * S + bob, 522 * S, max(0.0, math.sin(walk) * sx) * 34 * S)
    elif not sitting:
        for sx in (-1, 1): leg(cx + sx * 27 * S, 360 * S, 522 * S)
    # ---------- torso (sudadera) ----------
    ty = 212 * S + breathe + bob
    d.polygon([(cx - 82 * S, ty + 20 * S), (cx + 82 * S, ty + 20 * S), (cx + 64 * S, ty + 172 * S), (cx - 64 * S, ty + 172 * S)], fill=sc)
    d.ellipse((cx - 84 * S, ty, cx - 40 * S, ty + 50 * S), fill=sc); d.ellipse((cx + 40 * S, ty, cx + 84 * S, ty + 50 * S), fill=sc)
    d.rectangle((cx - 60 * S, ty, cx + 60 * S, ty + 40 * S), fill=sc)
    d.polygon([(cx + 30 * S, ty + 10 * S), (cx + 84 * S, ty + 24 * S), (cx + 64 * S, ty + 172 * S), (cx + 26 * S, ty + 172 * S)], fill=scd)  # lado sombra
    d.rounded_rectangle((cx - 66 * S, ty + 150 * S, cx + 66 * S, ty + 180 * S), 12 * S, fill=scd)            # puño de la sudadera
    if not coat:
        d.rounded_rectangle((cx - 40 * S, ty + 96 * S, cx + 40 * S, ty + 140 * S), 14 * S, fill=scd)         # bolsillo
        d.line((cx, ty + 30 * S, cx, ty + 150 * S), fill=_mix(sc, 0.6), width=3 * S)                    # cierre
        d.chord((cx - 52 * S, ty - 14 * S, cx + 52 * S, ty + 40 * S), 0, 180, fill=scd)                     # capucha
        for sx in (-1, 1): d.line((cx + sx * 14 * S, ty + 26 * S, cx + sx * 16 * S, ty + 70 * S), fill=WHITE, width=3 * S)  # cordones
    else:
        d.polygon([(cx - 26 * S, ty + 4 * S), (cx + 26 * S, ty + 4 * S), (cx, ty + 90 * S)], fill=SHIRTS[shirt % len(SHIRTS)])
        d.rectangle((cx + 30 * S, ty + 70 * S, cx + 52 * S, ty + 76 * S), fill=(70, 140, 220))
    # ---------- brazos ----------
    shl = (cx - 66 * S, ty + 34 * S); shr = (cx + 66 * S, ty + 34 * S)
    sw = math.sin(t * 2 + seed) * 5
    la, ra, lb, rb = 100 + sw, 80 - sw, -18, 18
    if pose == "phone": ra, rb = 112 + 3 * math.sin(t * 3), 125
    if pose == "arms_up": la, ra, lb, rb = -120 + 10 * math.sin(t * 6), -60 - 10 * math.sin(t * 6), 10, -10
    if pose == "shrug": la, ra, lb, rb = 160, 20, 75, -75
    if pose == "wave": ra, rb = -60, -30 + 25 * math.sin(t * 9)
    if walk is not None and pose == "stand": la, ra = 108 + 16 * math.sin(walk), 72 + 16 * math.sin(walk)
    if card: ra, rb = -50, -10
    L = 130 * S
    hl = _arm(d, shl, la, L, 32 * S, sc, scd, sk, lb, S)
    hr = _arm(d, shr, ra, L if pose != "phone" else 120 * S, 32 * S, sc, scd, sk, rb, S)
    # ---------- cabeza ----------
    hy = 52 * S + breathe + bob
    cx = cx + head_shake * 18 * S * math.sin(t * 14)
    d.rectangle((cx - 18 * S, hy + 140 * S, cx + 18 * S, ty + 12 * S), fill=skd)                          # cuello
    if hair_style == "long":
        d.rounded_rectangle((cx - 82 * S, hy + 10 * S, cx + 82 * S, hy + 206 * S), 64 * S, fill=hc)
    for sx in (-1, 1):                                                                                     # orejas
        d.ellipse((cx + sx * 78 * S - 12 * S, hy + 78 * S, cx + sx * 78 * S + 12 * S, hy + 112 * S), fill=sk if sx < 0 else skd)
    d.ellipse((cx - 76 * S, hy, cx + 76 * S, hy + 164 * S), fill=sk)                                       # cara
    d.chord((cx - 76 * S, hy, cx + 76 * S, hy + 164 * S), 300, 60, fill=skd)                               # lado sombra
    d.ellipse((cx - 70 * S, hy + 4 * S, cx + 64 * S, hy + 160 * S), fill=sk)
    # pelo
    if hair_style in ("short", "long"):
        d.chord((cx - 80 * S, hy - 12 * S, cx + 80 * S, hy + 116 * S), 180, 360, fill=hc)
        d.polygon([(cx - 78 * S, hy + 52 * S), (cx - 40 * S, hy + 30 * S), (cx - 20 * S, hy + 58 * S), (cx + 10 * S, hy + 34 * S), (cx + 30 * S, hy + 60 * S), (cx + 78 * S, hy + 52 * S), (cx + 78 * S, hy + 40 * S), (cx - 78 * S, hy + 40 * S)], fill=hc)
        d.arc((cx - 50 * S, hy - 2 * S, cx + 10 * S, hy + 40 * S), 200, 300, fill=hcl, width=6 * S)
    elif hair_style == "curly":
        for i in range(11):
            a = math.pi * (1.0 + i / 10); r = 70 * S
            px, py = cx + math.cos(a) * r, hy + 62 * S + math.sin(a) * r * 0.9
            d.ellipse((px - 26 * S, py - 26 * S, px + 26 * S, py + 26 * S), fill=hc)
        d.chord((cx - 74 * S, hy - 6 * S, cx + 74 * S, hy + 96 * S), 180, 360, fill=hc)
        for i in range(4): d.arc((cx - 50 * S + i * 26 * S, hy + 2 * S, cx - 30 * S + i * 26 * S, hy + 24 * S), 180, 330, fill=hcl, width=4 * S)
    elif hair_style == "bun":
        d.chord((cx - 78 * S, hy - 8 * S, cx + 78 * S, hy + 104 * S), 180, 360, fill=hc)
        d.ellipse((cx - 32 * S, hy - 56 * S, cx + 32 * S, hy + 6 * S), fill=hc)
        d.arc((cx - 22 * S, hy - 46 * S, cx + 10 * S, hy - 14 * S), 200, 300, fill=hcl, width=5 * S)
    elif hair_style == "cap":
        d.chord((cx - 80 * S, hy - 12 * S, cx + 80 * S, hy + 104 * S), 180, 360, fill=(220, 60, 60))
        d.rounded_rectangle((cx, hy + 38 * S, cx + 110 * S, hy + 56 * S), 9 * S, fill=(190, 46, 46))
        d.ellipse((cx - 8 * S, hy - 16 * S, cx + 8 * S, hy), fill=(190, 46, 46))
    # ---------- cara ----------
    ey = hy + 88 * S
    blink = ((t + seed * 0.7) % 3.1) < 0.12
    lx = 6 * S if pose == "phone" else 0; ly = 9 * S if pose == "phone" else 0
    for sx in (-1, 1):
        ex = cx + sx * 30 * S
        if blink or pose == "sleep":
            d.arc((ex - 14 * S, ey - 6 * S, ex + 14 * S, ey + 10 * S), 20, 160, fill=(40, 30, 40), width=4 * S)
        else:
            ew, eh = 15 * S, (18 if mood == "surprised" else 14) * S
            d.ellipse((ex - ew, ey - eh, ex + ew, ey + eh), fill=(252, 252, 255), outline=(60, 50, 60), width=2 * S)
            ir = (10 if mood == "surprised" else 9) * S
            ix, iy = ex + lx + (2 * S if sx < 0 else 0), ey + ly + 2 * S
            d.ellipse((ix - ir, iy - ir, ix + ir, iy + ir), fill=(110, 70, 40))
            d.ellipse((ix - ir * 0.55, iy - ir * 0.55, ix + ir * 0.55, iy + ir * 0.55), fill=(20, 16, 20))
            d.ellipse((ix + ir * 0.15, iy - ir * 0.65, ix + ir * 0.6, iy - ir * 0.2), fill=WHITE)
            if mood in ("sad", "angry"):
                d.chord((ex - ew - 2 * S, ey - eh - 2 * S, ex + ew + 2 * S, ey + eh * 0.2), 180, 360, fill=sk)   # párpado
        by = ey - (30 if mood == "surprised" else 24) * S
        if mood == "sad": d.line((ex - 15 * S, by + sx * 6 * S, ex + 15 * S, by - sx * 6 * S), fill=hc, width=6 * S)
        elif mood == "angry": d.line((ex - 15 * S, by - sx * 8 * S + 4 * S, ex + 15 * S, by + sx * 8 * S + 4 * S), fill=hc, width=7 * S)
        elif mood == "worried": d.line((ex - 15 * S, by + sx * 5 * S, ex + 15 * S, by - sx * 5 * S), fill=hc, width=6 * S)
        else: d.arc((ex - 16 * S, by - 6 * S, ex + 16 * S, by + 14 * S), 200, 340, fill=hc, width=6 * S)
    d.chord((cx - 6 * S, hy + 100 * S, cx + 12 * S, hy + 122 * S), 0, 360, fill=skd)                         # nariz
    for sx in (-1, 1): d.ellipse((cx + sx * 50 * S - 12 * S, hy + 112 * S, cx + sx * 50 * S + 12 * S, hy + 124 * S), fill=tuple(int(sk[i] * 0.78 + (235, 120, 120)[i] * 0.22) for i in range(3)))
    my = hy + 134 * S
    if mood == "surprised" or mouth > 0.2:
        rr = (9 + 9 * max(mouth, 0.6 if mood == "surprised" else 0)) * S
        d.ellipse((cx - rr * 0.8, my - rr * 0.6, cx + rr * 0.8, my + rr), fill=(110, 30, 44))
        d.chord((cx - rr * 0.6, my + rr * 0.1, cx + rr * 0.6, my + rr * 0.95), 0, 180, fill=(230, 100, 110))
    elif mood == "happy":
        d.chord((cx - 28 * S, my - 18 * S, cx + 28 * S, my + 18 * S), 0, 180, fill=(110, 30, 44))
        d.rectangle((cx - 20 * S, my, cx + 20 * S, my + 5 * S), fill=WHITE)
    elif mood in ("sad", "angry", "worried"):
        d.arc((cx - 20 * S, my, cx + 20 * S, my + 22 * S), 200, 340, fill=(90, 40, 44), width=5 * S)
    else:
        d.arc((cx - 16 * S, my - 10 * S, cx + 16 * S, my + 6 * S), 30, 150, fill=(90, 40, 44), width=5 * S)
    # ---------- accesorios ----------
    if card:
        p = hr
        d.rounded_rectangle((p[0] - 28 * S, p[1] - 48 * S, p[0] + 16 * S, p[1] + 10 * S), 6 * S, fill=(255, 204, 0))
        d.rectangle((p[0] - 28 * S, p[1] - 38 * S, p[0] + 16 * S, p[1] - 30 * S), fill=(40, 40, 50))
    if phone or pose == "phone":
        p = hr
        d.rounded_rectangle((p[0] - 24 * S, p[1] - 50 * S, p[0] + 24 * S, p[1] + 30 * S), 9 * S, fill=(25, 28, 36))
        scr = {"off": (40, 46, 60), "error": RED, "ok": CYAN, "load": (60, 80, 120)}.get(phone_state, (40, 46, 60))
        d.rounded_rectangle((p[0] - 18 * S, p[1] - 43 * S, p[0] + 18 * S, p[1] + 22 * S), 5 * S, fill=scr)
        if phone_state == "error":
            d.line((p[0] - 8 * S, p[1] - 20 * S, p[0] + 8 * S, p[1] - 4 * S), fill=WHITE, width=3 * S)
            d.line((p[0] + 8 * S, p[1] - 20 * S, p[0] - 8 * S, p[1] - 4 * S), fill=WHITE, width=3 * S)
    return im.resize((int(w / S * scale), int(h / S * scale)), Image.LANCZOS)

def activar():
    """Reemplaza characters.person por la v2 en todos los módulos cargados del motor."""
    import sys, characters
    characters.person = person
    for mod in list(sys.modules.values()):
        if mod is not None and getattr(mod, "person", None) is not None and getattr(mod, "__name__", "").startswith(("v0", "kit", "characters", "acabado")):
            try: mod.person = person
            except Exception: pass
