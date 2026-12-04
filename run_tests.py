"""Run the detector on every image in manifest.csv and write a results table.

Outcomes:
  correct         clean image -> "Likely normal", or stego image -> "Potentially suspicious"
  false positive  clean image flagged as "Potentially suspicious"
  missed          stego image judged "Likely normal"
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

from detector import analyze_png

ROOT = Path(__file__).parent


def outcome(label, verdict):
    flagged = verdict.startswith("Potentially")
    if label == "clean":
        return "false positive" if flagged else "correct"
    return "correct" if flagged else "missed"


def main():
    # python run_tests.py                      -> manifest.csv      -> results.md / results.csv
    # python run_tests.py manifest_heldout.csv -> manifest_heldout.csv -> results_heldout.md / .csv
    manifest = sys.argv[1] if len(sys.argv) > 1 else "manifest.csv"
    tag = "" if manifest == "manifest.csv" else "_" + Path(manifest).stem.replace("manifest_", "")
    with open(ROOT / manifest, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    results = []
    for r in rows:
        res = analyze_png(ROOT / r["file"])
        results.append(
            {
                **r,
                "verdict": res["verdict"],
                "score": res["score"],
                "max_score": res["max_score"],
                "outcome": outcome(r["label"], res["verdict"]),
                "lsb_ratio": round(res["indicators"]["avg_lsb_ratio"], 4),
                "pair_difference": round(res["indicators"]["avg_pair_difference"], 4),
            }
        )

    fields = ["file", "label", "method", "message_chars", "verdict", "score",
              "outcome", "lsb_ratio", "pair_difference"]
    with open(ROOT / f"results{tag}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(results)

    clean = [r for r in results if r["label"] == "clean"]
    stego = [r for r in results if r["label"] == "stego"]
    fp = sum(r["outcome"] == "false positive" for r in clean)
    miss = sum(r["outcome"] == "missed" for r in stego)

    lines = ["# Test results", "",
             f"- Clean images: {len(clean)} | false positives: {fp}",
             f"- Stego images: {len(stego)} | detected: {len(stego) - miss} | missed: {miss}", "",
             "## Detection rate by method and message length", "",
             "| Method | Message (chars) | Detected | Total |", "|---|---|---|---|"]
    groups = defaultdict(list)
    for r in stego:
        groups[(r["method"], int(r["message_chars"]))].append(r)
    for (method, n), items in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        det = sum(i["outcome"] == "correct" for i in items)
        lines.append(f"| {method} | {n} | {det} | {len(items)} |")

    lines += ["", "## Every image", "",
              "| File | Truth | Verdict | Score | Outcome |", "|---|---|---|---|---|"]
    for r in results:
        lines.append(
            f"| {r['file']} | {r['label']} | {r['verdict']} | {r['score']}/{r['max_score']} | {r['outcome']} |"
        )

    (ROOT / f"results{tag}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:5 + len(groups) + 4]))
    print(f"\nFull table saved to results{tag}.md and results{tag}.csv")


if __name__ == "__main__":
    main()
