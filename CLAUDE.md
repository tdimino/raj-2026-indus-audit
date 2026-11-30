# Claude Code Instructions (`CLAUDE.md`)

This repository holds an independent replication and negative-control audit of Siva Raj (with Claude) 2026 v0.7’s Indus language contest (`REP-1`, Zenodo DOI `10.5281/zenodo.24383779`). The full agent replication specification lives in [AGENTS.md](AGENTS.md); key commands and guardrails are summarized below so Claude Code can replicate everything immediately.

## Quick Replication

Requires Python 3.9+ (standard library only) and network access on the first run to fetch Raj’s Zenodo deposit and the pinned `yajnadevam/lipi` corpus (`fc8813a`, SHA-256 `b8dcb325a2e2cd3cde12ac12e7a418b0348e45713c9ee28aad81b645d2ac5ee4`).

```bash
# Run Test 1B, REP-1, REP-3, X-MUNDA-CONTEST, exact punmax=0, open synthetic gibberish & Ur III (~3–5 min)
python3 scripts/reproduce.py

# Also fetch statistics.zip (~47 MB) and run the §8.3 X7 Structural Fit audit
python3 scripts/reproduce.py --with-x7

# Or run only the extended audit suites (skipping pair_test.py and contest_controls.py)
python3 scripts/reproduce.py --skip-initial

# Optional: include Suite 4 using a local Monti 2017 Hurrian JSONL (not redistributed)
python3 scripts/reproduce.py --hurrian /path/to/monti_2017.jsonl
```

## Verify Bit-for-Bit Against Committed Baseline

`scripts/contest_audit_controls.py` automatically asserts `0.00` max absolute error against all 40 deposited `real`/`null` files in `REP-1_tamil_vs_sanskrit/outputs/headline/`, and `scripts/x7_structural_fit_audit.py` asserts `0.000000` max absolute error across all 203,732 `(sign, word)` scores in `scored_runs/x6_real/`. After `reproduce.py` finishes, confirm exact parity with `data/audit_controls_summary.json` (and `data/x7_audit_summary.json` if `--with-x7` was passed):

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

## Manual Per-Script Commands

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

- **No raw corpus redistribution:** Never commit `work/`, `inscriptions.csv`, `tests_archive.zip`, or any local Monti 2017 file; report aggregate counts only.
- **Exact seeds & attribution:** Keep existing seeds immutable when verifying baselines; if adding new controls, add them beside existing arms rather than overwriting `data/audit_controls_summary.json`.
- **Tone & scope:** Keep prose collegial, humble, and objective. Credit Raj 2026’s open Zenodo archive for enabling exact replication, and distinguish between testing `REP-1` and evaluating the broader Dravidian hypothesis.
- See [AGENTS.md](AGENTS.md) for the complete reference benchmark table and `--hurrian` JSONL schema.
