# Gemini / Antigravity Instructions (`GEMINI.md`)

This repository contains an independent replication and negative-control audit of Siva Raj (with Claude) 2026 v0.7’s Indus language contest (`REP-1`, Zenodo DOI `10.5281/zenodo.24383779`). See [AGENTS.md](AGENTS.md) for the full benchmark table and `--hurrian` schema; the exact commands and verification steps are included below so any Gemini / Antigravity agent can run a full replication end-to-end.

## Quick Replication

Requires Python 3.9+ (standard library only; no `pip` or `uv` installs needed). On the first run, network access is required to fetch Raj 2026’s CC BY 4.0 `tests_archive.zip` from Zenodo and `yajnadevam/lipi`’s `inscriptions.csv` at pinned commit `fc8813a` (checked against SHA-256 `b8dcb325a2e2cd3cde12ac12e7a418b0348e45713c9ee28aad81b645d2ac5ee4`). Suite 5’s ORACC Ur III Sumerian sequences (`data/ur3_gdl_sequences.json.gz`, CC BY-SA 3.0) are bundled locally.

```bash
# Full replication: Test 1B + REP-1, REP-3, X-MUNDA-CONTEST, exact punmax=0, synthetic gibberish & Ur III (~3–5 min)
python3 scripts/reproduce.py

# Also fetch statistics.zip (~47 MB) and run the §8.3 X7 Structural Fit audit
python3 scripts/reproduce.py --with-x7

# Extended audit suites only (skips pair_test.py and contest_controls.py)
python3 scripts/reproduce.py --skip-initial

# Optional: also run Suite 4 with a local Monti 2017 Hurrian JSONL (not redistributed)
python3 scripts/reproduce.py --hurrian /path/to/monti_2017.jsonl
```

## Verify Exact Reproduction

`scripts/contest_audit_controls.py` asserts `0.00` max absolute error across all 40 deposited real/null headline files (`outputs/headline/`), and `scripts/x7_structural_fit_audit.py` asserts `0.000000` max absolute error across all 203,732 `(sign, word)` scores in `scored_runs/x6_real/`. After `reproduce.py` finishes, verify bit-for-bit parity with `data/audit_controls_summary.json` (and `data/x7_audit_summary.json` if `--with-x7` was passed):

```bash
python3 -c "
import json
ref = json.load(open('data/audit_controls_summary.json'))
got = json.load(open('work/audit_controls_summary.reproduced.json'))
for k in ('meta', 'suite1_ablations', 'suite2_picture_and_options', 'suite3_symmetrization', 'suite5_sumerian_control', 'suite6_exact_gibberish_and_lr', 'suite7_other_contests'):
    assert ref[k] == got[k], f'Mismatch in {k}'
if 'suite4_hurrian' in got:
    assert ref['suite4_hurrian'] == got['suite4_hurrian'], 'Mismatch in suite4_hurrian'
print('ALL CONTEST SUITES MATCH COMMITTED BASELINE BIT-FOR-BIT')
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
```

## Guardrails

- **Do not redistribute third-party corpora:** Never commit `work/`, `inscriptions.csv`, `tests_archive.zip`, or any local Monti 2017 file; report aggregate statistics only and never output raw ICIT/lipi sign sequences.
- **Benchmark, do not estimate:** Run the scripts and diff against `data/audit_controls_summary.json` rather than summarizing from memory; never weaken assertions or alter existing seeds.
- **Collegial, objective framing:** Credit Raj 2026’s open deposit for making exact replication possible, and keep the epistemic boundary explicit—auditing `REP-1` tests one statistical scorer, not the broader Dravidian hypothesis.
- Full reference benchmarks and schema details live in [AGENTS.md](AGENTS.md).
