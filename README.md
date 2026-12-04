# Image Steganography Detector

A small Python tool that checks **PNG images** for signs of **simple LSB steganography** (secret data hidden in the last bit of the pixel values). It gives a cautious verdict, shows the indicators behind it, explains the result in plain words, and draws a plot. It runs from a simple desktop window or from the command line.

> The result is a **hint, not proof**. The tool can miss hidden data and can raise false alarms. See [Limitations](#limitations).

![Suspicious image](docs/screenshots/gui_suspicious.png)

## What it does
- Analyzes a PNG image and answers **"Likely normal"** or **"Potentially suspicious"** with a score.
- Shows every indicator, its value, the rule that triggers it, and whether it triggered.
- Explains the verdict in a short text.
- Plots the **LSB planes** or the **value histograms** of the red, green and blue channels.
- Shows a clear message when the file is not a PNG, is missing, or is damaged.
- *Extra, limited:* tries to read text that was hidden with simple sequential LSB embedding.

## Supported formats
| Format | Supported |
|---|---|
| PNG (8-bit RGB, grayscale, palette, with or without transparency) | Yes. Everything is converted to RGB for analysis. |
| JPEG, BMP, GIF and others | No. A clear message is shown. JPEG compression also destroys simple LSB data, which is why only PNG is used. |

## How it works
The tool computes a few simple indicators and adds points when they trigger. The verdict is "Potentially suspicious" when the score reaches 2 or more (maximum 7). The score is a count of triggered rules, **not a probability**.

| Indicator | Idea | Points |
|---|---|---|
| **RS analysis, whole image** | Flip last bits in a controlled way and count whether the image becomes rougher or smoother. Clean images react about the same both ways; hidden data makes the two reactions differ. | 2 |
| **RS analysis, start of image** | The same measurement on the first part of the image, compared with the rest of the same image. Simple encoders write their message from the first pixel. | 2 |
| **Random-looking start** | Does the start of the image have random-looking last bits while the rest does not? | 2 |
| **LSB ratio + value-pair difference** | Hiding random bits balances the last bits (ratio near 0.5) and evens out the counts of values `2k` and `2k+1`. Both must be true. Weak on its own, because many clean images do this too. | 1 |

The thresholds are in the first lines of `detector.py` with explanatory names.

## Installation
Requires **Python 3.10 or newer**. The window uses Tkinter, which is included with the standard Python installer on Windows and macOS (on some Linux systems: `sudo apt install python3-tk`).

**Windows (cmd):**
```
git clone https://github.com/<your-username>/image-steganography-detector.git
cd image-steganography-detector
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

**Linux / macOS:**
```
git clone https://github.com/<your-username>/image-steganography-detector.git
cd image-steganography-detector
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Usage
**Window:**
```
python main.py
```
Press **Choose PNG image...**, select a file, then press **Analyze**. Use the plot buttons to switch between LSB planes and value histograms, and the **Extract text** tab to try to read simple hidden text.

**Command line:**
```
python main.py images/clean/python_logo.png
python main.py images/stego/python_logo__seqR_200.png --extract
```

Two demo images are included: a clean image and a copy with a short harmless text hidden in it.

| Clean image | Image with hidden text | Unsupported file |
|---|---|---|
| ![clean](docs/screenshots/gui_clean.png) | ![extract](docs/screenshots/gui_extract.png) | ![error](docs/screenshots/gui_error.png) |

## Making your own test images
`test_encoder.py` hides a text in a PNG (for testing only) and reads it back:
```
python test_encoder.py embed images/clean/python_logo.png output/my_test.png "hello from me" --channels R
python test_encoder.py extract output/my_test.png
python main.py output/my_test.png
```
Very short messages are usually below what the detector can notice, so try a few hundred characters.

## Results
I tested the detector on three separate sets of images. Every stego image is a copy of a clean image with a harmless text hidden by `test_encoder.py`. Clean images are never modified.

| Set | Clean images wrongly flagged | Stego images detected |
|---|---|---|
| 1. Used to choose the thresholds (optimistic) | 1 of 7 | 22 of 28 (79%) |
| 2. Held-out, not used for tuning | 0 of 8 | 21 of 40 (52%) |
| 3. Fresh, run once with no changes | 2 of 8 | 37 of 48 (77%) |
| **Sets 2 and 3 together** | **2 of 16 (12.5%)** | **58 of 88 (66%)** |

The numbers to trust are those of sets 2 and 3. The two false alarms are artificial graphics (a colour wheel and a checkerboard). For comparison, the reference tool from the plan, run unchanged on my logo images, judged both the clean logo and the logo with hidden text as "likely normal" (it missed the message).

Full tables, the analysis, and what was missed and why are in [RESULTS_ANALYSIS.md](RESULTS_ANALYSIS.md). The project scope is in [scope.md](scope.md).

### Rebuilding the test sets
The repository keeps only two demo images. The three test sets are rebuilt by scripts (they need `scikit-image` for the sample photos) and give identical results:
```
python -m pip install -r requirements-dev.txt
python build_test_set.py
python build_heldout.py
python build_set3.py
python run_tests.py
python run_tests.py manifest_heldout.csv
python run_tests.py manifest_set3.csv
```
Each run writes a results table (`results*.md` and `results*.csv`).

## Limitations
- It finds **hints, not proof**. A flagged image may be clean, and a hidden message may go unnoticed.
- Short messages (for example 60 characters) are often missed.
- Textured images (grass, gravel, microscope images) and very dark photos were often missed.
- Smooth artificial graphics can look suspicious even when nothing is hidden.
- Data hidden at random positions is harder to detect and cannot be read back without the secret seed.
- It only knows simple LSB replacement. Other methods, other formats, encryption or passwords may evade it.
- Detecting an image does not mean the message can be recovered. The extra text reader only works for simple sequential LSB text that ends with a zero byte.
- The test images are few, come from one source, and were hidden with one simple encoder, so the numbers are indicative only.

Use it only on images you are allowed to analyze.

## Project structure
```
image-steganography-detector/
  main.py               starts the window, or analyzes images from the command line
  gui.py                the Tkinter window
  detector.py           indicators, scoring and verdict
  image_utils.py        loads PNG files, builds the plots
  extractor.py          optional reader for simple hidden text
  test_encoder.py       hides text in PNG files (testing only)
  run_tests.py          runs the detector on a test set and writes a results table
  build_*.py            rebuild the three test sets
  manifest*.csv         the true label of every test image
  RESULTS_ANALYSIS.md   test results and analysis
  scope.md              project scope
  docs/screenshots/     images used in this README
  images/               the two demo images (test sets are rebuilt by the scripts)
  output/               generated files
  requirements.txt      packages needed to run the program
  requirements-dev.txt  extra package needed only to rebuild the test sets
```

## Acknowledgements and references
- **Reference project:** [kRystalDevv/steganalysis-detector](https://github.com/kRystalDevv/steganalysis-detector). I studied it and ran it unchanged on my images for comparison. When I checked it (December 2026) it had no LICENSE file, so **no code was copied**; all code here is my own.
- **RS analysis:** the idea comes from J. Fridrich, M. Goljan and R. Du, "Detecting LSB Steganography in Color and Gray-Scale Images", IEEE Multimedia, 2001. I wrote the measurement from the published description and checked it against known amounts of hidden data; it is a simplified use of the idea, not a full reimplementation.
- **Value-pair idea:** related to the chi-square attack by A. Westfeld and A. Pfitzmann, "Attacks on Steganographic Systems", 1999.
- **Libraries:** [Pillow](https://python-pillow.org/), [NumPy](https://numpy.org/), [Matplotlib](https://matplotlib.org/), Tkinter (standard library), and [scikit-image](https://scikit-image.org/) (only to rebuild the test sets; its sample photos keep their own licenses, see its documentation).
- The Python logo is a trademark of the Python Software Foundation and is used here only as a test image.
- Developed with the help of an AI assistant (Claude).
