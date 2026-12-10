"""Voz Gemini por frases: una sola petición con pausas largas entre frases; luego se corta en frases
y se une con pausas cortas → tiempos exactos. Uso: GKEY=... python3 gtts_frases.py textos.txt N voz/SN.wav linesN.json [Voz]"""
import os, sys, json, base64, re, subprocess, urllib.request, wave
txtf, n, out_wav, out_json = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
voice = sys.argv[5] if len(sys.argv) > 5 else "Puck"
MODEL = os.environ.get("TTS_MODEL", "gemini-3.8-flash-tts")
SPLIT = lambda t: [p for p in re.split(r'(?<=[.!?])\s+(?=[¿¡A-ZÁÉÍÓÚÑ])', t.strip()) if p]
S = SPLIT(open(txtf).read().strip().split("\n")[n - 1])
PREFIX = os.environ.get("TTS_PREFIX", "Lee en español latinoamericano neutro, como un divulgador de tecnología cercano y con energía, ritmo ágil y natural. Haz una pausa larga y clara, de un segundo y medio, al final de cada línea. Solo genera el audio de este texto:")
prompt = PREFIX + "\n" + "\n".join(S)
body = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseModalities": ["AUDIO"],
        "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/" + MODEL + ":generateContent",
                             data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GKEY"]})
raw = out_wav + ".raw.wav"
if os.environ.get("REUSE") and os.path.exists(raw):
    with wave.open(raw) as w: pcm = w.readframes(w.getnframes())
else:
    try:
        r = json.load(urllib.request.urlopen(req, timeout=240))
    except urllib.error.HTTPError as e:
        print("ERROR", e.code, e.read().decode()[:900], file=sys.stderr); sys.exit(1)
    pcm = base64.b64decode(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
    with wave.open(raw, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
dur = len(pcm) / 2 / 24000
log = subprocess.run(["ffmpeg", "-nostdin", "-i", raw, "-af", "silencedetect=noise=-38dB:d=0.12", "-f", "null", "-"], capture_output=True, text=True).stderr
P = [(float(a), float(b)) for a, b in zip(re.findall(r"silence_start: ([\d.]+)", log), re.findall(r"silence_end: ([\d.]+)", log))]
P = [p for p in P if 0.1 < p[0] and p[1] < dur - 0.6]
K = len(S) - 1
# DP v2: duración de cada frase cerca de la esperada (caracteres x ritmo) + preferir pausas largas
L = [len(x) for x in S]
C = [p for p in P if p[1] - p[0] >= 0.15]; M = len(C); INF = 1e18
lead0 = P[0][1] if P and P[0][0] < 0.15 else 0.0
speech = dur - lead0 - sum(min(p[1]-p[0], 1.6) for p in C) * K / max(M, 1)
rate = speech / sum(L)
def segcost(t0, t1, i):
    import math
    e = max(L[i] * rate, 0.6); d = max(t1 - t0, 0.05)
    return 6.0 * abs(math.log(d / e)) ** 2 * (1 + 0.02 * L[i])
best = [[INF] * (M + 1) for _ in range(K + 1)]; back = [[-1] * (M + 1) for _ in range(K + 1)]
# best[k][j]: k cortes, el ultimo en C[j-1]; j=0 => inicio
best[0][0] = 0
for k in range(1, K + 1):
    for j in range(k, M + 1):
        pj = C[j - 1]
        for i in range(k - 1, j):
            if best[k - 1][i] >= INF: continue
            t0 = lead0 if i == 0 else C[i - 1][1]
            if i == 0 and k > 1: continue
            v = best[k - 1][i] + segcost(t0, pj[0], k - 1) - 2.5 * min(pj[1] - pj[0], 1.5)
            if v < best[k][j]: best[k][j] = v; back[k][j] = i
fin = lambda j: best[K][j] + segcost(C[j - 1][1] if j else lead0, dur, K)
j = min(range(K, M + 1), key=fin); longs = []
for k in range(K, 0, -1): longs.append(C[j - 1]); j = back[k][j]
longs = longs[::-1]
print("cortes:", [round(x, 2) for x, y in longs], "largos:", [round(y - x, 2) for x, y in longs], file=sys.stderr)
lead = P[0][1] if P and P[0][0] < 0.15 else 0.0
segs = []
starts_ = [lead] + [b_ for a_, b_ in longs]; ends_ = [a_ for a_, b_ in longs] + [dur]
parts, lines, t = [], [], 0.0
GAP = 0.22
for i in range(len(S)):
    seg_f = f"{out_wav}.p{i}.wav"
    a_, b_ = max(0, starts_[i] - 0.04), min(dur, ends_[i] + 0.06)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-ss", f"{a_:.3f}", "-to", f"{b_:.3f}",
                    "-ar", "48000", "-ac", "1", seg_f], check=True)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", seg_f], capture_output=True, text=True).stdout)
    lines.append([round(t, 3), round(d, 3)]); parts.append(seg_f); t += d + GAP
lst = out_wav + ".txt"
with open(lst, "w") as f:
    for i, p in enumerate(parts):
        f.write(f"file '{os.path.abspath(p)}'\n")
        if i < len(parts) - 1: f.write(f"file '{os.path.abspath(out_wav)}.gap.wav'\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", str(GAP), f"{out_wav}.gap.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:a", "pcm_s16le", out_wav], check=True)
for p in parts + [lst, f"{out_wav}.gap.wav"]: os.remove(p)
json.dump(lines, open(out_json, "w"))
for s, (a, d) in zip(S, lines): print(f"{a:6.2f}-{a+d:6.2f} {s[:50]}", file=sys.stderr)
