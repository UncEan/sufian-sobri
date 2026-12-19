"""Level 1 cover cards: a few real screens per project on a quiet ground (1200x1350). Run with a Python that has PIL.
Each card only uses screens that belong to that project; nothing is redrawn."""
from PIL import Image, ImageDraw, ImageFilter
import os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "img", "beu")
CARDS = {
    "card-design-system": ["nest-spec", "nest-screen"],
    "card-guideline": ["selected-1", "selected-3", "selected-5"],
    "card-dashboard": ["referral-1", "referral-3", "referral-4"],
    "card-onboarding": ["onboarding-1", "onboarding-2", "onboarding-3"],
}
W, H = 1200, 1350
def rounded(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0) + im.size, r, fill=255)
    out = im.convert("RGBA"); out.putalpha(m); return out
for name, shots in CARDS.items():
    bg = Image.new("RGB", (W, H), (240, 240, 238))
    n = len(shots)
    heights = [820] if n == 2 else [800, 940, 800]
    if n == 2: heights = [700, 960]
    ims = []
    for s, h in zip(shots, heights):
        im = Image.open(os.path.join(R, "screens", s + ".webp")).convert("RGB")
        w = int(im.width * h / im.height); ims.append(rounded(im.resize((w, h), Image.LANCZOS), 36))
    gap = -40 if n == 3 else 40
    total = sum(i.width for i in ims) + gap * (n - 1)
    x = (W - total) // 2
    order = [0, 2, 1] if n == 3 else [0, 1]
    pos = []
    for i in ims:
        pos.append(x); x += i.width + gap
    for k in order:
        i = ims[k]; y = (H - i.height) // 2 + 30
        sh = Image.new("RGBA", (i.width + 120, i.height + 120), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((60, 70, 60 + i.width, 70 + i.height), 36, fill=(0, 0, 0, 55))
        sh = sh.filter(ImageFilter.GaussianBlur(26))
        bg.paste(sh, (pos[k] - 60, y - 60), sh); bg.paste(i, (pos[k], y), i)
    bg.save(os.path.join(R, name + ".webp"), quality=86)
    print(name)
