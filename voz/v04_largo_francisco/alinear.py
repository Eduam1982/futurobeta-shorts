import json, re
L = json.load(open('/home/claude/v04_lines.json'))
B = json.load(open('/home/claude/futurobeta-shorts/voz/v04_largo_francisco/bloques.json'))
ev = [l.split(': ') for l in open('/home/claude/v04/sil.txt').read().split('\n') if l]
sil = []; st = None
for k, v in ev:
    if k == 'silence_start': st = float(v)
    elif st is not None: sil.append((st, float(v))); st = None
mids = [((a + b) / 2, b - a) for a, b in sil]
SPLIT = lambda t: [p for p in re.split(r'(?<=[.!?…:])\s+(?=[¿¡A-ZÁÉÍÓÚÑ])', t.strip()) if p]
out = []
for bi, (text, (b0, bd)) in enumerate(zip(L, B)):
    ss = SPLIT(text); tot = sum(len(s) for s in ss); acc = 0; bounds = [b0]
    cand = [m for m, d in mids if b0 + 0.3 < m < b0 + bd - 0.3]
    for s in ss[:-1]:
        acc += len(s); est = b0 + bd * acc / tot
        near = [m for m in cand if abs(m - est) < 1.5 and m > bounds[-1] + 0.5]
        bounds.append(min(near, key=lambda m: abs(m - est)) if near else est)
    bounds.append(b0 + bd)
    for i, s in enumerate(ss): out.append(dict(b=bi, text=s, start=round(bounds[i], 3), end=round(bounds[i + 1], 3)))
json.dump(out, open('/home/claude/v04/frases.json', 'w'), ensure_ascii=False, indent=0)
for i, o in enumerate(out): print(i, o['b'], o['start'], o['end'], o['text'][:60])
