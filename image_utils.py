"""Helpers for loading PNG images and preparing pixel data."""
from pathlib import Path

import numpy as np
from PIL import Image, UnidentifiedImageError


class ImageLoadError(Exception):
    """Raised when an image cannot be loaded for analysis."""


def load_png(path):
    """Load a PNG file and return its pixels as an (H, W, 3) uint8 RGB array.

    The file is only read, never modified. Raises ImageLoadError with a
    clear message if the file is missing, not a PNG, or unreadable.
    """
    p = Path(path)
    if not p.is_file():
        raise ImageLoadError(f"File not found: {p}")

    try:
        with Image.open(p) as img:
            if img.format != "PNG":
                raise ImageLoadError(
                    f"Unsupported format ({img.format}). Only PNG images are supported."
                )
            return np.array(img.convert("RGB"), dtype=np.uint8)
    except UnidentifiedImageError:
        raise ImageLoadError("This file cannot be read as an image.")
    except OSError as err:
        raise ImageLoadError(f"The image could not be opened (it may be corrupted): {err}")


def lsb_plane(channel):
    """Return the least significant bit of every pixel in one channel (0 or 1)."""
    return (channel & 1).astype(np.uint8)


def lsb_figure(rgb, title="LSB planes"):
    """Figure with the LSB plane of the R, G and B channels (white = bit 1).

    Uses matplotlib's Figure directly (no pyplot), so it is safe to use inside
    a Tkinter program and in background threads.
    """
    from matplotlib.figure import Figure

    fig = Figure(figsize=(9, 3.2), dpi=100)
    axes = fig.subplots(1, 3)
    for i, name in enumerate(("Red", "Green", "Blue")):
        axes[i].imshow(lsb_plane(rgb[..., i]) * 255, cmap="gray", vmin=0, vmax=255,
                       interpolation="nearest")
        axes[i].set_title(f"{name} LSB plane", fontsize=10)
        axes[i].axis("off")
    fig.suptitle(title, fontsize=11)
    fig.tight_layout()
    return fig


def histogram_figure(rgb, title="Value histograms"):
    """Figure with the pixel-value histogram of each colour channel."""
    from matplotlib.figure import Figure

    fig = Figure(figsize=(9, 3.2), dpi=100)
    axes = fig.subplots(1, 3, sharey=False)
    for i, (name, color) in enumerate((("Red", "#c0392b"), ("Green", "#1e8449"), ("Blue", "#2471a3"))):
        counts = np.bincount(rgb[..., i].ravel(), minlength=256)
        axes[i].bar(np.arange(256), counts, width=1.0, color=color)
        axes[i].set_title(f"{name} values", fontsize=10)
        axes[i].set_xlim(0, 255)
        axes[i].tick_params(labelsize=8)
    fig.suptitle(title, fontsize=11)
    fig.tight_layout()
    return fig


def figure_png_bytes(fig):
    """Render a Figure to PNG bytes (used to show it inside the window)."""
    import io

    from matplotlib.backends.backend_agg import FigureCanvasAgg

    buf = io.BytesIO()
    FigureCanvasAgg(fig).print_png(buf)
    return buf.getvalue()


def save_lsb_plot(rgb, out_path, title="LSB planes"):
    """Save the LSB plane figure to a PNG file."""
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_bytes(figure_png_bytes(lsb_figure(rgb, title)))
    return str(out_path)
