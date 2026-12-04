# Attribution Note (Phase 3)

## Reference project
- **kRystalDevv / steganalysis-detector** — https://github.com/kRystalDevv/steganalysis-detector
- Used as a **learning reference only**.

## License check
- The repository has **no LICENSE file**. The README only says "for academic and educational purposes", which is not a clear reuse license.
- **Decision:** no code is copied from it. All code in this project is written by me, based on the publicly described methods (LSB ratio, chi-square on value pairs, even-odd deviation).

## What I learned from it
- Structure: one file for LSB checks, one for histogram checks, one for image loading/plots, and a small test embedder.
- Three heuristics, each flagged when a value falls below a threshold; the image is "suspicious" when 2 of 3 flags trigger.
- Thresholds are fixed starting guesses (not calibrated probabilities).

## What I implemented myself vs. what I will change
| Item | Plan |
|---|---|
| Image loading | Pillow instead of OpenCV (fewer dependencies, PNG only) |
| LSB ratio, chi-square pairs, even-odd deviation | Own implementation from the described formulas |
| Verdict wording | "Likely normal" / "Potentially suspicious" with an explanation, no "confidence" claim |
| Local (region) analysis | New idea from my baseline test, see below |
| Test encoder | My own simple LSB encoder (already written in Phase 1) |

## Baseline results (reference tool run unchanged on my sample images)
| Image | Truth | Reference verdict | Result |
|---|---|---|---|
| python_logo.png | clean | Likely normal (0/3) | Correct |
| python_logo_stego.png | hidden message | Likely normal (0/3) | **Missed** |

## Why it failed
My hidden message used only about 1.8% of the red channel, so whole-image statistics barely changed (LSB ratio 0.8268 for the clean image vs 0.8237 for the stego image). Checking only the first 4,700 red pixels, the LSB ratio is 0.45 in the stego image versus 0.97 in the clean one, so the evidence is there but diluted.

## Next step (Phase 4)
Add a local check (statistics on the first part of the image, since simple encoders write from pixel 0) next to the whole-image checks, and tune thresholds on the clean and stego test images.
