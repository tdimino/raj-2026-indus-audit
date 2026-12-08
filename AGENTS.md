# Agent Replication Guide (`AGENTS.md`)

This repository contains an independent replication and negative-control audit of Siva Raj, with Claude (Anthropic), *Indus Script Read as Early Dravidian, with AI Assistance*—covering v0.7 (`REP-1`, `REP-3`, `X-MUNDA-CONTEST`, §8.3 `X7`, Zenodo DOI `10.5281/zenodo.24383779`) and v0.9.1 (`pattern_match_test/`, Zenodo DOI `10.5281/zenodo.24811580`; concept DOI `10.5281/zenodo.23717285`).

These instructions allow any coding agent or researcher to reproduce every figure in [data/audit_controls_summary.json](data/audit_controls_summary.json), [data/x7_audit_summary.json](data/x7_audit_summary.json), [data/v09_pattern_match_summary.json](data/v09_pattern_match_summary.json), and [data/typology_holdout_summary.json](data/typology_holdout_summary.json) from scratch and verify exact parity against the committed baselines. See [V07_TO_V091_CHANGES.md](V07_TO_V091_CHANGES.md) for the v0.7→v0.9.1 diff and [TYPOLOGY_AND_HOLDOUT_AUDIT.md](TYPOLOGY_AND_HOLDOUT_AUDIT.md) for Tests T1–T5.

## 1. Prerequisites

- **Python 3.9+** (standard library only; no external packages or `pip`/`uv` installs required).
- **Network access** on the first run to download checksum-verified third-party inputs that are not redistributed here:
  1. Raj 2026 v0.7 `tests_archive.zip` from Zenodo (CC BY 4.0, ~8.6 MB, MD5 `90debf23860f984ad56eb73538f08063`):
     `https://zenodo.org/records/24383779/files/tests_archive.zip?download=1`
  2. `yajnadevam/lipi` `inscriptions.csv` at pinned commit `fc8813a52e183d19c441631dc26c33a4dccbea39`:
     `https://raw.githubusercontent.com/yajnadevam/lipi/fc8813a52e183d19c441631dc26c33a4dccbea39/src/assets/data/inscriptions.csv`
     Expected SHA-256: `b8dcb325a2e2cd3cde12ac12e7a418b0348e45713c9ee28aad81b645d2ac5ee4`
  3. Optional (`--with-x7`): Raj 2026 v0.7 `statistics.zip` (~47 MB, MD5 `1fef24086ab58d637ed7f61347943a58`).
  4. Optional (`--with-v09` / `--only-v09` / `--with-typology` / `--only-typology`): Raj 2026 v0.9.1 `tests_archive.zip` (DOI `10.5281/zenodo.24811580`, ~23 MB, MD5 `204d5130756616e575f2bc15a73b5686`, SHA-256 `468e6f2ae0d166e7809cb13c89017f2b60406c9e45498da80e73ebbd9704251e`).
- **Bundled open control data:** `data/ur3_gdl_sequences.json.gz` (4,994 Ur III Sumerian GDL sign sequences derived from ORACC ePSD2 `admin/ur3`, CC BY-SA 3.0) is bundled locally for Suite 5, `x7_structural_fit_audit.py`, `v09_pattern_match_audit.py`, and `typology_and_holdout_audit.py`.
- **Optional private input (Suite 4):** Monti 2017 Hurrian personal names (`monti_2017.jsonl`) is all-rights-reserved and not redistributed. Without `--hurrian`, Suites 1–3 and 5–7 (plus `--with-x7`, `--with-v09`, and `--with-typology`) still run in full.

## 2. One-Command Replication

Run from the repository root:

```bash
# All 7 language-contest suites (Test 1B + REP-1 + REP-3 + X-MUNDA-CONTEST + exact punmax=0 + open gibberish + Ur III)
python3 scripts/reproduce.py

# Also fetch statistics.zip (~47 MB) and run the §8.3 X7 Structural Fit audit
python3 scripts/reproduce.py --with-x7

# Run only the v0.9.1 Pattern Match Test audit (fetches Zenodo 24811580 ~23 MB)
python3 scripts/reproduce.py --only-v09

# Run only the 5-test typology & geographic site-holdout suite (T1–T5, ~50s)
python3 scripts/reproduce.py --only-typology

# Run everything (v0.7 + §8.3 X7 + v0.9.1 + Typology/Holdout T1–T5)
python3 scripts/reproduce.py --with-x7 --with-v09 --with-typology
```

What `reproduce.py` does (total runtime ~3–5 minutes on a modern laptop):

1. Downloads `inscriptions.csv` into `work/inscriptions.csv` and aborts if its SHA-256 does not equal `b8dcb325a2e2cd3cde12ac12e7a418b0348e45713c9ee28aad81b645d2ac5ee4`.
2. Downloads `tests_archive.zip` into `work/tests_archive.zip` and extracts `REP-1_tamil_vs_sanskrit/`, `REP-3_akkadian/`, and `X-MUNDA-CONTEST_tamil_vs_munda/` into `work/tests_archive/`.
3. Runs `scripts/pair_test.py` (Test 1B worked example, independent of deposited code).
4. Runs `scripts/contest_controls.py` (subprocesses Raj's unmodified `code/contest.py` for headline Tamil/Sanskrit, 3 picture derangements, and the initial unsplit control).
5. Runs `scripts/contest_audit_controls.py` (Suites 1–3 and 5–7, asserting `0.00` max diff against all 40 deposited `REP-1` files and all 40 deposited `REP-3` files) and writes aggregate results to `work/audit_controls_summary.reproduced.json`.
6. With `--with-x7`: downloads and checksum-verifies `statistics.zip` (~47 MB) and runs `scripts/x7_structural_fit_audit.py` (asserting `0.000000` max diff across all 203,732 deposited `x6_real` scores) into `work/x7_audit_summary.reproduced.json`.
7. With `--with-v09` or `--only-v09`: downloads and checksum-verifies v0.9.1 `tests_archive.zip` (~23 MB) and runs `scripts/v09_pattern_match_audit.py` (asserting `diff <= 0.05`, observed `0.0`, across all 6 deposited baseline means) into `work/v09_pattern_match_summary.reproduced.json`.
8. With `--with-typology` or `--only-typology`: runs `scripts/typology_and_holdout_audit.py` (Tests T1–T5: entropy partition, Heaps’ Law scaling, complement/1↔2 alternation, Ventris–Kober check on Raj’s 151 readings, and Mohenjo-daro → other-sites holdout under a position-preserving null) into `work/typology_holdout_summary.reproduced.json`.

To skip Steps 3–4 and run only the extended audit suites:

```bash
python3 scripts/reproduce.py --skip-initial
```

To also run Suite 4 (Hurrian) with a local Monti 2017 JSONL file:

```bash
python3 scripts/reproduce.py --hurrian /path/to/monti_2017.jsonl
```

Expected JSONL schema for `--hurrian` (one JSON object per line):
- `name` (string): attested Hurrian personal name
- `normalisation` (string): morpheme-segmented normalization using `-` for compound boundaries and `=` for affixes (e.g., `"ag=a=b-šen"`)
- `mark` (string or `null`): entries with `mark` in `(null, "H")` and clean `normalisation` (no `[`, `]`, `?`, `(`, `)`, `/`, `,`, or spaces) are retained and deduplicated by `name`.

## 3. Manual Step-by-Step Execution (Offline / Cached Inputs)

If inputs are already on disk, invoke each script directly in isolated mode (`python3 -I`):

```bash
# Step 1: Test 1B worked example (expected: 2,165 texts, 28 reading-order, 4 catalog-order, shuffled mean ~5.7)
python3 -I scripts/pair_test.py work/inscriptions.csv

# Step 2: Deposited code rerun + initial 3 derangements + initial unsplit
python3 -I scripts/contest_controls.py \
    work/tests_archive/REP-1_tamil_vs_sanskrit \
    work/inscriptions.csv \
    work/rep1-work

# Step 3: Extended 7-suite contest audit (asserts 0.00 diff on all 40 REP-1 + 40 REP-3 deposited files)
python3 -I scripts/contest_audit_controls.py \
    --rep1 work/tests_archive/REP-1_tamil_vs_sanskrit \
    --rep3 work/tests_archive/REP-3_akkadian \
    --munda work/tests_archive/X-MUNDA-CONTEST_tamil_vs_munda \
    --lipi work/inscriptions.csv \
    --sumerian data/ur3_gdl_sequences.json.gz \
    --out work/audit_controls_summary.reproduced.json

# Step 4 (optional): §8.3 X6/X7 Structural Fit audit (asserts 0.000000 diff on 203,732 x6_real scores)
python3 -I scripts/x7_structural_fit_audit.py \
    --v06 work/statistics/statistics/v06_lines \
    --lipi work/inscriptions.csv \
    --sumerian data/ur3_gdl_sequences.json.gz \
    --out work/x7_audit_summary.reproduced.json

# Step 5 (optional): v0.9.1 Pattern Match Test audit (asserts diff <= 0.05, observed 0.0, across all 6 deposited baseline means)
python3 -I scripts/v09_pattern_match_audit.py \
    --pmt work/tests_archive_v09/pattern_match_test \
    --lipi work/inscriptions.csv \
    --sumerian data/ur3_gdl_sequences.json.gz \
    --out work/v09_pattern_match_summary.reproduced.json

# Step 6 (optional): 5-test typology & geographic site-holdout audit (Tests T1–T5)
python3 -I scripts/typology_and_holdout_audit.py \
    --pmt work/tests_archive_v09/pattern_match_test \
    --v09-zip work/tests_archive_v09.zip \
    --lipi work/inscriptions.csv \
    --sumerian data/ur3_gdl_sequences.json.gz \
    --out work/typology_holdout_summary.reproduced.json
```

## 4. Exact Verification Checklist

After `reproduce.py` completes, compare every reproduced JSON against the committed baselines in `data/` (and confirm `docs/*.json` mirrors match `data/*.json` byte-for-byte):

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

### Reference Benchmarks

| Check | Expected Result |
|---|---|
| Test 1B (`pair_test.py`) | `2,165` distinct complete texts; `28` with `235 → 240` (reading order), `4` (catalog order); shuffled mean `5.7` (2,000 runs) |
| Headline reproduction vs deposited `outputs/headline/` | `0.00` max diff across all 40 real/null files (Tamil `+223.0 ± 103.0`, 10/10; Sanskrit `−13.3 ± 44.7`, 4/10) |
| Suite 1 · `NUMSIGN` only (0 picture signs read) | Tamil `+61.8 ± 32.3` (10/10); Sanskrit `−18.1 ± 13.8` (1/10) |
| Suite 1 · No `NUMSIGN` (`fixed={}`) | Tamil `+144.4 ± 127.9` (boundary `+138.3`, 95.8%; internal `+6.1`); Sanskrit `+6.0 ± 47.7` |
| Suite 1 · Backwards seals | Tamil `+307.2 ± 92.8` (10/10); no-`NUMSIGN` Sanskrit `+37.1 ± 29.2` (9/10) |
| Suite 1 · No categories & no `NUMSIGN` | Tamil `+46.2 ± 105.1` (6/10); Sanskrit `+8.4 ± 46.1` (6/10) |
| Suite 2 · 30 picture derangements (`9100–9129`) | Tamil `+237.9 ± 92.8` (15/30 ≥ `+223.0`); no-`NUMSIGN`: `+153.6 ± 82.9` (18/30 ≥ `+144.4`) |
| Suite 2 · 20 random `celems` (no pictures) | Tamil `+253.7 ± 116.8` (with `NUMSIGN`); `+188.9 ± 104.4` (no `NUMSIGN`) |
| Suite 2 · Option-count parity (no `NUMSIGN`) | Tamil downsampled to 1.06 opts: `+29.6 ± 9.6`; Sanskrit at 2.52 opts: `+55.8 ± 62.2` |
| Suite 3 · Symmetrization | 31 Sanskrit prefixes retagged `grammar_suffix → grammar_prefix`; fixed Sanskrit real `PIC` `+16.2 ± 41.5` (6/10), at 2.52 opts `+56.4 ± 63.5`; clean unsplit Tamil no-`NUMSIGN` `+78.0 ± 53.6` |
| Suite 4 · Hurrian (optional `--hurrian`, Monti 2017) | 1,026 names; 2 mechanical tags `+119.6 ± 103.8`; zero categories `+67.1 ± 66.8`; compound-only `+58.3 ± 48.3` |
| Suite 5 · Ur III Sumerian (no `NUMSIGN`, 10 random maps) | Tail: Tamil `+99.5 ± 115.6` vs Sanskrit `+4.8 ± 25.6`; Head: Tamil `+77.9 ± 62.4` (10/10 > 0) vs Sanskrit `−0.1 ± 23.8` |
| Suite 6 · Exact picture matches (`punmax=0`, no `NUMSIGN`) | Tamil `52` exact + `122` fuzzy (`+12.4 ± 34.4`, 7/10) vs Sanskrit `49` exact + `24` fuzzy (`+17.9 ± 51.0`, 5/10) |
| Suite 6 · Open synthetic gibberish (`N=20`, no `NUMSIGN`, 2.52 opts) | 1,125 nonsense names (`222` `celems`): `+75.9 ± 128.8` (15/20 > 0, max `+349.3`) with 3 tags; `+27.0 ± 60.5` (13/20 > 0) zero tags |
| Suite 6 · `L/R` direction fix (do not reverse 35 `L/R` seals) | Headline Tamil `+216.3 ± 99.1`, Sanskrit `−21.8 ± 44.2`, Backwards Tamil `+280.0 ± 89.5` |
| Suite 7A · `REP-3_akkadian` (seeds 20–29, `0.00` vs 40 deposited files) | Headline `+247.4` vs `−2.1`; `NUMSIGN`-only `+52.8` vs `−33.8` (0/10); No-`NUMSIGN` Akkadian `+9.3` (7/10); Exact-only no-`NUMSIGN` Tamil `+15.9` (7/10) vs Akkadian `+9.9` (8/10) |
| Suite 7B · `X-MUNDA-CONTEST` (100 rounds) | Headline `+89.4` vs `+7.2`; Exact-only no-`NUMSIGN` Munda `+3.9` (84/100) beats Tamil `+2.7` (82/100); Drop ONLY sign `740` fuzzy *kuṭi*: Tamil collapses 98.2% to `+1.6 ± 67.7` (56/100); 10 derangements mean `+45.5` |
| §8.3 `X7` Structural Fit (`x7_structural_fit_audit.py`) | `0.000000` max diff on 203,732 `x6_real` scores; `CTX=GAP` drops `27 → 5` strong (`4.0%` ≤1%, `13.7%` ≤7.5%); `18/27` (`66.7%`) strong words have `p=0` (`47.4%` vs `20.9%` strong rate, `2.26×`); Held-out 50/50 Ur III Sumerian hits `36.3%` ≤1% / `67.0%` ≤7.5% (vs Raj `24.2%` / `54.0%`) |
| v0.9.1 Pattern Match Test (`v09_pattern_match_audit.py`) | `0.0` max diff across all 6 deposited means (`old_tamil +269.3`, `old_japanese +87.5`, `finnish +48.6`, `akkadian +35.8`, `sumerian +35.1`, `vedic_sanskrit +14.9`); Ur III Sumerian (no `NUMSIGN`) picks Old Tamil `#1` (`+59.7` tail 19/20, `+57.3` head 20/20) vs Sumerian `#5` (`+5.8` / `+2.4`); Reversed seals no-`NUMSIGN` Tamil `+203.2` (20/20); No-cats no-`NUMSIGN` Tamil `+119.5` (`int −2.5`); Exact (`punmax=0`) no-`NUMSIGN` Tamil `+51.6` (#3, `pic_mean_opts 2.97→0.83`) < Japanese `+97.5` (#1, `4.51→1.84`, vs `4.17` baseline), Sumerian `+65.6` (#2, `1.23→0.99`); Exact + no-cats + no-`NUMSIGN` Tamil `+31.9` (`−88.2%`, #3) vs Japanese `+87.3` (#1), Sumerian `+51.6` (#2); `nphon.phonemes()` drops `11.3%` of Akkadian chars (`1,246/10,980`) |
| Typology & Site Holdout (`typology_and_holdout_audit.py`, T1–T5) | T1: 96 core signs (`c≥15`, 82.9% tokens, `{I, M, F}`) split into `19` high-H (`15.3%`: `4` `NUMSIGN` + `15` non-`NUMSIGN`), `13` edge-locked (`23.5%`), `64` selective (`44.1%`); T2: Heaps `V@2500` Indus seals `340.6` (`β25=0.530`) bracketed by Ur III head (`307.3`, `0.464`) & random (`377.6`, `0.476`) vs Raj Old Tamil `867.6` (`0.711`, `2.55×`; cleaned `len≥2` `V@1500=584.8`, `2.17×`); T3: `comp_max_jaccard 0.250` (`z=+10.8`, `emp_p=0.020`, pair `555↔231+555`), `allo_ge5` null (`z=−1.6`); T4: symmetric distinct-word top-100 onset `p=0.419`, word-final `p=0.250`, unclipped sim `0.094` (`p=0.778`), clipped `nphon` `0.000` (`p=1.000`), category `16.9%` (`p=0.008` global / `0.016` pos-strat); T5: training pos-null (`fixed={}, info={}`) `0.0` signs selected (`20×10`); MD (`608`)→Provenanced Other (`341`, `11` `Unknown` excl.) clean exact arm vs pos-null Tamil `−0.3` (`6/20`) |

## 5. Repository Layout & Guardrails

- `README.md`—concise, objective overview and quick-start guide.
- `AUDIT_REPORT.md`—full 10-section v0.7 & §8.3 `X7` technical report.
- `V09_PATTERN_MATCH_AUDIT.md`—v0.9.1 Pattern Match Test technical addendum (Slides 10–11).
- `V07_TO_V091_CHANGES.md`—concise diff of what changed (and what didn’t) from v0.7 to v0.9.1.
- `TYPOLOGY_AND_HOLDOUT_AUDIT.md` & `tests/T1..T5*.md`—5-test typology & geographic site-holdout master index and individual reference docs.
- `scripts/`—`reproduce.py`, `pair_test.py`, `contest_controls.py`, `contest_audit_controls.py`, `x7_structural_fit_audit.py`, `v09_pattern_match_audit.py`, `typology_and_holdout_audit.py`.
- `data/`—`audit_controls_summary.json`, `x7_audit_summary.json`, `v09_pattern_match_summary.json`, `typology_holdout_summary.json`, and `ur3_gdl_sequences.json.gz`.
- `docs/`—static GitHub Pages documentation site (`index.html`, `cards/*.png`, and byte-identical mirrors of `data/*.json`).
- `work/`—gitignored scratch directory for fetched third-party files.

**Non-negotiable rules for agents working in this repository:**

1. **Never commit fetched third-party files** (`work/`, `inscriptions.csv`, `tests_archive*.zip`, `statistics.zip`, or any private Hurrian/Monti or local ICIT file).
2. **Never print or commit raw ICIT/lipi sign sequences.** Publish aggregate statistics and counts only.
3. **Keep `data/*.json` and `docs/*.json` byte-identical.** Whenever any summary JSON in `data/` is regenerated, mirror it immediately into `docs/` and verify byte parity.
4. **Preserve exact determinism.** Do not alter random seeds (`SEEDS = range(10)`, `range(20, 30)`, `9100+p`, `9200+u`, `50000+r`, `60000+r`, `70000+r`, `80000+r`, `85000+r`, `42000+r`, `9900+m`, `20261129`, `20261130`, `4242`, `800`, `123`, `42`) without documenting a new control arm alongside the existing ones.
5. **Maintain epistemic and scholarly discipline.** Keep all writing polite, collegial, and precise: auditing Raj 2026’s v0.7 and v0.9.1 statistical pipelines evaluates those statistical tests, not the broader Dravidian hypothesis for the Indus Valley Civilization.
