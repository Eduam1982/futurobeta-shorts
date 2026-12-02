"""Cambia el cierre largo (7 s) por uno de 2 s con 'ENVÍASELO A ...' en los Shorts CINE ya renderizados."""
import sys, subprocess, os
import kit_cine as K
from v03s_cine import SHORTS
from kit_cine import *
SHARE = {1: "QUIEN TRABAJE CON CARROS", 2: "QUIEN AME LOS CARROS", 3: "QUIEN ESPERÓ SU CARRO", 4: "QUIEN TENGA CARRO NUEVO",
         5: "QUIEN SOLO USE TARJETA", 6: "QUIEN NO LO SABÍA", 7: "UN FAN DE LA TECNOLOGÍA"}
END = 2.0
n = int(sys.argv[1]); scenes, mo, name = SHORTS[n]
sh = Short(n, scenes, mo); K._CUR = sh
src = "/home/claude/v03s/out/" + name; out = "/home/claude/v03s/out2/" + name; os.makedirs("/home/claude/v03s/out2", exist_ok=True)
T = sh.vend + END
def fr_end(t):
    f = end_frame(t - sh.vend, END, SHARE[n])
    if t < sh.vend + XF:
        prev = sh.scene_at(len(sh.scenes) - 1, sh.vend - 0.01)
        kk = ease_in_out(seg(t, sh.vend, sh.vend + XF)); f.putalpha(int(255 * kk)); prev.alpha_composite(f); f = prev
    ImageDraw.Draw(f).rectangle((0, 0, VW * t / T, 10), fill=YEL)
    return f.convert("RGB")
if len(sys.argv) > 2:
    for t in sys.argv[2:]: fr_end(sh.vend + float(t)).resize((540, 960)).save(f"chk_end{n}_{t}.png")
    sys.exit()
tail = out + ".tail.mp4"
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", tail], stdin=subprocess.PIPE)
nf0 = int(round(sh.vend * FPS)); nf1 = int(round(T * FPS))
for i in range(nf0, nf1): p.stdin.write(fr_end(i / FPS).tobytes())
p.stdin.close(); p.wait()
head = out + ".head.mp4"
# barra de progreso: la cabeza conserva la barra antigua (más lenta); se re-dibuja con un overlay que cubre la franja superior
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-frames:v", str(nf0), "-an",
                "-vf", f"drawbox=x=0:y=0:w=iw:h=10:color=black@1:t=fill,drawbox=x=0:y=0:w='iw*t/{T}':h=10:color=0xFFD23C@1:t=fill",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", head], check=True)
lst = out + ".txt"; open(lst, "w").write(f"file '{head}'\nfile '{tail}'\n")
mudo = out + ".mudo.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", mudo], check=True)
L = int(K.LEAD * 1000)
fc = (f"[1:a]adelay={L}|{L},apad=whole_dur={T}[v0];"
      f"[2:a]atrim={mo}:{mo + T},asetpts=PTS-STARTPTS,apad=whole_dur={T},volume=0.22,afade=t=in:d=0.6,afade=t=out:st={T - 1.0}:d=1.0[m];"
      "[v0]asplit=2[v][sc];[m][sc]sidechaincompress=threshold=0.04:ratio=5:attack=20:release=400[md];"
      "[v][md]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", mudo, "-i", sh.voz, "-i", "/home/claude/video03/music.wav",
                "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{T:.3f}", out], check=True)
for f in (tail, head, lst, mudo): os.remove(f)
print("listo", out, round(T, 1))
