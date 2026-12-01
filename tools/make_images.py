"""Slike za sajt: AVIF + WebP u više širina + JPG za deljenje. python3 tools/make_images.py"""
import glob, os, json
from PIL import Image
SRC = "/home/claude/kuce/review8/img"
OUT = "/home/claude/horizon-site/src/assets/img"
WIDTHS = [640, 1024, 1600, 2400]
meta = {}
for f in sorted(glob.glob(SRC + "/*.jpg")):
    key = os.path.basename(f)[:-4]
    im = Image.open(f).convert("RGB")
    W, H = im.size
    ws = [w for w in WIDTHS if w < W] + [W] if W not in WIDTHS else [w for w in WIDTHS if w <= W]
    ws = sorted(set(min(w, W) for w in ws))
    for w in ws:
        r = im.resize((w, round(H * w / W)), Image.LANCZOS)
        r.save(f"{OUT}/{key}-{w}.webp", "WEBP", quality=78, method=6)
        r.save(f"{OUT}/{key}-{w}.avif", "AVIF", quality=55)
    og = im.resize((1200, round(H * 1200 / W)), Image.LANCZOS) if W >= 1200 else im
    if key in ("hero", "luna_iznad", "terra_iznad"):
        c = og.crop((0, max(0, (og.height - 630) // 2), 1200, max(0, (og.height - 630) // 2) + 630)) if og.height >= 630 else og
        c.save(f"{OUT}/{key}-og.jpg", "JPEG", quality=82, optimize=True, progressive=True)
    meta[key] = {"w": W, "h": H, "widths": ws}
json.dump(meta, open(OUT + "/images.json", "w"), indent=1)
print(len(meta), "slika")
