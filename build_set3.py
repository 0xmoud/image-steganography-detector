"""Build a THIRD, fresh test set. Run the detector on it once, without tuning.

Different images from sets 1 and 2, different message lengths, a different
text and seed, and a new variant that hides the message in the green channel.
Large photos are cropped (not resized) so their pixel statistics stay natural.
Needs `pip install scikit-image` (or use set3.zip).
Output: images_set3/clean, images_set3/stego, manifest_set3.csv
"""
import csv
from pathlib import Path

import numpy as np
from PIL import Image

from test_encoder import embed_text, extract_text

ROOT = Path(__file__).parent
CLEAN = ROOT / "images_set3" / "clean"
STEGO = ROOT / "images_set3" / "stego"

SECRET_TEXT = "Package delivered. Password is swordfish, change it after use. "
SEED = 23

# (name, channels, mode, number of characters)
VARIANTS = [
    ("seqR_100", "R", "sequential", 100),
    ("seqR_500", "R", "sequential", 500),
    ("seqR_1000", "R", "sequential", 1000),
    ("randR_1000", "R", "random", 1000),
    ("seqRGB_900", "RGB", "sequential", 900),
    ("seqG_500", "G", "sequential", 500),   # green channel
]


def center_crop(a, size=512):
    h, w = a.shape[:2]
    ch, cw = min(size, h), min(size, w)
    y, x = (h - ch) // 2, (w - cw) // 2
    return a[y:y + ch, x:x + cw]


def main():
    from skimage import data

    def to_rgb(a):
        a = np.asarray(a)
        if a.dtype == bool:
            a = a.astype(np.uint8) * 255
        if a.ndim == 2:
            a = np.stack([a] * 3, -1)
        return a[..., :3].astype(np.uint8)

    sources = {
        "hubble": (to_rgb(center_crop(data.hubble_deep_field())), "scikit-image sample photo (crop)"),
        "motorcycle": (to_rgb(center_crop(data.stereo_motorcycle()[0])), "scikit-image sample photo (crop)"),
        "retina": (to_rgb(center_crop(data.retina())), "scikit-image sample photo (crop)"),
        "clock": (to_rgb(data.clock()), "scikit-image sample photo (gray)"),
        "cell": (to_rgb(data.cell()), "scikit-image microscopy (gray)"),
        "colorwheel": (to_rgb(data.colorwheel()), "scikit-image synthetic graphic"),
        "skimage_logo": (to_rgb(data.logo()), "scikit-image synthetic graphic"),
        "checkerboard": (to_rgb(data.checkerboard()), "scikit-image synthetic graphic"),
    }
    CLEAN.mkdir(parents=True, exist_ok=True)
    STEGO.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, (arr, src) in sources.items():
        Image.fromarray(arr).save(CLEAN / f"{name}.png")
        rows.append([f"images_set3/clean/{name}.png", "clean", name, "none", 0, "-", src])
        rgb = np.array(Image.open(CLEAN / f"{name}.png").convert("RGB"))
        for vname, channels, mode, n in VARIANTS:
            msg = (SECRET_TEXT * (n // len(SECRET_TEXT) + 1))[:n]
            stego = embed_text(rgb, msg, channels, mode, seed=SEED)
            assert extract_text(stego, channels, mode, seed=SEED) == msg
            out = STEGO / f"{name}__{vname}.png"
            Image.fromarray(stego).save(out)
            rows.append([f"images_set3/stego/{out.name}", "stego", name,
                         f"{mode}-{channels}", n, channels, src])

    with open(ROOT / "manifest_set3.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["file", "label", "source_image", "method", "message_chars", "channels", "source"])
        w.writerows(rows)
    print(f"Wrote manifest_set3.csv with {len(rows)} images "
          f"({sum(r[1] == 'clean' for r in rows)} clean, {sum(r[1] == 'stego' for r in rows)} stego)")


if __name__ == "__main__":
    main()
