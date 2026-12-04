"""Build a SEPARATE held-out test set that was not used to choose any threshold.

Different images, a different message text and a different random seed from
build_test_set.py. Needs `pip install scikit-image` (or use heldout_set.zip).
Output: images_heldout/clean, images_heldout/stego, manifest_heldout.csv
"""
import csv
from pathlib import Path

import numpy as np
from PIL import Image

from test_encoder import embed_text, extract_text

ROOT = Path(__file__).parent
CLEAN = ROOT / "images_heldout" / "clean"
STEGO = ROOT / "images_heldout" / "stego"

SECRET_TEXT = "Meet me at the old library at noon, bring the blue folder. "
SEED = 11

# (name, channels, mode, number of characters)
VARIANTS = [
    ("seqR_60", "R", "sequential", 60),
    ("seqR_200", "R", "sequential", 200),
    ("seqR_2000", "R", "sequential", 2000),
    ("randR_2000", "R", "random", 2000),
    ("seqRGB_300", "RGB", "sequential", 300),   # new: all three channels
]


def main():
    from skimage import data

    def to_rgb(a):
        return np.stack([a] * 3, -1) if a.ndim == 2 else a

    sources = {
        "coins": to_rgb(data.coins()),
        "moon": to_rgb(data.moon()),
        "brick": to_rgb(data.brick()),
        "grass": to_rgb(data.grass()),
        "gravel": to_rgb(data.gravel()),
        "cells": to_rgb(data.immunohistochemistry()),
        "rocket": to_rgb(data.rocket()),
        "text_page": to_rgb(data.text()),
    }
    CLEAN.mkdir(parents=True, exist_ok=True)
    STEGO.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, arr in sources.items():
        Image.fromarray(arr.astype(np.uint8)).save(CLEAN / f"{name}.png")
        rows.append([f"images_heldout/clean/{name}.png", "clean", name, "none", 0, "-", "scikit-image sample"])
        rgb = np.array(Image.open(CLEAN / f"{name}.png").convert("RGB"))
        for vname, channels, mode, n in VARIANTS:
            msg = (SECRET_TEXT * (n // len(SECRET_TEXT) + 1))[:n]
            stego = embed_text(rgb, msg, channels, mode, seed=SEED)
            assert extract_text(stego, channels, mode, seed=SEED) == msg
            out = STEGO / f"{name}__{vname}.png"
            Image.fromarray(stego).save(out)
            rows.append([f"images_heldout/stego/{out.name}", "stego", name,
                         f"{mode}-{channels}", n, channels, "scikit-image sample"])

    with open(ROOT / "manifest_heldout.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["file", "label", "source_image", "method", "message_chars", "channels", "source"])
        w.writerows(rows)
    print(f"Wrote manifest_heldout.csv with {len(rows)} images "
          f"({sum(r[1] == 'clean' for r in rows)} clean, {sum(r[1] == 'stego' for r in rows)} stego)")


if __name__ == "__main__":
    main()
