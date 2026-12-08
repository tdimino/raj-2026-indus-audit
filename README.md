# Replication & Negative-Control Audit of Raj 2026 (`REP-1`, `REP-3`, `X-MUNDA-CONTEST`, §8.3 `X7`, v0.9.1 Pattern Match Test & Typology T1–T5)

**Companion slide explainer:** [https://indus.knossot.org/](https://indus.knossot.org/)  
**Documentation & charts:** [https://tdimino.github.io/raj-2026-indus-audit/](https://tdimino.github.io/raj-2026-indus-audit/)  
**Full technical reports:** [AUDIT_REPORT.md](AUDIT_REPORT.md) (v0.7 & §8.3 `X7`) · [V09_PATTERN_MATCH_AUDIT.md](V09_PATTERN_MATCH_AUDIT.md) (v0.9.1 Pattern Match Test, Slides 10–11) · [V07_TO_V091_CHANGES.md](V07_TO_V091_CHANGES.md) (v0.7 → v0.9.1 diff) · [TYPOLOGY_AND_HOLDOUT_AUDIT.md](TYPOLOGY_AND_HOLDOUT_AUDIT.md) (Typology & Site Holdout, Tests T1–T5)  
**Machine-readable results:** [data/audit_controls_summary.json](data/audit_controls_summary.json) · [data/x7_audit_summary.json](data/x7_audit_summary.json) · [data/v09_pattern_match_summary.json](data/v09_pattern_match_summary.json) · [data/typology_holdout_summary.json](data/typology_holdout_summary.json)  
**Agent replication guides:** [AGENTS.md](AGENTS.md) · [CLAUDE.md](CLAUDE.md) · [GEMINI.md](GEMINI.md)

---

## Purpose & Acknowledgment

This repository is an independent replication and control study of the statistical tests in Siva Raj, with Claude (Anthropic), *Indus Script Read as Early Dravidian, with AI Assistance*—covering both **v0.7** (19 Nov 2026, Zenodo DOI `10.5281/zenodo.24383779`: `REP-1` Tamil vs Sanskrit, `REP-3` Tamil vs Akkadian, `X-MUNDA-CONTEST` Tamil vs Munda village names, and §8.3 “Structural Fit” `X6`/`X7`) and **v0.9.1** (3 Dec 2026, Zenodo DOI `10.5281/zenodo.24811580`; concept DOI `10.5281/zenodo.23717285`: 6-language Pattern Match Test).

Credit is due first to Siva Raj and his collaborators for an unusually open deposit: the code, name lists, picture-word translations, translator prompts, pre-registrations, all 80 deposited v0.7 `REP-1`/`REP-3` headline files, all 203,732 deposited `x6_real` sign–word scores, and all 6 deposited v0.9.1 Pattern Match Test baseline means are archived on Zenodo with pinned checksums. That transparency made it possible to reproduce every baseline **bit-for-bit** (`0.00` maximum difference on v0.7/`X7`, `0.0` on v0.9.1) and to ask a straightforward follow-up question: *what specific properties of the inputs and scorers produce the observed results?*

We offer these controls in a spirit of open peer check. Corrections, improved controls, and alternative interpretations are warmly welcome via GitHub issues or pull requests.

---

## Summary of Results

All language-contest scores below are held-out log-likelihood differences (real names minus scrambled names) computed with Raj’s exact `decoder.NameModel` and greedy selection routine.

| Arm | Result (real − scrambled) | Observation |
|---|---|---|
| **Headline rerun (`REP-1`)** | Tamil `+223.0 ± 103.0` (10/10); Sanskrit `−13.3 ± 44.7` (4/10) | Exact `0.00` reproduction of all 40 deposited files |
| **30 picture derangements** (`9100–9129`, 8.1% overlap) | Tamil `+237.9 ± 92.8` (median `+225.6`; 15/30 ≥ `+223.0`) | Shuffling sign depictions across signs does not reduce the score |
| **20 random `celems` draws** (no picture words) | Tamil `+253.7 ± 116.8` (range `+51.1` to `+480.4`) | Uniformly random recurring Tamil name parts perform comparably to or above the picture list |
| **Reversed seal order** (all seals read backwards) | Tamil `+307.2 ± 92.8` (10/10); no-`NUMSIGN` Sanskrit `+37.1 ± 29.2` (9/10) | Reading seals in reverse increases Tamil’s score by `+84.2` points (clean ICIT: `+281.7` vs `+141.6` forward) |
| **Hardcoded `NUMSIGN` only** (0 picture signs read) | Tamil `+61.8 ± 32.3` (10/10); Sanskrit `−18.1 ± 13.8` (1/10) | Four of eight Sanskrit number words are absent from `parts_sanskrit.jsonl`, creating an 80-point baseline difference before picture signs are decoded |
| **No `NUMSIGN`** (`fixed={}`) | Tamil `+144.4 ± 127.9` (boundary `+138.3`, 95.8%; internal `+6.1`) | Without hardcoded number signs, nearly all remaining gain comes from start/end boundaries (`<s>`/`</s>`) |
| **No categories (`info={}`) & no `NUMSIGN`** | Tamil `+46.2 ± 105.1` (6/10); Sanskrit `+8.4 ± 46.1` (6/10) | Removing the 23 hand-labeled categories (where 31 Sanskrit prefixes are tagged `grammar_suffix`) brings Tamil close to chance |
| **Option-count parity** (no `NUMSIGN`, 20 draws) | Tamil capped per sign at `min(Tamil, Sanskrit)` (≤1.06 opts/sign): `+29.6 ± 9.6`; Sanskrit at 2.52 opts/sign: `+55.8 ± 62.2` | Matching candidate counts per sign without hardcoded numbers reverses the ordering |
| **Exact picture matches only** (`punmax=0`, no `NUMSIGN`) | `REP-1`: Tamil `+12.4` vs Sanskrit `+17.9`; `X-MUNDA`: Tamil `+2.7` vs Munda `+3.9`; `REP-3`: Tamil `+15.9` (`7/10`) vs Akkadian `+9.9` (`8/10`) | Tamil’s candidate edge is ~70% fuzzy puns; dropping one fuzzy pun (`740` *kuṭam*→*kuṭi*) cuts `X-MUNDA` Tamil by 98.2% (`+89.4 → +1.6`) |
| **Bronze Age Hurrian & open synthetic gibberish** (no pictures, no `NUMSIGN`) | Hurrian `+119.6 ± 103.8` (2 tags; `+67.1` zero tags); Synthetic gibberish (N=20) `+75.9 ± 128.8` (3 tags, 15/20 > 0, max `+349.3`) | Unrelated Bronze Age names and pure synthetic nonsense both score strongly positive under matched options |
| **Ur III Sumerian tablets** (ORACC ePSD2, 951 length-matched texts, no `NUMSIGN`, 10 random maps) | Tail: Tamil `+99.5 ± 115.6` vs Sanskrit `+4.8 ± 25.6`; Head: Tamil `+77.9 ± 62.4` (10/10 > 0) vs Sanskrit `−0.1 ± 23.8` | The Tamil–Sanskrit gap persists on an unrelated Mesopotamian administrative corpus |
| **§8.3 “Structural Fit” (`X6`/`X7`)** (1,827 seals & tablets, 124 signs) | Raj `CTX=CUR` `25.0%` ≤1% / `52.4%` ≤7.5% (20-shuffle headline; `24.2%`/`54.0%` 10-shuffle ref); `CTX=GAP` `4.0%` / `13.7%` (27 → 5 strong); **Held-out 50/50 Ur III Sumerian** `36.3%` / `67.0%` | Exact `0.000000` match on 203,732 scores; 18/27 (66.7%) of Raj’s “strong” words have `p=0` (no picture, `2.26×` higher strong rate than pictured words); `X7` is circular (`CTX=CUR`) |

### v0.9.1 Addendum (Audited 8 Dec 2026—Slides 10 & 11)

In v0.8/v0.9.1 (released 3 Dec 2026, DOI `10.5281/zenodo.24811580`), Raj withdrew the picture-match claim from §6 and converted the contest into the shuffled-picture **Pattern Match Test** (`Old Tamil +269.3`, `Old Japanese +87.5`, `Finnish +48.6`, `Akkadian +35.8`, `Sumerian +35.1`, `Vedic Sanskrit +14.9`). Raj’s 8 Dec Early Dynastic Egyptian working figures remain unarchived on Zenodo. Full tables and code walkthrough: [V09_PATTERN_MATCH_AUDIT.md](V09_PATTERN_MATCH_AUDIT.md).

| v0.9.1 Arm (20 shuffles × 10 seeds) | Result | Observation |
|---|---|---|
| **Baseline rerun** (951 Indus seals) | Exact `0.0` match across all 6 deposited means | Reproduces `pattern_match_test/outputs/summary.txt` |
| **Ur III Sumerian tablets** (`head` N=592 / `tail` N=576, no `NUMSIGN`) | **Old Tamil `+57.3` (`20/20`) / `+59.7` (`19/20`)** #1; **Sumerian `+2.4` / `+5.8`** #5 | Administrative accounting tablets (so low Sumerian scores are partly expected); Old Tamil ranking #1 on a non-Dravidian logo-syllabic script is a clear false positive (Slide 10) |
| **Reversed Indus seals** (no `NUMSIGN`) | **Old Tamil `+203.2` (`20/20`)** vs `+208.7` forward | Reversing every seal barely moves Old Tamil once hardcoded `NUMSIGN` is removed (`−13.6` with `NUMSIGN` is driven by `bnd −117.5`) |
| **No categories (`info={}`)** + no `NUMSIGN` | Old Tamil `+119.5` (**internal bigrams `−2.5`**) | `lists/README.md` states categories only drop loans, but `code/decoder.py` weights them at `40%`; without them, 102% of Tamil’s score is edge placement |
| **Exact matches (`punmax=0`) + no categories + no `NUMSIGN`** | **Old Tamil `+31.9` (−88.2%, #3)**; **Old Japanese `+87.3` (#1)**; **Sumerian `+51.6` (#2)** | 72.1% of Tamil’s no-`NUMSIGN` pool is fuzzy puns (`2.97→0.83`), so stripping loose puns, `NUMSIGN`, and category tags drops Tamil to 3rd while Japanese (down to `1.84` exact words/sign) stays at `+87` (Slide 11) |
| **`nphon.phonemes()` character-drop check** | **Akkadian `11.3%`** (`1,246/10,980`), Japanese `2.5%`, Sumerian `1.6%`, Tamil/Sanskrit/Finnish `0.0%` | Fuzzy-pun parser silently skips non-Indic characters (`š, î, w, ḫ, û, q, z, ʾ`) |

### Typology & Zero-Leakage Holdout Suite (Tests T1–T5)

Five additional computational-linguistics and agentic-evaluation tests ([TYPOLOGY_AND_HOLDOUT_AUDIT.md](TYPOLOGY_AND_HOLDOUT_AUDIT.md), [scripts/typology_and_holdout_audit.py](scripts/typology_and_holdout_audit.py)) evaluate Raj’s word-per-sign logographic reading assumption (`151` signs → `105` distinct Old Tamil words/morphemes) and v0.9.1’s cross-site generalization under a position-preserving null:

| Test | Reference Doc | Key Finding (`data/typology_holdout_summary.json`) |
|---|---|---|
| **T1 · Entropy Partition** | [tests/T1_entropy_partition.md](tests/T1_entropy_partition.md) | 96 core signs (`c ≥ 15`, `82.9%` of tokens, `{I, M, F}` slots) split into **19 high-entropy signs** (`15.3%`: 4 stroke `NUMSIGN`s + 15 non-numerals), **13 edge-locked markers** (`23.5%`), and **64 selective signs** (`44.1%`). |
| **T2 · Heaps’ Law Growth** | [tests/T2_heaps_vocabulary_growth.md](tests/T2_heaps_vocabulary_growth.md) | At matched `N = 2,500` tokens, Indus seals need **`340.6`** sign types (`β = 0.530`, Top-150 `89.5%`), bracketed squarely between deduplicated length-matched logo-syllabic **Ur III Sumerian head (`307.3`, `β = 0.464`)** and **random interior slices (`377.6`, `β = 0.476`)**—whereas Raj’s own **Old Tamil `names.jsonl`** needs **`867.6` distinct morphemes (`2.55×` more, `β = 0.711`)**, and cleaned `len ≥ 2` Old Tamil still needs **`584.8` at `N = 1,500` (`2.17×` Indus seals’ `269.1`)**. |
| **T3 · Complements & 1↔2** | [tests/T3_complement_substitution.md](tests/T3_complement_substitution.md) | Significant optional-complement `comp_max_jaccard` (`0.250` vs `0.089 ± 0.015`, **`z = +10.8`, `emp_p = 0.020`**; winning pair `555 ↔ (231, 555)`), alongside null raw counts (`comp_ge5 z = −1.6`, `comp_max = 34` `z = +0.2`, `allo_ge5 z = −1.6`, `allo_max_jaccard = 0.500` `emp_p = 0.333`). |
| **T4 · Ventris–Kober Check** | [tests/T4_ventris_kober_alignment.md](tests/T4_ventris_kober_alignment.md) | Excluding 9 identical-word variant pairs, symmetric top-100 distinct-word pairs show **zero phonological alignment** (onset `p = 0.419`, word-final `p = 0.250`, unclipped phoneme sim `0.094`, **`p = 0.778`**, clipped `nphon` **`0.000`, `p = 1.000`**)—only `parts.jsonl` category match (`16.9%`, `p = 0.008` global / `p = 0.016` position-stratified) survives. |
| **T5 · Site Holdout & Pos-Null** | [tests/T5_site_holdout_pos_null.md](tests/T5_site_holdout_pos_null.md) | With `fixed={}` and `info={}`, a training-time position-preserving null yields **`0.0` signs selected (`+0.0`, `0/20` all 6 languages)** (Sweep 1 is 100% edge-bootstrapped). On Mohenjo-daro (`608`) → provenanced other sites (`341`, `11` `Unknown` excluded, `20 × 10` runs), removing `NUMSIGN` + 40% categories cuts pos-preserving Tamil **94.0%** (`+66.2 → +4.0`), and the clean exact arm (`punmax = 0`) leaves **Old Tamil at `−0.3` (`6/20`)**—noise around zero across all 6 languages. |

---

## Self-Audit & Scope

Our own first pass (`scripts/contest_controls.py`) also contained shortcomings that surfaced when we audited it more closely—we keep the original script alongside the extended suite for transparency:

- **Small initial derangement sample:** Running only 3 picture shuffles (`9100–9102`) left substantial variance, and draw `9100` accidentally assigned sign `740` another sign’s word that still resolved to `kuṭi` in all 10 seeds. Expanding to 30 derangements (`+237.9 ± 92.8`) and 20 random-`celems` draws (`+253.7 ± 116.8`) settled that uncertainty.
- **Confounds in the initial `unsplit_names()` check:** Joining Tamil morphemes before `clean()` left 438–442 concatenated names uncategorized in `morphemes.jsonl`, allowed 5–10 dropped loanwords back in, and simultaneously lowered `pic_mean_opts` (`2.52 → 1.74–2.00`). Suite 3 in `scripts/contest_audit_controls.py` corrects these issues (`+78.0 ± 53.6` without `NUMSIGN`).
- **Scope of this audit:** These controls evaluate Raj 2026’s three v0.7 language contests (`REP-1`, `REP-3`, `X-MUNDA-CONTEST`), its per-sign structural-fit scorer (`X6`/`X7`, §8.3), its v0.9.1 Pattern Match Test, and its word-per-sign logographic assumption (Tests T1–T5). They do **not** evaluate every qualitative epigraphic argument in the wider paper, and they do **not** refute the broader Dravidian hypothesis for the Indus Valley Civilization—which rests on independent archaeological, genetic, historical, and substrate arguments (e.g., Parpola, Mahadevan, Krishnamurti) and remains an open scholarly question.

---

## How to Replicate

Python 3.9+ standard library only—no third-party packages required.

```bash
git clone https://github.com/tdimino/raj-2026-indus-audit.git
cd raj-2026-indus-audit

# Run Test 1B, REP-1, REP-3, X-MUNDA-CONTEST, exact punmax=0, open synthetic gibberish & Ur III
python3 scripts/reproduce.py

# Also fetch statistics.zip (~47 MB) and run the §8.3 X7 Structural Fit audit
python3 scripts/reproduce.py --with-x7

# Run only the v0.9.1 Pattern Match Test audit (Slides 10–11, fetches Zenodo 24811580 ~23 MB)
python3 scripts/reproduce.py --only-v09

# Run only the 5-test typology & geographic site-holdout suite (T1–T5, ~50s)
python3 scripts/reproduce.py --only-typology

# Run everything (v0.7 + §8.3 X7 + v0.9.1 + Typology/Holdout T1–T5)
python3 scripts/reproduce.py --with-x7 --with-v09 --with-typology
```

`scripts/reproduce.py` fetches and checksum-verifies Raj 2026’s Zenodo archives (CC BY 4.0) and `yajnadevam/lipi`’s `inscriptions.csv` at pinned commit `fc8813a` (SHA-256 `b8dcb325a2e2cd3cde12ac12e7a418b0348e45713c9ee28aad81b645d2ac5ee4`), then runs:

1. `scripts/pair_test.py`—independent check of Test 1B (2,165 distinct complete texts, 28 reading-order `235 → 240` pairs vs shuffled mean 5.7).
2. `scripts/contest_controls.py`—exact subprocess rerun of Raj’s `code/contest.py` plus initial 3-derangement and unsplit controls.
3. `scripts/contest_audit_controls.py`—Suites 1–3 and 5–7 (asserting `0.00` diff against all 40 deposited `REP-1` files and all 40 deposited `REP-3` files, running exact `punmax=0`, open synthetic gibberish, `L/R` direction fix, `REP-3` Akkadian, `X-MUNDA-CONTEST`, and bundled CC BY-SA 3.0 Ur III Sumerian sequences in `data/ur3_gdl_sequences.json.gz`).
4. Optional (`--with-x7`): `scripts/x7_structural_fit_audit.py`—fetches `statistics.zip`, asserts `0.000000` diff across all 203,732 deposited `x6_real` scores, and runs the `CTX=GAP`, position-preserving shuffle, `p=0`/`p=1` picture-line audit, and Ur III Sumerian / Backwards Indus circularity controls.
5. Optional (`--with-v09` / `--only-v09`): `scripts/v09_pattern_match_audit.py`—fetches v0.9.1 `tests_archive.zip` (DOI `10.5281/zenodo.24811580`), asserts `0.0` diff across all 6 deposited baseline language means, and runs the 9 Indus ablation arms, Ur III Sumerian HEAD/TAIL controls, and `nphon.phonemes()` character-drop diagnostics.
6. Optional (`--with-typology` / `--only-typology`): `scripts/typology_and_holdout_audit.py`—fetches v0.9.1 `tests_archive.zip` (if uncached) and runs Tests T1–T5 (entropy partition, Heaps’ Law scaling, complement/1↔2 alternation, Ventris–Kober paradigmatic check on Raj’s 151 readings, and Mohenjo-daro → provenanced other-sites holdout under a position-preserving null).

To also run Suite 4 (Bronze Age Hurrian) using a local copy of Monti 2017’s name list (all rights reserved; not redistributed here):

```bash
python3 scripts/reproduce.py --hurrian /path/to/monti_2017.jsonl
```

For automated verification commands and exact expected values across every suite, see [AGENTS.md](AGENTS.md), [CLAUDE.md](CLAUDE.md), or [GEMINI.md](GEMINI.md).

---

## Licensing & Data Policy

- **Prose, report, and summary figures:** CC BY 4.0 (Tom di Mino).
- **Scripts (`scripts/`):** MIT License ([LICENSE](LICENSE)).
- **Ur III control (`data/ur3_gdl_sequences.json.gz`):** Derived from ORACC ePSD2 `admin/ur3` (`http://oracc.ub.uni-muenchen.de/json/epsd2-admin-ur3.zip`), CC BY-SA 3.0.
- **Not redistributed:** Raw Indus sign sequences (`yajnadevam/lipi` / ICIT) and Monti 2017 Hurrian name entries are never committed to this repository; only aggregate counts and statistics are published.
