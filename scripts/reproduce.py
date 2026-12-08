#!/usr/bin/env python3
"""One-command independent replication of the Raj 2026 (v0.7, §8.3 X7, v0.9.1 & Typology) audit.

Downloads and checksum-verifies the pinned third-party inputs that are not redistributed here:
  1. Raj 2026 v0.7 tests_archive.zip from Zenodo (DOI 10.5281/zenodo.24383779, CC BY 4.0)
  2. yajnadevam/lipi inscriptions.csv at pinned commit fc8813a52e183d19c441631dc26c33a4dccbea39
     (verified against SHA-256 b8dcb325a2e2cd3cde12ac12e7a418b0348e45713c9ee28aad81b645d2ac5ee4)
  3. Optional (--with-x7): Raj 2026 v0.7 statistics.zip from Zenodo (~47 MB) for the §8.3 X7 audit
  4. Optional (--with-v09 / --only-v09 / --with-typology / --only-typology): Raj 2026 v0.9.1
     tests_archive.zip from Zenodo (DOI 10.5281/zenodo.24811580, ~23 MB) for the Pattern Match
     Test (Slides 10–11) and Typology/Holdout (Tests T1–T5) audits

Then runs:
  - scripts/pair_test.py (Test 1B worked example)
  - scripts/contest_controls.py (exact REP-1 rerun + initial 3-shuffle & unsplit controls)
  - scripts/contest_audit_controls.py (Suites 1–3, 5–7: ablations, N=30 derangements,
    symmetrization, bundled ORACC Ur III Sumerian, exact punmax=0, open synthetic gibberish,
    L/R direction fix, REP-3 Akkadian, and X-MUNDA-CONTEST; pass --hurrian for Suite 4)
  - Optional (--with-x7): scripts/x7_structural_fit_audit.py (§8.3 X6/X7 structural fit audit)
  - Optional (--with-v09 / --only-v09): scripts/v09_pattern_match_audit.py (v0.9.1 Pattern Match Test audit)
  - Optional (--with-typology / --only-typology): scripts/typology_and_holdout_audit.py
    (5-test typology, Ventris-Kober alignment & geographic site-holdout audit)

Standard library only. Writes fetched files into ./work/ (gitignored).

Usage:
    python3 scripts/reproduce.py [--hurrian /path/to/monti_2017.jsonl] [--with-x7] [--with-v09]
                                 [--only-v09] [--with-typology] [--only-typology] [--skip-initial]
                                 [--out PATH] [--x7-out PATH] [--v09-out PATH] [--typology-out PATH]
"""
import argparse
import hashlib
import os
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "work"

ZENODO_TESTS_URL = "https://zenodo.org/records/24383779/files/tests_archive.zip?download=1"
ZENODO_TESTS_MD5 = "90debf23860f984ad56eb73538f08063"
ZENODO_STATS_URL = "https://zenodo.org/records/24383779/files/statistics.zip?download=1"
ZENODO_STATS_MD5 = "1fef24086ab58d637ed7f61347943a58"
ZENODO_V09_TESTS_URL = "https://zenodo.org/records/24811580/files/tests_archive.zip?download=1"
ZENODO_V09_TESTS_MD5 = "204d5130756616e575f2bc15a73b5686"
ZENODO_V09_TESTS_SHA256 = "468e6f2ae0d166e7809cb13c89017f2b60406c9e45498da80e73ebbd9704251e"
LIPI_RAW_URL = (
    "https://raw.githubusercontent.com/yajnadevam/lipi/"
    "fc8813a52e183d19c441631dc26c33a4dccbea39/src/assets/data/inscriptions.csv"
)
LIPI_SHA256 = "b8dcb325a2e2cd3cde12ac12e7a418b0348e45713c9ee28aad81b645d2ac5ee4"


def hash_file(path: Path, algo: str = "sha256") -> str:
    h = hashlib.new(algo)
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_checksum(path: Path, expected: str, algo: str, label: str) -> None:
    got = hash_file(path, algo)
    if got != expected:
        sys.exit(f"{algo.upper()} mismatch on {label} ({path}):\n  expected {expected}\n  got      {got}")
    print(f"Verified {label} {algo.upper()}: {got}")


def download(url: str, dest: Path, timeout: int = 60) -> None:
    if dest.is_file():
        print(f"Using cached {dest}")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    print(f"Downloading {url} -> {dest}")
    req = urllib.request.Request(url, headers={"User-Agent": "raj-2026-indus-audit/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp, tmp.open("wb") as out:
            while True:
                chunk = resp.read(1 << 16)
                if not chunk:
                    break
                out.write(chunk)
        os.replace(tmp, dest)
    except Exception:
        if tmp.exists():
            tmp.unlink()
        raise


def safe_extract(zip_path: Path, dest_dir: Path, predicate) -> None:
    dest_root = dest_dir.resolve()
    dest_root.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as zf:
        selected = []
        for member in zf.namelist():
            parts = PurePosixPath(member).parts
            if not parts or parts[0] == "/" or ".." in parts or "__MACOSX" in parts:
                continue
            if not predicate(member):
                continue
            target = (dest_root / PurePosixPath(member)).resolve()
            if target != dest_root and dest_root not in target.parents:
                sys.exit(f"Unsafe zip member path in {zip_path}: {member}")
            selected.append(member)
        zf.extractall(dest_root, selected)


def find_dirs(base: Path, name: str) -> list:
    if not base.is_dir():
        return []
    return sorted(
        p for p in base.rglob(name)
        if p.is_dir() and "__MACOSX" not in p.parts
    )


def main():
    p = argparse.ArgumentParser(description="Fetch pinned inputs and run the full Raj 2026 audit.")
    p.add_argument("--hurrian", type=Path, default=None, help="Optional path to local Monti 2017 JSONL (Suite 4)")
    p.add_argument("--with-x7", action="store_true", help="Also fetch statistics.zip (~47 MB) and run the §8.3 X7 Structural Fit audit")
    p.add_argument("--with-v09", action="store_true", help="Also fetch v0.9.1 tests_archive.zip (~23 MB) and run the Pattern Match Test audit")
    p.add_argument("--only-v09", action="store_true", help="Run only the v0.9.1 Pattern Match Test audit (skip v0.7 and X7 suites)")
    p.add_argument("--with-typology", action="store_true", help="Also run the 5-test typology & geographic site-holdout audit (uses v0.9.1 archive)")
    p.add_argument("--only-typology", action="store_true", help="Run only the 5-test typology & geographic site-holdout audit")
    p.add_argument("--skip-initial", action="store_true", help="Skip pair_test.py and contest_controls.py")
    p.add_argument("--out", type=Path, default=WORK / "audit_controls_summary.reproduced.json")
    p.add_argument("--x7-out", type=Path, default=WORK / "x7_audit_summary.reproduced.json")
    p.add_argument("--v09-out", type=Path, default=WORK / "v09_pattern_match_summary.reproduced.json")
    p.add_argument("--typology-out", type=Path, default=WORK / "typology_holdout_summary.reproduced.json")
    args = p.parse_args()

    WORK.mkdir(parents=True, exist_ok=True)
    lipi_csv = WORK / "inscriptions.csv"
    download(LIPI_RAW_URL, lipi_csv)
    verify_checksum(lipi_csv, LIPI_SHA256, "sha256", "lipi inscriptions.csv")

    only_mode = args.only_v09 or args.only_typology
    if only_mode and args.with_x7:
        p.error("--with-x7 cannot be combined with --only-v09 or --only-typology")
    if not only_mode:
        archive_zip = WORK / "tests_archive.zip"
        download(ZENODO_TESTS_URL, archive_zip)
        verify_checksum(archive_zip, ZENODO_TESTS_MD5, "md5", "v0.7 tests_archive.zip")
        targets = {
            "rep1": "REP-1_tamil_vs_sanskrit",
            "rep3": "REP-3_akkadian",
            "munda": "X-MUNDA-CONTEST_tamil_vs_munda",
        }
        dirs = {}
        for key, folder_name in targets.items():
            target_dir = WORK / "tests_archive" / folder_name
            if not target_dir.is_dir():
                found = find_dirs(WORK / "tests_archive", folder_name)
                if not found:
                    print(f"Extracting {folder_name} from {archive_zip}...")
                    safe_extract(archive_zip, WORK / "tests_archive", lambda m, fn=folder_name: f"{fn}/" in m)
                    found = find_dirs(WORK / "tests_archive", folder_name)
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

    if args.with_x7 and not only_mode:
        print("\n=== Step 4: §8.3 Structural Fit (X6/X7) audit (x7_structural_fit_audit.py) ===")
        stats_zip = WORK / "statistics.zip"
        download(ZENODO_STATS_URL, stats_zip)
        verify_checksum(stats_zip, ZENODO_STATS_MD5, "md5", "v0.7 statistics.zip")
        v06_found = [d for d in find_dirs(WORK / "statistics", "v06_lines") if (d / "X7" / "groups.json").is_file()]
        if not v06_found:
            print(f"Extracting v06_lines from {stats_zip}...")
            safe_extract(
                stats_zip,
                WORK / "statistics",
                lambda m: (
                    "v06_lines/scorer/" in m or "v06_lines/X4b/" in m
                    or "v06_lines/X6/" in m or "v06_lines/X7/groups.json" in m
                    or "v06_lines/scored_runs/x6_" in m
                ),
            )
            v06_found = [d for d in find_dirs(WORK / "statistics", "v06_lines") if (d / "X7" / "groups.json").is_file()]
        if not v06_found:
            sys.exit("Could not locate complete v06_lines inside statistics.zip")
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

    need_v09_archive = args.with_v09 or args.only_v09 or args.with_typology or args.only_typology
    if need_v09_archive:
        v09_zip = WORK / "tests_archive_v09.zip"
        download(ZENODO_V09_TESTS_URL, v09_zip)
        verify_checksum(v09_zip, ZENODO_V09_TESTS_MD5, "md5", "v0.9.1 tests_archive.zip")
        verify_checksum(v09_zip, ZENODO_V09_TESTS_SHA256, "sha256", "v0.9.1 tests_archive.zip")
        pmt_found = [d for d in find_dirs(WORK / "tests_archive_v09", "pattern_match_test") if (d / "outputs" / "summary.txt").is_file()]
        if not pmt_found:
            print(f"Extracting pattern_match_test from {v09_zip}...")
            safe_extract(v09_zip, WORK / "tests_archive_v09", lambda m: "pattern_match_test/" in m)
            pmt_found = [d for d in find_dirs(WORK / "tests_archive_v09", "pattern_match_test") if (d / "outputs" / "summary.txt").is_file()]
        if not pmt_found:
            sys.exit("Could not locate pattern_match_test inside tests_archive_v09.zip")

    if args.with_v09 or args.only_v09:
        print("\n=== Step 5: v0.9.1 Pattern Match Test audit (v09_pattern_match_audit.py) ===")
        subprocess.run(
            [
                sys.executable, "-I", str(ROOT / "scripts" / "v09_pattern_match_audit.py"),
                "--pmt", str(pmt_found[0]),
                "--lipi", str(lipi_csv),
                "--sumerian", str(ROOT / "data" / "ur3_gdl_sequences.json.gz"),
                "--out", str(args.v09_out),
            ],
            check=True,
        )

    if args.with_typology or args.only_typology:
        print("\n=== Step 6: Typology & Geographic Site-Holdout audit (typology_and_holdout_audit.py) ===")
        subprocess.run(
            [
                sys.executable, "-I", str(ROOT / "scripts" / "typology_and_holdout_audit.py"),
                "--pmt", str(pmt_found[0]),
                "--v09-zip", str(v09_zip),
                "--lipi", str(lipi_csv),
                "--sumerian", str(ROOT / "data" / "ur3_gdl_sequences.json.gz"),
                "--out", str(args.typology_out),
            ],
            check=True,
        )


if __name__ == "__main__":
    main()
