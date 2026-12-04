# Test results

- Clean images: 8 | false positives: 0
- Stego images: 40 | detected: 21 | missed: 19

## Detection rate by method and message length

| Method | Message (chars) | Detected | Total |
|---|---|---|---|
| random-R | 2000 | 5 | 8 |
| sequential-R | 60 | 1 | 8 |
| sequential-R | 200 | 5 | 8 |
| sequential-R | 2000 | 7 | 8 |
| sequential-RGB | 300 | 3 | 8 |

## Every image

| File | Truth | Verdict | Score | Outcome |
|---|---|---|---|---|
| images_heldout/clean/coins.png | clean | Likely normal | 1/7 | correct |
| images_heldout/stego/coins__seqR_60.png | stego | Likely normal | 1/7 | missed |
| images_heldout/stego/coins__seqR_200.png | stego | Potentially suspicious | 3/7 | correct |
| images_heldout/stego/coins__seqR_2000.png | stego | Potentially suspicious | 5/7 | correct |
| images_heldout/stego/coins__randR_2000.png | stego | Potentially suspicious | 3/7 | correct |
| images_heldout/stego/coins__seqRGB_300.png | stego | Potentially suspicious | 3/7 | correct |
| images_heldout/clean/moon.png | clean | Likely normal | 0/7 | correct |
| images_heldout/stego/moon__seqR_60.png | stego | Likely normal | 0/7 | missed |
| images_heldout/stego/moon__seqR_200.png | stego | Potentially suspicious | 4/7 | correct |
| images_heldout/stego/moon__seqR_2000.png | stego | Potentially suspicious | 6/7 | correct |
| images_heldout/stego/moon__randR_2000.png | stego | Potentially suspicious | 2/7 | correct |
| images_heldout/stego/moon__seqRGB_300.png | stego | Potentially suspicious | 2/7 | correct |
| images_heldout/clean/brick.png | clean | Likely normal | 1/7 | correct |
| images_heldout/stego/brick__seqR_60.png | stego | Likely normal | 1/7 | missed |
| images_heldout/stego/brick__seqR_200.png | stego | Potentially suspicious | 3/7 | correct |
| images_heldout/stego/brick__seqR_2000.png | stego | Potentially suspicious | 5/7 | correct |
| images_heldout/stego/brick__randR_2000.png | stego | Potentially suspicious | 3/7 | correct |
| images_heldout/stego/brick__seqRGB_300.png | stego | Likely normal | 1/7 | missed |
| images_heldout/clean/grass.png | clean | Likely normal | 1/7 | correct |
| images_heldout/stego/grass__seqR_60.png | stego | Likely normal | 1/7 | missed |
| images_heldout/stego/grass__seqR_200.png | stego | Likely normal | 1/7 | missed |
| images_heldout/stego/grass__seqR_2000.png | stego | Likely normal | 1/7 | missed |
| images_heldout/stego/grass__randR_2000.png | stego | Likely normal | 1/7 | missed |
| images_heldout/stego/grass__seqRGB_300.png | stego | Likely normal | 1/7 | missed |
| images_heldout/clean/gravel.png | clean | Likely normal | 1/7 | correct |
| images_heldout/stego/gravel__seqR_60.png | stego | Likely normal | 1/7 | missed |
| images_heldout/stego/gravel__seqR_200.png | stego | Likely normal | 1/7 | missed |
| images_heldout/stego/gravel__seqR_2000.png | stego | Potentially suspicious | 3/7 | correct |
| images_heldout/stego/gravel__randR_2000.png | stego | Likely normal | 1/7 | missed |
| images_heldout/stego/gravel__seqRGB_300.png | stego | Likely normal | 1/7 | missed |
| images_heldout/clean/cells.png | clean | Likely normal | 1/7 | correct |
| images_heldout/stego/cells__seqR_60.png | stego | Likely normal | 1/7 | missed |
| images_heldout/stego/cells__seqR_200.png | stego | Likely normal | 1/7 | missed |
| images_heldout/stego/cells__seqR_2000.png | stego | Potentially suspicious | 3/7 | correct |
| images_heldout/stego/cells__randR_2000.png | stego | Likely normal | 1/7 | missed |
| images_heldout/stego/cells__seqRGB_300.png | stego | Likely normal | 1/7 | missed |
| images_heldout/clean/rocket.png | clean | Likely normal | 1/7 | correct |
| images_heldout/stego/rocket__seqR_60.png | stego | Potentially suspicious | 3/7 | correct |
| images_heldout/stego/rocket__seqR_200.png | stego | Potentially suspicious | 3/7 | correct |
| images_heldout/stego/rocket__seqR_2000.png | stego | Potentially suspicious | 5/7 | correct |
| images_heldout/stego/rocket__randR_2000.png | stego | Potentially suspicious | 3/7 | correct |
| images_heldout/stego/rocket__seqRGB_300.png | stego | Potentially suspicious | 3/7 | correct |
| images_heldout/clean/text_page.png | clean | Likely normal | 1/7 | correct |
| images_heldout/stego/text_page__seqR_60.png | stego | Likely normal | 1/7 | missed |
| images_heldout/stego/text_page__seqR_200.png | stego | Potentially suspicious | 3/7 | correct |
| images_heldout/stego/text_page__seqR_2000.png | stego | Potentially suspicious | 5/7 | correct |
| images_heldout/stego/text_page__randR_2000.png | stego | Potentially suspicious | 3/7 | correct |
| images_heldout/stego/text_page__seqRGB_300.png | stego | Likely normal | 1/7 | missed |
