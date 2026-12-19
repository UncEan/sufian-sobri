"""Smart Spend screens: cut the phones out of the three supplied frames (Understand, Explore, Assess), already rendered to PNG at 2x.
Usage: venv/bin/python -I tools/build_ss.py <dir with Understand.png, Explore.png, Assess.png>"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from segment import screens
from PIL import Image
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "img", "ss"); os.makedirs(OUT, exist_ok=True)
src = sys.argv[1]
for name in ["Understand", "Explore", "Assess"]:
    im, boxes, bg = screens(os.path.join(src, name + ".png"), bg=(68, 68, 68), tol=6)
    W, H = im.size
    boxes.sort(key=lambda b: (round(b[1] / (H * .25)), b[0]))       # reading order: rows, then left to right
    print(name, len(boxes), boxes)
    for i, (x0, y0, x1, y1) in enumerate(boxes, 1):
        s = im.crop((x0, y0, x1, y1)); s = s.resize((560, round(s.height * 560 / s.width)), Image.LANCZOS)
        s.save(os.path.join(OUT, f"{name.lower()}-{i:02d}.webp"), "WEBP", quality=86, method=6)
    xs = [b[0] for b in boxes] + [b[2] for b in boxes]; ys = [b[1] for b in boxes] + [b[3] for b in boxes]
    m = 60; board = im.crop((max(0, min(xs) - m), max(0, min(ys) - m), min(W, max(xs) + m), min(H, max(ys) + m)))
    board = board.resize((1600, round(board.height * 1600 / board.width)), Image.LANCZOS) if board.width > 1600 else board
    board.save(os.path.join(OUT, f"board-{name.lower()}.webp"), "WEBP", quality=84, method=6)
