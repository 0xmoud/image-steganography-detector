# Image Steganography Detector: Project Scope

## 1. Core concepts
- **Steganography:** hiding data (for example a secret text) inside an ordinary file, such as an image, so that nobody notices it is there.
- **Steganalysis:** analyzing a file to find out whether it may contain hidden data.
- **LSB (Least Significant Bit):** the last bit of a pixel's colour value. Changing it changes the colour by only 1 out of 255, which the eye cannot see, but it can store one bit of a message.

Example: the value 154 is `10011010`. To store the bit 1 we change the last bit and it becomes `10011011`, which is 155.

## 2. What we build
A small desktop tool written in Python that analyzes **PNG** images and looks for signs of **simple LSB hiding**. It:
- gives a cautious verdict, either `Likely normal` or `Potentially suspicious`, never a claim of certainty;
- shows the indicators behind the verdict: LSB ratio, value-pair difference, a check of whether the start of the image looks random, and RS (regular/singular) analysis for the whole image and for the start of the image;
- shows a plot of the LSB planes or the value histograms;
- explains in plain words why the image was flagged or not;
- runs from the command line (`detector.py`) and from a simple Tkinter window (`gui.py`).

**Small extra feature:** a limited reader (`extractor.py`) that shows the hidden text when it was written with simple sequential LSB embedding. It is optional and clearly labelled as best effort.

## 3. Scope boundaries
**In scope:**
- PNG images only
- Basic LSB replacement
- Transparent, rule-based scoring
- Command-line and Tkinter interface
- Reading text hidden with simple sequential LSB embedding (extra, limited)
- Our own test encoder, used only to create test images

**Out of scope (on purpose):**
- Artificial intelligence and model training
- Cloud hosting, databases, user accounts and web frameworks (for example Flask)
- Batch processing
- JPEG and other image formats
- Extracting messages hidden by unknown, encrypted, password-protected or random-position methods

## 4. Wording decision
The tool never says "a hidden message was found". It says **"Likely normal"** or **"Potentially suspicious"**. The score is a count of triggered rules, not a calibrated probability.

## 5. Known limitations
These were measured with the project's own tests (see `RESULTS_ANALYSIS.md`).
- The tool finds hints, not proof.
- On images the thresholds were not tuned on (the held-out and third test sets), it detected **58 of 88 (66%)** of the images with hidden text, and wrongly flagged **2 of 16 (12.5%)** of the clean images. Both false alarms were artificial graphics.
- Very short messages (for example 60 characters) are often missed.
- Textured images (grass, gravel, microscope images) and very dark photos were often missed.
- Smooth artificial graphics can look suspicious even when nothing is hidden.
- Data hidden at random positions is harder to detect, and cannot be read back without the secret seed.
- Other embedding methods, and any other image format, may evade the tool. JPEG compression destroys LSB payloads, which is why only PNG is used.
- Detecting an image does not mean the message can be recovered.
- The test images are few, come from one source, and were hidden with one simple encoder, so the numbers are indicative only.

## 6. Success criteria
- A working PNG detector that is tested on clean images and on images with hidden text.
- Results documented honestly, including the failures and the limits above, with thresholds checked on images that were not used to choose them.
- A user can select an image in the window, press Analyze, and read the verdict, the indicators, the explanation and a plot.
- A clear message is shown when the file is not a PNG or cannot be opened.
- Documentation of installation, how to run the program, and what it can and cannot detect.

## 7. Test images
- `images/clean/` and `images/stego/`: the first set, used to choose the thresholds.
- `images_heldout/`: a second set that was not used to choose any threshold.
- `images_set3/`: a third set, run once with no changes afterwards.
- Every clean image is stored unchanged. Every stego image is a copy with a harmless test message hidden by our own encoder (`test_encoder.py`).
- `manifest*.csv` files list the true label of every image.

## 8. Project files
| File | Purpose |
|---|---|
| `image_utils.py` | Loads PNG files safely, extracts the LSB plane, builds the plots |
| `detector.py` | The indicators, the scoring and the verdict |
| `extractor.py` | Optional reader for simple hidden text |
| `gui.py` | The Tkinter window |
| `test_encoder.py` | Creates test images with hidden text (testing only) |
| `run_tests.py` | Runs the detector on a test set and writes the results table |
| `build_*.py` | Rebuild the test sets (optional) |
| `RESULTS_ANALYSIS.md` | Test results and analysis |
