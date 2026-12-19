"""Cut individual mobile screens out of a Figma frame export (PNG). Each frame has a flat background; screens are the large
non-background blobs. Used for the Family Banking and Be U Onboarding screen sequences. Run with the scratchpad venv (numpy, scipy, PIL)."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS = None

def screens(path, bg=None, tol=10, min_h=0.18, min_w=0.025, erode=2, pad=0):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(int)
    H, W = a.shape[:2]
    if bg is None:
        bg = tuple(np.median(a[int(H * .9):H - 4, 8:min(W, 200)].reshape(-1, 3), axis=0).astype(int))
    mask = (np.abs(a - np.array(bg)).max(axis=2) > tol)
    mask = ndi.binary_opening(mask, iterations=erode)
    lab, n = ndi.label(mask)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        if (y1 - y0) >= H * min_h and (x1 - x0) >= W * min_w:
            out.append((x0, y0, x1, y1))
    out.sort(key=lambda b: (round(b[0] / (W * .02)), b[1]))
    return im, out, bg

if __name__ == "__main__":
    import sys
    im, boxes, bg = screens(sys.argv[1])
    print(im.size, bg, len(boxes)); [print(b) for b in boxes]
