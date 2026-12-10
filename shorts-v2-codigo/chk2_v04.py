import sys
from v04s_cine import *
import kit_cine
from PIL import Image
n = int(sys.argv[1]); scenes, mo, name, share = SHORTS[n]
sh = Short(n, scenes, mo, base=BASE, share=share); kit_cine._CUR = sh
ts = [0.9] + [round(sh.starts[i] + (sh.starts[i + 1] - sh.starts[i]) * 0.7, 2) for i in range(len(scenes))]
ims = [sh.frame(t).resize((300, 533)) for t in ts]
cols = 5; rows = (len(ims) + cols - 1) // cols
g = Image.new("RGB", (cols * 300, rows * 533))
for i, im in enumerate(ims): g.paste(im, ((i % cols) * 300, (i // cols) * 533))
g.save(f"grid2_v04_{n}.jpg", quality=80)
