"""Phase 2 check: make sure the environment works by opening an image."""
import sys
from pathlib import Path

import matplotlib
import numpy as np
import PIL
from PIL import Image

print("Python    :", sys.version.split()[0])
print("Pillow    :", PIL.__version__)
print("NumPy     :", np.__version__)
print("Matplotlib:", matplotlib.__version__)

path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("images/clean/python_logo.png")
img = Image.open(path).convert("RGB")
pixels = np.array(img)

print(f"\nOpened   : {path}")
print("Size     :", img.size, "(width, height)")
print("Array    :", pixels.shape, pixels.dtype)

# First tiny taste of LSB: the least significant bit of the red channel.
lsb = pixels[..., 0] & 1
print("Red LSB ones ratio:", round(float(lsb.mean()), 4))
print("\nEnvironment OK")
