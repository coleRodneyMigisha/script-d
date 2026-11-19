"""
T25 step 5: compare the engine's stored marks with the hand marks.

Run from the project root:
    python tools/accuracy_compare.py evidence/2026-11-19

Reads hand_marks.csv, engine_marks.csv and direct_invalid_marks.csv in the folder; writes comparison.txt there.
"""
import csv
import sys
from pathlib import Path


def read(path, key_cols, value_col):
    with open(path, newline="", encoding="utf-8") as f:
        return {tuple(r[c] for c in key_cols): r for r in csv.DictReader(f)}, value_col


def main(folder):
    folder = Path(folder)
    hand, _ = read(folder / "hand_marks.csv", ("submission", "item"), "expected mark")
    engine, _ = read(folder / "engine_marks.csv", ("submission", "item"), "engine mark")
    out = []

    missing = sorted(set(hand) ^ set(engine))
    agree = 0
    disagreements = []
    for key in sorted(hand, key=lambda k: (k[0], int(k[1]))):
        if key not in engine:
            continue
        expected, got = int(hand[key]["expected mark"]), int(engine[key]["engine mark"])
        if expected == got:
            agree += 1
        else:
            disagreements.append((key, engine[key]["response"], expected, got))

    total = len(hand)
    submissions = len({k[0] for k in hand})
    out.append("T25 marking accuracy: hand marks vs stored auto_marks")
    out.append(f"submissions: {submissions}, answers hand marked: {total}, answers in engine export: {len(engine)}")
    if missing:
        out.append(f"MISSING on one side: {missing}")
    out.append(f"agreement: {agree} of {total} = {100 * agree / total:.1f}%")
    out.append("disagreements: " + ("none" if not disagreements else str(len(disagreements))))
    for (sub, item), response, expected, got in disagreements:
        out.append(f"  {sub} item {item} response {response!r}: expected {expected}, engine {got}")

    direct = folder / "direct_invalid_marks.csv"
    if direct.exists():
        with open(direct, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        wrong = [r for r in rows if int(r["engine mark"]) != 0]
        out.append(f"invalid numeric responses (hand mark 0 for all, design 2.2): {len(rows) - len(wrong)} of {len(rows)} agree")
        for r in wrong:
            out.append(f"  item {r['item']} response {r['response']!r}: expected 0, engine {r['engine mark']}")

    text = "\n".join(out) + "\n"
    (folder / "comparison.txt").write_text(text, encoding="utf-8")
    print(text)
    return 1 if (disagreements or missing) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "evidence/2026-11-19"))
