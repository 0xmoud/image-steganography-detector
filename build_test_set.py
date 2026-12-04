"""Build the labelled test set (images/clean, images/stego, manifest.csv).

Optional: needs `pip install scikit-image` for the sample photos. If you
already have the images/ folders from the test_set.zip, you do not need this.
Clean images are written once and never modified afterwards.
"""
import csv
from pathlib import Path

import numpy as np
from PIL import Image

from test_encoder import embed_text, extract_text

ROOT = Path(__file__).parent
CLEAN = ROOT / "images" / "clean"
STEGO = ROOT / "images" / "stego"

SECRET_TEXT = "This is a harmless test message for the steganography detector. "

# (name, channels, mode, number of characters)
VARIANTS = [
    ("seqR_60", "R", "sequential", 60),
    ("seqR_200", "R", "sequential", 200),
    ("seqR_2000", "R", "sequential", 2000),
    ("randR_2000", "R", "random", 2000),
]


def make_noisy_gradient():
    rng = np.random.default_rng(1)
    h = w = 256
    y, x = np.mgrid[0:h, 0:w]
    g = np.stack([x * 255 // w, y * 255 // h, (x + y) * 255 // (w + h)], -1)
    return np.clip(g + rng.normal(0, 3, g.shape), 0, 255).astype(np.uint8)


def make_clean_images():
    from skimage import data

    def to_rgb(a):
        return np.stack([a] * 3, -1) if a.ndim == 2 else a

    sources = {
        "astronaut": ("scikit-image sample photo", to_rgb(data.astronaut())),
        "coffee": ("scikit-image sample photo", to_rgb(data.coffee())),
        "chelsea_cat": ("scikit-image sample photo", to_rgb(data.chelsea())),
        "camera": ("scikit-image sample photo (gray)", to_rgb(data.camera())),
        "page": ("scikit-image sample document (gray)", to_rgb(data.page())),
    }
    CLEAN.mkdir(parents=True, exist_ok=True)
    meta = {}
    for name, (src, arr) in sources.items():
        Image.fromarray(arr.astype(np.uint8)).save(CLEAN / f"{name}.png")
        meta[name] = src
    # A synthetic image: smooth gradient with light noise (fixed seed, always identical)
    Image.fromarray(make_noisy_gradient()).save(CLEAN / "noisy_gradient.png")
    meta["noisy_gradient"] = "synthetic"
    # The Python logo is committed with the project (images/clean/python_logo.png)
    if (CLEAN / "python_logo.png").exists():
        meta["python_logo"] = "Python logo (committed with the project)"
    else:
        print("Note: images/clean/python_logo.png not found, so it is left out of the test set.")
    return meta


def main():
    meta = make_clean_images()
    STEGO.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, src in meta.items():
        rows.append([f"images/clean/{name}.png", "clean", name, "none", 0, "-", src])
        rgb = np.array(Image.open(CLEAN / f"{name}.png").convert("RGB"))
        for vname, channels, mode, n in VARIANTS:
            msg = (SECRET_TEXT * (n // len(SECRET_TEXT) + 1))[:n]
            stego = embed_text(rgb, msg, channels, mode, seed=7)
            assert extract_text(stego, channels, mode, seed=7) == msg  # sanity check
            out = STEGO / f"{name}__{vname}.png"
            Image.fromarray(stego).save(out)
            rows.append([f"images/stego/{out.name}", "stego", name, f"{mode}-{channels}", n, channels, src])

    with open(ROOT / "manifest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["file", "label", "source_image", "method", "message_chars", "channels", "source"])
        w.writerows(rows)
    print(f"Wrote manifest.csv with {len(rows)} images "
          f"({sum(r[1] == 'clean' for r in rows)} clean, {sum(r[1] == 'stego' for r in rows)} stego)")


if __name__ == "__main__":
    main()
