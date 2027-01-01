"""Pase de ACABADO para los Shorts (26 dic 2026). Lleva a nuestro motor 2D las ideas del video de las
"12 palabras" que mandó Alexander (que son de 3D), solo las que sirven en 2D y sin créditos:
  - sombra suave de contacto bajo cada personaje (sombras suaves + oclusión ambiental)
  - contorno de tinta en los personajes (contorno de tinta)
  - luz de borde del lado de la luz (luz de borde)
  - mapeo tonal tipo cine: curva en S + sombras frías y luces cálidas (mapeo tonal)
  - brillo suave en las luces (bloom, parte de la niebla/luz)
  - grano fino de película (ruido procedural) y viñeta
Uso: import acabado; acabado.activar()  -> parchea kit_cine.man (personajes) y da grade(img) para el cuadro.
Todo en uint8 con OpenCV para que el render no se vuelva lento."""
import numpy as np, cv2
from PIL import Image
import kit_cine

VW, VH = 1080, 1920

# ---------- personajes ----------
def sprite_fx(p, outline=5, rim=(255, 236, 200), light_dx=-1):
    a = np.array(p.getchannel("A"))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * outline + 1, 2 * outline + 1))
    pad = outline + 2
    a2 = cv2.copyMakeBorder(a, pad, pad, pad, pad, cv2.BORDER_CONSTANT, 0)
    rgb = cv2.copyMakeBorder(np.array(p.convert("RGB")), pad, pad, pad, pad, cv2.BORDER_CONSTANT, 0)
    dil = cv2.dilate(a2, k)
    out = np.zeros((a2.shape[0], a2.shape[1], 4), np.uint8)
    out[..., :3] = (18, 16, 30); out[..., 3] = dil                       # contorno de tinta
    # luz de borde: la parte del cuerpo que queda al descubierto al correr la silueta hacia la luz
    sh = np.roll(a2, (2, 6 * light_dx), axis=(0, 1))
    edge = cv2.subtract(a2, sh)
    edge = cv2.GaussianBlur(edge, (0, 0), 1.6)
    col = rgb.astype(np.uint16)
    e = (edge.astype(np.uint16) * 160 // 255)[..., None]
    col = (col * (255 - e) + np.array(rim, np.uint16) * e) // 255
    body = np.dstack([col.astype(np.uint8), a2])
    o = Image.fromarray(out, "RGBA"); o.alpha_composite(Image.fromarray(body, "RGBA"))
    return o, pad

def man_fx(fr, lt, x, base, s=1.2, **kw):
    p = kit_cine.person(lt, **kw); p = kit_cine.img_scale(p, s)
    w = p.width
    # sombra suave de contacto
    sw, shh = int(w * 0.95), int(w * 0.2)
    m = np.zeros((shh * 3, sw * 2), np.uint8)
    cv2.ellipse(m, (sw, int(shh * 1.5)), (sw // 2, shh // 2), 0, 0, 360, 170, -1)
    m = cv2.GaussianBlur(m, (0, 0), max(3, shh / 3))
    sh = Image.fromarray(np.dstack([np.zeros_like(m)] * 3 + [m]), "RGBA")
    fr.alpha_composite(sh, (int(x - sw), int(base - shh * 1.5)))
    q, pad = sprite_fx(p)
    fr.alpha_composite(q, (int(x - p.width / 2 - pad), int(base - p.height - pad)))

# ---------- cuadro completo ----------
def _lut():
    x = np.arange(256) / 255.0
    s = x + 0.22 * (x - 0.5) * (1 - np.abs(2 * x - 1))          # curva en S suave (contraste)
    s = np.clip(s, 0, 1)
    r = np.clip(s + 0.05 * (s - 0.35) * (s > 0.35), 0, 1)          # luces un poco cálidas
    g = s
    b = np.clip(s + 0.06 * (0.45 - s) * (s < 0.45), 0, 1)          # sombras un poco frías
    return [np.uint8(np.round(c * 255)) for c in (r, g, b)]
LUT_R, LUT_G, LUT_B = _lut()

def set_size(w, h):
    """Prepara viñeta y grano para otro tamaño de cuadro (p. ej. 1920x1080 en videos largos)."""
    global VW, VH, VIGN, VIGN8, GRAIN
    VW, VH = w, h
    _yy, _xx = np.mgrid[0:VH, 0:VW]
    _d = ((_xx - VW / 2) / (VW * 0.78)) ** 2 + ((_yy - VH * 0.47) / (VH * 0.64)) ** 2
    VIGN = np.clip(1 - 0.32 * _d, 0.55, 1.0).astype(np.float32)
    VIGN8 = (VIGN * 255).astype(np.uint8)
    _rng = np.random.default_rng(7)
    GRAIN = [(_rng.normal(0, 5.0, (VH // 2, VW // 2))).astype(np.int8) for _ in range(6)]
set_size(1080, 1920)

def grade(img, t=0.0, bloom=0.22):
    """Mapeo tonal + bloom + grano + viñeta sobre la escena (antes de subtítulos y contador)."""
    a = np.array(img.convert("RGB"))
    a = np.dstack([cv2.LUT(a[..., 0], LUT_R), cv2.LUT(a[..., 1], LUT_G), cv2.LUT(a[..., 2], LUT_B)])
    if bloom > 0:
        sm = cv2.resize(a, (VW // 4, VH // 4), interpolation=cv2.INTER_AREA)
        lum = cv2.cvtColor(sm, cv2.COLOR_RGB2GRAY)
        hi = cv2.bitwise_and(sm, sm, mask=cv2.inRange(lum, 232, 255))
        hi = cv2.GaussianBlur(hi, (0, 0), 7)
        a = cv2.addWeighted(a, 1.0, cv2.resize(hi, (VW, VH), interpolation=cv2.INTER_LINEAR), bloom, 0)
    a = cv2.multiply(a, np.dstack([VIGN8] * 3), scale=1 / 255)
    g = GRAIN[int(t * 12) % len(GRAIN)]
    g = cv2.resize(g.astype(np.int16), (VW, VH), interpolation=cv2.INTER_NEAREST)
    a = np.clip(a.astype(np.int16) + g[..., None], 0, 255).astype(np.uint8)
    return Image.fromarray(a).convert("RGBA")

def activar():
    kit_cine.man = man_fx
    import sys
    for mod in list(sys.modules.values()):
        if mod is not None and getattr(mod, "man", None) is not None and getattr(mod, "__name__", "").startswith(("v0", "kit")):
            try: mod.man = man_fx
            except Exception: pass
