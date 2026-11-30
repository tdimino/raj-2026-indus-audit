"""Independent rerun of Raj 2026's worked example (methodology §8.7, Test 1B): in the distinct complete texts, read in
the reverse of the catalog's order, how often is one sign directly followed by another, against shuffles within each
text? Written from the paper's description, not from the deposited code. Prints counts only.

    python3 -I pair_test.py <lipi inscriptions.csv @ fc8813a> [first second]   # default 235 240
"""

import csv
import random
import re
import sys


def base_texts(path: str) -> list:
    """Raj's 2,165-text base (README, "The corpus"): drop a face with a damaged or missing sign ('[', ']' or 000) or a
    line break ('/'), ignore 999, count each distinct text once, read in the reverse of the catalog's order."""
    texts = set()
    for row in csv.DictReader(open(path, encoding="utf-8")):
        t = row["text"]
        if "[" in t or "]" in t or "/" in t:
            continue
        signs = [s for s in re.split(r"[+\-]", t) if s]
        if "000" in signs:
            continue
        signs = [s for s in signs if s != "999"]
        if signs:
            texts.add(tuple(reversed(signs)))
    return sorted(texts)


def count(texts, a: str, b: str) -> int:
    return sum(1 for t in texts if any(x == a and y == b for x, y in zip(t, t[1:])))


def main(path: str, a: str, b: str) -> None:
    texts = base_texts(path)
    print(f"distinct complete texts: {len(texts)} (Raj: 2,165)")
    observed = count(texts, a, b)
    print(f"texts with {a} directly followed by {b}, reading order: {observed} (Raj: 28)")
    print(f"same, catalog order: {count([t[::-1] for t in texts], a, b)}")
    rng = random.Random(20261129)
    null = []
    for _ in range(2000):
        shuffled = []
        for t in texts:
            t = list(t)
            rng.shuffle(t)
            shuffled.append(t)
        null.append(count(shuffled, a, b))
    mean = sum(null) / len(null)
    print(f"shuffled within each text, 2,000 runs: mean {mean:.1f} (Raj: near 6), max {max(null)}, "
          f"runs at or above observed {sum(n >= observed for n in null)}")


if __name__ == "__main__":
    a, b = (sys.argv[2], sys.argv[3]) if len(sys.argv) > 3 else ("235", "240")
    main(sys.argv[1], a, b)
