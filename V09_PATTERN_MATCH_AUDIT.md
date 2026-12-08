# Addendum: Replication & Negative-Control Audit of Raj (2026) v0.9.1 Pattern Match Test

**Date:** 2026-12-08  
**Target:** Siva Raj, with Claude (Anthropic), *Indus Script Read as Early Dravidian, with AI Assistance*, v0.9.1 (3 Dec 2026, Zenodo DOI `10.5281/zenodo.24811580`; concept DOI `10.5281/zenodo.23717285`, `tests_archive.zip` → `pattern_match_test/`), plus Raj’s 8 Dec 2026 thread claiming validation on 468 Early Dynastic Egyptian texts (`+13.5`) and disputing “Freedom to Fit” (`Old Tamil 3.0` vs `Old Japanese 4.2` words/sign).  
**Companion slides:** Slides 10 and 11 at [https://indus.knossot.org/](https://indus.knossot.org/)  
**Script:** [scripts/v09_pattern_match_audit.py](scripts/v09_pattern_match_audit.py) (Python 3.9+ standard library only)  
**Machine-readable output:** [data/v09_pattern_match_summary.json](data/v09_pattern_match_summary.json)

---

## 1. What Changed Between v0.7 and v0.9.1

Following independent picture-derangement controls (Garlapati 2026; this audit’s Suite 1), Raj withdrew the v0.7 claim that sign depictions drive the language contest (*What Changed Since v0.7*, p. 3) and replaced `REP-1` with the **Pattern Match Test**:

- Picture words for each of six languages (`old_tamil`, `old_japanese`, `finnish`, `akkadian`, `sumerian`, `vedic_sanskrit`) are randomly dealt across the 69 Indus picture signs 20 times (`deals/words_deal_00..19.json`), while the 11 hardcoded stroke signs (`NUMSIGN`) remain fixed.
- Each deal runs 10 train/test seeds (`real` minus `null` scrambled names), averaging 200 runs per language.
- On 8 Dec 2026, Raj also tweeted working figures from an unpublished run on 468 Early Dynastic Egyptian texts (`Egyptian +13.5`, `Akkadian +8.1`, `Old Tamil +6.0`, `Finnish +2.4`, `Old Japanese +1.2`, `Vedic Sanskrit +0.6`, `Sumerian −10.9`) and a “Freedom to Fit” comparison (`Old Tamil 3.0` vs `Old Japanese 4.2` words/sign).

Running [scripts/v09_pattern_match_audit.py](scripts/v09_pattern_match_audit.py) reproduces all six deposited v0.9.1 baseline means and positive-deal counts in `pattern_match_test/outputs/summary.txt` to **`0.0` maximum absolute difference**:

| Language | Deposited v0.9.1 (`outputs/summary.txt`) | Reproduced (`v09_pattern_match_audit.py`) | Positive shuffles |
|---|---:|---:|---:|
| Old Tamil | `+269.3` | `+269.3` | `20/20` |
| Old Japanese | `+87.5` | `+87.5` | `17/20` |
| Finnish | `+48.6` | `+48.6` | `19/20` |
| Akkadian | `+35.8` | `+35.8` | `9/20` |
| Sumerian | `+35.1` | `+35.1` | `15/20` |
| Vedic Sanskrit | `+14.9` | `+14.9` | `12/20` |

---

## 2. Check 7 (Slide 10): Known-Script Control on Ur III Sumerian Tablets

Sumerian is already one of Raj’s six deposited language lists (`lists/sumerian/`). Running Raj’s exact v0.9.1 Pattern Match Test (all 20 shuffles × 10 seeds, without the 11 Indus-specific `NUMSIGN`s) on length-matched slices of our bundled ORACC ePSD2 Ur III Sumerian corpus ([data/ur3_gdl_sequences.json.gz](data/ur3_gdl_sequences.json.gz), `seed=42`, `GAP <= 1`) fails as a negative control for Old Tamil—picking **Old Tamil #1** on both opening (`head`, `N = 592`) and closing (`tail`, `N = 576`) windows and ranking **Sumerian 5th of 6**:

| Language (v0.9.1 lists, 20 shuffles × 10 seeds) | Ur III Sumerian HEAD (`N = 592`) | Ur III Sumerian TAIL (`N = 576`) |
|---|---:|---:|
| **Old Tamil** | **`+57.3`** (`20/20` > 0) | **`+59.7`** (`19/20` > 0) |
| Old Japanese | `+37.8` (`19/20`) | `+23.7` (`16/20`) |
| Akkadian | `+22.7` (`20/20`) | `+18.6` (`18/20`) |
| Finnish | `+6.3` (`16/20`) | `+7.4` (`16/20`) |
| **Sumerian** | **`+2.4`** (`10/20`) | **`+5.8`** (`16/20`) |
| Vedic Sanskrit | `−0.3` (`12/20`) | `+3.0` (`11/20`) |

**Methodological note:** `admin/ur3` consists of administrative accounting tablets rather than personal-name seals, so low scores for Sumerian personal names (`+2.4`/`+5.8`) are partly expected on genre grounds. The decisive falsification is the false positive for unrelated **Old Tamil (`+57.3`–`+59.7`, `19–20/20` shuffles)** on a non-Dravidian logo-syllabic script.

---

## 3. Check 8 (Slide 11): v0.9.1 Confounds & the “Freedom to Fit” Rebuttal

Raj’s 8 Dec “Freedom to Fit” chart argues that because Old Japanese averages `4.2` candidate words/sign versus Old Tamil’s `3.0` yet scores `+88` vs `+269`, search freedom does not drive Old Tamil’s win. Ablating Raj’s exact v0.9.1 Pattern Match Test across all 9 arms (20 shuffles × 10 seeds) isolates three built-in boosts behind Old Tamil’s `+269.3`:

| v0.9.1 Arm (951 Indus seals, 20 shuffles × 10 seeds) | Old Tamil | Old Japanese | Finnish | Akkadian | Sumerian | Vedic Sanskrit |
|---|---:|---:|---:|---:|---:|---:|
| **Baseline (exact v0.9.1)** | `+269.3` (`int +115.3`) | `+87.5` | `+48.6` | `+35.8` | `+35.1` | `+14.9` |
| Reversed seals (`NUMSIGN` kept) | `−13.6` (`int +103.9`) | `+115.7` | `−1.6` | `+12.8` | `−16.9` | `−99.5` |
| **Reversed seals (no `NUMSIGN`)** | **`+203.2`** (`20/20`) | `+129.0` | `+34.4` | `+64.1` | `+34.7` | `+22.8` |
| `NUMSIGN` only (0 picture signs; `1 × 10` seeds) | `+10.1` | **`−35.9`** | `+18.9` | **`−34.3`** | `−4.1` | `−18.1` |
| No `NUMSIGN` | `+208.7` (`int +51.0`) | `+97.0` | `+27.6` | `+67.0` | `+40.4` | `+23.8` |
| No categories (`info={}`), keep `NUMSIGN` | `+142.4` (`int +5.3`) | `+52.0` | `+26.0` | `+49.8` | `+42.9` | `+9.5` |
| No categories + no `NUMSIGN` | `+119.5` (**`int −2.5`**) | `+78.6` | `+26.7` | `+50.0` | `+48.8` | `+14.7` |
| Exact matches (`punmax=0`), no `NUMSIGN` | **`+51.6`** (#3) | **`+97.5`** (#1) | `+26.2` | `+47.0` | **`+65.6`** (#2) | `+22.7` |
| **Exact (`punmax=0`) + no categories + no `NUMSIGN`** | **`+31.9`** (`int −0.9`, #3) | **`+87.3`** (#1) | `+28.1` | `+28.5` | **`+51.6`** (#2) | `+17.8` |

Key findings verified directly from the v0.9.1 deposit:

1. **Undocumented 40% category weights (`lists/README.md` vs `code/decoder.py`):** `pattern_match_test/lists/README.md` (line 5) states: *"The program uses the categories only to drop parts marked as loans."* In fact, `code/contest.py` passes all 23 `parts.jsonl` categories into `decoder.NameModel`, where `code/decoder.py` (lines 19, 85) assigns category transitions **`l2 = 0.40`** (40% of bigram probability) plus category-driven stability smoothing. Removing categories while keeping loan filtering identical collapses Old Tamil’s internal bigram gain by **95.4%** (`+115.3 → +5.3`), and removing `NUMSIGN` too drives internal bigrams negative (**`−2.5`**, 102% boundary placement). Meanwhile, `vedic_sanskrit/parts.jsonl` still tags 31 initial prefixes as `grammar_suffix` (`I:123, F:4` vs Old Tamil `F:196, I:2`).
2. **Loose puns (`punmax = 0.5`) supply 72.1% of Old Tamil’s candidates and drive its lead:** Logged per arm as `pic_mean_opts` in [data/v09_pattern_match_summary.json](data/v09_pattern_match_summary.json), **72.1%** of Old Tamil’s no-`NUMSIGN` candidate pool consists of fuzzy phonetic puns (`2.97 → 0.83` words/sign under `punmax = 0`), versus 19.5% for Sumerian (`1.23 → 0.99`), 12.7% for Finnish (`0.55 → 0.48`), 50.0% for Akkadian (`0.52 → 0.26`), and 59.2% for Old Japanese (`4.51 → 1.84`, vs `4.17` baseline where `fixed` excludes 6 Japanese number words). Requiring exact word matches without `NUMSIGN` therefore starves Old Tamil to `0.83` exact words/sign and cuts its no-`NUMSIGN` score **75.3%** (`+208.7 → +51.6`, 3rd; **80.8%** off `+269.3`; Akkadian drops `29.9%`, `+67.0 → +47.0`), whereas Old Japanese (whose `+87.5` baseline at `4.17` options was dragged down by `−35.9` `NUMSIGN` penalties rather than poor fit) edges up to **`+97.5`** (#1 at `1.84` exact words/sign) and Sumerian rises to **`+65.6`** (#2 at `0.99` exact words/sign). Removing all three boosts (loose puns, pre-filled numbers, and category tags) cuts Old Tamil **88.2%** (`+269.3 → +31.9`, 3rd), while Old Japanese stays at **`+87.3`** (#1) and Sumerian at **`+51.6`** (#2).
3. **Hardcoded `NUMSIGN` head start:** Old Tamil has `7/8` number words in `names.jsonl` (all 7 tagged `number`), versus Old Japanese `6/8` (only `1` tagged `number`), Vedic Sanskrit `4/8`, Sumerian `2/8`, Finnish `1/8`, and Akkadian `0/8`—giving Tamil a **+46-point floor advantage over Old Japanese** (`+10.1` vs `−35.9`, with Finnish `+18.9`) before a single picture sign is read. Hardcoded `NUMSIGN`s are also the sole reason reversed Indus seals drop in v0.9.1 (`−13.6` total because reversed `NUMSIGN`s drive `bnd = −117.5`, while `int` stays `+103.9`; removing `NUMSIGN` restores **`+203.2`**, `20/20`, `bnd = +153.7`).
4. **Silent character deletion in `nphon.phonemes()`:** During fuzzy-pun scoring, `nphon.phonemes()` (`code/nphon.py:12–25`) skips every character outside its Indic/Dravidian `_PH` table (`else: i += 1`). Measured across raw `names.jsonl` (pre-loan-drop), this silently drops **11.3%** of Akkadian characters (`1,246/10,980`; top 8: `š, î, w, ḫ, û, q, z, ʾ`), **2.5%** of Old Japanese (`w, z, f`), and **1.6%** of Sumerian (`z`), vs **0.0%** of Old Tamil (`2/12,224`), Vedic Sanskrit (`0/10,195`), and Finnish (`0/8,721`).

---

## 4. How to Replicate

Python 3.9+ standard library only—no third-party packages required:

```bash
# Run only the v0.9.1 Pattern Match Test audit (fetches Zenodo 24811580 ~23 MB + pinned lipi CSV):
python3 scripts/reproduce.py --only-v09

# Or run the full v0.7 + §8.3 X7 + v0.9.1 suite together:
python3 scripts/reproduce.py --with-x7 --with-v09
```

Expected runtime for `--only-v09`: ~90 seconds on an 8-core machine. Output is written to `work/v09_pattern_match_summary.reproduced.json` and should match [data/v09_pattern_match_summary.json](data/v09_pattern_match_summary.json) across every arm and diagnostic.

**Scope & unpublished figures:** This addendum audits Raj’s deposited v0.9.1 Pattern Match Test pipeline (`10.5281/zenodo.24811580`); it does not evaluate every qualitative epigraphic proposal in the paper or refute the broader Dravidian hypothesis for the Indus script. Raj’s 8 Dec 2026 Early Dynastic Egyptian figures (`+13.5` on 468 TLA texts) are unarchived working figures and are therefore not audited here.
