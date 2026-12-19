"""AI sahne resimlerinden derinlik haritası (Depth Anything V2 Small, Apache-2.0)."""
import sys, os, torch
from PIL import Image
from transformers import pipeline
d = sys.argv[1]
pipe = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device="cpu")
for n in ("s1", "s2", "s3", "s5"):
    im = Image.open(os.path.join(d, f"a_{n}.png")).convert("RGB")
    dep = pipe(im)["depth"].resize(im.size, Image.BICUBIC)
    dep.save(os.path.join(d, f"a_{n}_depth.png"))
    print("✓", n)
