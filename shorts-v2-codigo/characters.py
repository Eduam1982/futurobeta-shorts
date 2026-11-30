"""Personajes originales de Futuro Beta, dibujados por código.
- host(): "Beta", presentador del canal (robot con pantalla-cara). Boca sincronizada con la voz.
- person(): personas planas con poses, expresiones y accesorios.
"""
import math
from PIL import Image, ImageDraw

YEL = (255, 204, 0); RED = (240, 64, 64); CYAN = (64, 214, 255); WHITE = (245, 247, 252)
NAVY2 = (4, 8, 20); GREEN = (70, 210, 120)


def _limb(d, p0, ang, length, width, color):
    x1 = p0[0] + length * math.cos(math.radians(ang)); y1 = p0[1] + length * math.sin(math.radians(ang))
    d.line((p0, (x1, y1)), fill=color, width=width)
    d.ellipse((p0[0] - width / 2, p0[1] - width / 2, p0[0] + width / 2, p0[1] + width / 2), fill=color)
    return (x1, y1)


def host(t, mouth=0.0, mood="neutral", wave=False, point=False, look=(0, 0), scale=1.0, online=True):
    """Beta: cabeza-pantalla, antena, cuerpo cápsula. mouth 0..1 (apertura). mood: neutral/happy/worried/surprised."""
    S = 4  # supersampling
    w, h = 420 * S, 560 * S
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    body = (38, 60, 120); trim = YEL
    bob = 6 * math.sin(t * 2.4) * S
    cx = w / 2
    # piernas
    for sx in (-1, 1):
        d.rounded_rectangle((cx + sx * 50 * S - 18 * S, 450 * S, cx + sx * 50 * S + 18 * S, 530 * S), 14 * S, fill=(28, 44, 90))
        d.rounded_rectangle((cx + sx * 50 * S - 34 * S, 515 * S, cx + sx * 50 * S + 30 * S, 545 * S), 14 * S, fill=(20, 30, 60))
    # cuerpo
    by = 300 * S + bob
    d.rounded_rectangle((cx - 95 * S, by, cx + 95 * S, by + 170 * S), 60 * S, fill=body, outline=trim, width=6 * S)
    d.ellipse((cx - 22 * S, by + 55 * S, cx + 22 * S, by + 99 * S), fill=GREEN if online else RED)
    # brazos
    sh_l = (cx - 92 * S, by + 50 * S); sh_r = (cx + 92 * S, by + 50 * S)
    la = 110 + 8 * math.sin(t * 2)
    ra = 70 - 8 * math.sin(t * 2)
    if wave: ra = -60 + 25 * math.sin(t * 9)
    if point: ra = -10
    hl = _limb(d, sh_l, la, 120 * S, 26 * S, body)
    hr = _limb(d, sh_r, ra, 120 * S, 26 * S, body)
    for p in (hl, hr):
        d.ellipse((p[0] - 22 * S, p[1] - 22 * S, p[0] + 22 * S, p[1] + 22 * S), fill=trim)
    # cuello y cabeza
    hy = 60 * S + bob * 1.2
    d.rectangle((cx - 20 * S, hy + 200 * S, cx + 20 * S, by + 10 * S), fill=(28, 44, 90))
    d.line((cx, hy, cx + 10 * S, hy - 50 * S), fill=(150, 160, 185), width=8 * S)
    blink_ant = (math.sin(t * 5) > 0)
    d.ellipse((cx + 10 * S - 16 * S, hy - 66 * S, cx + 10 * S + 16 * S, hy - 34 * S), fill=YEL if blink_ant or not online else (255, 240, 160))
    d.rounded_rectangle((cx - 150 * S, hy, cx + 150 * S, hy + 215 * S), 56 * S, fill=body, outline=trim, width=7 * S)
    d.rounded_rectangle((cx - 122 * S, hy + 26 * S, cx + 122 * S, hy + 190 * S), 40 * S, fill=(8, 14, 30))
    # orejas
    for sx in (-1, 1):
        d.rounded_rectangle((cx + sx * 150 * S - 14 * S, hy + 70 * S, cx + sx * 150 * S + 14 * S, hy + 140 * S), 10 * S, fill=trim)
    # ojos
    ey = hy + 95 * S
    blink = (t % 3.3) < 0.13
    lx, ly = look
    for sx in (-1, 1):
        ex = cx + sx * 55 * S
        if blink:
            d.line((ex - 26 * S, ey, ex + 26 * S, ey), fill=CYAN, width=9 * S)
        elif mood == "happy":
            d.arc((ex - 28 * S, ey - 16 * S, ex + 28 * S, ey + 30 * S), 200, 340, fill=CYAN, width=10 * S)
        else:
            r = 30 * S if mood == "surprised" else 26 * S
            d.ellipse((ex - r, ey - r * 1.15, ex + r, ey + r * 1.15), fill=CYAN)
            d.ellipse((ex - 10 * S + lx * 8 * S, ey - 12 * S + ly * 8 * S, ex + 8 * S + lx * 8 * S, ey + 6 * S + ly * 8 * S), fill=WHITE)
        if mood == "worried":
            d.line((ex - 26 * S, ey - 48 * S - sx * 10 * S, ex + 26 * S, ey - 48 * S + sx * 10 * S), fill=CYAN, width=7 * S)
    # boca
    my = hy + 150 * S
    o = max(0.0, min(1.0, mouth))
    if o > 0.06:
        d.rounded_rectangle((cx - 34 * S, my - (6 + 22 * o) * S, cx + 34 * S, my + (6 + 22 * o) * S), 18 * S, fill=CYAN)
        d.rounded_rectangle((cx - 22 * S, my + (2 + 8 * o) * S, cx + 22 * S, my + (6 + 20 * o) * S), 10 * S, fill=(30, 120, 160))
    elif mood == "worried":
        d.arc((cx - 32 * S, my, cx + 32 * S, my + 34 * S), 200, 340, fill=CYAN, width=8 * S)
    else:
        d.arc((cx - 34 * S, my - 26 * S, cx + 34 * S, my + 10 * S), 20, 160, fill=CYAN, width=8 * S)
    out = im.resize((int(w / S * scale), int(h / S * scale)), Image.LANCZOS)
    return out


SKINS = [(241, 194, 160), (198, 134, 96), (141, 85, 54), (224, 172, 125), (110, 68, 44)]
HAIRS = [(40, 28, 20), (90, 60, 30), (20, 20, 24), (170, 120, 60), (60, 40, 30)]
SHIRTS = [(220, 80, 80), (70, 140, 220), (80, 180, 120), (240, 170, 60), (150, 90, 200), (60, 70, 90)]


def person(t, skin=0, hair=0, shirt=0, hair_style="short", mood="neutral", pose="stand", phone=False,
           phone_state="off", seed=0, scale=1.0, sitting=False, mouth=0.0, walk=None, head_shake=0.0, card=False, coat=False):
    """Persona plana. pose: stand/phone/arms_up/shrug/wave/sleep. mood: neutral/happy/sad/surprised/angry."""
    S = 3
    w, h = 300 * S, 560 * S
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sk = SKINS[skin % len(SKINS)]; hc = HAIRS[hair % len(HAIRS)]; sc = SHIRTS[shirt % len(SHIRTS)]
    pants = (40, 50, 80)
    cx = w / 2
    breathe = 3 * math.sin(t * 2 + seed) * S
    # piernas
    bob = 0
    if walk is not None:
        bob = -abs(math.sin(walk)) * 10 * S
        for sx in (-1, 1):
            lift = max(0.0, math.sin(walk) * sx) * 34 * S
            x = cx + sx * 26 * S
            d.rounded_rectangle((x - 20 * S, 360 * S + bob, x + 20 * S, 520 * S - lift), 16 * S, fill=pants)
            d.rounded_rectangle((x - 26 * S, 505 * S - lift, x + 30 * S, 535 * S - lift), 12 * S, fill=(30, 30, 36))
    elif not sitting:
        for sx in (-1, 1):
            d.rounded_rectangle((cx + sx * 26 * S - 20 * S, 360 * S, cx + sx * 26 * S + 20 * S, 520 * S), 16 * S, fill=pants)
            d.rounded_rectangle((cx + sx * 26 * S - 26 * S, 505 * S, cx + sx * 26 * S + 30 * S, 535 * S), 12 * S, fill=(30, 30, 36))
    # torso
    ty = 210 * S + breathe + bob
    if coat: sc, inner = (236, 240, 246), sc
    d.rounded_rectangle((cx - 70 * S, ty, cx + 70 * S, ty + 170 * S), 46 * S, fill=sc)
    if coat:
        d.rounded_rectangle((cx - 74 * S, ty + 60 * S, cx + 74 * S, ty + 215 * S), 20 * S, fill=sc)
        d.polygon([(cx - 26 * S, ty + 4 * S), (cx + 26 * S, ty + 4 * S), (cx, ty + 90 * S)], fill=inner)
        d.line((cx, ty + 90 * S, cx, ty + 210 * S), fill=(200, 205, 215), width=3 * S)
        d.rectangle((cx + 30 * S, ty + 70 * S, cx + 52 * S, ty + 76 * S), fill=(70, 140, 220))
    # brazos
    shl = (cx - 62 * S, ty + 30 * S); shr = (cx + 62 * S, ty + 30 * S)
    sw = math.sin(t * 2 + seed) * 5
    la, ra = 100 + sw, 80 - sw
    if pose == "phone": ra = 168 + 3 * math.sin(t * 3); la = 100
    if pose == "arms_up": la, ra = -130 + 10 * math.sin(t * 6), -50 - 10 * math.sin(t * 6)
    if pose == "shrug": la, ra = 160, 20
    if pose == "wave": ra = -70 + 25 * math.sin(t * 9)
    if walk is not None and pose == "stand": la, ra = 112 + 16 * math.sin(walk), 68 + 16 * math.sin(walk)
    if card: ra = -55
    hl = _limb(d, shl, la, 125 * S, 30 * S, sc)
    hr = _limb(d, shr, ra, (90 * S if card else 125 * S) if pose != "phone" else 70 * S, 30 * S, sc)
    for p in (hl, hr):
        d.ellipse((p[0] - 17 * S, p[1] - 17 * S, p[0] + 17 * S, p[1] + 17 * S), fill=sk)
    # cabeza
    hy = 60 * S + breathe + bob
    cxb = cx
    cx = cx + head_shake * 18 * S * math.sin(t * 14)
    d.rectangle((cx - 16 * S, hy + 130 * S, cx + 16 * S, ty + 10 * S), fill=sk)
    if hair_style == "long":
        d.rounded_rectangle((cx - 78 * S, hy + 10 * S, cx + 78 * S, hy + 190 * S), 60 * S, fill=hc)
    d.ellipse((cx - 70 * S, hy, cx + 70 * S, hy + 150 * S), fill=sk)
    if hair_style in ("short", "long"):
        d.chord((cx - 74 * S, hy - 8 * S, cx + 74 * S, hy + 110 * S), 180, 360, fill=hc)
    elif hair_style == "bun":
        d.chord((cx - 72 * S, hy - 6 * S, cx + 72 * S, hy + 100 * S), 180, 360, fill=hc)
        d.ellipse((cx - 30 * S, hy - 50 * S, cx + 30 * S, hy + 6 * S), fill=hc)
    elif hair_style == "cap":
        d.chord((cx - 74 * S, hy - 10 * S, cx + 74 * S, hy + 100 * S), 180, 360, fill=(220, 60, 60))
        d.rounded_rectangle((cx, hy + 36 * S, cx + 100 * S, hy + 52 * S), 8 * S, fill=(200, 50, 50))
    # cara
    ey = hy + 78 * S
    blink = ((t + seed * 0.7) % 3.1) < 0.12
    eye_dx = 6 * S if pose == "phone" else 0
    eye_dy = 8 * S if pose == "phone" else 0
    for sx in (-1, 1):
        ex = cx + sx * 26 * S + eye_dx
        if blink or pose == "sleep":
            d.line((ex - 9 * S, ey + eye_dy, ex + 9 * S, ey + eye_dy), fill=(30, 30, 40), width=4 * S)
        else:
            r = 10 * S if mood == "surprised" else 7 * S
            d.ellipse((ex - r, ey - r + eye_dy, ex + r, ey + r + eye_dy), fill=(30, 30, 40))
        # cejas
        if mood == "sad": d.line((ex - 12 * S, ey - 18 * S - sx * 5 * S, ex + 12 * S, ey - 18 * S + sx * 5 * S), fill=hc, width=4 * S)
        elif mood == "angry": d.line((ex - 12 * S, ey - 22 * S + sx * 6 * S, ex + 12 * S, ey - 22 * S - sx * 6 * S), fill=hc, width=5 * S)
        elif mood == "surprised": d.arc((ex - 12 * S, ey - 30 * S, ex + 12 * S, ey - 12 * S), 200, 340, fill=hc, width=4 * S)
    my = hy + 112 * S
    if mood == "surprised" or mouth > 0.2:
        rr = (8 + 8 * max(mouth, 0.6 if mood == "surprised" else 0)) * S
        d.ellipse((cx - rr * 0.8, my - rr * 0.6, cx + rr * 0.8, my + rr), fill=(120, 40, 50))
    elif mood == "happy":
        d.chord((cx - 24 * S, my - 16 * S, cx + 24 * S, my + 14 * S), 0, 180, fill=(120, 40, 50))
    elif mood in ("sad", "angry"):
        d.arc((cx - 18 * S, my, cx + 18 * S, my + 20 * S), 200, 340, fill=(80, 40, 40), width=4 * S)
    else:
        d.line((cx - 12 * S, my + 4 * S, cx + 12 * S, my + 4 * S), fill=(80, 40, 40), width=4 * S)
    if card:
        p = hr
        d.rounded_rectangle((p[0] - 26 * S, p[1] - 44 * S, p[0] + 14 * S, p[1] + 10 * S), 6 * S, fill=(255, 204, 0))
        d.rectangle((p[0] - 26 * S, p[1] - 34 * S, p[0] + 14 * S, p[1] - 26 * S), fill=(40, 40, 50))
    # celular
    if phone or pose == "phone":
        p = hr
        d.rounded_rectangle((p[0] - 22 * S, p[1] - 44 * S, p[0] + 22 * S, p[1] + 30 * S), 8 * S, fill=(25, 28, 36))
        scr = {"off": (40, 46, 60), "error": RED, "ok": CYAN, "load": (60, 80, 120)}[phone_state]
        d.rounded_rectangle((p[0] - 16 * S, p[1] - 38 * S, p[0] + 16 * S, p[1] + 22 * S), 5 * S, fill=scr)
        if phone_state == "error":
            d.line((p[0] - 8 * S, p[1] - 16 * S, p[0] + 8 * S, p[1]), fill=WHITE, width=3 * S)
            d.line((p[0] + 8 * S, p[1] - 16 * S, p[0] - 8 * S, p[1]), fill=WHITE, width=3 * S)
    return im.resize((int(w / S * scale), int(h / S * scale)), Image.LANCZOS)


def bed_scene(t, wake_t=1.2, phone_state="load"):
    """Persona en la cama que despierta y mira el celular."""
    from PIL import ImageDraw
    W_, H_ = 900, 520
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 300, 860, 420), 30, fill=(70, 80, 130))
    d.rounded_rectangle((60, 260, 120, 470), 18, fill=(110, 80, 60))
    d.rounded_rectangle((800, 300, 860, 470), 18, fill=(110, 80, 60))
    d.rounded_rectangle((110, 260, 300, 320), 26, fill=(235, 235, 245))
    up = min(1.0, max(0.0, (t - wake_t) / 0.8))
    if up < 1:
        p = person(t, 1, 0, 1, "short", "neutral", "sleep", scale=0.8)
        p = p.rotate(80 * (1 - up), expand=True, resample=Image.BICUBIC)
        im.alpha_composite(p, (150 - int(40 * up), 160 - int(120 * up)))
    else:
        p = person(t, 1, 0, 1, "short", "surprised" if phone_state == "error" else "neutral", "phone",
                   phone_state=phone_state, scale=0.8, sitting=True)
        im.alpha_composite(p, (150, 40))
    d.rounded_rectangle((260, 320, 840, 400), 30, fill=(120, 140, 210))  # cobija
    return im
