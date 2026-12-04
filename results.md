# Test results

- Clean images: 7 | false positives: 1
- Stego images: 28 | detected: 22 | missed: 6

## Detection rate by method and message length

| Method | Message (chars) | Detected | Total |
|---|---|---|---|
| random-R | 2000 | 6 | 7 |
| sequential-R | 60 | 2 | 7 |
| sequential-R | 200 | 7 | 7 |
| sequential-R | 2000 | 7 | 7 |

## Every image

| File | Truth | Verdict | Score | Outcome |
|---|---|---|---|---|
| images/clean/astronaut.png | clean | Likely normal | 0/7 | correct |
| images/stego/astronaut__seqR_60.png | stego | Likely normal | 0/7 | missed |
| images/stego/astronaut__seqR_200.png | stego | Potentially suspicious | 2/7 | correct |
| images/stego/astronaut__seqR_2000.png | stego | Potentially suspicious | 4/7 | correct |
| images/stego/astronaut__randR_2000.png | stego | Potentially suspicious | 2/7 | correct |
| images/clean/coffee.png | clean | Likely normal | 1/7 | correct |
| images/stego/coffee__seqR_60.png | stego | Likely normal | 1/7 | missed |
| images/stego/coffee__seqR_200.png | stego | Potentially suspicious | 3/7 | correct |
| images/stego/coffee__seqR_2000.png | stego | Potentially suspicious | 5/7 | correct |
| images/stego/coffee__randR_2000.png | stego | Likely normal | 1/7 | missed |
| images/clean/chelsea_cat.png | clean | Likely normal | 1/7 | correct |
| images/stego/chelsea_cat__seqR_60.png | stego | Likely normal | 1/7 | missed |
| images/stego/chelsea_cat__seqR_200.png | stego | Potentially suspicious | 3/7 | correct |
| images/stego/chelsea_cat__seqR_2000.png | stego | Potentially suspicious | 5/7 | correct |
| images/stego/chelsea_cat__randR_2000.png | stego | Potentially suspicious | 3/7 | correct |
| images/clean/camera.png | clean | Likely normal | 1/7 | correct |
| images/stego/camera__seqR_60.png | stego | Potentially suspicious | 3/7 | correct |
| images/stego/camera__seqR_200.png | stego | Potentially suspicious | 3/7 | correct |
| images/stego/camera__seqR_2000.png | stego | Potentially suspicious | 5/7 | correct |
| images/stego/camera__randR_2000.png | stego | Potentially suspicious | 3/7 | correct |
| images/clean/page.png | clean | Likely normal | 1/7 | correct |
| images/stego/page__seqR_60.png | stego | Likely normal | 1/7 | missed |
| images/stego/page__seqR_200.png | stego | Potentially suspicious | 3/7 | correct |
| images/stego/page__seqR_2000.png | stego | Potentially suspicious | 5/7 | correct |
| images/stego/page__randR_2000.png | stego | Potentially suspicious | 3/7 | correct |
| images/clean/python_logo.png | clean | Likely normal | 0/7 | correct |
| images/stego/python_logo__seqR_60.png | stego | Likely normal | 0/7 | missed |
| images/stego/python_logo__seqR_200.png | stego | Potentially suspicious | 4/7 | correct |
| images/stego/python_logo__seqR_2000.png | stego | Potentially suspicious | 6/7 | correct |
| images/stego/python_logo__randR_2000.png | stego | Potentially suspicious | 2/7 | correct |
| images/clean/noisy_gradient.png | clean | Potentially suspicious | 3/7 | false positive |
| images/stego/noisy_gradient__seqR_60.png | stego | Potentially suspicious | 5/7 | correct |
| images/stego/noisy_gradient__seqR_200.png | stego | Potentially suspicious | 5/7 | correct |
| images/stego/noisy_gradient__seqR_2000.png | stego | Potentially suspicious | 5/7 | correct |
| images/stego/noisy_gradient__randR_2000.png | stego | Potentially suspicious | 5/7 | correct |
