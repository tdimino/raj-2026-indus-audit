# Test T1: Logogram-vs-Phonogram Entropy & Productivity Partition

**Master index:** [TYPOLOGY_AND_HOLDOUT_AUDIT.md](../TYPOLOGY_AND_HOLDOUT_AUDIT.md)  
**Script:** [scripts/typology_and_holdout_audit.py](../scripts/typology_and_holdout_audit.py) (`run_test1_entropy_partition`)  
**JSON key:** `test1_entropy_partition` in [data/typology_holdout_summary.json](../data/typology_holdout_summary.json)

---

## 1. Research Question

Raj (2026) v0.9.1 maps **151 Indus signs** many-to-one onto **105 distinct Old Tamil word/morpheme strings** (`sign_readings_v0.6.csv` + v0.9 edits `370/371` *katir*, `072` *kaṭampu*, including stroke numerals, grammatical suffixes, and graphic variants). Do the core high-frequency Indus signs behave distributionally like selective lexical roots, or do they partition into distinct structural regimes—including high-branching medial signs and edge-locked markers?

## 2. Method

Across all **1,975** complete deduplicated multi-sign directional Indus texts (`len ≥ 2`, `dir. ∈ {R/L, L/R}`, no `[`/`]`/`/`/`000`, `999` dropped, `R/L` reversed and `L/R` preserved; `8,908` tokens, `585` unique signs), every core sign with `count ≥ 15` (**96 signs**, covering **82.9%** of all tokens) is measured on:

- Left and right conditional branching entropies $H_L(s)$ and $H_R(s)$ in bits (including `<s>`/`</s>` boundaries),
- Positional entropy $H_{\text{pos}}(s)$ over `{I, M, F}` (initial, medial, final; maximum $\log_2 3 \approx 1.585$ bits because `len ≥ 2` excludes solo signs), and
- Positional shares (`I%`, `M%`, `F%`).

As a descriptive diagnostic partition (not an externally calibrated classifier), core signs are grouped into three regimes:

1. **Edge-locked structural marker:** `max(I%, F%) ≥ 65%` (formulaic openers, closers, determinatives, or terminal suffixes).
2. **High-entropy phonogram-like sign:** Not edge-locked, with broad branching on *both* sides ($H_L \ge 3.0$, $H_R \ge 3.0$) and high positional mobility ($H_{\text{pos}} \ge 1.1$).
3. **Selective / logogram-like sign:** Remaining core signs with lower branching on at least one side.

## 3. Results

| Regime (`count ≥ 15`, 96 core signs) | Signs | Tokens | Share of Corpus | Raj v0.9.1 Assigned Signs |
|---|---:|---:|---:|---:|
| **High-entropy phonogram-like** | `19` | `1,363` | `15.3%` | **`19 / 19`** (`4` stroke `NUMSIGN`s + `15` non-`NUMSIGN`s) |
| **Edge-locked structural marker** | `13` | `2,093` | `23.5%` | **`13 / 13`** |
| **Selective / logogram-like** | `64` | `3,928` | `44.1%` | `60 / 64` |
| **Total core (`c ≥ 15`)** | **`96`** | **`7,384`** | **`82.9%`** | **`92 / 96`** |

### Top 12 High-Entropy Signs in Raj’s v0.9.1 Table

| Sign | Count | $H_L$ (bits) | $H_R$ (bits) | $H_{\text{pos}}$ | I / M / F % | `NUMSIGN`? | Raj v0.9.1 Reading |
|---|---:|---:|---:|---:|---:|---|---|
| `032` | 229 | `4.58` | `4.74` | `1.14` | `23.6 / 69.0 / 7.4` | Yes | *iru* (numeral) |
| `390` | 168 | `4.42` | `3.15` | `1.31` | `7.7 / 49.4 / 42.9` | No | *-aṉ* (suffix) |
| `031` | 138 | `4.54` | `5.65` | `1.38` | `29.7 / 56.5 / 13.8` | Yes | *oru* (numeral) |
| `590` | 119 | `4.45` | `3.50` | `1.17` | `21.8 / 68.9 / 9.2` | No | *muruku* |
| `003` | 107 | `3.81` | `4.66` | `1.20` | `33.6 / 60.7 / 5.6` | Yes | *mū* (numeral) |
| `368` | 76 | `4.71` | `3.96` | `1.21` | `7.9 / 64.5 / 27.6` | No | *koṭi* |
| `550` | 70 | `3.61` | `3.28` | `1.32` | `38.6 / 52.9 / 8.6` | No | *tuṭi* |
| `140` | 64 | `3.44` | `5.03` | `1.27` | `42.2 / 51.6 / 6.2` | No | *āy* |
| `004` | 56 | `3.33` | `3.17` | `1.18` | `26.8 / 66.1 / 7.1` | Yes | *nāl* (numeral) |
| `700` | 56 | `3.81` | `3.14` | `1.53` | `28.6 / 25.0 / 46.4` | No | *kalam* |
| `125` | 44 | `3.88` | `4.43` | `1.20` | `29.5 / 63.6 / 6.8` | No | *vēḷ* |
| `142` | 41 | `3.69` | `3.06` | `1.18` | `26.8 / 65.9 / 7.3` | No | *kāvalaṉ* |

## 4. Interpretation & Caveats

- **Mixed functional core:** Across the 96 core signs, `38.8%` of all corpus tokens sit outside selective lexical-root behavior (`15.3%` high-branching signs + `23.5%` edge-locked markers). Four of the top 12 high-entropy signs are stroke numerals (`032`, `031`, `003`, `004`) and one is a suffix (`390` *-aṉ*), where broad combinatorics are expected even in a logography. However, the remaining **15 non-`NUMSIGN` high-entropy signs** include strongly medial (`51%–69%` medial; `700` is `46.4%` final with maximal positional spread $H_{\text{pos}} = 1.53$) signs that Raj assigns full multi-syllabic lexical nouns (*muruku*, *koṭi*, *tuṭi*, *āy*, *kalam*, *vēḷ*, *kāvalaṉ*).
- **Methodological caveats:** Plug-in Shannon entropy scales mechanically with token frequency ($\max H = \log_2 c$), and the cutoffs ($H_L, H_R \ge 3.0$, $H_{\text{pos}} \ge 1.1$, `65%`) are descriptive heuristics rather than calibrated typological thresholds. Test T1 therefore serves as a descriptive inventory partition paired with Heaps’ Law scaling ([T2](T2_heaps_vocabulary_growth.md)) and paradigmatic alignment ([T4](T4_ventris_kober_alignment.md)).

**Replication:** `python3 scripts/reproduce.py --only-typology`  
**Scope:** Structural diagnostic on the Indus sign inventory and Raj’s v0.9.1 reading table; does not refute the broader Dravidian hypothesis.
