"""Shorts v2 — renderizador (formato aprobado por Alexander el 30 nov 2026).
Reglas fijas: vertical 1080x1920 a pantalla completa, título + parte solo los primeros 2 s, gancho de texto
gigante con flash y sacudida, una escena por frase, zoom + flash en cada corte, subtítulos karaoke grandes,
barra de progreso y cierre de suscripción con Beta.

Uso desde un archivo de escenas:
    from kit import *
    render(dict(out=..., voz=..., music=..., cta=..., t0=<seg en la voz>, sents=[...], beats=[(t, fn), ...],
                title="¿...?", parte="PARTE 6 DE 7", hook=[("TEXTO", color, tamaño), ...], next_txt="SIGUE LA PARTE 7"))
"""
from kit_parts import *


# ---------- subtítulos karaoke por frase ----------
def caption_chunks(sents, maxw=6):
    out = []
    for s in sents:
        words = s["text"].split()
        n = max(1, math.ceil(len(words) / maxw))
        per = math.ceil(len(words) / n)
        groups = [words[i:i + per] for i in range(0, len(words), per)]
        total = sum(len(" ".join(g)) for g in groups)
        t = s["start"]
        for g in groups:
            d = (s["end"] - s["start"]) * len(" ".join(g)) / total
            # tiempo por palabra proporcional a sus letras
            L = sum(len(w) + 1 for w in g); acc = t; wt = []
            for w in g:
                wd = d * (len(w) + 1) / L; wt.append((acc, acc + wd)); acc += wd
            out.append((t, t + d, g, wt)); t += d
    return out


def draw_captions(fr, t, chunks, y=1700):
    cur = None
    for c in chunks:
        if c[0] <= t < c[1] + 0.25: cur = c
        if c[0] > t: break
    if not cur: return
    g, wt = cur[2], cur[3]
    k = next((i for i, (a, b) in enumerate(wt) if a <= t < b), len(g) - 1)
    f = F(66, "ExtraBold")
    lines = wrap(" ".join(g), f, 940)
    yy = y - (len(lines) - 1) * 42
    wmax = max(f.getlength(l) for l in lines) + 28 * 6
    ly, ld = layer(); ld.rounded_rectangle((VW / 2 - wmax / 2 - 30, yy - 56, VW / 2 + wmax / 2 + 30, yy + (len(lines) - 1) * 84 + 56), 26, fill=(0, 0, 0, 130)); fr.alpha_composite(ly)
    idx = 0
    for l in lines:
        ws = l.split()
        ims = [text_img(w, 66, YEL if idx + j == k else WHITE) for j, w in enumerate(ws)]
        gap = 28
        total = sum(im.width - 20 for im in ims) + gap * (len(ws) - 1)
        xx = VW / 2 - total / 2
        for j, im in enumerate(ims):
            sc = 1.08 if idx + j == k else 1.0
            paste(fr, im, xx + (im.width - 20) / 2, yy, 1.0, sc)
            xx += im.width - 20 + gap
        idx += len(ws); yy += 84


# ---------- cierre de suscripción ----------
def cta_frame(t, dur, env, next_txt):
    fr = space_bg(t)
    fr.alpha_composite(radial(1200, (40, 120, 255), 120, 1.5), (VW // 2 - 600, 700 - 600))
    mo = float(env[min(len(env) - 1, int(t * FPS))]) if env is not None else 0.4 * max(0, math.sin(t * 15))
    hm = host(t, mo, "happy", wave=True, scale=1.15)
    k = ease_back(clamp(t / 0.5), 2)
    paste(fr, hm, VW / 2, 820, 1.0, 0.4 + 0.6 * k)
    # botón suscribirse con clic
    tc = min(1.6, dur - 1.2)
    pressed = t > tc
    btn = Image.new("RGBA", (640, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(btn)
    d.rounded_rectangle((0, 0, 639, 149), 75, fill=(90, 96, 112) if pressed else RED)
    f = F(64, "ExtraBold"); txt = "SUSCRITO ✓" if pressed else "SUSCRÍBETE"
    txt = "SUSCRITO" if pressed else "SUSCRÍBETE"
    d.text((320 - f.getlength(txt) / 2, 36), txt, font=f, fill=WHITE)
    bs = 1.0 - (0.08 if tc < t < tc + 0.15 else 0)
    paste(fr, btn, VW / 2, 1360, clamp(t * 3), bs * (0.5 + 0.5 * ease_back(clamp(t / 0.5))))
    # mano/cursor que llega y hace clic
    hx = VW / 2 + 150 + 300 * (1 - ease_out(clamp((t - 0.4) / 1.0)))
    hy = 1410 + 260 * (1 - ease_out(clamp((t - 0.4) / 1.0)))
    cur = Image.new("RGBA", (90, 120), (0, 0, 0, 0)); cd = ImageDraw.Draw(cur)
    cd.polygon([(10, 5), (10, 95), (32, 74), (50, 112), (64, 105), (46, 68), (78, 66)], fill=WHITE, outline=(20, 20, 30))
    paste(fr, cur, hx, hy, clamp((t - 0.3) * 3))
    if pressed:
        fr.alpha_composite(sparks(t - tc, VW / 2, 1360, 24, 0.7, 3, YEL))
    if next_txt and t > 0.3:
        paste(fr, chip(next_txt, YEL, 52), VW / 2, 1580, clamp((t - 0.3) * 3), 0.6 + 0.4 * ease_back(clamp((t - 0.3) * 2.5)))
    return fr


def load_env(path):
    with wave.open(path) as w:
        sr = w.getframerate(); n = w.getnframes(); ch = w.getnchannels()
        a = np.frombuffer(w.readframes(n), np.int16).astype(np.float32)
    if ch > 1: a = a.reshape(-1, ch).mean(1)
    hop = sr // FPS
    r = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a) - hop, hop)]) / 32768
    r = r / (r.max() + 1e-6)
    return np.clip((np.convolve(r, [0.25, 0.5, 0.25], mode="same") - 0.12) * 1.4, 0, 1), len(a) / sr


# ---------- render principal ----------
def render(spec):
    out = spec["out"]; sents = spec["sents"]; beats = sorted(spec["beats"], key=lambda b: b[0])
    total = spec["dur"]
    env, cta_len = (None, 0)
    if spec.get("cta") and os.path.exists(spec["cta"]):
        env, cta_len = load_env(spec["cta"])
    cta_dur = round(cta_len + 0.7, 2) if env is not None else 2.5
    T = total + cta_dur
    chunks = caption_chunks(sents)
    starts = [s["start"] for s in sents]
    cuts = [b[0] for b in beats]
    hook = spec.get("hook", [])

    def frame(t):
        if t >= total:
            fr = cta_frame(t - total, cta_dur, env, spec.get("next_txt"))
            lt = t - total
            if lt < 0.18:
                fr = flash(cam(fr, 1.0 + 0.25 * (1 - lt / 0.18)), 180 * (1 - lt / 0.18))
            d = ImageDraw.Draw(fr); d.rectangle((0, 0, VW, 10), fill=YEL)
            return fr.convert("RGB")
        i = max(j for j, c in enumerate(cuts) if c <= t) if t >= cuts[0] else 0
        b0 = beats[i][0]; fn = beats[i][1]
        nxt = beats[i + 1][0] if i + 1 < len(beats) else total
        fr = fn(t - b0, nxt - b0).convert("RGBA")
        lt = t - b0
        # zoom de golpe en cada frase que no coincide con un corte
        ps = [s for s in starts if 0 <= t - s < 0.3 and all(abs(s - c) > 0.3 for c in cuts)]
        if ps:
            fr = cam(fr, 1.0 + 0.06 * (1 - (t - ps[0]) / 0.3))
        if i > 0 and lt < 0.18:  # corte con zoom + flash
            fr = flash(cam(fr, 1.0 + 0.25 * (1 - lt / 0.18)), 180 * (1 - lt / 0.18))
        fr = fr.convert("RGBA")
        # gancho de texto gigante (0-2.4 s)
        if hook and t < 2.4:
            fade = 1 - clamp((t - 2.0) / 0.4)
            ov = Image.new("RGBA", (VW, VH), (0, 0, 0, 0))
            ImageDraw.Draw(ov).rectangle((0, 520, VW, 1120), fill=(0, 0, 0, int(120 * fade)))
            fr.alpha_composite(ov)
            y = 820 - (len(hook) - 1) * 95
            for j, (txt, col, size) in enumerate(hook):
                t0 = 0.05 + j * 0.3
                if t >= t0:
                    k = clamp((t - t0) / 0.35)
                    sc = 0.3 + 0.7 * ease_back(k, 2.4) if k < 1 else 1 + 0.015 * math.sin(t * 8)
                    im = text_img(txt, size, col)
                    if im.width * sc > VW - 40: sc *= (VW - 40) / (im.width * sc)
                    paste(fr, im, VW / 2, y, clamp(k * 3) * fade, sc)
                y += size * 1.05 + 20
            if t < 0.4:
                d = ImageDraw.Draw(fr); d.rectangle((0, 0, VW, 26), fill=RED); d.rectangle((0, VH - 26, VW, VH), fill=RED)
        # título + parte solo al inicio
        out_k = ease_in_out(clamp((t - 1.7) / 0.5))
        if out_k < 1:
            ty = 210 - 360 * out_k
            paste(fr, chip(spec["parte"], RED, 40, WHITE), VW / 2, ty - 70, 1 - out_k)
            tim = text_img(spec["title"], 56, YEL)
            paste(fr, tim, VW / 2, ty + 20, 1 - out_k, min(1.0, (VW - 60) / tim.width))
        draw_captions(fr, t, chunks)
        d = ImageDraw.Draw(fr); d.rectangle((0, 0, int(VW * t / T), 10), fill=YEL)
        return fr.convert("RGB")

    if spec.get("frames"):
        for t in spec["frames"]:
            frame(t).resize((540, 960)).save(f"chk_{t}.png")
        return
    mudo = out + ".mudo.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", mudo], stdin=subprocess.PIPE)
    for n in range(int(T * FPS)):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close()
    if p.wait() != 0: raise SystemExit("ffmpeg falló")
    segs = spec["segs"]; t0 = segs[0][0]; voz = spec["voz"]; mus = spec["music"]
    extra = []
    n = len(segs)
    fc = "[1:a]asplit=%d%s;" % (n, "".join(f"[s{i}]" for i in range(n))) if n > 1 else "[1:a]anull[s0];"
    fc += "".join(f"[s{i}]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b - a - 0.03}:d=0.03[t{i}];" for i, (a, b) in enumerate(segs))
    pieces = "".join(f"[t{i}]" for i in range(n))
    if env is not None:
        fc += f"[3:a]adelay=200|200[ct];{pieces}[ct]concat=n={n + 1}:v=0:a=1,apad=whole_dur={T}[v0];"
        extra = ["-i", spec["cta"]]
    else:
        fc += f"{pieces}concat=n={n}:v=0:a=1,apad=whole_dur={T}[v0];"
    fc += (f"[2:a]atrim={t0}:{t0 + T},asetpts=PTS-STARTPTS,apad=whole_dur={T},volume=0.22,afade=t=out:st={T - 0.8}:d=0.8[m];"
           "[v0]asplit=2[v][sc];[m][sc]sidechaincompress=threshold=0.04:ratio=5:attack=20:release=400[md];"
           "[v][md]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", mudo, "-i", voz, "-i", mus, *extra,
                    "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-shortest", out + ".part.mp4"], check=True)
    os.replace(out + ".part.mp4", out); os.remove(mudo)
    print("short", out, round(T, 1), "s")


def sents_from(timeline, ids, t_off=0.2, skip=0):
    """frases de las escenas ids (en orden) con tiempos relativos al Short.
    Devuelve (segs, dur, sents): segs = trozos [ini, fin] de la voz (segundos absolutos) que se concatenan."""
    tl = {s["id"]: s for s in json.load(open(timeline))}
    segs, out, cur = [], [], 0.0
    for n, i in enumerate(ids):
        sc = tl[i]
        ss = sc["sents"][skip:] if n == 0 else sc["sents"]
        a = sc["start"] + (ss[0]["start"] - 0.15 if n == 0 and skip else (t_off if n == 0 else 0))
        b = sc["start"] + sc["dur"]
        if n == len(ids) - 1: b = min(b, sc["start"] + ss[-1]["end"] + 0.45)
        for x in ss:
            out.append(dict(text=x["text"], start=cur + sc["start"] + x["start"] - a, end=cur + sc["start"] + x["end"] - a))
        segs.append([round(a, 3), round(b, 3)]); cur += b - a
    return segs, cur, out
