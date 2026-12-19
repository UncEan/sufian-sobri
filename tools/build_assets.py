"""Optimise the five new Work projects' source renders into assets/img/<project>/.
Inputs are PNG renders of the source PDFs/SVGs (sips / browser canvas); run with the scratchpad venv (PIL, numpy, scipy)."""
import sys, os, glob, json
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from segment import screens
Image.MAX_IMAGE_PIXELS = None
R = "/private/tmp/claude-502/s/726286952481/scratchpad/"
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "img")

def save(im, path, w=None, q=80):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if w and im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.convert("RGB").save(path, "WEBP", quality=q, method=6)
    return im.size

def autocrop(im, pad=24, tol=6):
    a = np.asarray(im.convert("RGB")).astype(int)
    bg = np.median(a[:6, :].reshape(-1, 3), axis=0)
    m = np.abs(a - bg).max(axis=2) > tol
    ys, xs = np.where(m)
    if not len(ys): return im
    return im.crop((max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, im.width), min(ys.max() + pad, im.height)))

manifest = {}
# ---- Design system: full spec sheets, trimmed ----
for f in sorted(glob.glob(R + "hi/ds/*.png")):
    n = os.path.basename(f)[:-4]
    if n == "light-tokens": continue          # sliced into ds/tok-*.webp (primitives, core, semantic) in a one-off step
    im = autocrop(Image.open(f).convert("RGB"))
    manifest["ds/" + n] = save(im, f"{OUT}/ds/{n}.webp", 1600, 78)
# ---- Guideline slides ----
for f in sorted(glob.glob(R + "hi/gl/*.png")):
    n = os.path.basename(f)[:-4]
    if n == "main-frame": continue            # sliced into 13 panels in gl/type/ in a one-off step
    im = Image.open(f).convert("RGB")
    manifest["gl/" + n] = save(im, f"{OUT}/gl/{n}.webp", 1600 if n != "main-frame" else 5200, 80)
# ---- Onboarding screens (segmented, 1x = 375 wide @2x 750) ----
for f in sorted(glob.glob(R + "obseg/*.png")):
    n = os.path.basename(f)[:-4]
    im = Image.open(f).convert("RGB")
    manifest["ob/" + n] = save(im, f"{OUT}/ob/{n}.webp", 560, 82)
# ---- Family Banking screens ----
for n in ["approval", "permission-settings", "request-permission", "payment-exceed-limit"]:
    im, boxes, _ = screens(R + f"fbout/{n}.png")
    for i, b in enumerate(boxes, 1):
        manifest[f"fb/{n}-{i:02d}"] = save(im.crop(b), f"{OUT}/fb/{n}-{i:02d}.webp", 560, 84)
# ---- Original boards (as designed, for "View original board") ----
for f in sorted(glob.glob(R + "hi/ob/*.png")):
    n = os.path.basename(f)[:-4]
    if n == "ekyc-error-1": continue          # an empty board in the source
    manifest["ob/board-" + n] = save(Image.open(f).convert("RGB"), f"{OUT}/ob/board-{n}.webp", 2200, 74)
for n in ["approval", "permission-settings", "request-permission", "payment-exceed-limit"]:
    manifest["fb/board-" + n] = save(Image.open(R + f"fbout/{n}.png").convert("RGB"), f"{OUT}/fb/board-{n}.webp", 2200, 78)
json.dump(manifest, open(R + "manifest.json", "w"), indent=0)
print(len(manifest), "assets")
