# Reference: What Changed from Raj (2026) v0.7 to v0.9.1

A concise change map across Siva Raj, with Claude (Anthropic), *Indus Script Read as Early Dravidian, with AI Assistance* from **v0.7** (audited in [AUDIT_REPORT.md](AUDIT_REPORT.md)) through **v0.9.1** (audited in [V09_PATTERN_MATCH_AUDIT.md](V09_PATTERN_MATCH_AUDIT.md)) and Raj’s 8 Dec 2026 X thread.

---

## 1. Version Timeline

| Version | Date (2026) | Zenodo DOI | Core Change |
|---|---|---|---|
| **v0.7** | 19 Nov | `10.5281/zenodo.24383779` | Main deposit audited in `AUDIT_REPORT.md`: `REP-1` (`+223` Old Tamil vs `−13` Vedic Sanskrit, pictures in place), `REP-3` Akkadian, `X-MUNDA-CONTEST`, §8.3 `X7` Structural Fit, 150 signs read. |
| **v0.8** | 2 Dec | `10.5281/zenodo.24766491` | **Method pivot:** Withdrew the picture-match claim from §6 and replaced `REP-1`/`REP-3` with the shuffled-picture **Pattern Match Test** across 6 languages (Old Tamil rebuilt `1,125→1,174` names); removed v0.7 contest folders from `tests_archive.zip`; downgraded Munda to “indicative only”; recounted §11.1 armlet marks and withdrew copper/smith marks; added prose caveats (`X7`, §11 archaeology, coverage) and 14 errata. Zero sign readings changed. |
| **v0.9** | 3 Dec | `10.5281/zenodo.24811202` | **Readings update:** Signs `370`/`371` changed from *koḷ* to *katir*; sign `072` added as *kaṭampu* (151 signs total); 2 glosses sharpened (`317` *ēṇi*, `231` *kuṟi*); 44 seal titles reworded; 6 more seals read in full; 4 sign-level tests added (`O1–O4` in `tests_archive_v0.9_additions.zip`, register `499→503`). Pattern Match Test (`tests_archive.zip`), `X7` (`statistics.zip`), and language-test methods unchanged. |
| **v0.9.1** | 3 Dec | `10.5281/zenodo.24811580` | Removed one sentence from the abstract of the methodology paper; byte-identical to v0.9 on all data and archive files. |
| **X thread** | 8 Dec | *(unpublished working figures)* | Reported an unarchived Pattern Match Test run on 468 pre-2700 BC TLA Egyptian texts (`Egyptian +13.5`, `Akkadian +8.1`, `Old Tamil +6.0`, `Finnish +2.4`, `Old Japanese +1.2`, `Vedic Sanskrit +0.6`, `Sumerian −10.9`; `Egyptian −7` on Indus) and a “Freedom to Fit” chart (`Old Tamil 3.0` vs `Old Japanese 4.2` words/sign). |

*Concept DOI for all Zenodo versions: `10.5281/zenodo.23717285`.*

---

## 2. What Raj Changed and Withdrew (v0.7 → v0.9.1)

1. **Sign depictions removed from the language test:** Following independent picture-derangement and list-selection controls (Garlapati 2026; this audit’s Suite 1), v0.8 withdrew the v0.7 statement *“The test that separated them, below, needed the pictures.”* In the new **Pattern Match Test**, each language’s picture-word lists are randomly dealt (shuffled) across the 69 picture signs 20 times (`deals/words_deal_00..19.json`), while the 11 `NUMSIGN` stroke signs remain fixed. Because sign-to-depiction pairings are scrambled by design, no pictorial or rebus match enters the language test.
2. **Six-language §6 comparison & rebuilt Tamil list:** Expanded §6 from two to six languages—Old Tamil (`+269.3`, rebuilt from 1,125 to 1,174 names under a written recipe; 638 names shared with v0.7), Old Japanese (`+87.5`), Finnish (`+48.6`), Akkadian (`+35.8`, previously tested in `REP-3`), Sumerian (`+35.1`), and Vedic Sanskrit (`+14.9`)—all scored with `weights="once"` (equal weight per name, as in v0.7 `REP-1`). Legacy v0.7 contest folders (`REP-1..7`, `X-MUNDA-*`) were removed from v0.8+ `tests_archive.zip` and remain archived only in v0.7 (`24383779`).
3. **Munda downgraded & §11.1 object marks revised:** The v0.7 Munda contest (`+89` vs `+7`; 98.2% driven in our audit by one fuzzy pun on sign `740`) was replaced by 249 village names a side (`N2`: `+32` vs `+14`, `14/20` deals—failing its pre-registered `16/20` pass rule) and labeled *“indicative only.”* In §11.1, Raj withdrew copper (*cempu*) and smith (*kol*) marks (which sit inside repeated texts), recounted armlet/bangle marks per object and per distinct text (`840` *toṭi*: `1 in 1.5M` by object, `1 in 50` by distinct text), and added `790` *cuṭar*.
4. **Transparency caveats & errata:** v0.8 issued 14 errata and plainer statements across three sections: §8.3 Structural Fit (`X7`) now states each word is scored *“with the other readings in place”* (`CTX=CUR`, neighboring signs fixed to Raj’s readings) and words found by statistical search *“pass by construction”*; §11 notes 5/5 archaeology–findspot tests (`G63–G81`) found no link; coverage (86%) tracks sign frequency rather than reading correctness; and Raj’s own v0.8 limit check (`outputs/summary.txt`) reports that removing the 5 commonest picture signs drops Old Tamil to `−15.8`.

---

## 3. Control-by-Control Audit: v0.7 vs v0.9.1

| Control / Diagnostic | v0.7 (`REP-1` / `X7`) | v0.9.1 (`Pattern Match Test`) | Status |
|---|---|---|---|
| **Baseline reproduction** | `0.00` diff (`40 REP-1 + 40 REP-3` files) & `0.000000` (`203,732 X7` scores) | `0.0` diff (all 6 deposited language means) | Exact match |
| **Backwards Indus seals** | `+307.2` (10/10, +84 above forward) | `−13.6` with `NUMSIGN` (`bnd −117.5`); **`+203.2` (20/20) without `NUMSIGN`** vs `+208.7` forward | Without the 11 hand-fixed `NUMSIGN`s, directional sensitivity disappears (all 6 languages score positive backwards); `code/contest.py:17–18` still flips all 35 `L/R` seals backwards |
| **Hardcoded 11 `NUMSIGN`s** | `+61.8` Tamil vs `−18.1` Sanskrit (0 picture signs) | `+10.1` Tamil (`+18.9` Finnish) vs `−35.9` Japanese / `−34.3` Akkadian (0 picture signs) | Still baked in (`7/8` Tamil numbers tagged `number` vs `1/8` Japanese, `0/8` Akkadian): `+46`-pt floor edge over #2 Japanese; removing `NUMSIGN` cuts Tamil `60.6` pts (`+269.3→+208.7`) while raising 4 other languages |
| **23 morpheme categories** | Removing categories + `NUMSIGN`: Tamil `+46.2` (6/10) | Removing categories + `NUMSIGN`: Tamil `+119.5` (**internal bigrams `−2.5`** vs `+115.3` baseline; 102% edge placement) | `lists/README.md:5` states categories only drop loans, but `code/decoder.py:19,85` weights them at **40%**; `vedic_sanskrit` (`I:123, F:4`) & `akkadian` (`I:86, F:4`) still mislabel prefixes as `grammar_suffix` |
| **Exact matches (`punmax=0`, no `NUMSIGN`)** | `REP-1`: Tamil `+12.4` < Sanskrit `+17.9`; Munda `+3.9` > Tamil `+2.7` | **Tamil `+51.6` (#3)** < **Japanese `+97.5` (#1)** & **Sumerian `+65.6` (#2)** | **72.1%** of Tamil’s no-`NUMSIGN` pool is fuzzy puns (`2.97→0.83`), so exact matching starves Tamil to `0.83` words/sign and cuts its score 75% (`+208.7→+51.6`; Akkadian −30%); Japanese (`4.51→1.84`, vs `4.17` baseline) rises (`+97.0→+97.5`, freed from `−35.9` `NUMSIGN` penalties) and Sumerian (`1.23→0.99`) rises (`+40.4→+65.6`) |
| **Exact + no categories + no `NUMSIGN`** | — | **Tamil `+31.9` (−88.2%, #3)** vs Japanese `+87.3` (#1), Sumerian `+51.6` (#2) | Internal bigrams `−0.9`; removes Tamil’s v0.9.1 lead |
| **Ur III Sumerian tablets (no `NUMSIGN`)** | Tamil `+99.5` tail / `+77.9` head vs Sanskrit `+4.8` / `−0.1` | **Tamil `+59.7` (19/20) tail / `+57.3` (20/20) head (#1)** vs Sumerian `+5.8` / `+2.4` (#5) | Administrative accounting tablets (not name seals), so low Sumerian scores are partly expected; Old Tamil ranking `#1` on a known non-Dravidian script is a clear false positive |
| **`nphon.phonemes()` character parser (`names.jsonl`)** | Indic/Dravidian `_PH` table & `_NEAR` pairs | Unchanged (`code/nphon.py:12–25`): silently drops **11.3% of Akkadian** (`1,246/10,980`), 2.5% Japanese, 1.6% Sumerian, 0.0% Tamil / Sanskrit / Finnish | Character parsing and fuzzy-pun rules remain asymmetrically tuned for Indic/Dravidian orthography |
| **§8.3 Structural Fit (`X7`)** | Held-out Ur III `36.3%` ≤1% beats Indus `24.2%` (10-shuffle ref; `25.0%` 20-shuffle headline) | Unchanged (`statistics.zip` MD5 identical since v0.6); v0.9 sign `072` (*kaṭampu*, `O4`) also promoted via `CTX=CUR` | Circularity (`CTX=CUR`) unfixed |

---

## 4. Replicating Both Versions

```bash
# v0.7 contests + §8.3 X7 + v0.9.1 Pattern Match Test
python3 scripts/reproduce.py --with-x7 --with-v09

# v0.9.1 Pattern Match Test only (~90–120s)
python3 scripts/reproduce.py --only-v09
```

**Scope:** These controls audit Raj’s v0.7 and v0.9.1 statistical pipelines; they do not evaluate every qualitative epigraphic proposal in the paper or refute the broader Dravidian hypothesis for the Indus script.
