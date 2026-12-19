"""Level 1 cover images (1600x1000), composed only from each project's own assets.
One rule for all five: content sits inside a 60px safe margin (x 60..1540, y 60..940); sheets and slides use radius 30, phones radius 34.
The three phone covers (Onboarding, Family Banking, Smart Spend) share one geometry: four screens, same height, staggered 80px, equal gaps."""
import os
from PIL import Image, ImageDraw, ImageFilter
A = os.path.join(os.path.dirname(__file__), "..", "assets", "img")
W, H = 1600, 1000

def load(p): return Image.open(os.path.join(A, p)).convert("RGB")
def rounded(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255); o = im.convert("RGBA"); o.putalpha(m); return o
def put(canvas, im, x, y, w=None, h=None, r=28, shadow=True, crop=None):
    if crop: im = im.crop(crop)
    if w and h: im = im.resize((w, h), Image.LANCZOS)
    elif w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    elif h: im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    t = rounded(im, r)
    if shadow:
        sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
        d.rounded_rectangle((x, y + 18, x + im.width, y + im.height + 18), r, fill=(16, 16, 37, 70)); sh = sh.filter(ImageFilter.GaussianBlur(26)); canvas.alpha_composite(sh)
    canvas.alpha_composite(t, (x, y)); return im.size
def save(c, name): c.convert("RGB").save(os.path.join(A, name), "WEBP", quality=84, method=6); print(name)

# 01 Design System: colour ramps, button sheet, card sheet on a cool paper tone
c = Image.new("RGBA", (W, H), (244, 242, 248, 255))
put(c, load("ds/tok-primitives-1.webp"), 60, 70, crop=(0, 120, 1560, 1000), w=780, h=440, r=30)
put(c, load("ds/button_light.webp"), 880, 60, crop=(0, 0, 1600, 1000), w=660, h=412, r=30)
put(c, load("ds/card.webp"), 880, 500, crop=(0, 0, 1600, 1000), w=660, h=412, r=30)
put(c, load("ds/tile_light.webp"), 60, 560, crop=(0, 0, 1600, 640), w=780, h=312, r=30)
save(c, "cover-ds.webp")
# 02 Design Guideline: editorial slides on beige
c = Image.new("RGBA", (W, H), (249, 239, 232, 255))
put(c, load("gl/frame-1.webp"), 60, 60, w=900, h=506, r=30)
put(c, load("gl/frame-4.webp"), 640, 434, w=900, h=506, r=30)
put(c, load("gl/dont-1.webp"), 1060, 60, w=480, h=336, r=30)
put(c, load("gl/type/typesettings.webp"), 60, 620, w=520, h=292, r=30)
save(c, "cover-gl.webp")

SAFE_L, SAFE_R, TOP, PH_H, STAG = 60, 1540, 70, 760, 80
def phones(c, ims):
    ws = [round(im.width * PH_H / im.height) for im in ims]
    gap = (SAFE_R - SAFE_L - sum(ws)) // (len(ims) - 1); x = SAFE_L
    for i, (im, w) in enumerate(zip(ims, ws)):
        put(c, im, x, TOP + (i % 2) * STAG, w=w, h=PH_H, r=34); x += w + gap
def tall(p, ratio):
    im = load(p); return im.crop((0, 0, im.width, min(im.height, round(im.width * ratio))))
# 03 Onboarding: phones along a journey on board-blue
c = Image.new("RGBA", (W, H), (235, 242, 253, 255))
phones(c, [load(p + ".webp") for p in ("ob/splash-screen-01", "ob/product-selection-01", "ob/registration-05", "ob/ekyc-03")])
save(c, "cover-ob.webp")
# 04 Family Banking: main (blue) and supplementary (teal) accounts
c = Image.new("RGBA", (W, H), (222, 226, 232, 255))
phones(c, [tall(p + ".webp", 1399 / 646) for p in ("fb/approval-01", "fb/approval-03", "fb/request-permission-01", "fb/permission-settings-02")])
save(c, "cover-fb.webp")
# 05 Smart Spend: the four verdict screens on the app's pale green
c = Image.new("RGBA", (W, H), (227, 237, 232, 255))
phones(c, [tall("ss/assess-0%d.webp" % i, 1670 / 750) for i in (1, 2, 3, 4)])
save(c, "cover-ss.webp")
