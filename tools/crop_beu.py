#!/usr/bin/env python3
"""Cuts the Be U artboards (assets/img/beu/*.webp) into one file per screen for the Level 4 gallery.
Pixels are not altered: each file is a straight crop of the original artboard, which stays in place.
Needs Pillow:  python3 tools/crop_beu.py"""
import os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets/img/beu")
OUT = os.path.join(SRC, "screens")
os.makedirs(OUT, exist_ok=True)
CROPS = {
    "beu-onboarding.webp": {"onboarding-1": (40, 140, 520, 1250), "onboarding-2": (520, 140, 1000, 1250),
                            "onboarding-3": (1000, 140, 1480, 1250), "onboarding-4": (1480, 140, 1960, 1250)},
    "beu-referral.webp": {"referral-1": (40, 60, 520, 1250), "referral-2": (520, 60, 1000, 1250),
                          "referral-3": (1000, 60, 1480, 1250), "referral-4": (1480, 60, 1960, 1250)},
    "beu-savings.webp": {"nest-screen": (290, 60, 840, 1250), "nest-spec": (880, 190, 1620, 1040)},
    "beu-final.webp": {"selected-1": (40, 40, 430, 1130), "selected-2": (430, 40, 810, 1130), "selected-3": (810, 40, 1190, 1130),
                       "selected-4": (1190, 40, 1570, 1130), "selected-5": (1570, 40, 1960, 1130)},
}
for f, boxes in CROPS.items():
    im = Image.open(os.path.join(SRC, f)).convert("RGB")
    for name, box in boxes.items():
        im.crop(box).save(os.path.join(OUT, name + ".webp"), "WEBP", quality=92, method=6)
        print(name, box[2] - box[0], "x", box[3] - box[1])
