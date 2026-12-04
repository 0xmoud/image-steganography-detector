# Results and Analysis (Phases 4 and 5)

## Versions of the detector compared
| Version | What it checks |
|---|---|
| Reference tool (unchanged, Phase 3) | LSB ratio, chi-square pairs, even-odd deviation on the whole image |
| v1: my detector | Whole-image LSB ratio and pair difference, plus a "start of image looks random" check |
| v2: my detector + RS | v1 plus RS analysis (whole image and start of image) |

## Test sets
- **Tuning set** (`manifest.csv`): 7 clean images and 28 stego images. I used it to choose the thresholds, so its numbers are optimistic.
- **Held-out set** (`manifest_heldout.csv`): 8 different clean images and 40 stego images, with a different message text and random seed, and one new variant (message spread over all three colour channels). No threshold was chosen using it, so it gives the fairer estimate.
- **Third set** (`manifest_set3.csv`): 8 more clean images (photos, microscopy and synthetic graphics), 48 stego images, new message lengths (100, 500, 1,000, 900 over RGB), a green-channel variant, a different text and seed. The detector was run on it once, with no changes afterwards (checked by file hash).
- Every stego image is a copy of a clean image made with my own test encoder (`test_encoder.py`). Original images were never modified.
- Photos come from the scikit-image sample data. Check their licenses before publishing them.

## Results
| | Tuning set | Held-out set |
|---|---|---|
| v1: false positives | 0 of 7 | not run |
| v1: stego detected | 2 of 28 | not run |
| **v2 (final): false positives** | **1 of 7** (synthetic `noisy_gradient`) | **0 of 8** |
| **v2 (final): stego detected** | **22 of 28 (79%)** | **21 of 40 (52%)** |

Held-out detection by message type:

| Method | Message (chars) | Detected |
|---|---|---|
| Sequential, red channel | 60 | 1 of 8 |
| Sequential, red channel | 200 | 5 of 8 |
| Sequential, red channel | 2,000 | 7 of 8 |
| Random positions, red channel | 2,000 | 5 of 8 |
| Sequential, all three channels | 300 | 3 of 8 |

### Third set (final check, no tuning)
- False positives: **2 of 8** clean images. Both are synthetic graphics (`colorwheel`, `checkerboard`): perfectly smooth artificial images make the RS measurement read high even though nothing is hidden.
- Stego detected: **37 of 48 (77%)**.

| Method | Message (chars) | Detected |
|---|---|---|
| Sequential, red | 100 | 5 of 8 |
| Sequential, red | 500 | 7 of 8 |
| Sequential, red | 1,000 | 7 of 8 |
| Random positions, red | 1,000 | 4 of 8 |
| Sequential, all three channels | 900 | 7 of 8 |
| Sequential, green | 500 | 7 of 8 |

Missed: every stego copy of `hubble` (a mostly black space photo, so almost no natural variation to compare against), and most random-position and very short messages.

### Combined estimate on images the detector had not been tuned on (held-out + third set)
- Stego detected: **58 of 88 (66%)**.
- False positives: **2 of 16 clean images (12.5%)**, both synthetic graphics.

The reference tool from Phase 3 correctly judged the clean logo but missed the hidden message in my own logo test image.

## What changed between v1 and v2, and why it helped
Real photos already have random-looking last bits, so "does the start look random?" cannot work on them (v1 detected nothing in photos). RS analysis looks at how the image behaves when last bits are flipped, which changes when data is hidden even if the bits already look random. I first checked that the RS measurement tracks known hidden amounts (2%, 6%, 12%, 25%, 50%, 100%) before adding it. Two uses:
1. **Start of image vs the rest of the same image:** finds messages written from the first pixel.
2. **Whole image:** finds data spread out at random positions.

## Known weaknesses (found by testing)
- **Textured images** such as grass, gravel and microscope cells were often missed, because their natural pixel patterns vary a lot between regions.
- **Short messages** are not detected reliably: 60 characters about 1 in 8, and 200 characters about 5 in 8.
- **Messages spread over all three channels** are harder, since each channel holds only a third of the bits (3 of 8 detected).
- **False positives on synthetic images:** `noisy_gradient` (a smooth vertical gradient with noise) has a top that differs from the rest, and perfectly smooth graphics (`colorwheel`, `checkerboard`) give a high whole-image RS value. Natural content that changes from top to bottom can do the same. The detector is not reliable on artificial graphics.
- **Very dark or nearly constant photos** (such as `hubble`) were missed in every variant.
- Only simple LSB replacement is considered. Other embedding methods may evade it, and JPEG is out of scope.
- The score is a count of triggered rules, not a probability.

## Honest summary
The detector finds simple LSB messages of a few hundred characters or more in many ordinary photos, but it still misses short messages, textured and very dark images, and it wrongly flags some artificial graphics. On images it was not tuned on, it detected 66% of stego images (58 of 88) with 12.5% false positives on clean ones (2 of 16). Those are the numbers to quote, not the 79% from the tuning set.

## Limits of this evaluation
The test images are few (23 clean, 116 stego), all come from the scikit-image samples, and use one simple encoder. All three sets have now been seen, so any further threshold change would need a new, fresh set.

## Optional extra: reading simple hidden text (`extractor.py`)
The project scope lists "extracting unknown messages" as out of scope, so this is a small, clearly limited extra. It tries to read text hidden with simple sequential LSB embedding (one bit per pixel value, from the first pixel, in red, green, blue or a mix, ending with a zero byte), and shows it only if it is readable text of at least 6 characters.

Tested on all three sets:

| Test | Result |
|---|---|
| Sequential messages (all channel choices, 60 to 2,000 characters) | 93 of 93 recovered exactly, with the correct channels |
| Random-position messages | 0 of 23 recovered (expected: the positions depend on a secret seed) |
| Clean images | 0 of 23 produced a false "message" |
| Arabic (UTF-8) text | recovered correctly |

Limits: it cannot read data hidden at random positions, with a password, encrypted, compressed, or by other tools. Finding readable text is strong evidence, but finding nothing proves nothing. Extraction does not depend on the detector's verdict: an image can be read even when the detector missed it, and the detector can flag an image the extractor cannot read.
