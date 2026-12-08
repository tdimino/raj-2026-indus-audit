# Test T5: Zero-Leakage Geographic Site Holdout & Position-Preserving Null

**Master index:** [TYPOLOGY_AND_HOLDOUT_AUDIT.md](../TYPOLOGY_AND_HOLDOUT_AUDIT.md)  
**Script:** [scripts/typology_and_holdout_audit.py](../scripts/typology_and_holdout_audit.py) (`run_test5_site_holdout`)  
**JSON key:** `test5_site_holdout_pos_null` in [data/typology_holdout_summary.json](../data/typology_holdout_summary.json)

---

## 1. Research Question

Raj’s v0.9.1 Pattern Match Test splits the same 951 seals randomly (`S1`/`S2`) and contrasts `real` names against a **uniform morpheme scramble** that destroys initial/medial/final position distributions. Two standard requirements of an out-of-distribution computational-linguistics and agentic-evaluation audit are:

1. **Geographic holdout (zero site leakage):** Fit readings strictly on **Mohenjo-daro** seals (`N = 608`) and evaluate strictly on **provenanced non-Mohenjo-daro** sites (`N = 341`: Harappa 174, Dholavira 47, Lothal 34, Chanhu-daro 20, Kalibangan 19, plus smaller provenanced sites; `11` unprovenanced `Unknown`-site museum seals excluded). Global text deduplication precedes site splitting (`L/R` seal direction preserved before deduplication, yielding `608 + 341 + 11 = 960` complete covered seals vs Raj’s `951` where `L/R` faces are reversed after raw deduplication; only `9` seals share identical `GAP`-masked templates across splits).
2. **Position-preserving null:** Replace Raj’s uniform `scramble()` with within-slot `{Initial, Medial, Final, Solo}` scrambling—removing pure start/end boundary inflation so only genuine **internal sign-to-sign bigram structure** can score above `0`.

## 2. Method

Using Raj’s exact v0.9.1 `decoder.NameModel`, `nphon.pun_cost`, and all 20 deposited deals (`deals/words_deal_00..19.json`), run five arms (`20 deals × 10 seeds = 200 runs/language` on every arm) on the Mohenjo-daro (`608`) → Provenanced Non-Mohenjo-daro (`341`) split:

1. **Four ablation arms (`v09_full`, `no_numsign`, `no_cats_no_numsign`, `clean_exact`):** Train with Raj’s exact 2-sweep greedy selector on Mohenjo-daro seals, then evaluate the learned readings on held-out non-Mohenjo-daro seals against **both** Raj’s uniform held-out null and a **position-preserving (`I/M/F/S`) held-out null**.
2. **Training-null bootstrap check (`pos_null_in_training_no_cats_no_numsign`):** Replace Raj’s uniform scramble with a position-preserving null **during greedy selection (`MA`)** with `fixed={}` and `info={}` to test whether Sweep 1 of `select()` can bootstrap any sign reading from internal bigrams alone.

## 3. Results

### A. Held-Out Provenanced Non-Mohenjo-daro Seals (`N = 341`, 20 deals × 10 seeds)

| Arm (Fit Mohenjo-daro `608` → Score Provenanced Other `341`) | Null Model | Old Tamil | Old Japanese | Finnish | Akkadian | Sumerian | Vedic Sanskrit |
|---|---|---:|---:|---:|---:|---:|---:|
| **v0.9.1 full** (`cats + NUMSIGN + puns`) | Uniform | `+169.1` (`20/20`) | `+32.7` (`15/20`) | `+31.6` (`19/20`) | `+14.3` (`9/20`) | `+18.9` (`14/20`) | `+8.4` (`13/20`) |
| **v0.9.1 full** (`cats + NUMSIGN + puns`) | **Pos-preserving** | `+66.2` (`20/20`) | `+15.1` (`16/20`) | `+8.7` (`18/20`) | `−7.4` (`4/20`) | `−1.7` (`11/20`) | `+4.6` (`14/20`) |
| **No `NUMSIGN`** (`cats + puns`) | Uniform | `+103.8` (`19/20`) | `+60.1` (`16/20`) | `+14.3` (`16/20`) | `+41.1` (`19/20`) | `+14.1` (`14/20`) | `+14.1` (`14/20`) |
| **No `NUMSIGN`** (`cats + puns`) | **Pos-preserving** | `+20.7` (`18/20`) | `+15.6` (`16/20`) | `+0.3` (`12/20`) | `+2.0` (`16/20`) | `+3.4` (`11/20`) | `+0.0` (`10/20`) |
| **No cats, no `NUMSIGN`** (`puns`) | Uniform | `+74.3` (`20/20`) | `+42.8` (`16/20`) | `+16.2` (`16/20`) | `+32.1` (`20/20`) | `+26.0` (`16/20`) | `+9.6` (`12/20`) |
| **No cats, no `NUMSIGN`** (`puns`) | **Pos-preserving** | **`+4.0`** (`14/20`) | `+0.5` (`8/20`) | `+0.3` (`13/20`) | `−0.6` (`5/20`) | **`+4.2`** (`14/20`) | `+0.1` (`10/20`) |
| **Clean** (`exact punmax = 0`, no cats, no `NUMSIGN`) | Uniform | `+19.1` (#3, `18/20`) | **`+51.5`** (#1, `18/20`) | `+16.7` (`17/20`) | `+18.5` (`19/20`) | **`+27.3`** (#2, `17/20`) | `+13.1` (`14/20`) |
| **Clean** (`exact punmax = 0`, no cats, no `NUMSIGN`) | **Pos-preserving** | **`−0.3`** (`6/20`) | **`−1.4`** (`9/20`) | **`+0.1`** (`11/20`) | **`+0.0`** (`9/20`) | **`+3.5`** (`10/20`) | **`+0.1`** (`13/20`) |

### B. Training-Time Position-Preserving Null (`fixed={}`, `info={}`, 20 deals × 10 seeds)

| Metric | Old Tamil | Old Japanese | Finnish | Akkadian | Sumerian | Vedic Sanskrit |
|---|---:|---:|---:|---:|---:|---:|
| Mean signs selected | **`0.0`** | **`0.0`** | **`0.0`** | **`0.0`** | **`0.0`** | **`0.0`** |
| Held-out score (uniform & pos-pres) | **`0.0`** (`0/20`) | **`0.0`** (`0/20`) | **`0.0`** (`0/20`) | **`0.0`** (`0/20`) | **`0.0`** (`0/20`) | **`0.0`** (`0/20`) |

## 4. Interpretation & Methodological Caveats

1. **Unablated v0.9.1 generalizes across sites—because its confounds do:** Full v0.9.1 (`cats + NUMSIGN + puns`) scores `+169.1` (uniform) and `+66.2` (`20/20`, pos-preserving) on held-out non-Mohenjo-daro seals. Removing `NUMSIGN` cuts the pos-preserving score **68.7%** (`+66.2 → +20.7`, barely ahead of Old Japanese `+15.6`). Removing the undocumented 40% category weights too cuts the cross-site pos-preserving score **94.0%** from full v0.9.1 (`+66.2 → +4.0`, behind Sumerian `+4.2`)—and drops it **94.6%** relative to the uniform null within the same arm (`+74.3 → +4.0`).
2. **Exact matching collapses every language to noise around zero:** Under `clean_exact` (`punmax = 0`, no cats, no `NUMSIGN`), Old Tamil scores **`−0.3` (`6/20`)** under the position-preserving held-out null—and critically, even **Old Japanese** (which still leads the uniform null at `+51.5` with `2.2×` more exact candidates/sign) collapses to **`−1.4` (`9/20`)**, preempting any candidate-starvation objection. All six languages sit within `[−1.4, +3.5]` (noise around zero).
3. **Algebraic caveat on Sweep-1 `0.0` (`pos_null_in_training`):** When `fixed={}` and `info={}`, `select()` starts every sign at `'GAP'`, so the only non-`'GAP'` neighbors in Sweep 1 are `<s>` and `</s>`, whose gain cancels identically (`g = 0.0`) under a position-preserving training null. This `0.0` result is an algebraic property of `'GAP'`-initialized greedy coordinate ascent (it would equally select `0` signs on a true decipherment without `NUMSIGN` or boundary contrast)—showing that `contest.py`’s greedy decoder is **100% edge- or `NUMSIGN`-bootstrapped** rather than capable of discovering internal syntax on its own.

**Replication:** `python3 scripts/reproduce.py --only-typology`  
**Scope:** Out-of-site and null-model audit of Raj’s v0.9.1 Pattern Match Test; does not refute the broader Dravidian hypothesis.
