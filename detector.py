"""LSB steganography checks and a cautious, rule-based verdict.

These are heuristics. The score is NOT a calibrated probability, and the
verdict never claims that a hidden message exists.
"""
import sys

import numpy as np

from image_utils import ImageLoadError, load_png, lsb_plane

# ---- Initial heuristic thresholds (tuned by testing, see README/results) ----
WINDOW = 512             # pixels per window in the local check
RANDOM_TOLERANCE = 0.08  # how close to 0.5 a window must be to look "random"
MIN_HEAD_WINDOWS = 2     # random-looking windows needed at the start (about 1000 bits)
MIN_TAIL_WINDOWS = 4     # windows needed after the head to compare against
TAIL_RANDOM_MAX = 0.10   # the rest of the image may be at most 10% random-looking (was 0.20, see results)

RATIO_TOLERANCE = 0.02   # whole-image LSB ratio within 0.02 of 0.5
PAIR_DIFF_MAX = 0.10     # value-pair counts differ by less than 10%

# ---- RS (regular/singular) indicator ----
RS_WINDOW = 4096         # pixels per window (1024 groups of 4)
RS_HEAD_EXCESS_MIN = 0.12  # start-of-image RS contrast above the image's own typical window
RS_WHOLE_MIN = 0.035     # whole-image RS contrast (clean images measured 0.002 to 0.033)
MIN_RS_TAIL_WINDOWS = 4  # windows needed after the first one to compare against

LOCAL_POINTS = 2         # a local flag counts more than a whole-image flag
RS_HEAD_POINTS = 2
RS_WHOLE_POINTS = 2
GLOBAL_POINTS = 1
SUSPICIOUS_AT = 2        # total points needed for "Potentially suspicious"


def lsb_ratio(channel):
    """Share of 1-bits in the LSB plane (0.5 means perfectly balanced)."""
    return float(lsb_plane(channel).mean())


def pair_difference(channel):
    """How different the counts of values 2k and 2k+1 are (0 = identical).

    LSB embedding turns 2k into 2k+1 and back at random, which pushes the two
    counts of every pair toward each other.
    """
    counts = np.bincount(channel.ravel(), minlength=256).astype(np.float64)
    even, odd = counts[0::2], counts[1::2]
    total = (even + odd).sum()
    if total == 0:
        return 1.0
    return float(np.abs(even - odd).sum() / total)


def window_stats(channel):
    """Per-window LSB ratio and bit-transition rate, reading pixels in order."""
    bits = lsb_plane(channel).ravel()
    n = len(bits) // WINDOW
    if n == 0:
        return np.array([]), np.array([])
    w = bits[: n * WINDOW].reshape(n, WINDOW)
    ratio = w.mean(axis=1)
    transitions = (w[:, 1:] != w[:, :-1]).mean(axis=1)
    return ratio, transitions


def head_vs_tail(channel):
    """Does the start of the image look random while the rest does not?

    Simple LSB encoders write their message starting at the first pixel. The
    message bits look random (ratio about 0.5, about half of neighbouring bits
    differ), while most natural images do not look like that.
    """
    ratio, transitions = window_stats(channel)
    n = len(ratio)
    if n < MIN_HEAD_WINDOWS + MIN_TAIL_WINDOWS:
        return {"head_windows": 0, "tail_random": None, "flag": False}

    looks_random = (np.abs(ratio - 0.5) <= RANDOM_TOLERANCE) & (
        np.abs(transitions - 0.5) <= RANDOM_TOLERANCE
    )
    head = n if looks_random.all() else int(np.argmin(looks_random))
    tail = looks_random[head:]
    tail_random = float(tail.mean()) if len(tail) else 1.0

    flag = (
        head >= MIN_HEAD_WINDOWS
        and len(tail) >= MIN_TAIL_WINDOWS
        and tail_random <= TAIL_RANDOM_MAX
    )
    return {"head_windows": head, "tail_random": tail_random, "flag": bool(flag)}


def _smoothness(groups):
    """Sum of absolute differences between neighbours in each group of 4 pixels."""
    return np.abs(np.diff(groups, axis=2)).sum(axis=2)


def rs_window_contrasts(channel):
    """RS contrast for each consecutive window of RS_WINDOW pixels.

    Idea (RS analysis, Fridrich et al.): flip the last bit of the two middle
    pixels of every group of 4 in two ways, and count in how many groups the
    image becomes rougher ("regular") or smoother ("singular"). In a clean
    image both ways give about the same counts. Hidden data makes them differ.
    The value returned is that difference: about 0 for clean, larger with more
    hidden data.
    """
    flat = channel.ravel()
    n_win = len(flat) // RS_WINDOW
    if n_win == 0:
        return np.array([])
    g = flat[: n_win * RS_WINDOW].astype(np.int32).reshape(n_win, -1, 4)
    base = _smoothness(g)

    plus = g.copy()
    plus[..., 1:3] ^= 1                              # swap 2k <-> 2k+1
    minus = g.copy()
    minus[..., 1:3] = ((minus[..., 1:3] + 1) ^ 1) - 1  # swap 2k-1 <-> 2k

    def regular_minus_singular(flipped):
        f = _smoothness(flipped)
        return ((f > base).sum(axis=1) - (f < base).sum(axis=1)) / base.shape[1]

    return regular_minus_singular(minus) - regular_minus_singular(plus)


def rs_indicators(channel):
    """Return (whole-image RS contrast, start-of-image excess or None)."""
    cs = rs_window_contrasts(channel)
    if len(cs) == 0:
        return None, None
    whole = float(cs.mean())
    if len(cs) < 1 + MIN_RS_TAIL_WINDOWS:
        return whole, None
    excess = float(cs[0] - np.median(cs[1:]))
    return whole, excess


def analyze_image(rgb):
    """Analyze an (H, W, 3) uint8 array and return measurements and a verdict."""
    names = ("R", "G", "B")
    channels = [rgb[..., i] for i in range(3)]

    ratios = [lsb_ratio(c) for c in channels]
    pairs = [pair_difference(c) for c in channels]
    local = [head_vs_tail(c) for c in channels]
    rs = [rs_indicators(c) for c in channels]

    rs_whole = {n: w for n, (w, _) in zip(names, rs)}
    rs_head = {n: e for n, (_, e) in zip(names, rs)}
    rs_whole_channels = [n for n, v in rs_whole.items() if v is not None and v > RS_WHOLE_MIN]
    rs_head_channels = [n for n, v in rs_head.items() if v is not None and v > RS_HEAD_EXCESS_MIN]

    avg_ratio = float(np.mean(ratios))
    avg_pair = float(np.mean(pairs))
    local_channels = [n for n, r in zip(names, local) if r["flag"]]
    global_flag = abs(avg_ratio - 0.5) <= RATIO_TOLERANCE and avg_pair <= PAIR_DIFF_MAX

    score = 0
    reasons = []
    if local_channels:
        score += LOCAL_POINTS
        reasons.append(
            "The first pixels (channel %s) have random-looking LSBs while the rest "
            "of the image does not. This is typical of a message written from the "
            "start of the image." % ", ".join(local_channels)
        )
    if rs_head_channels:
        score += RS_HEAD_POINTS
        reasons.append(
            "RS analysis: the first part of the image (channel %s) behaves like an "
            "image with hidden data compared with the rest of the same image. "
            "Natural content that changes from top to bottom can cause this too."
            % ", ".join(rs_head_channels)
        )
    if rs_whole_channels:
        score += RS_WHOLE_POINTS
        reasons.append(
            "RS analysis: the whole image (channel %s) shows the pattern that "
            "spread-out hidden data leaves behind. Small payloads stay below the "
            "detection limit." % ", ".join(rs_whole_channels)
        )
    if global_flag:
        score += GLOBAL_POINTS
        reasons.append(
            "The whole image has balanced LSBs (ratio %.3f) and nearly equal "
            "value-pair counts (difference %.3f). This can also happen in clean "
            "noisy images." % (avg_ratio, avg_pair)
        )

    verdict = "Potentially suspicious" if score >= SUSPICIOUS_AT else "Likely normal"
    if not reasons:
        reasons.append("No LSB indicator was triggered.")
    if verdict == "Likely normal" and score > 0:
        reasons.append("One weak indicator alone is not enough to flag the image.")

    return {
        "verdict": verdict,
        "score": score,
        "max_score": LOCAL_POINTS + RS_HEAD_POINTS + RS_WHOLE_POINTS + GLOBAL_POINTS,
        "indicators": {
            "rs_whole": rs_whole,
            "rs_head_excess": rs_head,
            "rs_whole_flag": bool(rs_whole_channels),
            "rs_head_flag": bool(rs_head_channels),
            "lsb_ratio": dict(zip(names, ratios)),
            "pair_difference": dict(zip(names, pairs)),
            "local_check": dict(zip(names, local)),
            "avg_lsb_ratio": avg_ratio,
            "avg_pair_difference": avg_pair,
            "global_flag": bool(global_flag),
            "local_flag": bool(local_channels),
        },
        "reasons": reasons,
    }


def analyze_png(path):
    """Load a PNG file and analyze it. Raises ImageLoadError if it cannot be read."""
    return analyze_image(load_png(path))


def print_report(result, name=""):
    """Print a short human-readable report."""
    ind = result["indicators"]
    print("=" * 50)
    print(f"Image  : {name}")
    print(f"Verdict: {result['verdict']}   (score {result['score']}/{result['max_score']})")
    print("-" * 50)
    print(f"Whole-image LSB ratio      : {ind['avg_lsb_ratio']:.4f}")
    print(f"Whole-image pair difference: {ind['avg_pair_difference']:.4f}")
    fmt = lambda v: "n/a" if v is None else f"{v:+.3f}"
    for ch in ("R", "G", "B"):
        print(
            f"RS check {ch}                 : whole image = {fmt(ind['rs_whole'][ch])}"
            f" (flag above {RS_WHOLE_MIN}), start excess = {fmt(ind['rs_head_excess'][ch])}"
            f" (flag above {RS_HEAD_EXCESS_MIN})"
        )
    for ch, r in ind["local_check"].items():
        tail = "n/a" if r["tail_random"] is None else f"{r['tail_random']:.2f}"
        print(
            f"Start-of-image check {ch}    : random-looking windows at start = "
            f"{r['head_windows']}, random share of rest = {tail}"
        )
    print("-" * 50)
    for reason in result["reasons"]:
        print("*", reason)
    print("=" * 50)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python detector.py <image.png> [more images...]")
        sys.exit(1)
    for img_path in sys.argv[1:]:
        try:
            print_report(analyze_png(img_path), img_path)
        except ImageLoadError as err:
            print(f"[ERROR] {img_path}: {err}")
