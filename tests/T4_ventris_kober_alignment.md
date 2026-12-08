# Test T4: Ventris–Kober Paradigmatic Alignment vs Raj’s 151 Proposed Readings

**Master index:** [TYPOLOGY_AND_HOLDOUT_AUDIT.md](../TYPOLOGY_AND_HOLDOUT_AUDIT.md)  
**Script:** [scripts/typology_and_holdout_audit.py](../scripts/typology_and_holdout_audit.py) (`run_test4_kober_vs_raj`)  
**JSON key:** `test4_kober_vs_raj_readings` in [data/typology_holdout_summary.json](../data/typology_holdout_summary.json)

---

## 1. Research Question

In deciphered logo-syllabic scripts (e.g., Linear B via Kober’s triplets and Ventris’s grid), signs that are **distributionally interchangeable** (high cosine similarity across left and right neighbor distributions) share phonological onsets, word-final phonemes, or inflectional structure. Do **Raj’s 151 proposed Old Tamil readings** (`sign_readings_v0.6.csv` + v0.9 edits `370/371` *katir*, `072` *kaṭampu*; `105` distinct word/morpheme strings) show phonological alignment across interchangeable Indus signs—or only positional/semantic category clustering?

## 2. Method

1. Across all 1,975 complete multi-sign directional Indus texts (`len ≥ 2`), build each sign’s vector of separate tagged left-neighbor `("L", l)` and right-neighbor `("R", r)` counts for all **111** signs in Raj’s 151-sign table with `count ≥ 10` (`6,105` unordered sign pairs).
2. Rank all pairs by context cosine similarity and evaluate the **top 100 most interchangeable pairs** against **500 random permutations** (`seed = 42`) of Raj’s 111 sign-to-word assignments on five metrics (using `nphon.phonemes(w)` so Tamil digraphs are preserved):
   - **Onset phoneme match** (same initial phoneme),
   - **Word-final phoneme match** (same final phoneme; mostly vowels in Old Tamil),
   - **Clipped `nphon` similarity** (`1 − min(1, nphon.pun_cost(w1, w2))`),
   - **Unclipped normalized phoneme similarity** (`1 − levenshtein(ph1, ph2) / max(len(ph1), len(ph2))`, eliminating zero-inflation), and
   - **Tamil `parts.jsonl` category match** (same category tag among listed words).
3. **Two critical controls:**
   - **Symmetric distinct-word filtering:** Raj assigns identical Tamil words to graphically similar variant pairs (`9` of the top 100 pairs, e.g., `390/405` *aṉ*, `705/706` *kol*—which are identical by construction under Raj’s Variant Rule 1). For distinct-word evaluation, both real and every permutation take the exact **top 100 pairs where `wmap[a] != wmap[b]`**.
   - **Position-stratified permutation:** Permutes Raj’s readings strictly within `{I-dominant, M-dominant, F-dominant}` sign groups to test whether category clustering survives after controlling for coarse positional slot.

## 3. Results

| Metric (top-100 interchangeable pairs, 500 permutations) | All Top-100 (incl. 9 identical-word variants) | **Distinct-Word Top-100 (Global Perm)** | **Distinct-Word Top-100 (Pos-Stratified Perm)** |
|---|---|---|---|
| **Onset phoneme match** | `18.0%` vs `9.7% ± 3.2%` (`p = 0.018`) | **`10.0%` vs `9.3% ± 3.2%` (`p = 0.419`)** | **`10.0%` vs `9.5% ± 2.7%` (`p = 0.483`)** |
| **Word-final phoneme match** | `24.0%` vs `13.6% ± 3.8%` (`p = 0.012`) | **`16.0%` vs `13.1% ± 3.8%` (`p = 0.250`)** | **`16.0%` vs `15.8% ± 3.7%` (`p = 0.495`)** |
| **Clipped `nphon` similarity** | `0.090` vs `0.007 ± 0.008` (`p = 0.002`) | **`0.000` vs `0.003 ± 0.004` (`p = 1.000`)** | **`0.000` vs `0.006 ± 0.006` (`p = 1.000`)** |
| **Unclipped phoneme similarity** | `0.171` vs `0.111 ± 0.017` (`p = 0.002`) | **`0.094` vs `0.107 ± 0.016` (`p = 0.778`)** | **`0.094` vs `0.106 ± 0.014` (`p = 0.794`)** |
| **Tamil `parts.jsonl` category match** | `28.8%` vs `7.8% ± 3.6%` (`p = 0.002`) | **`16.9%` vs `7.1% ± 3.4%` (`p = 0.008`)** | **`16.9%` vs `7.3% ± 3.3%` (`p = 0.016`)** |

### Top 10 Distributionally Closest Indus Sign Pairs Under Raj’s v0.9.1 Readings

| Cosine | Sign A | Raj Reading A | Sign B | Raj Reading B | Identical Word? |
|---:|---|---|---|---|---|
| `0.989` | `817` | *potu* | `861` | *nāl* | No |
| `0.972` | `090` | *ār* | `679` | *kavalai* | No |
| `0.968` | `692` | *kūṭal* | `920` | *vil* | No |
| `0.961` | `390` | *aṉ* | `405` | *aṉ* | **Yes** |
| `0.960` | `151` | *poṟai* | `740` | *kuṭi* | No |
| `0.959` | `705` | *kol* | `706` | *kol* | **Yes** |
| `0.957` | `817` | *potu* | `820` | *valai* | No |
| `0.954` | `752` | *ēṉam* | `760` | *kuṭam* | No |
| `0.948` | `760` | *kuṭam* | `923` | *piṟai* | No |
| `0.946` | `400` | *atu* | `565` | *kai* | No |

## 4. Interpretation & Steelman Caveat

- **Zero distinct-word phonological alignment:** Once the 9 identical-word variant pairs are excluded, **every phonological signal disappears completely**—including unclipped normalized phoneme similarity (`0.094` vs null `0.107`, **`p = 0.778`** global / **`p = 0.794`** position-stratified), onset phoneme match (`p = 0.419` / `0.483`), word-final phoneme match (`p = 0.250` / `0.495`), and clipped `nphon` similarity (`0.000`—zero pairs even below `pun_cost = 1.0`, `p = 1.000`).
- **Steelman caveat on category clustering (`p = 0.008` / `p = 0.016`):** Raj’s stated hypothesis is a *word-per-sign logography*, not a syllabary; under a logography, distinct signs substituting in the same syntactic slot are expected to share *semantic/grammatical category* rather than onset/final phonemes. Test T4 therefore rules out Ventris–Kober phonological structure in Raj’s 151 readings, while acknowledging that `16.9%` category match (`p = 0.016` even within `{I, M, F}` strata) is compatible with either logographic semantic slots or with how Raj’s statistical scorers (`decoder.py` `l2 = 0.40` and §8.3 `X7` `CTX=CUR`) reward positional/category-slot matching (and T4 alone cannot separate those two explanations).

**Replication:** `python3 scripts/reproduce.py --only-typology`  
**Scope:** Distributional-to-phonological alignment audit of Raj’s 151-sign v0.9.1 table; does not refute the broader Dravidian hypothesis.
