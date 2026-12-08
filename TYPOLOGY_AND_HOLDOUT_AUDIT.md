# Typology & Zero-Leakage Holdout Audit (Tests T1–T5)

**Date:** 2026-12-08  
**Target:** Siva Raj, with Claude (Anthropic), *Indus Script Read as Early Dravidian, with AI Assistance*, v0.9.1 (Zenodo DOI `10.5281/zenodo.24811580`; concept DOI `10.5281/zenodo.23717285`)  
**Script:** [scripts/typology_and_holdout_audit.py](scripts/typology_and_holdout_audit.py) (Python 3.9+ standard library only)  
**Machine-readable output:** [data/typology_holdout_summary.json](data/typology_holdout_summary.json)

---

## Executive Summary

Raj (2026) v0.9.1 maps **151 Indus signs** many-to-one onto **105 distinct Old Tamil word/morpheme strings** (`sign_readings_v0.6.csv` + v0.9 updates `370/371` *katir*, `072` *kaṭampu*, including stroke numerals, suffixes, and graphic variants) and validates the reading model via a shuffled-picture bigram contest trained and scored on random splits of the same 951 seals against a uniform morpheme scramble. Five independent computational-linguistics and zero-leakage evaluation tests evaluate (a) whether the Indus script behaves like a word-per-sign Old Tamil logography or a logo-syllabic system, and (b) whether Raj’s v0.9.1 Pattern Match Test generalizes across provenanced archaeological sites under a position-preserving null.

| Test | Reference Doc | Core Question | Key Result (`data/typology_holdout_summary.json`) |
|---|---|---|---|
| **T1** | [tests/T1_entropy_partition.md](tests/T1_entropy_partition.md) | Do high-frequency Indus signs behave uniformly like selective lexical logograms? | 96 core signs (`c ≥ 15`, `82.9%` of tokens, `{I, M, F}` positions) split into **19 high-entropy signs** (`15.3%`: 4 stroke `NUMSIGN`s + 15 non-numerals including `-aṉ` and multi-syllabic nouns), **13 edge-locked markers** (`23.5%`), and **64 selective signs** (`44.1%`). |
| **T2** | [tests/T2_heaps_vocabulary_growth.md](tests/T2_heaps_vocabulary_growth.md) | Does Indus’s vocabulary growth match Old Tamil morpheme logography or logo-syllabic writing? | At matched `N = 2,500` tokens, Indus seals need **`340.6`** sign types (`β = 0.530`, Top-150 `89.5%`), bracketed squarely between deduplicated length-matched logo-syllabic **Ur III Sumerian head (`307.3`, `β = 0.464`)** and **random interior slices (`377.6`, `β = 0.476`)**—whereas Raj’s own **Old Tamil `names.jsonl`** needs **`867.6` distinct morphemes (`2.55×` more, `β = 0.711`, Top-150 `61.4%`)**, and even cleaned `len ≥ 2` Old Tamil needs **`584.8` at `N = 1,500` (`2.17×` Indus seals’ `269.1`)**. |
| **T3** | [tests/T3_complement_substitution.md](tests/T3_complement_substitution.md) | Does Indus show optional complements (`L ↔ L+C/C+L`) or 1↔2 substitutions above a position-preserving null? | **Mixed / nuanced:** Significant `comp_max_jaccard` (`0.250` vs `0.089 ± 0.015`, **`z = +10.8`, `emp_p = 0.020`**; winning pair `555 ↔ (231, 555)`), alongside null raw counts (`comp_ge5 z = −1.6`, `comp_max = 34` `z = +0.2`, `allo_ge5 z = −1.6`, `allo_max_jaccard = 0.500` `emp_p = 0.333`)—whereas deduplicated Ur III random slices clear all 6 metrics (`emp_p = 0.020–0.039`). |
| **T4** | [tests/T4_ventris_kober_alignment.md](tests/T4_ventris_kober_alignment.md) | Do distributionally interchangeable Indus signs share phonology under Raj’s 151 readings? | **Zero distinct-word phonological alignment:** Excluding 9 identical-word variant pairs, symmetric top-100 distinct-word pairs show chance onset (`p = 0.419`), word-final phoneme (`p = 0.250`), unclipped phoneme similarity (`0.094`, **`p = 0.778`**), and clipped `nphon` (`0.000`, **`p = 1.000`**)—only `parts.jsonl` category match (`16.9%`, **`p = 0.008`** global / **`p = 0.016`** position-stratified) survives. |
| **T5** | [tests/T5_site_holdout_pos_null.md](tests/T5_site_holdout_pos_null.md) | Does v0.9.1 generalize from Mohenjo-daro (`N = 608`) to provenanced other sites (`N = 341`; `11` `Unknown` excluded) under a position-preserving null? | With `fixed={}` and `info={}`, a training-time position-preserving null yields **`0.0` signs selected (`+0.0`, `0/20` across all 6 languages)**—an algebraic proof that Sweep 1 is 100% edge-bootstrapped. On held-out non-Mohenjo-daro seals (`20 × 10` runs), unablated v0.9.1 scores `+66.2` pos-preserving, but removing `NUMSIGN` + 40% categories cuts it **94.0%** to `+4.0` (behind Sumerian `+4.2`), and the clean arm (`punmax = 0`) leaves **Old Tamil at `−0.3` (`6/20`)**—noise around zero across all 6 languages. |

---

## Replicating All Five Tests

Python 3.9+ standard library only—uses the exact pinned `inscriptions.csv`, v0.9.1 `tests_archive.zip`, and bundled `data/ur3_gdl_sequences.json.gz` (~55 seconds):

```bash
# Run only the 5-test typology & geographic site-holdout suite
python3 scripts/reproduce.py --only-typology

# Or run the entire repository audit (v0.7 + §8.3 X7 + v0.9.1 + Typology/Holdout)
python3 scripts/reproduce.py --with-x7 --with-v09 --with-typology
```

**Scope:** These five tests evaluate Raj (2026) v0.9.1’s word-per-sign logographic reading assumption and Pattern Match Test pipeline against distributional, typological, and out-of-site controls. They do not evaluate every qualitative epigraphic proposal in the paper or refute the broader Dravidian hypothesis for the Indus Valley Civilization.
