"""Writes phone_bg.json: the bottom-edge colour of every phone screen, so a screen shown in a taller
shared frame is padded with its own background instead of white. Run: venv/bin/python -I tools/phone_bg.py"""
import glob, json, os
from PIL import Image
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = {}
for d in ("ob", "fb", "ss"):
    for f in sorted(glob.glob(os.path.join(root, "assets/img", d, "*.webp"))):
        if "board" in os.path.basename(f):
            continue
        im = Image.open(f).convert("RGB"); w, h = im.size
        px = [im.getpixel((x, y)) for y in range(h - 4, h) for x in range(0, w, max(1, w // 24))]
        px.sort(key=sum); r, g, b = px[len(px) // 2]
        out[os.path.relpath(f, root)] = "#%02x%02x%02x" % (r, g, b)
json.dump(out, open(os.path.join(root, "phone_bg.json"), "w"), indent=0)
print(len(out))
