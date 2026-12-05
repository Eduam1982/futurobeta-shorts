import sys
from v02s_cine import *
import kit_cine
from PIL import Image
n = int(sys.argv[1]); scenes, mo, name, share = SHORTS[n]
sh = Short(n, scenes, mo, base=BASE, share=share); kit_cine._CUR = sh
ts = [round(sh.starts[i] + (sh.starts[i + 1] - sh.starts[i]) * 0.7, 2) for i in range(len(scenes))] + [round(sh.vend + 1.5, 2)]
ims = [sh.frame(t).resize((360, 640)) for t in ts]
cols = 5; rows = (len(ims) + cols - 1) // cols
g = Image.new("RGB", (cols * 360, rows * 640))
for i, im in enumerate(ims): g.paste(im, ((i % cols) * 360, (i // cols) * 640))
g.save(f"grid_v02_{n}.jpg", quality=80); print(ts, round(sh.T, 1))
