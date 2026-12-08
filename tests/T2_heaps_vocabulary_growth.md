# Test T2: Heaps’ Law & Zipf Vocabulary-Growth Scaling

**Master index:** [TYPOLOGY_AND_HOLDOUT_AUDIT.md](../TYPOLOGY_AND_HOLDOUT_AUDIT.md)  
**Script:** [scripts/typology_and_holdout_audit.py](../scripts/typology_and_holdout_audit.py) (`run_test2_heaps`)  
**JSON key:** `test2_heaps_vocabulary_growth` in [data/typology_holdout_summary.json](../data/typology_holdout_summary.json)

---

## 1. Research Question

If Indus inscriptions were written in a **word-per-sign logography** encoding Sangam/Tamil-Brahmi proper names (as Raj’s 151-sign table assumes), then the Indus corpus’s vocabulary growth curve $V(N) \propto N^\beta$ and type count at matched token sizes ($N = 1,500$ and $N = 2,500$) should resemble **Raj’s own Old Tamil proper-name morpheme corpus** (`lists/old_tamil/names.jsonl`: 535 personal names, 241 places, 149 groups, 88 deities, 161 other proper names). Conversely, if Indus is **logo-syllabic**, its growth curve should track attested logo-syllabic writing (such as length-matched Ur III Sumerian cuneiform) with far lower type growth than morpheme-level Old Tamil names.

## 2. Method

Across 20 random text-order permutations (`seed = 42`), compute mean unique types $V(N)$ at checkpoints up to $N = 1,500$ and $N = 2,500$ tokens, OLS log–log Heaps’ exponents $\beta_{1500}$ (available for every corpus) and $\beta_{2500}$ (only when `n_tokens ≥ 2,500`), full-corpus Top-69 / Top-150 token coverage, and full-corpus hapax-type share on:

- **Indus** (all 1,975 complete multi-sign directional texts, `len ≥ 2`; 1,351 complete seals only; and Indus projected onto Raj’s 151 Tamil words + unmapped signs),
- **Logo-syllabic Ur III Sumerian** (`data/ur3_gdl_sequences.json.gz`, all 4,994 tablets): full corpus plus **1,975 distinct, deduplicated tablet slices** matched to the exact length distribution of the 1,975 Indus texts (`8,908` tokens exact, zero wraparound)—tested under both **opening slices (`head`)** and **random interior windows (`random`)**, and
- **All six of Raj’s v0.9.1 `names.jsonl` morpheme lists**, plus a strict **`raj_old_tamil_clean_len_ge2`** sensitivity arm applying Raj’s `clean()` loan filter, `len ≥ 2`, and deduplication (matching Indus’s `len ≥ 2` deduplicated filter).

## 3. Results

| Corpus | Texts | Tokens | Mean Len | $\beta_{1500}$ | $\beta_{2500}$ | $V(1500)$ | $V(2500)$ | Top-69 Cov | Top-150 Cov | Hapax % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Ur III Sumerian (exact Indus lengths, `head`)** | 1,975 | 8,908 | `4.51` | `0.488` | **`0.464`** | `252.5` | **`307.3`** | `75.0%` | `90.1%` | `31.5%` |
| **Indus (seals only)** | 1,351 | 6,541 | **`4.84`** | `0.547` | **`0.530`** | **`269.1`** | **`340.6`** | **`77.9%`** | **`89.5%`** | `37.4%` |
| **Indus (all complete texts)** | 1,975 | 8,908 | **`4.51`** | `0.538` | **`0.523`** | **`275.2`** | **`349.9`** | **`77.0%`** | **`88.8%`** | `36.2%` |
| Indus projected onto Raj’s 151 words + unmapped | 1,975 | 8,908 | `4.51` | `0.538` | `0.527` | `243.2` | `313.1` | `82.4%` | `91.4%` | `38.1%` |
| Ur III Sumerian (full corpus, logo-syllabic) | 4,994 | 361,019 | `72.29` | `0.525` | `0.500` | `290.6` | `356.8` | `61.2%` | `80.7%` | `12.3%` |
| **Ur III Sumerian (exact Indus lengths, `random`)** | 1,975 | 8,908 | `4.51` | `0.505` | **`0.476`** | `312.2` | **`377.6`** | `64.8%` | `83.2%` | `25.9%` |
| Raj Sumerian `names.jsonl` (formulaic morphemes) | 1,018 | 2,252 | `2.21` | `0.553` | — | `310.1` | — | `73.5%` | `87.3%` | `39.2%` |
| Raj Akkadian `names.jsonl` (morphemes) | 1,207 | 2,405 | `1.99` | `0.605` | — | `399.6` | — | `62.7%` | `79.0%` | `48.9%` |
| Raj Old Japanese `names.jsonl` (morphemes) | 1,119 | 2,835 | `2.53` | `0.669` | `0.644` | `489.2` | **`646.6`** | `56.5%` | `71.9%` | `51.5%` |
| **Raj Old Tamil (`clean()` + `len ≥ 2`, dedup)** | 882 | 2,364 | **`2.68`** | **`0.709`** | — | **`584.8`** | — | **`49.9%`** | **`65.1%`** | `59.4%` |
| **Raj Old Tamil `names.jsonl` (raw morphemes)** | 1,174 | 2,764 | **`2.35`** | **`0.734`** | **`0.711`** | **`630.6`** | **`867.6`** | **`46.5%`** | **`61.4%`** | `60.5%` |
| Raj Finnish `names.jsonl` (morphemes) | 1,097 | 1,760 | `1.60` | `0.798` | — | `727.7` | — | `45.9%` | `58.6%` | `75.1%` |
| Raj Vedic Sanskrit `names.jsonl` (morphemes) | 1,367 | 1,981 | `1.45` | `0.861` | — | `995.0` | — | `27.6%` | `38.5%` | `77.9%` |

## 4. Interpretation & Caveats

- **Indus is bracketed directly by logo-syllabic Ur III Sumerian:** At matched $N = 2,500$ tokens, Indus (`340.6` seals / `349.9` all complete texts) sits directly between deduplicated length-matched Ur III head slices (`307.3`) and random interior Ur III slices (`377.6`), and nearly identical to the full Ur III corpus (`356.8`).
- **Direct mismatch with Raj’s Old Tamil proper-name morphemes:** At matched $N = 2,500$ tokens, Raj’s raw Old Tamil morphemes require **`2.55×` more distinct types than Indus seals (`867.6` vs `340.6`)** with a much steeper growth slope ($\beta_{2500} = 0.711$ vs `0.530`), despite being less than half as long (`2.35` morphemes vs `4.84` signs). Even under the strict `clean()` + `len ≥ 2` + deduplicated sensitivity check (`raj_old_tamil_clean_len_ge2`), Old Tamil still requires **`2.17×` more types at $N = 1,500$ (`584.8` vs `269.1`, $\beta_{1500} = 0.709$ vs `0.547`)**.
- **Caveats:** (1) Full-corpus `Top-150 Cov` and `Hapax %` are evaluated at each corpus’s own total token count (hapax share declines mechanically with larger $N$), so the apples-to-apples comparisons are $V(1500)$, $V(2500)$, $\beta_{1500}$, and $\beta_{2500}$. (2) `names.jsonl` is a deduplicated *type list* (each name weighted once) containing some unsegmented compound place-name hapaxes, whereas real token-weighted corpora repeat common names—though Indus seals (`1,351` texts) are *also* deduplicated by unique sign sequence (`weight = 1`), keeping both comparisons strictly on unique-text type lists. (3) Highly formulaic onomastic templates can compress word-level growth (note Raj’s Sumerian name list at $V(1500) = 310.1$, $\beta_{1500} = 0.553$), but Raj’s own Old Tamil proper-name corpus does not exhibit that compression.

**Replication:** `python3 scripts/reproduce.py --only-typology`  
**Scope:** Typological vocabulary-scaling comparison of Indus against Ur III Sumerian and Raj’s deposited morpheme lists; does not refute the broader Dravidian hypothesis.
