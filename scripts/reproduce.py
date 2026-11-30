#!/usr/bin/env python3
"""One-command independent replication of the Raj 2026 (v0.7) audit.

Downloads the pinned third-party inputs that are not redistributed in this repository:
  1. Raj 2026 v0.7 tests_archive.zip from Zenodo (DOI 10.5281/zenodo.24383779, CC BY 4.0)
  2. yajnadevam/lipi inscriptions.csv at pinned commit fc8813a52e183d19c441631dc26c33a4dccbea39
     (verified against SHA-256 b8dcb325a2e2cd3cde12ac12e7a418b0348e45713c9ee28aad81b645d2ac5ee4)
  3. Optional (--with-x7): Raj 2026 v0.7 statistics.zip from Zenodo (~47 MB) for the §8.3 X7 audit

Then runs:
  - scripts/pair_test.py (Test 1B worked example)
  - scripts/contest_controls.py (exact REP-1 rerun + initial 3-shuffle & unsplit controls)
  - scripts/contest_audit_controls.py (Suites 1–3, 5–7: ablations, N=30 derangements,
    symmetrization, bundled ORACC Ur III Sumerian, exact punmax=0, open synthetic gibberish,
    L/R direction fix, REP-3 Akkadian, and X-MUNDA-CONTEST; pass --hurrian for Suite 4)
  - Optional (--with-x7): scripts/x7_structural_fit_audit.py (§8.3 X6/X7 structural fit audit)

Standard library only. Writes fetched files into ./work/ (gitignored).

Usage:
    python3 scripts/reproduce.py [--hurrian /path/to/monti_2017.jsonl] [--with-x7] [--skip-initial]
"""
import argparse
import hashlib
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "work"

ZENODO_TESTS_URL = "https://zenodo.org/records/24383779/files/tests_archive.zip?download=1"
ZENODO_STATS_URL = "https://zenodo.org/records/24383779/files/statistics.zip?download=1"
LIPI_RAW_URL = (
    "https://raw.githubusercontent.com/yajnadevam/lipi/"
    "fc8813a52e183d19c441631dc26c33a4dccbea39/src/assets/data/inscriptions.csv"
)
LIPI_SHA256 = "b8dcb325a2e2cd3cde12ac12e7a418b0348e45713c9ee28aad81b645d2ac5ee4"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, dest: Path) -> None:
    if dest.is_file():
        print(f"Using cached {dest}")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {url} -> {dest}")
    req = urllib.request.Request(url, headers={"User-Agent": "raj-2026-indus-audit/1.0"})
    with urllib.request.urlopen(req) as resp, dest.open("wb") as out:
        while True:
            chunk = resp.read(1 << 16)
            if not chunk:
                break
            out.write(chunk)


def main():
    p = argparse.ArgumentParser(description="Fetch pinned inputs and run the full Raj 2026 audit.")
    p.add_argument("--hurrian", type=Path, default=None, help="Optional path to local Monti 2017 JSONL (Suite 4)")
    p.add_argument("--with-x7", action="store_true", help="Also fetch statistics.zip (~47 MB) and run the §8.3 X7 Structural Fit audit")
    p.add_argument("--skip-initial", action="store_true", help="Skip pair_test.py and contest_controls.py")
    p.add_argument("--out", type=Path, default=WORK / "audit_controls_summary.reproduced.json")
    p.add_argument("--x7-out", type=Path, default=WORK / "x7_audit_summary.reproduced.json")
    args = p.parse_args()

    WORK.mkdir(parents=True, exist_ok=True)
    lipi_csv = WORK / "inscriptions.csv"
    download(LIPI_RAW_URL, lipi_csv)
    got_sha = sha256_file(lipi_csv)
    if got_sha != LIPI_SHA256:
        sys.exit(f"SHA-256 mismatch on lipi inscriptions.csv:\n  expected {LIPI_SHA256}\n  got      {got_sha}")
    print(f"Verified lipi inscriptions.csv SHA-256: {got_sha}")

    archive_zip = WORK / "tests_archive.zip"
    download(ZENODO_TESTS_URL, archive_zip)
    targets = {
        "rep1": "REP-1_tamil_vs_sanskrit",
        "rep3": "REP-3_akkadian",
        "munda": "X-MUNDA-CONTEST_tamil_vs_munda",
    }
    dirs = {}
    for key, folder_name in targets.items():
        target_dir = WORK / "tests_archive" / folder_name
        if not target_dir.is_dir():
            found = list((WORK / "tests_archive").rglob(folder_name)) if (WORK / "tests_archive").is_dir() else []
            if not found:
                print(f"Extracting {folder_name} from {archive_zip}...")
                with zipfile.ZipFile(archive_zip) as zf:
                    members = [m for m in zf.namelist() if f"{folder_name}/" in m]
                    zf.extractall(WORK / "tests_archive", members)
                found = list((WORK / "tests_archive").rglob(folder_name))
            if not found:
                sys.exit(f"Could not locate {folder_name} inside tests_archive.zip")
            target_dir = found[0]
        dirs[key] = target_dir
    rep1_dir = dirs["rep1"]

    if not args.skip_initial:
        print("\n=== Step 1: Test 1B worked example (pair_test.py) ===")
        subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "pair_test.py"), str(lipi_csv)], check=True)

        print("\n=== Step 2: Initial REP-1 rerun + 3 shuffles + unsplit (contest_controls.py) ===")
        subprocess.run(
            [sys.executable, "-I", str(ROOT / "scripts" / "contest_controls.py"),
             str(rep1_dir), str(lipi_csv), str(WORK / "rep1-work")],
            check=True,
        )

    print("\n=== Step 3: Extended 7-suite audit (contest_audit_controls.py) ===")
    cmd = [
        sys.executable, "-I", str(ROOT / "scripts" / "contest_audit_controls.py"),
        "--rep1", str(rep1_dir),
        "--rep3", str(dirs["rep3"]),
        "--munda", str(dirs["munda"]),
        "--lipi", str(lipi_csv),
        "--sumerian", str(ROOT / "data" / "ur3_gdl_sequences.json.gz"),
        "--out", str(args.out),
    ]
    if args.hurrian:
        cmd.extend(["--hurrian", str(args.hurrian)])
    subprocess.run(cmd, check=True)

    if args.with_x7:
        print("\n=== Step 4: §8.3 Structural Fit (X6/X7) audit (x7_structural_fit_audit.py) ===")
        stats_zip = WORK / "statistics.zip"
        download(ZENODO_STATS_URL, stats_zip)
        v06_found = list((WORK / "statistics").rglob("v06_lines")) if (WORK / "statistics").is_dir() else []
        if not v06_found:
            print(f"Extracting v06_lines from {stats_zip}...")
            with zipfile.ZipFile(stats_zip) as zf:
                members = [
                    m for m in zf.namelist()
                    if "v06_lines/scorer/" in m or "v06_lines/X4b/" in m
                    or "v06_lines/X6/" in m or "v06_lines/X7/groups.json" in m
                    or "v06_lines/scored_runs/x6_" in m
                ]
                zf.extractall(WORK / "statistics", members)
            v06_found = list((WORK / "statistics").rglob("v06_lines"))
        if not v06_found:
            sys.exit("Could not locate v06_lines inside statistics.zip")
        subprocess.run(
            [
                sys.executable, "-I", str(ROOT / "scripts" / "x7_structural_fit_audit.py"),
                "--v06", str(v06_found[0]),
                "--lipi", str(lipi_csv),
                "--sumerian", str(ROOT / "data" / "ur3_gdl_sequences.json.gz"),
                "--out", str(args.x7_out),
            ],
            check=True,
        )


if __name__ == "__main__":
    main()
