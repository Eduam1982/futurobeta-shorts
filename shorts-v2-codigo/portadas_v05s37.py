"""Portadas únicas de V05S3-S7 (24 dic 2026). Regla 17: fondo, color, objeto y composición distintos.
Mismo método que la plantilla de claude/CODIGO-PORTADAS.md (SVG + Chromium). Cifras solo del guion."""
import sys, os, math, random
sys.path.insert(0, "/home/claude/shorts_v2")
from characters import person, host
OUT = "/home/claude/portadas37"
os.chdir(OUT)
person(1.0, skin=1, hair=2, shirt=5, mood="surprised", pose="stand", scale=1.6).save("p_surp.png")
person(1.0, skin=1, hair=2, shirt=5, mood="worried", pose="shrug", scale=1.6).save("p_shrug.png")
person(1.0, skin=1, hair=2, shirt=5, mood="happy", pose="stand", scale=1.6).save("p_happy.png")
host(1.0, mood="happy", scale=.6).save("b_happy.png")
host(1.0, mood="worried", scale=.6).save("b_worried.png")

HEAD = '''<meta charset=utf8><style>body{margin:0}text{font-family:Inter,Arial;font-weight:900}</style>
<svg width="1080" height="1920" xmlns="http://www.w3.org/2000/svg"><defs>
<filter id="s" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="16" stdDeviation="14" flood-opacity=".45"/></filter>
<filter id="blur"><feGaussianBlur stdDeviation="40"/></filter>'''
def T(x, y, size, col, txt, anchor="middle", stroke="#10131f"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{col}" text-anchor="{anchor}" stroke="{stroke}" stroke-width="{int(size*0.16)}" paint-order="stroke" stroke-linejoin="round">{txt}</text>'

def s3():  # AGUA: cian brillante, llave gigante seca arriba a la derecha, título abajo a la izquierda
    r = random.Random(1)
    drops = "".join(f'<path d="M{x} {y} q-22 34 0 52 q22 -18 0 -52z" fill="#fff" opacity=".18"/>' for x, y in [(r.randint(40, 1040), r.randint(40, 1880)) for _ in range(40)])
    return HEAD + '''<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#16c2e8"/><stop offset="1" stop-color="#0a5fa8"/></linearGradient></defs>
<rect width="1080" height="1920" fill="url(#g)"/>''' + drops + '''
<g filter="url(#s)"><rect x="360" y="250" width="760" height="150" rx="60" fill="#d9e1ea"/><rect x="420" y="330" width="170" height="330" rx="60" fill="#d9e1ea"/>
<rect x="780" y="150" width="140" height="120" rx="20" fill="#b8c2cf"/><rect x="740" y="120" width="220" height="50" rx="20" fill="#9aa6b5"/></g>
<path d="M505 700 q-46 70 0 108 q46 -38 0 -108z" fill="#bfefff" stroke="#0a3f70" stroke-width="8"/>
<g filter="url(#s)"><rect x="560" y="900" width="430" height="190" rx="44" fill="#fff"/>''' + T(775, 1020, 90, "#e23", "SIN AGUA", stroke="#fff") + '''</g>
<image href="p_surp.png" x="60" y="560" height="560"/>
<image href="b_worried.png" x="870" y="700" width="150"/>
<g filter="url(#s)">''' + T(60, 1300, 118, "#fff", "¿Y SI TAMBIÉN", "start") + T(60, 1450, 150, "#ffd21f", "SE VA EL", "start") + T(60, 1590, 150, "#ffd21f", "AGUA?", "start") + '</g></svg>'

def s4():  # REFRI: naranja con anillo de cuenta regresiva, refrigerador gigante a la izquierda, reloj a la derecha
    ring = "".join(f'<rect x="{770-8}" y="{860-300}" width="16" height="44" rx="8" fill="#fff" opacity="{.9 if a < 120 else .25}" transform="rotate({a} 770 860)"/>' for a in range(0, 360, 12))
    return HEAD + '''<radialGradient id="g" cx=".6" cy=".45" r=".8"><stop offset="0" stop-color="#ffb347"/><stop offset=".6" stop-color="#f26b1d"/><stop offset="1" stop-color="#8a2b0a"/></radialGradient></defs>
<rect width="1080" height="1920" fill="url(#g)"/>
<g filter="url(#s)">''' + T(540, 300, 92, "#fff", "¿CUÁNTO AGUANTA") + T(540, 440, 100, "#ffe14d", "TU REFRIGERADOR?") + '''</g>
<g filter="url(#s)"><rect x="70" y="560" width="430" height="840" rx="40" fill="#f3f6fa" stroke="#9aa6b5" stroke-width="8"/><line x1="70" y1="870" x2="500" y2="870" stroke="#9aa6b5" stroke-width="8"/>
<rect x="440" y="640" width="22" height="160" rx="11" fill="#9aa6b5"/><rect x="440" y="920" width="22" height="240" rx="11" fill="#9aa6b5"/></g>
''' + ring + '''<circle cx="770" cy="860" r="230" fill="#fff" filter="url(#s)"/>''' + T(770, 930, 200, "#e23", "4 H", stroke="#fff") + '''
<g filter="url(#s)"><rect x="560" y="1170" width="440" height="170" rx="40" fill="#1d2440"/>''' + T(780, 1285, 84, "#fff", "CERRADO", stroke="#1d2440") + '''</g>
<image href="p_shrug.png" x="560" y="1330" height="300"/>
<image href="b_happy.png" x="150" y="1420" width="150"/></svg>'''

def s5():  # ARRANQUE EN NEGRO: verde oscuro, rayo gigante al centro saliendo de una presa, título arriba y abajo
    stripes = "".join(f'<rect x="0" y="{y}" width="1080" height="4" fill="#fff" opacity=".05"/>' for y in range(0, 1920, 40))
    return HEAD + '''<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f3b2e"/><stop offset="1" stop-color="#05140f"/></linearGradient></defs>
<rect width="1080" height="1920" fill="url(#g)"/>''' + stripes + '''
<circle cx="540" cy="930" r="420" fill="#34e08a" opacity=".22" filter="url(#blur)"/>
<g filter="url(#s)">''' + T(540, 300, 108, "#fff", "PARA PRENDER") + T(540, 430, 108, "#fff", "LA LUZ…") + '''</g>
<g filter="url(#s)"><polygon points="560,520 760,520 600,880 760,880 420,1360 520,980 360,980" fill="#ffd21f" stroke="#3a2a00" stroke-width="12"/></g>
<rect x="0" y="1330" width="1080" height="80" fill="#2a6fb0"/><polygon points="300,1330 780,1330 900,1460 180,1460" fill="#9aa1ad"/>
<g filter="url(#s)">''' + T(540, 1560, 104, "#ffd21f", "¿SE NECESITA LUZ?") + '''</g>
<image href="b_worried.png" x="860" y="560" width="150"/>
<image href="p_surp.png" x="40" y="1000" height="330"/></svg>'''

def s6():  # NOCHE: violeta con Vía Láctea en diagonal, persona pequeña mirando arriba, título al centro
    r = random.Random(7)
    stars = "".join(f'<circle cx="{r.randint(0,1080)}" cy="{r.randint(0,1920)}" r="{r.choice([1.5,2,2.5,3.5])}" fill="#fff" opacity="{r.uniform(.5,1):.2f}"/>' for _ in range(500))
    return HEAD + '''<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b0b3a"/><stop offset="1" stop-color="#3a1460"/></linearGradient></defs>
<rect width="1080" height="1920" fill="url(#g)"/>
<path d="M-100 1500 C 300 1100, 700 700, 1200 300" stroke="#d9c8ff" stroke-width="260" opacity=".28" fill="none" filter="url(#blur)"/>
<path d="M-100 1500 C 300 1100, 700 700, 1200 300" stroke="#fff" stroke-width="90" opacity=".25" fill="none" filter="url(#blur)"/>''' + stars + '''
<g filter="url(#s)">''' + T(540, 820, 94, "#fff", "LA PRIMERA NOCHE") + T(540, 980, 150, "#ffd21f", "SIN LUZ") + '''</g>
<g filter="url(#s)"><rect x="170" y="1050" width="740" height="130" rx="40" fill="#fff"/>''' + T(540, 1138, 56, "#3a1460", "¿HAS VISTO LA VÍA LÁCTEA?", stroke="#fff") + '''</g>
<rect x="0" y="1530" width="1080" height="390" fill="#0d0820"/>
<image href="p_surp.png" x="430" y="1230" height="330"/>
<image href="b_happy.png" x="870" y="1380" width="140"/></svg>'''

def s7():  # KIT: amarillo con 5 íconos en abanico alrededor de una caja, título arriba a la izquierda
    def icon(cx, cy, col, inner):
        return f'<g filter="url(#s)"><circle cx="{cx}" cy="{cy}" r="125" fill="{col}"/>{inner}</g>'
    water = '<rect x="-40" y="-80" width="80" height="150" rx="22" fill="#e8f4ff"/><rect x="-30" y="-20" width="60" height="80" rx="14" fill="#5aa8f0"/><rect x="-18" y="-100" width="36" height="24" fill="#2a6fd0"/>'
    canx = '<rect x="-45" y="-70" width="90" height="140" rx="14" fill="#d6dae2"/><rect x="-45" y="-35" width="90" height="70" fill="#e04a3c"/>'
    torch = '<rect x="-80" y="-24" width="120" height="48" rx="12" fill="#2a2e3a"/><circle cx="52" cy="0" r="30" fill="#fff6c8"/><polygon points="80,-26 150,-70 150,70 80,26" fill="#fff6c8" opacity=".6"/>'
    radiox = '<rect x="-80" y="-50" width="160" height="100" rx="20" fill="#c86a3a"/><circle cx="-35" cy="0" r="32" fill="#3c281e"/><rect x="10" y="-30" width="55" height="28" rx="6" fill="#ffe69a"/><line x1="50" y1="-50" x2="80" y2="-110" stroke="#333" stroke-width="8"/>'
    bank = '<rect x="-45" y="-75" width="90" height="150" rx="18" fill="#2a2e44"/>' + "".join(f'<rect x="-28" y="{40-i*30}" width="56" height="20" rx="5" fill="#46d27a"/>' for i in range(4))
    pos = [(220, 760), (540, 650), (860, 760), (250, 1110), (830, 1110)]
    icons = [("#1f8fe0", water), ("#e8503c", canx), ("#2d2f45", torch), ("#3aa06a", radiox), ("#7a4cc8", bank)]
    body = "".join(icon(x, y, c, f'<g transform="translate({x} {y})">{inner}</g>') + T(x - 80, y - 85, 60, "#fff", str(i + 1)) for i, ((x, y), (c, inner)) in enumerate(zip(pos, icons)))
    return HEAD + '''<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe14d"/><stop offset="1" stop-color="#f5a623"/></linearGradient></defs>
<rect width="1080" height="1920" fill="url(#g)"/>
<g filter="url(#s)">''' + T(60, 300, 150, "#fff", "5 COSAS", "start", "#5a3a00") + T(60, 450, 112, "#1d2440", "PARA TENER HOY", "start", "#fff") + '''</g>''' + body + '''
<g filter="url(#s)"><polygon points="340,1240 290,1170 520,1200 540,1240" fill="#c49660"/><polygon points="740,1240 790,1170 560,1200 540,1240" fill="#b88a58"/>
<rect x="340" y="1240" width="400" height="260" fill="#d2a268" stroke="#966e46" stroke-width="8"/>''' + T(540, 1395, 72, "#5a3c1e", "TU KIT", stroke="#d2a268") + '''</g>
<image href="b_happy.png" x="70" y="1330" width="150"/>
<image href="p_happy.png" x="780" y="1230" height="330"/></svg>'''

from playwright.sync_api import sync_playwright
jobs = {"V05S3_si_tambien_se_va_el_agua": s3, "V05S4_tu_refrigerador_contra_el_reloj": s4,
        "V05S5_para_prender_la_luz_se_necesita_luz": s5, "V05S6_la_primera_noche_sin_luz": s6,
        "V05S7_cinco_cosas_para_tener_hoy": s7}
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport=dict(width=1080, height=1920))
    for name, f in jobs.items():
        open("c.html", "w").write(f()); g.goto("file://" + OUT + "/c.html"); g.wait_for_timeout(300)
        g.screenshot(path=f"{name}_portada.jpg", type="jpeg", quality=90); print(name)
    b.close()
