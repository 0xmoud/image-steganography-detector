"""Best-effort reader for text hidden with SIMPLE sequential LSB embedding.

It only works when the message was written one bit per pixel value, starting
at the first pixel, in a fixed colour order, and ends with a zero byte (this
is how test_encoder.py hides text). It cannot read data hidden at random
positions, with a password, encrypted, compressed, or by other tools.
Finding readable text is strong evidence; finding nothing proves nothing.

Usage:  python extractor.py image.png
"""
import sys

import numpy as np

from image_utils import ImageLoadError, load_png

MAX_BYTES = 16384          # look at most this far into the image
MIN_CHARS = 6              # shorter "messages" are treated as chance
COMBOS = ("R", "G", "B", "RG", "RB", "GB", "RGB")
_INDEX = {"R": 0, "G": 1, "B": 2}


def _bit_stream(rgb, channels):
    """LSBs of the chosen channels, pixel by pixel (first MAX_BYTES bytes' worth)."""
    idx = [_INDEX[c] for c in channels]
    n_pixels = min(rgb.shape[0] * rgb.shape[1], (MAX_BYTES * 8) // len(idx) + 1)
    pixels = rgb.reshape(-1, 3)[:n_pixels][:, idx]
    return (pixels.reshape(-1) & 1).astype(np.uint8)


def _decode(bits):
    """Return readable text that ends with a zero byte, or None."""
    data = np.packbits(bits[: len(bits) // 8 * 8]).tobytes()
    end = data.find(b"\0")
    if end < MIN_CHARS:      # also covers "no terminator found" (-1)
        return None
    try:
        text = data[:end].decode("utf-8")
    except UnicodeDecodeError:
        return None
    if len(text) < MIN_CHARS:
        return None
    if not all(ch.isprintable() or ch in "\n\r\t" for ch in text):
        return None
    return text


def try_extract(rgb):
    """Try every simple channel combination.

    Returns a list of {"channels": "R", "text": "..."} (longest text first).
    An empty list means nothing readable was found with these simple methods.
    """
    found = []
    for channels in COMBOS:
        text = _decode(_bit_stream(rgb, channels))
        if text is not None:
            found.append({"channels": channels, "text": text})
    found.sort(key=lambda c: len(c["text"]), reverse=True)
    return found


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python extractor.py <image.png>")
        sys.exit(1)
    try:
        results = try_extract(load_png(sys.argv[1]))
    except ImageLoadError as err:
        print(f"[ERROR] {err}")
        sys.exit(1)
    if not results:
        print("No readable text found with the simple methods (sequential LSB).")
        print("This does not prove nothing is hidden.")
    for r in results:
        print(f"Channels {r['channels']}:\n{r['text']}\n")
