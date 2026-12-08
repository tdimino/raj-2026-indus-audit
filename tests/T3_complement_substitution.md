# Test T3: Optional Complement & 1↔2 Distributional Substitution Alternation

**Master index:** [TYPOLOGY_AND_HOLDOUT_AUDIT.md](../TYPOLOGY_AND_HOLDOUT_AUDIT.md)  
**Script:** [scripts/typology_and_holdout_audit.py](../scripts/typology_and_holdout_audit.py) (`run_test3_substitutions`)  
**JSON key:** `test3_complement_and_substitution` in [data/typology_holdout_summary.json](../data/typology_holdout_summary.json)

---

## 1. Research Question

In logo-syllabic scripts (Egyptian, Cuneiform, Luwian, Mayan), single signs frequently alternate in identical `(left, right)` framing contexts either with (a) **the same sign plus an optional phonetic complement or suffix** (`L ↔ L+C` or `C+L`), or (b) **a distinct two-sign phonetic spelling** (`L ↔ S1+S2`, `L ∉ {S1, S2}`). Does the Indus corpus exhibit either alternation above a strict position-preserving shuffle null, and how does it compare to deduplicated length-matched Ur III Sumerian and cleaned Old Tamil `names.jsonl`?

## 2. Method

Across all 1,975 complete deduplicated multi-sign directional Indus texts (`len ≥ 2`), 1,975 distinct deduplicated length-matched Ur III Sumerian slices (both `head` and `random` interior windows), and 882 cleaned deduplicated multi-morpheme Old Tamil names (`raj_old_tamil_clean_len_ge2`), index every non-trivial `(left_sign, right_sign)` frame—**excluding whole-text `("<s>", "</s>")` from both intersection counts and Jaccard union denominators**—shared between a single sign `L` and an adjacent bigram `(S1, S2)`:

- **3A. Optional complement (`L ∈ {S1, S2}`):** Pairs sharing `≥ 5` identical frames (`comp_ge5`), maximum shared frames (`comp_max`), and maximum frame-set Jaccard similarity across pairs with `≥ 3` shared frames (`comp_max_jaccard`).
- **3B. Pure 1↔2 substitution (`L ∉ {S1, S2}`):** Same three statistics (`allo_ge5`, `allo_max`, `allo_max_jaccard`).

Each metric is evaluated against **50 position-preserving shuffles** (`{I, M, F}` slots, `seed = 123`), reporting both z-score and one-sided empirical permutation p-value (`(count >= real + 1) / 51`, floor `0.020`).

## 3. Results

| Corpus (`50` pos-preserving shuffles) | `comp_ge5` (`z`, `p`) | `comp_max` (`z`, `p`) | `comp_max_jaccard` (`z`, `p`) | `allo_ge5` (`z`, `p`) | `allo_max` (`z`, `p`) | `allo_max_jaccard` (`z`, `p`) |
|---|---:|---:|---:|---:|---:|---:|
| **Indus (1,975 complete texts)** | `39` (`−1.6`, `0.941`) | `34` (`+0.2`, `0.431`) | **`0.250`** vs `0.089 ± 0.015` (**`+10.8`, `0.020`**) | `186` (`−1.6`, `0.941`) | `15` (`−3.0`, `1.000`) | `0.500` vs `0.422 ± 0.175` (`+0.4`, `0.333`) |
| **Ur III Sumerian (`head`, 1,975 slices)** | `57` (`+10.5`, `0.020`) | `31` (`+3.7`, `0.020`) | **`0.308`** vs `0.068 ± 0.016` (**`+15.3`, `0.020`**) | `215` (`+5.0`, `0.020`) | `24` (`+3.7`, `0.020`) | `0.429` vs `0.264 ± 0.074` (`+2.2`, `0.059`) |
| **Ur III Sumerian (`random`, 1,975 slices)** | `14` (`+16.2`, `0.020`) | `8` (`+4.3`, `0.020`) | **`0.150`** vs `0.044 ± 0.014` (**`+7.3`, `0.020`**) | `19` (`+17.5`, `0.020`) | `7` (`+3.1`, `0.039`) | **`0.375`** vs `0.119 ± 0.049` (**`+5.2`, `0.020`**) |
| **Raj Old Tamil (`clean()` + `len ≥ 2`, 882 names)** | `0` (`0.0`, `1.000`) | `3` (`+1.9`, `0.137`) | `0.033` vs `0.005 ± 0.007` (`+4.1`, `0.020`) | `0` (`0.0`, `1.000`) | `2` (`−0.1`, `0.941`) | `0.000` vs `0.009 ± 0.032` (`−0.3`, `1.000`) |

**Top Indus 3A pairs by Jaccard (`c ≥ 3` frames):**
- `555 ↔ (231, 555)`: **3** shared frames, Jaccard **`0.250`** (winning `comp_max_jaccard` pair)
- `226 ↔ (032, 226)`: **3** shared frames, Jaccard **`0.130`**
- `100 ↔ (415, 100)`: **5** shared frames, Jaccard **`0.119`**
- `705 ↔ (233, 705)`: **6** shared frames, Jaccard **`0.107`**

**Top Indus 3A pairs by raw frame count (null overall, `comp_max z = +0.2`, `emp_p = 0.431`):** `740 ↔ (740, 400)` (34 frames), `740 ↔ (740, 090)` (19), `740 ↔ (760, 740)` (18), `740 ↔ (100, 740)` (15), `740 ↔ (176, 740)` (12), `740 ↔ (798, 740)` (9).

**Top Indus 3B pairs by Jaccard (`allo_max_jaccard = 0.500`, null `emp_p = 0.333`):** `222 ↔ (240, 904)` (3 frames, `0.500`), `773 ↔ (017, 575)` (5 frames, `0.455`), `222 ↔ (032, 877)` (3 frames, `0.429`), `773 ↔ (001, 760)` (3 frames, `0.429`).

## 4. Interpretation & Honest Null Reporting

- **What passes (`comp_max_jaccard`):** Indus clears the empirical permutation floor on optional-complement frame Jaccard (`0.250` vs `0.089 ± 0.015`, `z = +10.8`, `emp_p = 0.020`, driven by `555 ↔ (231, 555)` and `100 ↔ (415, 100)`), matching Ur III’s strong complement Jaccard (`emp_p = 0.020` on both head and random slices).
- **What does not pass—and why we report it cleanly:** Unlike deduplicated Ur III random slices (which clear *all six* metrics at `emp_p = 0.020–0.039`), Indus is **null** on `comp_ge5` (`z = −1.6`), `comp_max` (`34`, `z = +0.2`, `emp_p = 0.431`), `allo_ge5` (`z = −1.6`), `allo_max` (`z = −3.0`), and `allo_max_jaccard` (`0.500`, `emp_p = 0.333`). Furthermore, (1) Old Tamil `clean()` (`N = 882`, mostly 2-element names where whole-text `("<s>", "</s>")` is excluded) is underpowered for non-trivial bigram frames yet still hits `emp_p = 0.020` on `comp_max_jaccard = 0.033`, reflecting extreme-value skew; and (2) optional framing around high-frequency anchors like `740 ↔ 740+400` is compatible with grammatical suffixation as well as phonetic complementation. Test T3 therefore does *not* by itself establish 1↔2 syllabic spelling equivalence; the decisive typological evidence comes from Heaps’ Law ([T2](T2_heaps_vocabulary_growth.md)) and the absence of Ventris–Kober phonology in Raj’s table ([T4](T4_ventris_kober_alignment.md)).

**Replication:** `python3 scripts/reproduce.py --only-typology`  
**Scope:** Distributional alternation test on Indus vs Ur III Sumerian and Old Tamil `names.jsonl`; reports both the positive complement-Jaccard signal and all null metrics transparently.
