"""Simple LSB test encoder. FOR GENERATING TEST IMAGES ONLY.

It hides a short text in the least significant bits of a PNG's pixels so we
can check whether the detector notices it. The original image is never
modified; a new PNG is written.

Usage:
    python test_encoder.py embed  in.png out.png "secret text"
    python test_encoder.py embed  in.png out.png "secret text" --channels RGB
    python test_encoder.py embed  in.png out.png "secret text" --mode random --seed 7
    python test_encoder.py extract out.png
"""
import argparse
import sys

import numpy as np
from PIL import Image

CHANNEL_INDEX = {"R": 0, "G": 1, "B": 2}


def _slots(shape, channels, mode, nbits, seed):
    """Return the flat positions (in the pixel-by-pixel RGB layout) that will hold bits."""
    h, w, _ = shape
    idx = [CHANNEL_INDEX[c] for c in channels]
    # Slot order: pixel 0 (its chosen channels), pixel 1, ... (sequential writing)
    all_slots = (np.arange(h * w)[:, None] * 3 + np.array(idx)[None, :]).ravel()
    if nbits > len(all_slots):
        raise ValueError(
            f"Message too long: needs {nbits} bits but the image holds {len(all_slots)}."
        )
    if mode == "sequential":
        return all_slots[:nbits]
    rng = np.random.default_rng(seed)
    return all_slots[rng.permutation(len(all_slots))[:nbits]]


def embed_text(rgb, message, channels="R", mode="sequential", seed=0):
    """Return a copy of the (H, W, 3) array with `message` hidden in its LSBs."""
    bits = np.unpackbits(np.frombuffer((message + "\0").encode("utf-8"), dtype=np.uint8))
    slots = _slots(rgb.shape, channels, mode, len(bits), seed)
    out = rgb.copy()
    flat = out.reshape(-1)
    flat[slots] = (flat[slots] & 0xFE) | bits
    return out


def extract_text(rgb, channels="R", mode="sequential", seed=0, max_bits=200000):
    """Read hidden text back (stops at the first zero byte)."""
    nbits = min(max_bits, rgb.shape[0] * rgb.shape[1] * len(channels))
    slots = _slots(rgb.shape, channels, mode, nbits, seed)
    bits = (rgb.reshape(-1)[slots] & 1).astype(np.uint8)
    data = np.packbits(bits[: len(bits) // 8 * 8]).tobytes().split(b"\0")[0]
    return data.decode("utf-8", errors="replace")


def _load_rgb(path):
    with Image.open(path) as img:
        return np.array(img.convert("RGB"), dtype=np.uint8)


def main():
    p = argparse.ArgumentParser(description="LSB test encoder (testing only)")
    p.add_argument("action", choices=["embed", "extract"])
    p.add_argument("input")
    p.add_argument("output", nargs="?")
    p.add_argument("message", nargs="?")
    p.add_argument("--channels", default="R", help="R, G, B or a combination such as RGB")
    p.add_argument("--mode", choices=["sequential", "random"], default="sequential")
    p.add_argument("--seed", type=int, default=0)
    a = p.parse_args()

    if a.action == "embed":
        if not (a.output and a.message):
            sys.exit("embed needs: input output message")
        if not a.output.lower().endswith(".png"):
            sys.exit("Output must be a .png file (JPEG would destroy the hidden bits).")
        stego = embed_text(_load_rgb(a.input), a.message, a.channels, a.mode, a.seed)
        Image.fromarray(stego).save(a.output)
        print(f"Saved {a.output} ({len(a.message)} characters hidden)")
    else:
        # for extract, the second positional argument is not used
        print(extract_text(_load_rgb(a.input), a.channels, a.mode, a.seed))


if __name__ == "__main__":
    main()
