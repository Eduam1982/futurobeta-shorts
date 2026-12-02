import sys
from v03s_cine import *
from PIL import Image
n = int(sys.argv[1]); scenes, mo, name = SHORTS[n]
sh = Short(n, scenes, mo)
ts = []
for i in range(len(scenes)):
    a, b = sh.starts[i], sh.starts[i + 1]; ts.append(round(a + (b - a) * 0.7, 2))
ts.append(round(sh.vend + 2.5, 2))
import kit_cine; kit_cine._CUR = sh
ims = [sh.frame(t).resize((360, 640)) for t in ts]
cols = 5; rows = (len(ims) + cols - 1) // cols
g = Image.new("RGB", (cols * 360, rows * 640))
for i, im in enumerate(ims): g.paste(im, ((i % cols) * 360, (i // cols) * 640))
g.save(f"grid_s{n}.jpg", quality=82); print(ts, round(sh.T, 1))
