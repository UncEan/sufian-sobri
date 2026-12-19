"""Level 1 / Level 2 cover images (1600x1000) composed only from each project's own assets. Smart Spend: cover from its four verdict screens."""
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
put(c, load("gl/frame-1.webp"), 70, 80, w=900, h=506, r=24)
put(c, load("gl/frame-4.webp"), 640, 440, w=900, h=506, r=24)
put(c, load("gl/dont-1.webp"), 1060, 90, w=420, h=294, r=22)
put(c, load("gl/type/typesettings.webp"), 70, 640, w=520, h=292, r=22)
save(c, "cover-gl.webp")
# 03 Onboarding: phones along a journey on board-blue
c = Image.new("RGBA", (W, H), (235, 242, 253, 255))
ids = ["ob/splash-screen-01", "ob/product-selection-01", "ob/registration-05", "ob/ekyc-03", "ob/application-debit-card-01"]
ph = 690; x = 52
for i, p in enumerate(ids[:4]):
    im = load(p + ".webp"); w = round(im.width * ph / im.height); put(c, im, x, 70 + (i % 2) * 90, w=w, h=ph, r=34); x += w + 40
save(c, "cover-ob.webp")
# 04 Family Banking: main (blue) and supplementary (teal) accounts
c = Image.new("RGBA", (W, H), (222, 226, 232, 255))
ids = [("fb/approval-01", 50, 70), ("fb/approval-03", 450, 190), ("fb/request-permission-01", 850, 70), ("fb/permission-settings-02", 1250, 190)]
for p, x, y in ids:
    im = load(p + ".webp"); h1 = round(im.width * 1399 / 646); im = im.crop((0, 0, im.width, min(im.height, h1))); w = 300; h = round(im.height * w / im.width); put(c, im, x, y, w=w, h=h, r=30)
save(c, "cover-fb.webp")

# 05 Smart Spend: the four verdict screens on the app's pale green
c = Image.new("RGBA", (W, H), (227, 237, 232, 255))
ph = [("ss/assess-0%d.webp" % i) for i in (1, 2, 3, 4)]
ims = [load(p) for p in ph]
th = 690; tw = round(th * 750 / 1670)
x = (W - (4 * tw + 3 * 40)) // 2
for k, im in enumerate(ims):
    im = im.crop((0, 0, im.width, round(im.width * 1670 / 750)))
    put(c, im, x + k * (tw + 40), 150 + (k % 2) * 40, w=tw, h=th, r=34)
save(c, "cover-ss.webp")
