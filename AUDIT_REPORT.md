# Audit of Raj 2026’s Indus Language Contests (`REP-1`, `REP-3`, `X-MUNDA-CONTEST`) & §8.3 Structural Fit (`X7`)

**Authors:** di Mino & Claude  
**Date:** 2026-11-30  
**Target:** Siva Raj, with Claude (Anthropic), *Indus Script Read as Early Dravidian, with AI Assistance*, v0.7 (19 Nov 2026), Zenodo DOI `10.5281/zenodo.24383779` (`tests_archive.zip` → `REP-1_tamil_vs_sanskrit/`, `REP-3_akkadian/`, `X-MUNDA-CONTEST_tamil_vs_munda/`; and `statistics.zip` → `v06_lines/`).  
**Corpus policy:** Counts and aggregate statistics only; no raw ICIT/lipi sign sequences are reproduced.

> **Version note (Dec 2026):** This report audits **v0.7** (`19 Nov 2026`). In **v0.8–v0.9.1** (`2–3 Dec 2026`, DOI `10.5281/zenodo.24811580`), Raj withdrew the picture-match claim from §6 and replaced `REP-1`/`REP-3` with the 6-language shuffled-picture **Pattern Match Test**, while leaving §8.3 `X7` (`statistics.zip`) unchanged. For the v0.7 → v0.9.1 diff, the v0.9.1 Pattern Match Test audit, and the 5-test Typology & Geographic Site-Holdout suite (`T1–T5`), see [V07_TO_V091_CHANGES.md](V07_TO_V091_CHANGES.md), [V09_PATTERN_MATCH_AUDIT.md](V09_PATTERN_MATCH_AUDIT.md), and [TYPOLOGY_AND_HOLDOUT_AUDIT.md](TYPOLOGY_AND_HOLDOUT_AUDIT.md).

---

## 1. Executive Summary

Raj 2026’s central statistical argument for Dravidian affiliation in §6 (`REP-1`, register `M1`) is a language contest on 951 Indus seals: Old Tamil names score **`+223.0 ± 103.0`** (10/10 splits above scrambled names) while Vedic Sanskrit names score **`−13.3 ± 44.7`** (4/10). The paper attributes this gap to pictorial rebus fit (*“The things the signs depict are the things Tamil names are built from”*, p. 27) combined with Tamil name structure.

We reproduced Raj’s deposited headline results **bit-for-bit** (`0.00` maximum absolute difference across all 80 deposited `real`/`null` seed outputs—40 in `REP-1` and 40 in `REP-3`—and `0.000000` across all 203,732 deposited `x6_real` scores in §8.3 `X7`) and then ran seven suites of negative controls and ablations plus the §8.3 `X7` Structural Fit circularity audit ([scripts/contest_audit_controls.py](scripts/contest_audit_controls.py), [scripts/x7_structural_fit_audit.py](scripts/x7_structural_fit_audit.py); raw aggregate outputs in [data/audit_controls_summary.json](data/audit_controls_summary.json) and [data/x7_audit_summary.json](data/x7_audit_summary.json)).

**Verdict:** Raj 2026’s language contest provides **no evidence that the Indus script encodes Dravidian**. Every claim made for the `+223` score fails its control:

1. **The sign pictures add nothing.** Shuffling every sign’s picture words onto another sign across 30 full derangements (mean candidate overlap 8.1%) yields **`+237.9 ± 92.8`** (15/30 beat the real picture table). Discarding picture words altogether and assigning random recurring Tamil name parts (`celems`) at Tamil’s per-sign option counts scores **`+253.7 ± 116.8`**—higher than Raj’s real pictures.
2. **Reading the Indus seals backwards raises Tamil’s score.** Reversing every seal from reading order to catalog order increases Tamil from `+223.0` to **`+307.2 ± 92.8`** (10/10)—and without hardcoded number signs, turns Sanskrit positive (**`+37.1 ± 29.2`**, 9/10).
3. **Hardcoded number signs, seal-edge placement, and asymmetric category labels account for the rest.**
   - Eleven hardcoded number signs (`NUMSIGN`) alone give Tamil **`+61.8 ± 32.3` (10/10)** and put Sanskrit at **`−18.1 ± 13.8` (1/10)** with **zero** picture signs decoded (4 of 8 Sanskrit number words are absent from `parts_sanskrit.jsonl`).
   - Without `NUMSIGN`, **95.8%** of Tamil’s score comes from start/end boundaries (`+138.3` `<s>`/`</s>` edges vs **`+6.1`** internal sign-to-sign bigrams).
   - Removing both `NUMSIGN` and Raj’s 23 hand-labeled categories (`info={}`) collapses Tamil to **`+46.2 ± 105.1` (6/10)**—indistinguishable from noise.
   - Matching per-sign candidate counts without `NUMSIGN` flips the contest: Tamil’s real `PIC` capped per sign at `min(Tamil, Sanskrit)` (≤1.06 options/sign) drops to **`+29.6 ± 9.6`**, while Sanskrit at Tamil’s 2.52 options/sign rises to **`+55.8 ± 62.2`** (max `+193.4`).
4. **An unrelated Bronze Age language scores like Tamil.** Running 1,026 attested Bronze Age **Hurrian** personal names (Monti 2017) on the Indus seals with zero picture words, no `NUMSIGN`, and Tamil’s 2.52 options/sign yields **`+119.6 ± 103.8`** (max `+328.3`) using only two mechanical tags from Monti’s punctuation (`=` suffix vs stem)—comparable to Tamil’s `+144.4` with real pictures and 23 categories. With zero categories, Hurrian (`+67.1 ± 66.8`) tracks Tamil under the identical setup (`+80.9 ± 71.5`) and beats Tamil’s real-picture no-category run (`+46.2`).
5. **Tamil beats Sanskrit on Ur III Sumerian clay tablets.** Swapping the Indus seals for 951 length-matched Ur III Sumerian administrative sequences (ORACC ePSD2, no `NUMSIGN`, real Tamil and Sanskrit `PIC` tables) yields **Tamil `+99.5 ± 115.6` vs Sanskrit `+4.8 ± 25.6`** on closing colophon windows (10 random sign maps, max `+409.0`) and **Tamil `+77.9 ± 62.4` vs Sanskrit `−0.1 ± 23.8`** on opening ledger windows (**10 of 10 random sign maps positive**).
6. **Exact picture-word matches (`punmax = 0.0`) collapse or flip all three contests, and §8.3 “Structural Fit” (`X7`) is circular.** Requiring exact picture-word matches without `NUMSIGN` leaves Tamil behind Sanskrit in `REP-1` (`+12.4` vs `+17.9`), behind Munda in `X-MUNDA-CONTEST` (`+2.7` vs `+3.9`; Tamil’s `+89.4` headline is driven by a single fuzzy pun on jar sign `740`, *kuṭam*→*kuṭi*), and behind Akkadian’s win rate in `REP-3` (`+15.9` [`7/10`] vs `+9.9` [`8/10`], after an 86.6-point `NUMSIGN` floor gap). On Raj’s per-sign Structural Fit scorer (§8.3 `X7`, reproduced to `0.000000` across 203,732 scores), removing circular pre-filled neighbor readings (`CTX = GAP`) collapses strong words from `27 → 5`, while fitting Raj’s 91 Tamil words with zero pictures onto **Ur III Sumerian clay tablets** (fit on half 1, scored by `X7` on **held-out** half 2) yields **`36.3%` top-1% / `67.0%` top-7.5%**, beating Raj’s forward Indus table (`24.2%` / `54.0%` 10-shuffle reference; `25.0%` / `52.4%` 20-shuffle headline).

**Epistemic boundary:** Falsifying Raj 2026’s v0.7 language contests (`REP-1`, `REP-3`, `X-MUNDA-CONTEST`) and §8.3 `X7` scorer does **not** refute the Dravidian hypothesis for the Indus Valley Civilization. Early Dravidian remains a serious scholarly hypothesis on archaeological, genetic, and substrate/Meluhha grounds (Parpola, Mahadevan, Krishnamurti), but it remains unproven and receives zero statistical support from these tests.

---

## 2. Provenance, Inputs & Exact Reproduction

### 2.1 Pinned Sources

| Asset | Source / Version | Verification |
|---|---|---|
| Methodology paper | `Indus_Methodology_v0.7.pdf` | DOI `10.5281/zenodo.24383779`; §6 quote verified on p. 27 |
| Language contest deposit | `tests_archive.zip` → `REP-1_tamil_vs_sanskrit/` | Plan SHA-256 `50a6ecf0ed3fe2ec0933c1c02e3ad04f339eee700aa70519c31c7cb11df6c985` |
| Indus corpus (`inscriptions.csv`) | `yajnadevam/lipi` @ `fc8813a52e183d19c441631dc26c33a4dccbea39` | SHA-256 `b8dcb325…5ee4` (cross-checked against a local clean ICIT dump in §9.1) |
| Bronze Age Hurrian onomasticon | Monti 2017 (optional local JSONL via `--hurrian`) | 3,632 rows; 1,026 distinct clean Hurrian names (open synthetic companion in Suite 6) |
| Ur III Sumerian control corpus | [data/ur3_gdl_sequences.json.gz](data/ur3_gdl_sequences.json.gz) | 4,994 Ur III administrative texts (ORACC ePSD2 `admin/ur3`, 240,959 tokens) |

### 2.2 Corpus Filter & Test 1B Check

- Independent re-implementation of Test 1B ([scripts/pair_test.py](scripts/pair_test.py), written from the paper’s prose alone) reproduced Raj’s base exactly: **2,165** distinct complete texts, **28** texts with sign `235` directly followed by `240` in reading order (4 in catalog order), vs mean **5.7** (max 14, 0/2,000 ≥ 28) under within-text shuffles.
- Inside `REP-1`’s `code/contest.py` (lines 14–18, 40–41), filtering to `SEAL*` faces with `dir. in ('R/L', 'L/R')`, no `[`, `]`, `/`, or `000`, ignoring `999`, deduplicating, and keeping texts with at most 1 `GAP` and ≥ 2 covered signs yields **951** seal texts across **69** picture signs plus **11** fixed number signs (`NUMSIGN`).
- **Direction-handling bug noted:** `contest.py` lines 17–18 filter `r['dir.'] in ('R/L', 'L/R')` (1,306 `R/L` and 35 `L/R` faces before the `GAP` filter) and unconditionally reverse all of them (`S.append(ss[::-1])`).

### 2.3 Bit-for-Bit Headline Reproduction (Seeds 0–9)

Both `contest_controls.py` (running Raj’s unmodified `contest.py` via subprocess) and `contest_audit_controls.py` (in-process `PreparedContest`) matched all 40 deposited JSON files in `REP-1_tamil_vs_sanskrit/outputs/headline/` to **`0.00`** absolute error on every `heldout` score:

| Seed | Tamil real | Tamil null | Tamil Δ | Raj `RESULT.md` | Sanskrit real | Sanskrit null | Sanskrit Δ | Raj `RESULT.md` |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | +217.05 | +113.22 | +103.8 | +104 | −27.96 | −21.55 | −6.4 | −6 |
| 1 | +210.52 | −27.00 | +237.5 | +238 | −79.46 | −33.90 | −45.6 | −46 |
| 2 | +192.07 | +33.88 | +158.2 | +158 | +13.17 | −13.39 | +26.6 | +27 |
| 3 | +222.71 | −32.31 | +255.0 | +255 | −44.79 | +21.29 | −66.1 | −66 |
| 4 | +243.05 | +50.66 | +192.4 | +192 | +21.15 | +34.12 | −13.0 | −13 |
| 5 | +120.85 | −123.59 | +244.4 | +244 | +19.68 | −24.79 | +44.5 | +44 |
| 6 | +258.76 | +73.43 | +185.3 | +185 | +14.61 | −31.18 | +45.8 | +46 |
| 7 | +308.94 | +133.05 | +175.9 | +176 | −35.45 | +24.39 | −59.8 | −60 |
| 8 | +221.26 | −265.69 | +487.0 | +487 | −8.07 | +60.20 | −68.3 | −68 |
| 9 | +145.41 | −45.18 | +190.6 | +191 | −37.95 | −47.07 | +9.1 | +9 |
| **Mean ± SD** | **+214.1** | **−9.0** | **+223.0 ± 103.0** | **+223 ± 103 (10/10)** | **−16.5** | **−3.2** | **−13.3 ± 44.7** | **−13 ± 45 (4/10)** |

---

## 3. Mechanism Audit: What `contest.py` Actually Measures

### 3.1 Scoring Function & Greedy Selection

In `code/contest.py` and `code_surviving/decoder.py`:

1. **Candidate construction (`PIC[s]`):** Each sign `s` has 4 English glosses translated into native words (`words_*_new.json`). Any recurring name morpheme `m` (`len(m) >= 2`, count `>= 2` in the name list, not a fixed number word) enters `PIC[s]` if it matches a picture word exactly or shares the same first character, has length within 3, and has `nphon.pun_cost(m, w) <= 0.5`.
2. **Name model (`decoder.NameModel`):** Trained on half the name list (`A` for selection, `B` for held-out scoring), with `breaks = True`, `break_p = 0.3`, scoring each adjacent pair `(a, b)` in `['<s>'] + seal + ['</s>']` via:
   $$p(b \mid a) = 0.45\,P_{\text{word}}(b \mid a) + 0.40\,P_{\text{cat}}(c_b \mid c_a)\,P_{\text{in-cat}}(b \mid c_b) + 0.15\,P_{\text{uni}}(b)$$
   interpolated with a boundary restart term `0.3 * P(</s> | a) * P(b | <s>)`.
3. **Scramble contrast:** Both `gain()` (during 2-sweep greedy selection on seal half `S1` using `MA`) and `score()` (on held-out seal half `S2` using `MB`) compute `logp(real_model) − mean(logp(8 scrambled_models))`. Crucially, `scramble()` pools **all morphemes across all positions** of all names and redistributes them uniformly—completely flattening initial/final positional distributions of categories and words.
4. **Consequence:** Any sign `s` that strongly prefers seal-initial or seal-final position in `S1` (and therefore also in `S2`) earns massive held-out score as soon as `PIC[s]` contains *any* morpheme whose category strongly prefers name-initial or name-final position in `A` (and therefore also in `B`). The Indus corpus has extreme edge-locked signs: e.g., `740` (`n=501`, **80.4% final**), `520` (`n=120`, **90.0% final**), `817` (`n=95`, **96.8% initial**), `820` (`n=104`, **80.8% initial**), `861` (`n=110`, **78.2% initial**).

### 3.2 Five Baked-In Input Asymmetries Between Tamil and Sanskrit

Direct inspection of `names_model_clean.jsonl`, `morphemes.jsonl`, `names_sanskrit.jsonl`, and `parts_sanskrit.jsonl` exposes five structural asymmetries that systematically bias `contest.py` toward Tamil before a single seal is read:

| Property | Old Tamil (`REP-1`) | Vedic Sanskrit (`REP-1`) | Impact on `contest.py` |
|---|---|---|---|
| Names (post-`clean()`) | 1,125 | 1,367 | — |
| Single-element (unsplit) rate | **19.9%** (224/1,125) | **57.1%** (780/1,367) | Fewer multi-element transitions & recurring parts in Sanskrit |
| Recurring morphemes (`celems`, c ≥ 2) | **350** | **269** | Smaller candidate pool for Sanskrit |
| Mean `PIC` candidates per sign (69 signs) | **2.52** (56 signs ≥ 1) | **1.06** (40 signs ≥ 1) | 2.4× wider greedy search per sign for Tamil |
| `NUMSIGN` number words in `parts` file | **7 of 8** (`category="number"`, stab 3; only `pattu` missing) | **4 of 8** (`catur`, `pañca`, `ṣaṣ`, `dvādaśa` **missing** → `other`, stab 2) | **+80-point baseline head start** for Tamil with 0 picture signs read |
| `grammar_suffix` positional polarity | **0.6% initial / 94.1% final** (`n=169`) | **93.2% initial / 3.0% final** (`n=132`) | **31 Vedic prefixes** (`su-`, `vi-`, `a-`, `pra-`, `prati-`, `dur-`, `upa-`, …) mislabeled as `grammar_suffix` |

Additional category-level asymmetry in multi-element names:

- **Tamil** concentrates heavy final-position mass in categories well-represented in `PIC`: `place_word` (75.1% final, 22 `PIC` candidates—including `kuṭi`, which sign `740` selects in **9/10 headline seeds**), `grammar_suffix` (94.1% final, 7 `PIC` candidates), `honorific` (96.0% final), `dynasty_clan` (63.2% final), `title_rank` (53.6% final). Note a factual correction to early summary notes: in headline Tamil, sign `740` selects **`kuṭi` (`place_word`)**, not `-aṉ`/`-ar`/`-avar`.
- **Sanskrit** has no `place_word` or `kinship` (94.8% final) in its top `PIC` categories, only 4 `verb_deed` `PIC` candidates, and its `grammar_suffix` label is inverted (93.2% initial).

---

## 4. Evidence Suite 1: Pictures & Candidate-Count Parity

To test whether sign depictions drive Tamil’s score, we expanded the initial 3-derangement check (`9100–9102`, mean `+213.3`)—which was underpowered and had an accidental collision in draw `9100` where sign `740` still received another sign’s picture word resolving to `kuṭi` in 10/10 seeds—to **30 full derangements** (`9100–9129`, mean candidate overlap **8.1%**), plus **20 draws of completely random `celems`** (eliminating picture words altogether), plus **exact option-count downsampling**:

| Arm | Draws (× 10 seeds) | Mean ± SD | Median | Range | Finding |
|---|---:|---:|---:|---:|---|
| Headline Tamil (real `PIC`, with `NUMSIGN`) | 1 | **+223.0 ± 103.0** | — | — | Reference |
| Tamil, 30 picture derangements (with `NUMSIGN`) | 30 | **+237.9 ± 92.8** | +225.6 | +82.4 to +417.3 | **15/30 ≥ +223.0** (empirical *p* ≈ 0.52) |
| Tamil, 30 picture derangements (no `NUMSIGN`) | 30 | **+153.6 ± 82.9** | +165.5 | +18.6 to +358.2 | **18/30 ≥ +144.4** (no-`NUMSIGN` headline) |
| Tamil, **random `celems`** (no pictures; 2.52 opts/sign, with `NUMSIGN`) | 20 | **+253.7 ± 116.8** | +254.5 | +51.1 to +480.4 | Beats real pictures by +30.7 |
| Tamil, **random `celems`** (no pictures; 2.52 opts/sign, no `NUMSIGN`) | 20 | **+188.9 ± 104.4** | +195.2 | −16.1 to +381.8 | Beats real no-`NUMSIGN` pictures (+144.4) by +44.5 |
| Tamil, **random `celems`** (no pictures, no categories, no `NUMSIGN`) | 20 | **+80.9 ± 71.5** | +95.2 | −45.8 to +204.5 | Beats real no-cat no-`NUMSIGN` pictures (+46.2) |
| Tamil real `PIC` **capped per sign at `min(Tamil, Sanskrit)` (≤1.06 opts/sign)** (with `NUMSIGN`) | 20 | **+88.2 ± 10.7** | +88.8 | +66.0 to +106.5 | Only +26.4 above `+61.8` `NUMSIGN`-only floor |
| Tamil real `PIC` **capped per sign at `min(Tamil, Sanskrit)` (≤1.06 opts/sign)** (no `NUMSIGN`) | 20 | **+29.6 ± 9.6** | +31.4 | +11.1 to +42.5 | Collapses 87% from headline (−79.5% vs no-`NUMSIGN` `+144.4`) |
| Sanskrit, **random `celems` at Tamil’s 2.52 opts/sign** (with `NUMSIGN`) | 20 | **+30.3 ± 75.0** | +28.2 | −103.2 to +207.4 | Turns positive despite `−18.1` `NUMSIGN` penalty |
| Sanskrit, **random `celems` at Tamil’s 2.52 opts/sign** (no `NUMSIGN`) | 20 | **+55.8 ± 62.2** | +55.1 | −84.8 to +193.4 | **Exceeds Tamil at 1.06 opts (`+29.6`)** |

**Key takeaway:** Picture words do not even act via semantic overlap with concrete Sangam nouns—**uniformly random Tamil name parts outperform Raj’s Tamil picture list** (`+253.7` vs `+223.0`; without `NUMSIGN`, `+188.9` vs `+144.4`). The picture list only functions as a cardinality generator (`2.52` vs `1.06` candidates per sign).

---

## 5. Evidence Suite 2: `NUMSIGN`, Backwards Seals, Boundaries & Categories

| Ablation (seeds 0–9) | Tamil Mean ± SD (>0) | Sanskrit Mean ± SD (>0) | Diagnostic meaning |
|---|---|---|---|
| **Headline** | +223.0 ± 103.0 (10/10) | −13.3 ± 44.7 (4/10) | Baseline |
| **`NUMSIGN` only** (all 69 picture signs forced to `'GAP'`) | **+61.8 ± 32.3 (10/10)** | **−18.1 ± 13.8 (1/10)** | **+79.9-point baseline gap** with zero picture signs read |
| **No `NUMSIGN`** (`fixed={}`) | **+144.4 ± 127.9 (9/10)** | **+6.0 ± 47.7 (5/10)** | Removing hardcoded numbers closes gap by **97.9 points** |
| **Boundary (`<s>`/`</s>`) vs internal** (headline) | `+162.6` (72.9%) / `+60.4` (27.1%) | `−16.4` / `+3.1` | Nearly ¾ of headline Tamil is edge placement |
| **Boundary vs internal** (no `NUMSIGN`) | **`+138.3` (95.8%) / `+6.1` (4.2%)** | `+5.3` / `+0.7` | Almost all internal score came from hardcoded `NUMSIGN` |
| **Backwards seals** (all seals reversed, with `NUMSIGN`) | **+307.2 ± 92.8 (10/10)** | −97.4 ± 36.5 (0/10) | Reading seals backwards **raises Tamil by +84.2** |
| **Backwards seals** (all seals reversed, no `NUMSIGN`) | **+304.5 ± 92.3 (10/10)** | **+37.1 ± 29.2 (9/10)** | Reversed seals turn **Sanskrit 9/10 positive** |
| **No category table (`info={}`)** (with `NUMSIGN`) | +62.4 ± 96.1 (8/10) | — | Hand-labeled categories account for ~72% of Tamil’s score |
| **No category table (`info={}`)** (no `NUMSIGN`) | **+46.2 ± 105.1 (6/10)** | +8.4 ± 46.1 (6/10) | Statistically indistinguishable from zero (`t = 1.39`) |
| **Position-preserving scramble** *(supplementary offline check)* (within I/M/F/S slots, with `NUMSIGN`) | +131.5 ± 81.4 (9/10) | −22.7 ± 18.5 (1/10) | Reflects category-bigram & `NUMSIGN` asymmetry |

**Why backwards seals score higher (`+307.2` vs `+223.0`):** Reversing every seal puts the most frequent closers (`740` 80.4% final, `520` 90.0% final) at seal-initial position. Because Tamil’s `PIC` actually holds more initial-heavy candidates (`artefact` 30, `landscape` 26, `quality_size` 24) than final-heavy ones (`place_word` 22, `grammar_suffix` 7), the greedy decoder finds *better* edge matches on reversed Indus seals than on forward seals. Simultaneously, Sanskrit’s mislabeled initial prefixes (`grammar_suffix`, 93.2% initial) align with the reversed seal openers, lifting no-`NUMSIGN` Sanskrit to `+37.1` (9/10). This refutes the hypothesis that `REP-1` measures Dravidian stem-plus-ending order.

---

## 6. Evidence Suite 3: Input Symmetrization

To test the effect of equalizing segmentation granularity and category hygiene across both languages, Suite 3 repairs the 31 mislabeled Sanskrit prefixes and 4 missing Sanskrit number words while testing Tamil unsplit after `clean()` to match Sanskrit’s 57.1% single-element rate (preserving `personal_name` category tags and loanword filtering):

**Symmetrization results (`suite3_symmetrization`):**

| Arm | Draws | Mean ± SD | Range / Above control |
|---|---:|---:|---|
| Sanskrit: 31 mislabeled prefixes moved `grammar_suffix → grammar_prefix` + 4 missing number words added, real `PIC` | 1 (10 seeds) | **+16.2 ± 41.5** | 6/10 (up from −13.3, 4/10) |
| Same, no `NUMSIGN`, real `PIC` | 1 (10 seeds) | +8.7 ± 46.4 | 5/10 |
| Same, no `NUMSIGN`, random `celems` at 2.52 opts/sign | 20 | **+56.4 ± 63.5** | −88.1 to +195.6 |
| Tamil: clean post-`clean()` unsplit to 57.1% (`personal_name` stab 1 assigned), with `NUMSIGN` | 5 | +119.5 ± 47.8 | +65.9 to +176.6 |
| Same, **no `NUMSIGN`** | 5 | **+78.0 ± 53.6** | +15.2 to +138.5 |

Notice that once `NUMSIGN` is removed, Sanskrit at 2.52 options/sign (`+56.4`) and cleanly unsplit Tamil (`+78.0`, still averaging ~1.86 options/sign) sit well within one standard deviation of each other.

---

## 7. Evidence Suite 4: Third-Language Control (Bronze Age Hurrian)

To test an unrelated, attested Bronze Age language with agglutinative suffixing name structure, we extracted **1,026 distinct clean Hurrian personal names** from Monti 2017’s Hurrian personal-name database (`monti_2017.jsonl`, optional via `--hurrian`, excluding doubtful `?` and non-Hurrian `S`/`Su`/`A` marks, and entries with brackets/slashes/spaces). Monti’s scholarly normalization marks compound boundaries (`-`) and grammatical affixes (`=`), yielding two clean splits without manual editing:

- **Morpheme split (`-` and `=`, merging 1-char thematic vowels):** 1,026 names, **16.2% single-element**, **250 `celems`** (top recurring elements: `-ya` 168, `adal` 90, `šarri` 46, `evri` 36, `-nna` 36, `ḫažib` 35, `navar` 32, `teššob` 19, `šen` 16, `-nni` 16).
- **Compound split (`-` only):** 1,026 names, **47.7% single-element**, **171 `celems`**.

All Hurrian runs used **`fixed={}` (no `NUMSIGN`)**, **zero picture words**, and 20 draws of random `celems` matched to Tamil’s exact per-sign option counts (2.52/sign):

| Language & Setup (all no `NUMSIGN`, 951 Indus seals) | Category table | Options | Mean ± SD | Median | Range |
|---|---|---|---:|---:|---:|
| **Hurrian** (morph split, 16.2% single) | **2 mechanical tags only** (`=` suffix vs stem) | 2.52 random `celems` | **+119.6 ± 103.8** | +96.7 | −23.1 to **+328.3** |
| Tamil (headline, 19.9% single) | 23 hand-labeled categories | 2.52 **real `PIC`** | +144.4 ± 127.9 | — | (9/10 seeds) |
| **Hurrian** (morph split, 16.2% single) | **None (`info={}`)** | 2.52 random `celems` | **+67.1 ± 66.8** | +69.4 | −45.8 to +202.9 |
| **Hurrian** (compound split, 47.7% single) | **None (`info={}`)** | 2.52 random `celems` | **+58.3 ± 48.3** | +66.6 | −50.0 to +151.7 |
| Tamil (headline, 19.9% single) | **None (`info={}`)** | 2.52 random `celems` | +80.9 ± 71.5 | +95.2 | −45.8 to +204.5 |
| Tamil (headline, 19.9% single) | **None (`info={}`)** | 2.52 **real `PIC`** | +46.2 ± 105.1 | — | (6/10 seeds) |

Unrelated Hurro-Urartian **Hurrian** reproduces the Tamil signal: `+119.6` (mean 7.6/10 seeds positive per draw, up to `+328.3`) with zero picture words and only two mechanical punctuation tags, and `+67.1` with zero categories (exceeding Tamil’s `+46.2` with real picture words and zero categories).

---

## 8. Evidence Suite 5: Non-Indus Negative Control (Ur III Sumerian)

As a corpus-level negative control, we replaced the 951 Indus seals with **951 distinct Ur III Sumerian administrative tablets** from [data/ur3_gdl_sequences.json.gz](data/ur3_gdl_sequences.json.gz) (ORACC ePSD2 `admin/ur3`), slicing one contiguous GDL-sign window per tablet matched to the exact length distribution of the 951 Indus seals—testing both **closing colophon windows (`tail`)** and **opening ledger windows (`head`)**. Top 69 Sumerian GDL signs were mapped onto the 69 Indus sign slots either by **rank frequency** or across **10 independent random mappings**, with `fixed={}` (no `NUMSIGN`) and Raj’s **real** Tamil and Sanskrit `PIC` tables:

| Ur III Sumerian Slice & Sign Mapping (no `NUMSIGN`) | Old Tamil (real `PIC`) | Vedic Sanskrit (real `PIC`) |
|---|---|---|
| Closing windows (`tail`), rank-frequency map | **+52.3 ± 62.1** (7/10 seeds > 0) | −2.6 ± 26.8 (6/10) |
| Closing windows (`tail`), 10 random sign maps | **+99.5 ± 115.6** (med `+75.4`, range `−32.5` to **`+409.0`**) | +4.8 ± 25.6 (med `+10.8`, range `−46.4` to `+30.3`) |
| Opening windows (`head`), rank-frequency map | **+53.1 ± 83.2** (8/10 seeds > 0) | +12.9 ± 21.6 (7/10) |
| Opening windows (`head`), 10 random sign maps | **+77.9 ± 62.4** (med `+69.5`, range **`+11.6` to `+233.0`**, **10/10 positive**) | −0.1 ± 23.8 (med `−8.7`, range `−27.5` to `+46.0`) |

Old Tamil decisively defeats Vedic Sanskrit even when fed **Ur III Sumerian accounting tablets**—a completely unrelated Mesopotamian corpus whose signs share no pictorial correspondence with Indus signs.

---

## 9. Additional Contests, Corpus Sensitivity & Per-Sign Structural Fit (§8.3)

To verify that our findings are not specific to `REP-1` or `yajnadevam/lipi`, we extended the audit to Raj’s other two deposited language contests (`REP-3_akkadian` and `X-MUNDA-CONTEST_tamil_vs_munda`), exact picture-word matching (`punmax = 0.0`), a pure synthetic gibberish control, an `L/R` direction-fix check, a clean ICIT corpus sensitivity check, and Raj’s second major statistical pillar—the per-sign “Structural Fit” scorer (`X6`/`X7`, §8.3).

### 9.1 Exact Picture-Word Matches (`punmax = 0.0`) & Corpus Sensitivity (`REP-1`)

In `REP-1`, `PIC[s]` admits both exact dictionary matches (`pun_cost = 0.0`) and fuzzy phonetic collisions (`pun_cost <= 0.5`). Decomposing the 69-sign candidate tables reveals that **exact picture-word matches are nearly tied** between Old Tamil and Vedic Sanskrit, whereas Tamil’s 2.4× candidate-count advantage comes almost entirely from fuzzy phonetic puns:

| Language (`REP-1`, 69 signs) | Exact picture matches (`pun=0`) | Fuzzy pun collisions (`0 < pun ≤ 0.5`) | Total `PIC` slots | Exact-only with `NUMSIGN` | Exact-only **no `NUMSIGN`** |
|---|---:|---:|---:|---:|---:|
| **Old Tamil** | **52** (29.9%) | **122** (70.1%) | 174 (2.52/sign) | `+89.8 ± 41.7` (10/10) | **`+12.4 ± 34.4`** (7/10) |
| **Vedic Sanskrit** | **49** (67.1%) | **24** (32.9%) | 73 (1.06/sign) | `+3.8 ± 43.4` (6/10) | **`+17.9 ± 51.0`** (5/10) |

With `NUMSIGN` removed and fuzzy puns turned off (`punmax = 0.0`), Old Tamil’s `+223.0` headline collapses to **`+12.4`**—slightly **below** Vedic Sanskrit (**`+17.9`**).

As a 100% open, zero-private-data companion to Monti 2017 Hurrian (Suite 4), Suite 6 also generates **1,125 pure synthetic gibberish names** (`st001` + `fn03`, matching Tamil’s exact length distribution, `222` `celems`, zero real words, no `NUMSIGN`, 2.52 options/sign, `N=20` draws): pure gibberish averages **`+75.9 ± 128.8`** (`15/20` draws positive, up to **`+349.3`**) with 3 mechanical tags (`modifier`/`stem`/`suffix`) and **`+27.0 ± 60.5`** (`13/20` positive, up to `+139.4`) with zero categories (`info={}`).

Two corpus-level sensitivity checks confirm that neither `contest.py`’s unconditional reversal of 35 `L/R` seals nor `yajnadevam/lipi`’s 57 curator edits alter any conclusion:

- **`L/R` direction fix** (reversing only the 1,306 `R/L` seals and preserving the 35 `L/R` seals): Headline Tamil `+216.3 ± 99.1` (10/10), Sanskrit `−21.8 ± 44.2` (4/10), Backwards Tamil **`+280.0 ± 89.5`** (10/10).
- **Clean ICIT corpus** *(supplementary offline check using a local non-redistributable ICIT dump; 1,268 complete deduplicated `SEAL*` texts, 1,174 overlap with `lipi`, 883 texts after the `GAP <= 1` filter)*: Headline Tamil `+141.6 ± 128.7` (9/10), Sanskrit `+3.2 ± 37.5` (6/10), No-`NUMSIGN` Tamil `+89.3 ± 42.2` (10/10), Backwards Tamil **`+281.7 ± 93.4`** (10/10, nearly 2× forward), and 10 picture derangements average **`+156.8 ± 72.2`** (`[+42.4, +248.0]`, again exceeding the real picture list).

### 9.2 `REP-3_akkadian` (Tamil vs Akkadian, Seeds 20–29)

Running the same ablations on `tests_archive.zip` → `REP-3_akkadian/` reproduces the exact same failure modes:

| `REP-3` Arm (seeds 20–29) | Old Tamil (mean ± SD, >0) | Akkadian (mean ± SD, >0) | Options (`exact + fuzzy`) |
|---|---|---|---|
| **Headline** | `+247.4 ± 98.6` (10/10) | `−2.1 ± 34.2` (5/10) | Tamil `52 + 122` vs Akkadian `17.8 + 16.3` |
| **`NUMSIGN` only** (0 picture signs) | **`+52.8 ± 21.9` (10/10)** | **`−33.8 ± 14.0` (0/10)** | **+86.6-point floor gap** before decoding |
| **No `NUMSIGN`** (`fixed={}`) | `+186.0 ± 114.1` (10/10) | **`+9.3 ± 15.1` (7/10)** | Akkadian turns positive once `NUMSIGN` penalty removed |
| **Backwards seals** | **`+223.6 ± 92.6` (10/10)** | — | Reversed seals remain 10/10 positive |
| **Exact-only (`punmax=0`, no `NUMSIGN`)** | **`+15.9 ± 34.3` (7/10)** | **`+9.9 ± 13.5` (8/10)** | Akkadian beats control in **more seeds** (8/10 vs 7/10) with 3× fewer options |

### 9.3 `X-MUNDA-CONTEST` (Tamil vs Munda Village Names, 100 Rounds)

In `X-MUNDA-CONTEST_tamil_vs_munda/`, Raj draws 146 modern village names per round across 100 rounds (`seeds 0–99`, no category table `parts_none.jsonl`, `weights="once"`):

| `X-MUNDA-CONTEST` Arm (100 rounds) | Old Tamil (mean ± SD, >0) | Munda (mean ± SD, >0) | Options (`exact + fuzzy`) |
|---|---|---|---|
| **Headline** | `+89.4 ± 64.7` (96/100) | `+7.2 ± 15.9` (73/100) | Tamil `5.6 + 23.1` vs Munda `7.0 + 8.0` |
| **`NUMSIGN` only** | `+0.4 ± 4.5` (37/100) | `0.0 ± 0.0` (0/100) | Negligible in village names |
| **No `NUMSIGN`** (`fixed={}`) | `+89.5 ± 66.4` (95/100) | `+7.6 ± 15.2` (78/100) | — |
| **Backwards seals** | `+12.2 ± 56.2` (71/100) | `+13.9 ± 17.8` (78/100) | — |
| **Exact-only (`punmax=0`, no `NUMSIGN`)** | **`+2.7 ± 3.7` (82/100)** | **`+3.9 ± 4.0` (84/100)** | **Munda beats Tamil** on exact picture-word matches |
| **Drop ONE fuzzy pun (`740` *kuṭam*→*kuṭi* only)** | **`+1.6 ± 67.7` (56/100)** | — | **98.2% collapse** (`+89.4 → +1.6`, below Munda’s `+7.2`) with all other 27.7 options intact |
| **10 picture derangements** (20 rds each) | `+45.5 ± 43.1` (`[+1.0, +103.2]`) | — | Single-sign fuzzy driver |

Inspecting every sign–word match in `X-MUNDA-CONTEST` isolates the exact mechanism: **98.2%** of Tamil’s `+89.4` headline is driven by **a single fuzzy pun on the single most frequent Indus sign**—sign **`740`** (654 occurrences, 79% seal-final; picture word *kuṭam* “pot/jar”) fuzzy-matching Tamil village-ending ***kuṭi*** (41 occurrences, 88% name-final, `pun_cost = 0.2`). Removing **only** that one fuzzy candidate drops Tamil from `+89.4` (96/100) to **`+1.6 ± 67.7` (56/100)**—below Munda’s headline `+7.2` (73/100). Munda has no fuzzy match on sign `740` (its closest final village ending, *hatu*, matches only sign `156` across 29 seals—22.6× fewer). Turning off fuzzy puns altogether (`punmax = 0.0`) drops Tamil to **`+2.7`**, below Munda’s **`+3.9`**.

### 9.4 Per-Sign “Structural Fit” Scorer (`X6`/`X7`, §8.3)

Raj 2026’s second major statistical pillar (`statistics.zip` → `v06_lines/`, `scorer/code/sim/scan_audit3.py` & `X7/analyze.py`) evaluates 124 individual sign readings (`current_v05.json`, 91 distinct words) across 1,827 seals and tablets (1,341 seals + 486 tablets), stamping readings in the top 1% of 1,722 Tamil words as **`strong`** and top 7.5% as **`line`**.

Using [scripts/x7_structural_fit_audit.py](scripts/x7_structural_fit_audit.py), we first reproduced all **203,732** `(sign, word)` scores in Raj’s deposited `scored_runs/x6_real/*.json` **bit-for-bit (`0.000000` maximum absolute difference)**, reproducing Raj’s exact headline (`25.0%` signs ≤1%, `52.4%` ≤7.5%; 27 `strong`, 25 `line`, 29 `no line`, 10 `cannot judge`; total own-reading gain `+4,665.1`). Decomposing and stress-testing `X7` reveals why it cannot validate individual sign readings:

1. **Removing circular pre-filled neighbors (`CTX = GAP`) collapses `X7`:** `scan_audit3.py` scores each sign `s` while holding **every other sign in every text fixed to Raj’s own Tamil readings (`CTX = CUR`)**. Setting `CTX = GAP` (scoring each sign from its own corpus positions alone) drops `X7` from **25.0% → 4.0%** (≤1%) and **52.4% → 13.7%** (≤7.5%), collapsing `strong` words from **27 → 5** (25.1% of total gain).
2. **Position-preserving shuffles confirm 71.8% of `X7`’s gain sits in `CTX = CUR` neighbor collocations:** Comparing real texts against 20 position-preserving shuffles (preserving I/M/F slots, destroying collocations) retains `+3,350.0` (71.8%) of total gain (`22` strong, `30` line), whereas fake-collocation corpora scored against Raj’s global shuffle yield only `3.9 ± 2.1` strong words (28.2% of gain).
3. **Why that 71.8% collocation gain is circular—Ur III Sumerian clay tablets and Backwards Indus beat Raj’s forward Indus table in `X7`:** Because `X7` evaluates `CUR[s]` while holding its co-occurring neighbors fixed to `CTX = CUR`, **any** non-random script whose recurring sign bigrams `(A, B)` are greedily assigned high-probability Tamil word pairs `(w_A, w_B)` manufactures massive mutual validation—**even on a strict 50/50 held-out text split**, because frequent corpus bigrams repeat across both halves!

| `X7` Circularity Control (10 shuffles; zero picture words on controls) | Active signs | vs Global Shuffle (`≤1%` / `≤7.5%`) | vs Position-Preserving Shuffle (`≤1%` / `≤7.5%`) |
|---|---:|---:|---:|
| **Reference: Raj `CUR` on Real Indus** *(10-shuffle uniform-pool harness; 20-shuffle exact `X7/analyze.py` headline is `25.0%` / `52.4%`)* | 124 | `24.2%` (30) / `54.0%` (67) | `21.0%` (26) / `53.2%` (66) |
| **Backwards Indus** + 2-sweep greedy fit (Raj’s 91 words) | 87 | **`33.3%` (29) / `78.2%` (68)** | **`32.2%` (28) / `73.6%` (64)** |
| **Ur III Sumerian tablets** + 2-sweep greedy fit (Raj’s 91 words) | 90 | **`42.2%` (38) / `78.9%` (71)** | **`41.1%` (37) / `77.8%` (70)** |
| **Real Indus** + greedy fit from **3 random Tamil words/sign** | 92 | `6.5%` (6) / `42.4%` (39) | `7.6%` (7) / `40.2%` (37) |
| **Ur III Sumerian** + greedy fit from **3 random Tamil words/sign** | 92 | `4.3%` (4) / **`48.9%` (45)** | `5.4%` (5) / **`47.8%` (44)** |
| **Ur III Sumerian (fit half 1, `X7` on HELD-OUT half 2)** | 91 | **`36.3%` (33) / `67.0%` (61)** | **`34.1%` (31) / `63.7%` (58)** |
| **Backwards Indus (fit half 1, `X7` on HELD-OUT half 2)** | 88 | **`25.0%` (22) / `48.9%` (43)** | **`22.7%` (20) / `53.4%` (47)** |

Reading **Ur III Sumerian administrative tablets** as Old Tamil with zero picture words—even when fit on half the tablets and evaluated by `X7` on the **held-out** half—produces **36.3% top-1% (“strong”, 33 signs) and 67.0% top-7.5% (“line”, 61 signs)**, beating Raj’s forward Indus readings in both rate (`24.2%` / `54.0%` 10-shuffle reference; `25.0%` / `52.4%` 20-shuffle headline) and raw top-1% sign count (`33` vs `30`). Reading **Indus texts backwards** on a 50/50 held-out split matches Raj (`25.0%` vs `24.2%`). Thus `X7` measures internal self-consistency of a bigram-fitted reading table (`CTX = CUR`), not Dravidian decipherment.

4. **Pre-empting the search-freedom objection (`X7/groups.json` `p = 0` vs `p = 1` audit):** A natural objection to the 91-word greedy control above is that 91 words per sign affords more search freedom than a picture-constrained shortlist (compare the 3 random words/sign rows: `42.4%–48.9%` at `≤7.5%` but `4.3%–6.5%` at `≤1%`). Inspecting Raj’s own deposited `X7/groups.json` shows that **`current_v05.json` was not picture-constrained either**:
   - **18 of Raj’s 27 “strong” (`≤1%`) words (`66.7%`) have `p = 0` (no picture-line support)**—including all three of `plan_X7.md`’s own control words (`valai`, `kuṭa`, `kaṭal`).
   - Across all 81 judged words, **unpictured (`p = 0`, `n = 38`) readings are `2.26×` more likely** to be stamped `"strong"` (`47.4%`, `18/38`; `76.3%` strong+line) than **picture-supported (`p = 1`, `n = 43`) readings** (`20.9%`, `9/43`; `53.5%` strong+line)—directly reflecting the extra search freedom of open-vocabulary (`1,722`-word) model selection over picture-constrained selection.

- **`Indus_Sign_Readings_v0.7.csv` sanity check:** None of the 150 Tamil sign readings violate Proto-Dravidian word-initial constraints (0/150 begin with `r`, `l`, or a retroflex), which is expected because all 150 are native Old Tamil words.

---

## 10. Methodological Bar & Reproducibility

### 10.1 What Any Future Language Contest Must Pass

Following Ringe (1992, *On Calculating the Factor of Chance in Language Comparison*, APS), Kessler (2001, *The Significance of Word Lists*, CSLI), and the negative-control standards of our companion Aegean and Indus computational-linguistics suites, any corpus-level language-identification scorer on the Indus script must demonstrate **all four** properties before its score can be interpreted as linguistic evidence:

1. **Picture-derangement sensitivity:** True sign-to-picture pairings must significantly outperform full derangements (`p < 0.01` over ≥ 30 derangements) and cardinality-matched random candidate draws.
2. **Directional & internal-syntax specificity:** Forward reading order must beat reversed reading order, and held-out gain must survive a **position-preserving null** (scrambling within initial/medial/final slots) with `<s>`/`</s>` boundary terms separated from internal sign-to-sign bigrams.
3. **Strict input symmetry:** Equal segmentation granularity, equal candidate-set cardinality per sign, ablated or symmetrically populated `NUMSIGN` tables, and either no hand-labeled semantic categories (`info={}`) or an identically constructed mechanical schema across languages.
4. **Negative controls on rivals and corpora:** Unrelated typologically similar languages (e.g., Hurrian, Kassite, Elamite) must not match the target language’s score under equalized inputs, and the target language must not beat rivals on non-Indus logographic corpora (e.g., Ur III Sumerian).

### 10.2 Reproducing the Automated Audit Suite

```bash
# One-command replication (fetches Zenodo tests_archive.zip + pinned lipi CSV,
# verifies checksums, and runs Test 1B + initial controls + Suites 1–3 and 5–7)
python3 scripts/reproduce.py

# Also fetch statistics.zip (~47 MB) and run the §8.3 X7 Structural Fit audit:
python3 scripts/reproduce.py --with-x7

# Run only the v0.9.1 Pattern Match Test audit (Zenodo 24811580 ~23 MB):
python3 scripts/reproduce.py --only-v09

# Run only the 5-test typology & geographic site-holdout suite (Tests T1–T5):
python3 scripts/reproduce.py --only-typology

# Run everything (v0.7 + §8.3 X7 + v0.9.1 + Typology/Holdout T1–T5):
python3 scripts/reproduce.py --with-x7 --with-v09 --with-typology

# To also run Suite 4 with a local Monti 2017 Hurrian JSONL:
python3 scripts/reproduce.py --hurrian /path/to/monti_2017.jsonl
```

*Note on supplementary offline checks:* All rows in `data/audit_controls_summary.json`, `data/x7_audit_summary.json`, `data/v09_pattern_match_summary.json`, and `data/typology_holdout_summary.json` are reproduced directly by `scripts/reproduce.py`. Three supplementary v0.7 sensitivity notes in this report—the 8.1% mean derangement overlap (§4), the position-preserving scramble row (§5), and the clean ICIT corpus cross-check (§9.1, which requires a non-redistributable local ICIT dump)—were run offline and are not emitted by `reproduce.py`.

### 10.3 Files in This Repository

- [AUDIT_REPORT.md](AUDIT_REPORT.md)—this full v0.7 & §8.3 `X7` evidence report
- [V09_PATTERN_MATCH_AUDIT.md](V09_PATTERN_MATCH_AUDIT.md)—v0.9.1 Pattern Match Test technical addendum (Slides 10–11)
- [V07_TO_V091_CHANGES.md](V07_TO_V091_CHANGES.md)—concise change map from v0.7 to v0.9.1
- [TYPOLOGY_AND_HOLDOUT_AUDIT.md](TYPOLOGY_AND_HOLDOUT_AUDIT.md) & `tests/T1–T5*.md`—5-test typology & geographic site-holdout master index and individual reference docs
- [README.md](README.md)—concise overview and quick-start replication guide
- [AGENTS.md](AGENTS.md), [CLAUDE.md](CLAUDE.md), [GEMINI.md](GEMINI.md)—exact agent replication & verification guides
- [docs/index.html](docs/index.html)—interactive static documentation site (GitHub Pages)
- [scripts/reproduce.py](scripts/reproduce.py)—one-command pinned fetcher, checksum verifier, and runner
- [scripts/pair_test.py](scripts/pair_test.py)—independent Test 1B reproduction
- [scripts/contest_controls.py](scripts/contest_controls.py)—exact `REP-1` rerun + initial 3-shuffle and unsplit controls
- [scripts/contest_audit_controls.py](scripts/contest_audit_controls.py)—extended 7-suite language-contest audit script
- [scripts/x7_structural_fit_audit.py](scripts/x7_structural_fit_audit.py)—§8.3 `X6`/`X7` Structural Fit replication and circularity audit
- [scripts/v09_pattern_match_audit.py](scripts/v09_pattern_match_audit.py)—v0.9.1 Pattern Match Test replication and negative-control audit
- [scripts/typology_and_holdout_audit.py](scripts/typology_and_holdout_audit.py)—5-test typology, Ventris–Kober alignment & geographic site-holdout audit (`T1–T5`)
- [data/audit_controls_summary.json](data/audit_controls_summary.json)—complete aggregate JSON output from all 7 v0.7 contest suites
- [data/x7_audit_summary.json](data/x7_audit_summary.json)—complete aggregate JSON output from the §8.3 `X7` Structural Fit audit
- [data/v09_pattern_match_summary.json](data/v09_pattern_match_summary.json)—complete aggregate JSON output from the v0.9.1 Pattern Match Test audit
- [data/typology_holdout_summary.json](data/typology_holdout_summary.json)—complete aggregate JSON output from Tests T1–T5
- [data/ur3_gdl_sequences.json.gz](data/ur3_gdl_sequences.json.gz)—compact Ur III Sumerian GDL sign sequences (ORACC ePSD2 `admin/ur3`, CC BY-SA 3.0)
- [docs/cards/](docs/cards/)—4-card v0.7 `REP-1` visual summary series (`2000 × 1125` PNGs)
