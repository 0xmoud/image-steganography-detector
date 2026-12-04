"""Starts the Image Steganography Detector.

    python main.py                        open the window
    python main.py image.png [more.png]   print a text report for each image
    python main.py image.png --extract    also try to read simple hidden text

The result is a set of hints, not proof.
"""
import argparse
import sys


def run(argv=None):
    parser = argparse.ArgumentParser(
        description="Detect signs of simple LSB steganography in PNG images.",
        epilog="With no image, the window opens.",
    )
    parser.add_argument("images", nargs="*", help="PNG image(s) to analyze")
    parser.add_argument("--extract", action="store_true",
                        help="also try to read text hidden with simple sequential LSB embedding")
    args = parser.parse_args(argv)

    if not args.images:
        if args.extract:
            parser.error("--extract needs at least one image")
        import gui  # imported here so the text mode works even without Tkinter

        gui.main(path="")
        return 0

    from detector import analyze_image, print_report
    from extractor import try_extract
    from image_utils import ImageLoadError, load_png

    status = 0
    for path in args.images:
        try:
            rgb = load_png(path)
        except ImageLoadError as err:
            print(f"[ERROR] {path}: {err}")
            status = 1
            continue
        print_report(analyze_image(rgb), path)
        if args.extract:
            found = try_extract(rgb)
            if not found:
                print("Extract: no readable text found with the simple methods.")
                print("         This does not prove nothing is hidden.")
            for item in found:
                print(f"Extract (channels {item['channels']}): {item['text'][:500]}")
            print()
    return status


if __name__ == "__main__":
    sys.exit(run())
