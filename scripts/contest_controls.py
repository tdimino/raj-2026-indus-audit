"""Reruns Raj 2026's language contest (register M1, REP-1: Old Tamil against Vedic Sanskrit names on the Indus seals)
from the deposited code, then adds two controls the paper does not run:

  pictures   each sign takes another sign's picture words (a derangement over the 69 signs); names stay real.
             If Tamil keeps its lead, the picture words are not what produces it.
  unsplit    Tamil names left whole at Sanskrit's rate: 57% single-element names, as in Raj's own count for the
             Sanskrit list (Tamil 20%). If Tamil's lead falls, the contest measures how finely names were split.

The deposited folder is copied to a work directory, so the archive stays as deposited. Prints and writes aggregate
scores only (held-out score per run and the mean of real minus scrambled per arm).

    python3 -I contest_controls.py <REP-1 folder> <lipi inscriptions.csv @ fc8813a> <work dir>
"""

import json
import random
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

SEEDS = range(10)
SANSKRIT_SINGLE = 0.57  # Raj, REP-1 RESULT.md: "57% of the Sanskrit names are a single unsplit word (Tamil 20%)"


def run(work: Path, cfg: Path, seed: int, mode: str, out: Path) -> float:
    proc = subprocess.run(
        [sys.executable, "-I", str(work / "code" / "contest.py"), str(cfg), str(seed), mode, str(out)],
        capture_output=True, text=True, cwd=work,
    )
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr or proc.stdout)
        proc.check_returncode()
    lang = json.loads(cfg.read_text(encoding="utf-8"))["lang"]
    return json.loads((out / f"{lang}_{mode}_{seed}.json").read_text(encoding="utf-8"))["heldout"]


def arm(work: Path, cfg: Path, label: str) -> dict:
    out = work / "out" / label
    diffs = [run(work, cfg, s, "real", out) - run(work, cfg, s, "null", out) for s in SEEDS]
    res = {"arm": label, "mean": round(statistics.mean(diffs), 1), "sd": round(statistics.stdev(diffs), 1),
           "above_control": sum(d > 0 for d in diffs), "per_seed": [round(d, 1) for d in diffs]}
    print(f"{label:<34} {res['mean']:>+8.1f} ± {res['sd']:<6.1f} above control {res['above_control']}/10   "
          f"{res['per_seed']}", flush=True)
    return res


def derived_cfg(work: Path, base: str, label: str, **changes) -> Path:
    cfg = json.loads((work / "inputs" / base).read_text(encoding="utf-8"))
    cfg.update(changes)
    p = work / "inputs" / f"cfg_{label}.json"
    p.write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    return p


def shuffled_pictures(work: Path, perm_seed: int) -> str:
    words = json.loads((work / "inputs" / "words_tamil_new.json").read_text(encoding="utf-8"))
    signs = sorted(words)
    rng = random.Random(perm_seed)
    while True:
        dest = signs[:]
        rng.shuffle(dest)
        if all(a != b for a, b in zip(signs, dest)):
            break
    name = f"words_tamil_shuffled_{perm_seed}.json"
    (work / "inputs" / name).write_text(json.dumps({d: words[s] for s, d in zip(signs, dest)}, ensure_ascii=False),
                                        encoding="utf-8")
    return name


def unsplit_names(work: Path, seed: int) -> str:
    src = work / "inputs_surviving" / "names_model_clean.jsonl"
    names = [json.loads(line) for line in src.read_text(encoding="utf-8").splitlines() if line.strip()]
    multi = [i for i, n in enumerate(names) if len(n["morphemes"]) > 1]
    single = len(names) - len(multi)
    need = max(0, round(SANSKRIT_SINGLE * len(names)) - single)
    for i in random.Random(seed).sample(multi, need):
        names[i] = {**names[i], "morphemes": ["".join(names[i]["morphemes"])]}
    name = f"names_tamil_unsplit_{seed}.jsonl"
    (work / "inputs_surviving" / name).write_text(
        "".join(json.dumps(n, ensure_ascii=False) + "\n" for n in names), encoding="utf-8")
    print(f"  unsplit seed {seed}: single-element names {single} -> {single + need} of {len(names)}")
    return name


def main(rep1: Path, lipi: Path, work: Path) -> None:
    rep1 = rep1.resolve()
    lipi = lipi.resolve()
    work = work.resolve()
    if work in (Path("/"), Path.cwd().resolve(), Path(__file__).resolve().parent.parent):
        sys.exit(f"Refusing to overwrite protected work directory: {work}")
    if work.exists():
        shutil.rmtree(work)
    shutil.copytree(rep1, work, ignore=shutil.ignore_patterns("__pycache__", "outputs", "step0"))
    shutil.copy2(lipi, work / "inputs_surviving" / "inscriptions.csv")
    results = [arm(work, work / "inputs" / "cfg_headline_tamil.json", "headline Tamil"),
               arm(work, work / "inputs" / "cfg_headline_sanskrit.json", "headline Sanskrit")]
    for p in range(3):
        cfg = derived_cfg(work, "cfg_headline_tamil.json", f"pictures_{p}", words=shuffled_pictures(work, 9100 + p))
        results.append(arm(work, cfg, f"Tamil, pictures shuffled #{p}"))
    for u in range(3):
        cfg = derived_cfg(work, "cfg_headline_tamil.json", f"unsplit_{u}",
                          names=f"../inputs_surviving/{unsplit_names(work, 9200 + u)}")
        results.append(arm(work, cfg, f"Tamil, names unsplit to 57% #{u}"))
    (work / "controls_summary.json").write_text(json.dumps(results, indent=1), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] in ("-h", "--help"):
        sys.exit("Usage: python3 -I scripts/contest_controls.py <REP-1 folder> <lipi inscriptions.csv> <work dir>")
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
