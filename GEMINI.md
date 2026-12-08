# Gemini / Antigravity Instructions (`GEMINI.md`)

This repository contains an independent replication and negative-control audit of Siva Raj (with Claude) 2026—covering v0.7 (`REP-1`, `REP-3`, `X-MUNDA-CONTEST`, §8.3 `X7`, Zenodo DOI `10.5281/zenodo.24383779`), v0.9.1 (`pattern_match_test/`, Zenodo DOI `10.5281/zenodo.24811580`; concept DOI `10.5281/zenodo.23717285`), and the 5-test Typology & Site-Holdout suite ([TYPOLOGY_AND_HOLDOUT_AUDIT.md](TYPOLOGY_AND_HOLDOUT_AUDIT.md), `tests/T1–T5*.md`). See [AGENTS.md](AGENTS.md) for the full benchmark table and [V07_TO_V091_CHANGES.md](V07_TO_V091_CHANGES.md) for the v0.7→v0.9.1 summary.

## Quick Replication

Requires Python 3.9+ (standard library only; no `pip` or `uv` installs needed). On the first run, network access is required to fetch and checksum-verify Raj 2026’s CC BY 4.0 Zenodo archives (v0.7 `24383779`, v0.9.1 `24811580`) and `yajnadevam/lipi`’s `inscriptions.csv` at pinned commit `fc8813a` (SHA-256 `b8dcb325a2e2cd3cde12ac12e7a418b0348e45713c9ee28aad81b645d2ac5ee4`). ORACC Ur III Sumerian sequences (`data/ur3_gdl_sequences.json.gz`, CC BY-SA 3.0) are bundled locally for Suite 5, `X7`, v0.9.1, and Typology T1–T5.

```bash
# Full replication: Test 1B + REP-1, REP-3, X-MUNDA-CONTEST, exact punmax=0, synthetic gibberish & Ur III (~3–5 min)
python3 scripts/reproduce.py

# Also fetch statistics.zip (~47 MB) and run the §8.3 X7 Structural Fit audit
python3 scripts/reproduce.py --with-x7

# Run only the v0.9.1 Pattern Match Test audit (Zenodo 24811580 ~23 MB)
python3 scripts/reproduce.py --only-v09

# Run only the 5-test typology & geographic site-holdout suite (T1–T5)
python3 scripts/reproduce.py --only-typology

# Run everything (v0.7 + §8.3 X7 + v0.9.1 + Typology/Holdout T1–T5)
python3 scripts/reproduce.py --with-x7 --with-v09 --with-typology

# Extended audit suites only (skips pair_test.py and contest_controls.py)
python3 scripts/reproduce.py --skip-initial

# Optional: also run Suite 4 with a local Monti 2017 Hurrian JSONL (not redistributed)
python3 scripts/reproduce.py --hurrian /path/to/monti_2017.jsonl
```

## Verify Exact Reproduction

`scripts/contest_audit_controls.py` asserts `0.00` max absolute error across all 80 deposited real/null headline files (40 in `REP-1`, 40 in `REP-3`), `scripts/x7_structural_fit_audit.py` asserts `0.000000` max absolute error across all 203,732 `(sign, word)` scores in `scored_runs/x6_real/`, and `scripts/v09_pattern_match_audit.py` asserts `diff <= 0.05` (observed `0.0`) across all 6 deposited v0.9.1 baseline means. After `reproduce.py` finishes, verify bit-for-bit parity with `data/*.json` and `docs/*.json`:

```bash
python3 -c "
import json, pathlib
for name in ('audit_controls_summary.json', 'x7_audit_summary.json', 'v09_pattern_match_summary.json', 'typology_holdout_summary.json'):
    assert pathlib.Path('data', name).read_bytes() == pathlib.Path('docs', name).read_bytes(), f'docs/{name} out of sync'
if pathlib.Path('work/audit_controls_summary.reproduced.json').is_file():
    ref = json.load(open('data/audit_controls_summary.json'))
    got = json.load(open('work/audit_controls_summary.reproduced.json'))
    for k in ('meta', 'suite1_ablations', 'suite2_picture_and_options', 'suite3_symmetrization', 'suite5_sumerian_control', 'suite6_exact_gibberish_and_lr', 'suite7_other_contests'):
        assert ref[k] == got[k], f'Mismatch in {k}'
    if 'suite4_hurrian' in got:
        assert ref['suite4_hurrian'] == got['suite4_hurrian'], 'Mismatch in suite4_hurrian'
if pathlib.Path('work/x7_audit_summary.reproduced.json').is_file():
    assert json.load(open('data/x7_audit_summary.json')) == json.load(open('work/x7_audit_summary.reproduced.json')), 'Mismatch in X7'
if pathlib.Path('work/v09_pattern_match_summary.reproduced.json').is_file():
    assert json.load(open('data/v09_pattern_match_summary.json')) == json.load(open('work/v09_pattern_match_summary.reproduced.json')), 'Mismatch in v0.9.1'
if pathlib.Path('work/typology_holdout_summary.reproduced.json').is_file():
    assert json.load(open('data/typology_holdout_summary.json')) == json.load(open('work/typology_holdout_summary.reproduced.json')), 'Mismatch in typology'
print('ALL PRESENT REPRODUCED OUTPUTS MATCH COMMITTED BASELINES BIT-FOR-BIT')
"
```

## Manual Per-Script Commands (Offline / Cached Inputs)

```bash
python3 -I scripts/pair_test.py work/inscriptions.csv
python3 -I scripts/contest_controls.py work/tests_archive/REP-1_tamil_vs_sanskrit work/inscriptions.csv work/rep1-work
python3 -I scripts/contest_audit_controls.py \
    --rep1 work/tests_archive/REP-1_tamil_vs_sanskrit \
    --rep3 work/tests_archive/REP-3_akkadian \
    --munda work/tests_archive/X-MUNDA-CONTEST_tamil_vs_munda \
    --lipi work/inscriptions.csv \
    --sumerian data/ur3_gdl_sequences.json.gz \
    --out work/audit_controls_summary.reproduced.json
python3 -I scripts/x7_structural_fit_audit.py \
    --v06 work/statistics/statistics/v06_lines \
    --lipi work/inscriptions.csv \
    --sumerian data/ur3_gdl_sequences.json.gz \
    --out work/x7_audit_summary.reproduced.json
python3 -I scripts/v09_pattern_match_audit.py \
    --pmt work/tests_archive_v09/pattern_match_test \
    --lipi work/inscriptions.csv \
    --sumerian data/ur3_gdl_sequences.json.gz \
    --out work/v09_pattern_match_summary.reproduced.json
python3 -I scripts/typology_and_holdout_audit.py \
    --pmt work/tests_archive_v09/pattern_match_test \
    --v09-zip work/tests_archive_v09.zip \
    --lipi work/inscriptions.csv \
    --sumerian data/ur3_gdl_sequences.json.gz \
    --out work/typology_holdout_summary.reproduced.json
```

## Guardrails

- **Do not redistribute third-party corpora:** Never commit `work/`, `inscriptions.csv`, `tests_archive*.zip`, `statistics.zip`, or any local Monti 2017 or ICIT file; report aggregate statistics only and never output raw ICIT/lipi sign sequences.
- **Benchmark, do not estimate:** Run the scripts, diff against `data/*.json` rather than summarizing from memory, mirror any regenerated `data/*.json` byte-for-byte into `docs/*.json`, and never weaken assertions or alter existing seeds.
- **Collegial, objective framing:** Credit Raj 2026’s open deposits for making exact replication possible, and keep the epistemic boundary explicit—auditing Raj’s v0.7 and v0.9.1 statistical pipelines evaluates those tests, not the broader Dravidian hypothesis.
- Full reference benchmarks and schema details live in [AGENTS.md](AGENTS.md).
