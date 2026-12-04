# Test results

- Clean images: 8 | false positives: 2
- Stego images: 48 | detected: 37 | missed: 11

## Detection rate by method and message length

| Method | Message (chars) | Detected | Total |
|---|---|---|---|
| random-R | 1000 | 4 | 8 |
| sequential-G | 500 | 7 | 8 |
| sequential-R | 100 | 5 | 8 |
| sequential-R | 500 | 7 | 8 |
| sequential-R | 1000 | 7 | 8 |
| sequential-RGB | 900 | 7 | 8 |

## Every image

| File | Truth | Verdict | Score | Outcome |
|---|---|---|---|---|
| images_set3/clean/hubble.png | clean | Likely normal | 1/7 | correct |
| images_set3/stego/hubble__seqR_100.png | stego | Likely normal | 1/7 | missed |
| images_set3/stego/hubble__seqR_500.png | stego | Likely normal | 1/7 | missed |
| images_set3/stego/hubble__seqR_1000.png | stego | Likely normal | 1/7 | missed |
| images_set3/stego/hubble__randR_1000.png | stego | Likely normal | 1/7 | missed |
| images_set3/stego/hubble__seqRGB_900.png | stego | Likely normal | 1/7 | missed |
| images_set3/stego/hubble__seqG_500.png | stego | Likely normal | 1/7 | missed |
| images_set3/clean/motorcycle.png | clean | Likely normal | 0/7 | correct |
| images_set3/stego/motorcycle__seqR_100.png | stego | Likely normal | 0/7 | missed |
| images_set3/stego/motorcycle__seqR_500.png | stego | Potentially suspicious | 2/7 | correct |
| images_set3/stego/motorcycle__seqR_1000.png | stego | Potentially suspicious | 2/7 | correct |
| images_set3/stego/motorcycle__randR_1000.png | stego | Likely normal | 0/7 | missed |
| images_set3/stego/motorcycle__seqRGB_900.png | stego | Potentially suspicious | 2/7 | correct |
| images_set3/stego/motorcycle__seqG_500.png | stego | Potentially suspicious | 2/7 | correct |
| images_set3/clean/retina.png | clean | Likely normal | 1/7 | correct |
| images_set3/stego/retina__seqR_100.png | stego | Likely normal | 1/7 | missed |
| images_set3/stego/retina__seqR_500.png | stego | Potentially suspicious | 3/7 | correct |
| images_set3/stego/retina__seqR_1000.png | stego | Potentially suspicious | 3/7 | correct |
| images_set3/stego/retina__randR_1000.png | stego | Likely normal | 1/7 | missed |
| images_set3/stego/retina__seqRGB_900.png | stego | Potentially suspicious | 3/7 | correct |
| images_set3/stego/retina__seqG_500.png | stego | Potentially suspicious | 3/7 | correct |
| images_set3/clean/clock.png | clean | Likely normal | 1/7 | correct |
| images_set3/stego/clock__seqR_100.png | stego | Potentially suspicious | 3/7 | correct |
| images_set3/stego/clock__seqR_500.png | stego | Potentially suspicious | 3/7 | correct |
| images_set3/stego/clock__seqR_1000.png | stego | Potentially suspicious | 5/7 | correct |
| images_set3/stego/clock__randR_1000.png | stego | Potentially suspicious | 3/7 | correct |
| images_set3/stego/clock__seqRGB_900.png | stego | Potentially suspicious | 3/7 | correct |
| images_set3/stego/clock__seqG_500.png | stego | Potentially suspicious | 3/7 | correct |
| images_set3/clean/cell.png | clean | Likely normal | 1/7 | correct |
| images_set3/stego/cell__seqR_100.png | stego | Potentially suspicious | 3/7 | correct |
| images_set3/stego/cell__seqR_500.png | stego | Potentially suspicious | 3/7 | correct |
| images_set3/stego/cell__seqR_1000.png | stego | Potentially suspicious | 3/7 | correct |
| images_set3/stego/cell__randR_1000.png | stego | Likely normal | 1/7 | missed |
| images_set3/stego/cell__seqRGB_900.png | stego | Potentially suspicious | 3/7 | correct |
| images_set3/stego/cell__seqG_500.png | stego | Potentially suspicious | 3/7 | correct |
| images_set3/clean/colorwheel.png | clean | Potentially suspicious | 2/7 | false positive |
| images_set3/stego/colorwheel__seqR_100.png | stego | Potentially suspicious | 4/7 | correct |
| images_set3/stego/colorwheel__seqR_500.png | stego | Potentially suspicious | 4/7 | correct |
| images_set3/stego/colorwheel__seqR_1000.png | stego | Potentially suspicious | 4/7 | correct |
| images_set3/stego/colorwheel__randR_1000.png | stego | Potentially suspicious | 2/7 | correct |
| images_set3/stego/colorwheel__seqRGB_900.png | stego | Potentially suspicious | 6/7 | correct |
| images_set3/stego/colorwheel__seqG_500.png | stego | Potentially suspicious | 6/7 | correct |
| images_set3/clean/skimage_logo.png | clean | Likely normal | 0/7 | correct |
| images_set3/stego/skimage_logo__seqR_100.png | stego | Potentially suspicious | 2/7 | correct |
| images_set3/stego/skimage_logo__seqR_500.png | stego | Potentially suspicious | 6/7 | correct |
| images_set3/stego/skimage_logo__seqR_1000.png | stego | Potentially suspicious | 6/7 | correct |
| images_set3/stego/skimage_logo__randR_1000.png | stego | Potentially suspicious | 2/7 | correct |
| images_set3/stego/skimage_logo__seqRGB_900.png | stego | Potentially suspicious | 4/7 | correct |
| images_set3/stego/skimage_logo__seqG_500.png | stego | Potentially suspicious | 4/7 | correct |
| images_set3/clean/checkerboard.png | clean | Potentially suspicious | 2/7 | false positive |
| images_set3/stego/checkerboard__seqR_100.png | stego | Potentially suspicious | 4/7 | correct |
| images_set3/stego/checkerboard__seqR_500.png | stego | Potentially suspicious | 6/7 | correct |
| images_set3/stego/checkerboard__seqR_1000.png | stego | Potentially suspicious | 6/7 | correct |
| images_set3/stego/checkerboard__randR_1000.png | stego | Potentially suspicious | 2/7 | correct |
| images_set3/stego/checkerboard__seqRGB_900.png | stego | Potentially suspicious | 6/7 | correct |
| images_set3/stego/checkerboard__seqG_500.png | stego | Potentially suspicious | 6/7 | correct |
