#!/usr/bin/env python3
"""Computational-linguistics typology & zero-leakage holdout audit of Raj (2026) v0.9.1.

Tests whether the Indus script behaves like a word-per-sign logography (as assumed by
Raj's 151-sign -> 108-word Old Tamil reading table) or a logo-syllabic writing system,
and whether Raj's v0.9.1 Pattern Match Test generalizes across provenanced archaeological
sites under a position-preserving null.

Python 3.9+ standard library only. Uses only the pinned inputs already fetched/bundled by
scripts/reproduce.py (inscriptions.csv, v0.9.1 tests_archive.zip, ur3_gdl_sequences.json.gz).

Five deterministic tests:
  1. Logogram-vs-Phonogram Entropy Partition (core signs c >= 15, {I, M, F} positions)
  2. Heaps' Law & Zipf Vocabulary-Growth Scaling at matched N=1,500 and N=2,500 tokens
     (Indus vs deduplicated distinct Ur III Sumerian slices vs Raj's 6 morpheme lists,
     including a clean()+len>=2 Old Tamil sensitivity check)
  3. Optional Complement (L <-> L+C/C+L) & 1<->2 Substitution Alternation vs 50
     position-preserving shuffles (exact non-trivial frame Jaccard + empirical p-values)
  4. Ventris-Kober Paradigmatic Alignment vs Raj's 151 Proposed Readings (500 permutations:
     symmetric top-100 distinct-word evaluation, unclipped phoneme similarity, and
     position-stratified permutation check for category clustering)
  5. Zero-Leakage Geographic Site Holdout (Mohenjo-daro -> provenanced Non-Mohenjo-daro sites,
     excluding Unknown-provenance seals; 20 deals x 10 seeds across all 5 arms) scored against
     both Raj's uniform scramble null and a position-preserving (I/M/F/S) null.

Usage:
    python3 -I scripts/typology_and_holdout_audit.py \
        --pmt work/tests_archive_v09/pattern_match_test \
        --v09-zip work/tests_archive_v09.zip \
        --lipi work/inscriptions.csv \
        --sumerian data/ur3_gdl_sequences.json.gz \
        --out work/typology_holdout_summary.reproduced.json
"""
import argparse
import collections
import csv
import gzip
import io
import json
import math
import os
import random
import re
import statistics
import sys
import time
import zipfile
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

LANGS = ["old_tamil", "old_japanese", "finnish", "akkadian", "sumerian", "vedic_sanskrit"]
NUMSIGN = {
    "032": 2, "033": 3, "031": 1, "001": 1, "003": 3, "017": 7,
    "004": 4, "055": 12, "005": 5, "013": 3, "016": 6,
}


def norm_zero(x: float, ndigits: int = 1) -> float:
    return round(x, ndigits) + 0.0


def entropy(counter) -> float:
    tot = sum(counter.values())
    if tot == 0:
        return 0.0
    return -sum((c / tot) * math.log2(c / tot) for c in counter.values() if c > 0)


def levenshtein(a, b) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
        prev = curr
    return prev[-1]


def load_indus_texts(lipi_path: Path, seals_only: bool = False, fix_lr: bool = True):
    with lipi_path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    seen = set()
    out = []
    for r in rows:
        t = r["text"].strip()
        ss = [s for s in re.findall(r"\d{3}", t) if s != "999"]
        if (
            not ss
            or ("[" in t or "]" in t or "/" in t)
            or r["dir."] not in ("R/L", "L/R")
            or "000" in ss
            or len(ss) < 2
        ):
            continue
        if seals_only and not r["type"].startswith("SEAL"):
            continue
        seq = ss[::-1] if (not fix_lr or r["dir."] == "R/L") else ss
        key = tuple(seq)
        if key in seen:
            continue
        seen.add(key)
        out.append({
            "seq": seq,
            "site": r.get("site", "").strip(),
            "type": r.get("type", "").strip(),
        })
    return out


def load_raj_readings_v09(v09_zip: Path):
    """Load Raj's 150 v0.6 sign readings from tests_archive_v09.zip and apply the 3 v0.9 updates."""
    with zipfile.ZipFile(v09_zip) as zf:
        txt = zf.read("MEAN-UNIFORM_meaning_round/inputs/sign_readings_v0.6.csv").decode("utf-8-sig")
    readings = {}
    for row in csv.DictReader(io.StringIO(txt)):
        s = row["sign"].strip().zfill(3)
        readings[s] = {
            "reading": row["reading"].strip(),
            "gloss": row["gloss"].strip(),
            "picture": row["picture"].strip(),
        }
    # v0.9 updates documented in What_Changed_Since_v0.8.pdf (p. 1):
    # zero reading changes v0.7->v0.8; in v0.9 signs 370/371 koḷ -> katir and 072 added as kaṭampu.
    assert "370" in readings and "371" in readings, "Expected signs 370/371 in sign_readings_v0.6.csv"
    assert "072" not in readings, "Expected sign 072 to be newly added in v0.9"
    for s in ("370", "371"):
        readings[s]["reading"] = "katir"
        readings[s]["gloss"] = "ear of grain / ray"
    readings["072"] = {"reading": "kaṭampu", "gloss": "kadamba tree", "picture": ""}
    assert len(readings) == 151, f"Expected 151 v0.9.1 readings, got {len(readings)}"
    return readings


def sample_ur3_length_matched(sumerian_gz: Path, target_lens, mode: str = "head", seed: int = 42):
    """Sample distinct, deduplicated Ur III GDL slices matching target_lens without wraparound."""
    with gzip.open(sumerian_gz, "rt", encoding="utf-8") as f:
        ur3 = json.load(f)["texts"]
    ur3_list = [v for _, v in sorted(ur3.items()) if len(v) >= 2]
    rng = random.Random(seed)
    rng.shuffle(ur3_list)
    slices = []
    seen = set()
    used_idx = set()
    # Match each target length to a distinct tablet with len(t) >= target_len
    for L in target_lens:
        picked = None
        for idx, t in enumerate(ur3_list):
            if idx in used_idx or len(t) < L:
                continue
            if mode == "head":
                sl = tuple(t[:L])
            else:
                start = rng.randint(0, len(t) - L)
                sl = tuple(t[start : start + L])
            if sl not in seen:
                seen.add(sl)
                used_idx.add(idx)
                picked = list(sl)
                break
        if picked is None:
            raise RuntimeError(f"Could not find distinct Ur III tablet of length >= {L}")
        slices.append(picked)
    return slices


def run_test1_entropy_partition(indus_seqs, raj_readings):
    freq = collections.Counter(s for seq in indus_seqs for s in seq)
    left_c = collections.defaultdict(collections.Counter)
    right_c = collections.defaultdict(collections.Counter)
    pos_c = collections.defaultdict(collections.Counter)
    for seq in indus_seqs:
        pad = ["<s>"] + seq + ["</s>"]
        n = len(seq)
        for i, s in enumerate(seq):
            left_c[s][pad[i]] += 1
            right_c[s][pad[i + 2]] += 1
            slot = "I" if i == 0 else ("F" if i == n - 1 else "M")
            pos_c[s][slot] += 1

    rows = []
    for s, c in freq.most_common():
        if c < 15:
            continue
        hl = entropy(left_c[s])
        hr = entropy(right_c[s])
        hp = entropy(pos_c[s])
        i_share = pos_c[s]["I"] / c
        m_share = pos_c[s]["M"] / c
        f_share = pos_c[s]["F"] / c
        if max(i_share, f_share) >= 0.65:
            regime = "edge_locked_marker"
        elif hl >= 3.0 and hr >= 3.0 and hp >= 1.1:
            regime = "high_entropy_phonogram_like"
        else:
            regime = "selective_logogram_like"
        rows.append({
            "sign": s,
            "count": c,
            "h_left": norm_zero(hl, 2),
            "h_right": norm_zero(hr, 2),
            "h_pos": norm_zero(hp, 2),
            "i_pct": norm_zero(100.0 * i_share, 1),
            "m_pct": norm_zero(100.0 * m_share, 1),
            "f_pct": norm_zero(100.0 * f_share, 1),
            "regime": regime,
            "is_numsign": s in NUMSIGN,
            "raj_word": raj_readings.get(s, {}).get("reading", ""),
        })

    tot_all = sum(freq.values())
    tot_ge15 = sum(r["count"] for r in rows)
    reg_counts = collections.Counter(r["regime"] for r in rows)
    reg_tokens = collections.Counter()
    for r in rows:
        reg_tokens[r["regime"]] += r["count"]
    raj_in_ge15 = [r for r in rows if r["raj_word"]]
    raj_reg = collections.Counter(r["regime"] for r in raj_in_ge15)
    hi_all = [r for r in rows if r["regime"] == "high_entropy_phonogram_like" and r["raj_word"]]
    hi_non_num = [r for r in hi_all if not r["is_numsign"]]
    return {
        "n_texts": len(indus_seqs),
        "n_tokens": tot_all,
        "n_unique_signs": len(freq),
        "position_slots": ["I", "M", "F"],
        "max_h_pos_bits": norm_zero(math.log2(3), 3),
        "core_signs_ge15": len(rows),
        "core_coverage_pct": norm_zero(100.0 * tot_ge15 / max(1, tot_all), 1),
        "raj_distinct_words": len({v["reading"] for v in raj_readings.values()}),
        "regimes": {
            reg: {
                "signs": reg_counts[reg],
                "tokens": reg_tokens[reg],
                "token_pct": norm_zero(100.0 * reg_tokens[reg] / max(1, tot_all), 1),
                "raj_assigned_signs": raj_reg[reg],
            }
            for reg in ("high_entropy_phonogram_like", "edge_locked_marker", "selective_logogram_like")
        },
        "high_entropy_numsign_count": sum(1 for r in hi_all if r["is_numsign"]),
        "high_entropy_non_numsign_count": len(hi_non_num),
        "top_high_entropy_raj_signs": hi_all[:12],
    }


def heaps_stats(seqs, sample_ns=(200, 500, 1000, 1500, 2000, 2500), n_perms=20, seed=42):
    rng = random.Random(seed)
    all_toks = [x for s in seqs for x in s]
    n_tot = len(all_toks)
    freq = collections.Counter(all_toks)
    v_tot = len(freq)
    hapax_types = sum(1 for c in freq.values() if c == 1)
    sorted_counts = [c for _, c in freq.most_common()]
    cov = lambda k: norm_zero(100.0 * sum(sorted_counts[:k]) / max(1, n_tot), 1)

    valid_ns = [n for n in sample_ns if n <= n_tot]
    curves = {n: [] for n in valid_ns}
    for _ in range(n_perms):
        order = list(seqs)
        rng.shuffle(order)
        seen = set()
        tok_n = 0
        tidx = 0
        for s in order:
            for x in s:
                seen.add(x)
                tok_n += 1
                while tidx < len(valid_ns) and tok_n >= valid_ns[tidx]:
                    curves[valid_ns[tidx]].append(len(seen))
                    tidx += 1
            if tidx >= len(valid_ns):
                break
    mean_v = {str(n): norm_zero(statistics.mean(vs), 1) for n, vs in curves.items() if vs}

    def fit_beta(max_n):
        pts = [(int(n), v) for n, v in mean_v.items() if int(n) <= max_n]
        if len(pts) < 2 or max(n for n, _ in pts) < max_n:
            return None
        xs = [math.log(n) for n, _ in pts]
        ys = [math.log(v) for _, v in pts]
        mx, my = statistics.mean(xs), statistics.mean(ys)
        denom = sum((x - mx) ** 2 for x in xs)
        return norm_zero(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / denom, 3) if denom > 0 else None

    return {
        "n_texts": len(seqs),
        "n_tokens": n_tot,
        "v_types": v_tot,
        "mean_len": norm_zero(n_tot / max(1, len(seqs)), 2),
        "heaps_beta_to_1500": fit_beta(1500),
        "heaps_beta_to_2500": fit_beta(2500),
        "v_at_1500": mean_v.get("1500"),
        "v_at_2500": mean_v.get("2500"),
        "top69_cov_pct": cov(69),
        "top150_cov_pct": cov(150),
        "hapax_type_pct": norm_zero(100.0 * hapax_types / max(1, v_tot), 1),
        "curve": mean_v,
    }


def load_clean_lang_names(pmt_dir: Path, lang: str, nphon, min_len: int = 1, deduplicate: bool = False):
    cfg_path = pmt_dir / "configs" / f"{lang}__deal_00.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    cfg_dir = cfg_path.parent
    loans = set(cfg.get("drop_parts", []))
    with (cfg_dir / cfg["parts"]).open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                x = json.loads(line)
                if x.get("category") == cfg.get("loan_category", "sanskrit_loan"):
                    loans.add(nphon.norm(x["m"]))
    keep_ni = set(cfg.get("keep_noninitial", []))
    seqs = []
    seen = set()
    with (cfg_dir / cfg["names"]).open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            ms = [nphon.norm(m) for m in json.loads(line)["morphemes"] if m]
            ms = [m for i, m in enumerate(ms) if m and not (m in loans and not (m in keep_ni and i > 0))]
            if len(ms) < min_len:
                continue
            if deduplicate:
                key = tuple(ms)
                if key in seen:
                    continue
                seen.add(key)
            seqs.append(ms)
    return seqs


def run_test2_heaps(indus_all, indus_seals, raj_readings, pmt_dir: Path, sumerian_gz: Path):
    code_dir = str(pmt_dir / "code")
    if code_dir not in sys.path:
        sys.path.insert(0, code_dir)
    import nphon  # noqa: E402

    target_lens = [len(s) for s in indus_all]
    ur3_head = sample_ur3_length_matched(sumerian_gz, target_lens, mode="head", seed=42)
    ur3_rand = sample_ur3_length_matched(sumerian_gz, target_lens, mode="random", seed=42)
    with gzip.open(sumerian_gz, "rt", encoding="utf-8") as f:
        ur3_full = [v for _, v in sorted(json.load(f)["texts"].items()) if len(v) >= 2]
    indus_raj_proj = [[raj_readings[s]["reading"] if s in raj_readings else f"U_{s}" for s in seq] for seq in indus_all]

    corpora_list = [
        ("indus_all_complete", indus_all),
        ("indus_seals_only", indus_seals),
        ("indus_projected_raj_151_words", indus_raj_proj),
        ("ur3_sumerian_indus_lengths_head", ur3_head),
        ("ur3_sumerian_indus_lengths_random", ur3_rand),
        ("ur3_sumerian_full_corpus", ur3_full),
        ("raj_old_tamil_clean_len_ge2", load_clean_lang_names(pmt_dir, "old_tamil", nphon, min_len=2, deduplicate=True)),
    ]
    for lang in LANGS:
        seqs = []
        with (pmt_dir / "lists" / lang / "names.jsonl").open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    ms = [m for m in json.loads(line)["morphemes"] if m]
                    if ms:
                        seqs.append(ms)
        corpora_list.append((f"raj_{lang}_morphemes", seqs))

    corpora = {name: heaps_stats(seqs) for name, seqs in corpora_list}
    tamil_v25 = corpora["raj_old_tamil_morphemes"]["v_at_2500"]
    indus_v25 = corpora["indus_seals_only"]["v_at_2500"]
    tamil_clean_v15 = corpora["raj_old_tamil_clean_len_ge2"]["v_at_1500"]
    indus_v15 = corpora["indus_seals_only"]["v_at_1500"]
    return {
        "corpora": corpora,
        "ratios": {
            "tamil_raw_to_indus_seals_v2500": norm_zero(tamil_v25 / indus_v25, 2) if (tamil_v25 and indus_v25) else None,
            "tamil_clean_len_ge2_to_indus_seals_v1500": norm_zero(tamil_clean_v15 / indus_v15, 2) if (tamil_clean_v15 and indus_v15) else None,
        },
    }


def _substitution_metrics(seqs):
    """Count non-trivial shared (left, right) frames (excluding whole-text ('<s>','</s>') from BOTH
    numerator and Jaccard union denominator)."""
    uni_frames = collections.defaultdict(set)
    bi_frames = collections.defaultdict(set)
    for seq in seqs:
        pad = ["<s>"] + seq + ["</s>"]
        n = len(seq)
        for i in range(n):
            fr = (pad[i], pad[i + 2])
            if fr != ("<s>", "</s>"):
                uni_frames[seq[i]].add(fr)
        for i in range(n - 1):
            fr = (pad[i], pad[i + 3])
            if fr != ("<s>", "</s>"):
                bi_frames[(seq[i], seq[i + 1])].add(fr)
    frame_to_uni = collections.defaultdict(set)
    for u, frs in uni_frames.items():
        for fr in frs:
            frame_to_uni[fr].add(u)
    comp = collections.Counter()
    allo = collections.Counter()
    for bi, frs in bi_frames.items():
        s1, s2 = bi
        for fr in frs:
            for u in frame_to_uni.get(fr, ()):
                if u == s1 or u == s2:
                    comp[(u, bi)] += 1
                else:
                    allo[(u, bi)] += 1
    comp_j = sorted(
        [(c / len(uni_frames[u] | bi_frames[bi]), c, u, bi) for (u, bi), c in comp.items() if c >= 3],
        key=lambda x: (-x[0], -x[1], x[2], x[3]),
    )
    allo_j = sorted(
        [(c / len(uni_frames[u] | bi_frames[bi]), c, u, bi) for (u, bi), c in allo.items() if c >= 3],
        key=lambda x: (-x[0], -x[1], x[2], x[3]),
    )
    return {
        "comp_ge5": sum(1 for c in comp.values() if c >= 5),
        "comp_max": comp.most_common(1)[0][1] if comp else 0,
        "allo_ge5": sum(1 for c in allo.values() if c >= 5),
        "allo_max": allo.most_common(1)[0][1] if allo else 0,
        "comp_max_jaccard": comp_j[0][0] if comp_j else 0.0,
        "allo_max_jaccard": allo_j[0][0] if allo_j else 0.0,
        "top_comp_by_count": [[u, list(bi), int(c)] for (u, bi), c in comp.most_common(6)],
        "top_comp_by_jaccard": [[u, list(bi), int(c), norm_zero(j, 3)] for j, c, u, bi in comp_j[:6]],
        "top_allo_by_count": [[u, list(bi), int(c)] for (u, bi), c in allo.most_common(6)],
        "top_allo_by_jaccard": [[u, list(bi), int(c), norm_zero(j, 3)] for j, c, u, bi in allo_j[:6]],
    }


def _shuffle_within_positions(seqs, rng):
    slots = collections.defaultdict(list)
    for seq in seqs:
        n = len(seq)
        for i, x in enumerate(seq):
            slot = "I" if i == 0 else ("F" if i == n - 1 else "M")
            slots[slot].append(x)
    for sl in ("I", "M", "F"):
        rng.shuffle(slots[sl])
    its = {sl: iter(slots[sl]) for sl in ("I", "M", "F")}
    return [
        [next(its["I" if i == 0 else ("F" if i == len(seq) - 1 else "M")]) for i in range(len(seq))]
        for seq in seqs
    ]


def run_test3_substitutions(indus_all, pmt_dir: Path, sumerian_gz: Path, n_shuffles: int = 50):
    code_dir = str(pmt_dir / "code")
    if code_dir not in sys.path:
        sys.path.insert(0, code_dir)
    import nphon  # noqa: E402

    target_lens = [len(s) for s in indus_all]
    ur3_head = sample_ur3_length_matched(sumerian_gz, target_lens, mode="head", seed=42)
    ur3_rand = sample_ur3_length_matched(sumerian_gz, target_lens, mode="random", seed=42)
    tamil_seqs = load_clean_lang_names(pmt_dir, "old_tamil", nphon, min_len=2, deduplicate=True)

    out = {}
    int_keys = {"comp_ge5", "comp_max", "allo_ge5", "allo_max"}
    metric_keys = ("comp_ge5", "comp_max", "allo_ge5", "allo_max", "comp_max_jaccard", "allo_max_jaccard")
    for label, seqs in [
        ("indus_all_complete", indus_all),
        ("ur3_sumerian_indus_lengths_head", ur3_head),
        ("ur3_sumerian_indus_lengths_random", ur3_rand),
        ("raj_old_tamil_clean_len_ge2", tamil_seqs),
    ]:
        real = _substitution_metrics(seqs)
        r2 = random.Random(123)
        nulls = [_substitution_metrics(_shuffle_within_positions(seqs, r2)) for _ in range(n_shuffles)]
        rec = {"n_texts": len(seqs), "n_shuffles": n_shuffles, "metrics": {}}
        for k in metric_keys:
            arr = [x[k] for x in nulls]
            m = statistics.mean(arr)
            sd = statistics.stdev(arr) if len(arr) > 1 else 0.0
            z = (real[k] - m) / sd if sd > 0 else 0.0
            emp_p = (sum(1 for x in arr if x >= real[k]) + 1) / (len(arr) + 1)
            nd = 3 if "jaccard" in k else 1
            rec["metrics"][k] = {
                "real": int(real[k]) if k in int_keys else norm_zero(real[k], nd),
                "null_mean": norm_zero(m, nd),
                "null_sd": norm_zero(sd, nd),
                "z": norm_zero(z, 1),
                "emp_p": norm_zero(emp_p, 3),
            }
        if label == "indus_all_complete":
            rec["top_complement_by_count"] = real["top_comp_by_count"]
            rec["top_complement_by_jaccard"] = real["top_comp_by_jaccard"]
            rec["top_substitution_by_count"] = real["top_allo_by_count"]
            rec["top_substitution_by_jaccard"] = real["top_allo_by_jaccard"]
        out[label] = rec
    return out


def run_test4_kober_vs_raj(indus_all, raj_readings, pmt_dir: Path, n_perms: int = 500):
    code_dir = str(pmt_dir / "code")
    if code_dir not in sys.path:
        sys.path.insert(0, code_dir)
    import nphon  # noqa: E402

    freq = collections.Counter(s for seq in indus_all for s in seq)
    ctx = collections.defaultdict(collections.Counter)
    pos_c = collections.defaultdict(collections.Counter)
    for seq in indus_all:
        pad = ["<s>"] + seq + ["</s>"]
        n = len(seq)
        for i, s in enumerate(seq):
            ctx[s][("L", pad[i])] += 1
            ctx[s][("R", pad[i + 2])] += 1
            slot = "I" if i == 0 else ("F" if i == n - 1 else "M")
            pos_c[s][slot] += 1

    signs = sorted(s for s in raj_readings if freq[s] >= 10)
    norms = {s: math.sqrt(sum(v * v for v in ctx[s].values())) for s in signs}
    words = {s: nphon.norm(raj_readings[s]["reading"]) for s in signs}
    phons = {s: tuple(nphon.phonemes(words[s])) for s in signs}
    dom_pos = {s: max(("I", "M", "F"), key=lambda sl: pos_c[s][sl]) for s in signs}

    p2c = {}
    with (pmt_dir / "lists/old_tamil/parts.jsonl").open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                p2c[nphon.norm(r["m"])] = r.get("category", "other")
    cats = {s: p2c.get(words[s], "unlisted") for s in signs}

    all_sims = []
    for i in range(len(signs)):
        for j in range(i + 1, len(signs)):
            s1, s2 = signs[i], signs[j]
            dot = sum(v * ctx[s2][k] for k, v in ctx[s1].items() if k in ctx[s2])
            cos = dot / (norms[s1] * norms[s2]) if norms[s1] and norms[s2] else 0.0
            all_sims.append((cos, s1, s2))
    all_sims.sort(key=lambda x: (-x[0], x[1], x[2]))

    same_word_top100 = sum(1 for _, a, b in all_sims[:100] if words[a] == words[b])

    @lru_cache(maxsize=None)
    def unclipped_phon_sim(pa, pb):
        if not pa and not pb:
            return 1.0
        return 1.0 - levenshtein(pa, pb) / max(len(pa), len(pb))

    @lru_cache(maxsize=None)
    def clipped_pun_sim(wa, wb):
        return 1.0 - min(1.0, nphon.pun_cost(wa, wb))

    def evaluate_top100(wmap, pmap, cmap, exclude_same_word: bool):
        if exclude_same_word:
            top = []
            for item in all_sims:
                _, a, b = item
                if wmap[a] != wmap[b]:
                    top.append(item)
                    if len(top) == 100:
                        break
        else:
            top = all_sims[:100]
        if not top:
            return 0.0, 0.0, 0.0, 0.0, 0.0
        n = len(top)
        onset = sum(1 for _, a, b in top if pmap[a][:1] == pmap[b][:1]) / n
        final_ph = sum(1 for _, a, b in top if pmap[a][-1:] == pmap[b][-1:]) / n
        pun = statistics.mean(clipped_pun_sim(wmap[a], wmap[b]) for _, a, b in top)
        unclip = statistics.mean(unclipped_phon_sim(pmap[a], pmap[b]) for _, a, b in top)
        cp = [(a, b) for _, a, b in top if cmap[a] != "unlisted" and cmap[b] != "unlisted"]
        cat = sum(1 for a, b in cp if cmap[a] == cmap[b]) / max(1, len(cp))
        return onset, final_ph, pun, unclip, cat

    def perm_block(exclude_same_word: bool, stratify_by_pos: bool = False):
        ro, rf, rp, ru, rcat = evaluate_top100(words, phons, cats, exclude_same_word)
        rng = random.Random(42)
        no, nf, np_, nu, ncat = [], [], [], [], []
        by_pos = collections.defaultdict(list)
        for i, s in enumerate(signs):
            by_pos[dom_pos[s]].append(i)
        w_list = [words[s] for s in signs]
        p_list = [phons[s] for s in signs]
        c_list = [cats[s] for s in signs]
        for _ in range(n_perms):
            if stratify_by_pos:
                perm_map = {}
                for sl in ("I", "M", "F"):
                    idxs = by_pos[sl]
                    sh = list(idxs)
                    rng.shuffle(sh)
                    for orig, tgt in zip(idxs, sh):
                        perm_map[orig] = tgt
                wm = {signs[i]: w_list[perm_map[i]] for i in range(len(signs))}
                pm = {signs[i]: p_list[perm_map[i]] for i in range(len(signs))}
                cm = {signs[i]: c_list[perm_map[i]] for i in range(len(signs))}
            else:
                idx = list(range(len(signs)))
                rng.shuffle(idx)
                wm = {signs[i]: w_list[idx[i]] for i in range(len(signs))}
                pm = {signs[i]: p_list[idx[i]] for i in range(len(signs))}
                cm = {signs[i]: c_list[idx[i]] for i in range(len(signs))}
            o, f_, p, u, ct = evaluate_top100(wm, pm, cm, exclude_same_word)
            no.append(o)
            nf.append(f_)
            np_.append(p)
            nu.append(u)
            ncat.append(ct)
        pv = lambda r, arr: norm_zero((sum(1 for x in arr if x >= r) + 1) / (len(arr) + 1), 3)
        return {
            "onset_phoneme_match_pct": {"raj": norm_zero(100 * ro, 1), "null_mean": norm_zero(100 * statistics.mean(no), 1), "null_sd": norm_zero(100 * statistics.stdev(no), 1), "p": pv(ro, no)},
            "final_phoneme_match_pct": {"raj": norm_zero(100 * rf, 1), "null_mean": norm_zero(100 * statistics.mean(nf), 1), "null_sd": norm_zero(100 * statistics.stdev(nf), 1), "p": pv(rf, nf)},
            "nphon_clipped_similarity": {"raj": norm_zero(rp, 3), "null_mean": norm_zero(statistics.mean(np_), 3), "null_sd": norm_zero(statistics.stdev(np_), 3), "p": pv(rp, np_)},
            "unclipped_phoneme_similarity": {"raj": norm_zero(ru, 3), "null_mean": norm_zero(statistics.mean(nu), 3), "null_sd": norm_zero(statistics.stdev(nu), 3), "p": pv(ru, nu)},
            "tamil_category_match_pct": {"raj": norm_zero(100 * rcat, 1), "null_mean": norm_zero(100 * statistics.mean(ncat), 1), "null_sd": norm_zero(100 * statistics.stdev(ncat), 1), "p": pv(rcat, ncat)},
        }

    top10_pairs = [
        {
            "cosine": norm_zero(cos, 3),
            "sign_a": a,
            "reading_a": raj_readings[a]["reading"],
            "sign_b": b,
            "reading_b": raj_readings[b]["reading"],
            "same_word": words[a] == words[b],
        }
        for cos, a, b in all_sims[:10]
    ]
    return {
        "active_raj_signs_ge10": len(signs),
        "n_pairs": len(all_sims),
        "n_permutations": n_perms,
        "identical_word_pairs_in_top100": same_word_top100,
        "all_top100_including_variants": perm_block(exclude_same_word=False, stratify_by_pos=False),
        "distinct_word_top100_global_perm": perm_block(exclude_same_word=True, stratify_by_pos=False),
        "distinct_word_top100_pos_stratified_perm": perm_block(exclude_same_word=True, stratify_by_pos=True),
        "top10_interchangeable_pairs": top10_pairs,
    }


def _site_holdout_worker(args):
    pmt_str, lang, arm_name, train_seals, test_seals, keep_cats, keep_numsign, punmax, pos_null_train, n_seeds = args
    pmt_dir = Path(pmt_str)
    code_dir = str(pmt_dir / "code")
    if code_dir not in sys.path:
        sys.path.insert(0, code_dir)
    import decoder, nphon  # noqa: E402

    cfg_path = pmt_dir / "configs" / f"{lang}__deal_00.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    cfg_dir = cfg_path.parent

    def jl(p):
        with Path(p).open(encoding="utf-8") as f:
            return [json.loads(l) for l in f if l.strip()]

    numw = {int(k): v for k, v in cfg["number_words"].items()}
    info = {}
    loans = set(cfg.get("drop_parts", []))
    for x in jl(cfg_dir / cfg["parts"]):
        if x.get("category") == cfg.get("loan_category", "sanskrit_loan"):
            loans.add(nphon.norm(x["m"]))
        info[nphon.norm(x["m"])] = x
    keep_ni = set(cfg.get("keep_noninitial", []))
    named = []
    for n in jl(cfg_dir / cfg["names"]):
        ms = [nphon.norm(m) for m in n["morphemes"] if m]
        ms = [m for i, m in enumerate(ms) if m and not (m in loans and not (m in keep_ni and i > 0))]
        if ms:
            w = n.get("weight", 1) if cfg.get("weights", "stored") == "stored" else 1
            named.append((ms, w))

    deals = []
    for k in range(20):
        pw = collections.defaultdict(set)
        wpath = pmt_dir / "lists" / lang / "deals" / f"words_deal_{k:02d}.json"
        for s, d in json.loads(wpath.read_text(encoding="utf-8")).items():
            for ws in d.values():
                pw[s] |= {nphon.norm(w) for w in ws}
        for s in NUMSIGN:
            pw.pop(s, None)
        deals.append(pw)

    fixed = {s: numw[v] for s, v in NUMSIGN.items()} if keep_numsign else {}
    use_info = info if keep_cats else {}
    signs = sorted(s for s in deals[0] if any(s in t for t in train_seals))

    def scram_uni(nms, seed):
        pool = [m for n, _ in nms for m in n]
        random.Random(seed).shuffle(pool)
        it = iter(pool)
        return [([next(it) for _ in n], w) for n, w in nms]

    def scram_pos(nms, seed):
        slots = collections.defaultdict(list)
        for n, _ in nms:
            ln = len(n)
            for i, m in enumerate(n):
                sl = "S" if ln == 1 else ("I" if i == 0 else ("F" if i == ln - 1 else "M"))
                slots[sl].append(m)
        r = random.Random(seed)
        for sl in ("S", "I", "M", "F"):
            r.shuffle(slots[sl])
        its = {sl: iter(slots[sl]) for sl in ("S", "I", "M", "F")}
        return [
            ([next(its["S" if len(n) == 1 else ("I" if i == 0 else ("F" if i == len(n) - 1 else "M"))]) for i in range(len(n))], w)
            for n, w in nms
        ]

    def make_m(nms):
        nm = decoder.NameModel(nms, use_info)
        nm.breaks = True
        nm.break_p = 0.3
        nm.lp = lru_cache(maxsize=None)(nm.logp)
        return nm

    sl1 = collections.defaultdict(collections.Counter)
    for t in train_seals:
        seq = ["<s>"] + t + ["</s>"]
        for j in range(len(seq) - 1):
            a, b = seq[j], seq[j + 1]
            for s in {a, b} & set(signs):
                sl1[s][(a, b)] += 1
    nocc = collections.Counter(x for t in train_seals for x in t)
    order_signs = sorted(signs, key=lambda s: -nocc[s])

    # celems is invariant across both scram_uni and scram_pos (multiset-preserving bijections)
    voc = collections.Counter(m for n, _ in named for m in n)
    celems = sorted(m for m, c in voc.items() if len(m) >= 2 and c >= 2 and m not in fixed.values())
    eset = set(celems)

    pc = lru_cache(maxsize=None)(nphon.pun_cost)
    train_scram = scram_pos if pos_null_train else scram_uni
    seed_cache = {}
    for seed in range(n_seeds):
        for mode in ("real", "null"):
            full = train_scram(named, 7000 + seed) if mode == "null" else named
            idx = list(range(len(full)))
            random.Random(500 + seed).shuffle(idx)
            a_sp = [full[i] for i in idx[: len(idx) // 2]]
            b_sp = [full[i] for i in idx[len(idx) // 2 :]]
            ma = [make_m(a_sp)] + [make_m(train_scram(a_sp, 3000 + i)) for i in range(8)]
            mb_uni = [make_m(b_sp)] + [make_m(scram_uni(b_sp, 4000 + i)) for i in range(8)]
            mb_pos = [make_m(b_sp)] + [make_m(scram_pos(b_sp, 4000 + i)) for i in range(8)]
            seed_cache[(seed, mode)] = (ma, mb_uni, mb_pos)

    val = lambda x, a: a.get(x) or fixed.get(x) or ("GAP" if x not in ("<s>", "</s>") else x)
    d_uni, d_pos, n_selected = [], [], []
    for k in range(20):
        pw = deals[k]
        pic = {}
        for s in signs:
            c = set()
            for w in pw[s]:
                if w in eset:
                    c.add(w)
                if punmax > 0:
                    for m in celems:
                        if abs(len(m) - len(w)) <= 3 and m[:1] == w[:1] and pc(m, w) <= punmax:
                            c.add(m)
            pic[s] = sorted(c)
        su, sp = [], []
        for seed in range(n_seeds):
            vu, vp = {}, {}
            for mode in ("real", "null"):
                ma, mb_uni, mb_pos = seed_cache[(seed, mode)]
                a = {s: "GAP" for s in signs}
                for _ in range(2):
                    for s in order_signs:
                        used = {v for kk, v in a.items() if kk != s and v != "GAP"}
                        best, bm = 0.0, "GAP"
                        for m in pic.get(s, []):
                            if m in used:
                                continue
                            pairs = []
                            for (l, r), n in sl1[s].items():
                                pairs.append((
                                    n,
                                    m if l == s else val(l, a),
                                    m if r == s else val(r, a),
                                    "GAP" if l == s else val(l, a),
                                    "GAP" if r == s else val(r, a),
                                ))
                            out = [sum(n * (mm.lp(l1, r1) - mm.lp(l0, r0)) for n, l1, r1, l0, r0 in pairs) for mm in ma]
                            g = out[0] - statistics.mean(out[1:])
                            if g > best:
                                best, bm = g, m
                        a[s] = bm
                if mode == "real":
                    n_selected.append(sum(1 for v in a.values() if v != "GAP"))
                tu = tp = 0.0
                for t in test_seals:
                    seq = ["<s>"] + [val(x, a) for x in t] + ["</s>"]
                    v1 = [sum(mm.lp(p, q) for p, q in zip(seq, seq[1:])) for mm in mb_uni]
                    v2 = [sum(mm.lp(p, q) for p, q in zip(seq, seq[1:])) for mm in mb_pos]
                    tu += v1[0] - statistics.mean(v1[1:])
                    tp += v2[0] - statistics.mean(v2[1:])
                vu[mode], vp[mode] = tu, tp
            su.append(vu["real"] - vu["null"])
            sp.append(vp["real"] - vp["null"])
        d_uni.append(statistics.mean(su))
        d_pos.append(statistics.mean(sp))
    return arm_name, lang, {
        "uniform_null_mean": norm_zero(statistics.mean(d_uni), 1),
        "uniform_null_pos": sum(1 for x in d_uni if x > 0),
        "pos_pres_null_mean": norm_zero(statistics.mean(d_pos), 1),
        "pos_pres_null_pos": sum(1 for x in d_pos if x > 0),
        "mean_signs_selected": norm_zero(statistics.mean(n_selected), 1),
        "n_deals": 20,
        "n_seeds": n_seeds,
    }


def run_test5_site_holdout(pmt_dir: Path, lipi_path: Path, workers: int = 6):
    seals_raw = load_indus_texts(lipi_path, seals_only=True, fix_lr=True)
    w0 = json.loads((pmt_dir / "lists/old_tamil/deals/words_deal_00.json").read_text(encoding="utf-8"))
    top = set(w0) | set(NUMSIGN)
    md, non_md = [], []
    excluded_unknown = 0
    other_site_counts = collections.Counter()
    for r in seals_raw:
        t = [x if x in top else "GAP" for x in r["seq"]]
        if t.count("GAP") <= 1 and len(t) - t.count("GAP") >= 2:
            site = r["site"]
            sl = site.lower()
            if sl.startswith("mohenjo"):
                md.append(t)
            elif not sl or sl == "unknown":
                excluded_unknown += 1
            else:
                non_md.append(t)
                other_site_counts[site] += 1

    # Check masked GAP-template overlap across train/test splits
    md_templates = {tuple(t) for t in md}
    masked_overlap = sum(1 for t in non_md if tuple(t) in md_templates)

    arms = [
        ("v09_full_cats_numsign_puns", True, True, 0.5, False, 10),
        ("no_numsign_cats_puns", True, False, 0.5, False, 10),
        ("no_cats_no_numsign_puns", False, False, 0.5, False, 10),
        ("clean_exact_no_cats_no_numsign", False, False, 0.0, False, 10),
        ("pos_null_in_training_no_cats_no_numsign", False, False, 0.5, True, 10),
    ]
    tasks = [
        (str(pmt_dir), lang, name, md, non_md, cats, num, pun, ptrain, n_seeds)
        for name, cats, num, pun, ptrain, n_seeds in arms
        for lang in LANGS
    ]
    results = collections.defaultdict(dict)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for arm_name, lang, res in ex.map(_site_holdout_worker, tasks):
            results[arm_name][lang] = res

    return {
        "split": "Mohenjo-daro (train) -> Provenanced Non-Mohenjo-daro sites (held-out test; Unknown excluded; L/R preserved)",
        "n_train_mohenjo_daro": len(md),
        "n_test_other_provenanced_sites": len(non_md),
        "n_excluded_unknown_site": excluded_unknown,
        "cross_split_masked_template_overlap": masked_overlap,
        "top_other_sites": other_site_counts.most_common(8),
        "arms": dict(results),
    }


def main():
    p = argparse.ArgumentParser(description="Typology & Zero-Leakage Site Holdout Audit of Raj (2026) v0.9.1.")
    p.add_argument("--pmt", type=Path, required=True, help="Path to extracted pattern_match_test/")
    p.add_argument("--v09-zip", type=Path, required=True, help="Path to v0.9.1 tests_archive_v09.zip")
    p.add_argument("--lipi", type=Path, required=True, help="Path to pinned lipi inscriptions.csv")
    p.add_argument("--sumerian", type=Path, required=True, help="Path to data/ur3_gdl_sequences.json.gz")
    p.add_argument("--out", type=Path, required=True, help="Output JSON summary path")
    p.add_argument("--workers", type=int, default=min(6, os.cpu_count() or 4))
    args = p.parse_args()
    if args.workers < 1:
        sys.exit("--workers must be >= 1")

    t0 = time.time()
    indus_all = [r["seq"] for r in load_indus_texts(args.lipi, seals_only=False, fix_lr=True)]
    indus_seals = [r["seq"] for r in load_indus_texts(args.lipi, seals_only=True, fix_lr=True)]
    raj_readings = load_raj_readings_v09(args.v09_zip)

    print("Running Test 1: Logogram-vs-Phonogram entropy partition...")
    t1 = run_test1_entropy_partition(indus_all, raj_readings)
    print("Running Test 2: Heaps' Law & Zipf vocabulary growth...")
    t2 = run_test2_heaps(indus_all, indus_seals, raj_readings, args.pmt, args.sumerian)
    print("Running Test 3: Optional complement & 1<->2 substitution alternation...")
    t3 = run_test3_substitutions(indus_all, args.pmt, args.sumerian, n_shuffles=50)
    print("Running Test 4: Ventris-Kober paradigmatic alignment vs Raj's 151 readings...")
    t4 = run_test4_kober_vs_raj(indus_all, raj_readings, args.pmt, n_perms=500)
    print("Running Test 5: Zero-leakage site holdout + position-preserving null (20 deals x 10 seeds)...")
    t5 = run_test5_site_holdout(args.pmt, args.lipi, workers=args.workers)

    summary = {
        "provenance": {
            "target_paper": "Raj (2026), Indus Script Read as Early Dravidian, with AI Assistance, v0.9.1",
            "zenodo_doi": "10.5281/zenodo.24811580",
            "concept_doi": "10.5281/zenodo.23717285",
            "lipi_commit": "fc8813a52e183d19c441631dc26c33a4dccbea39",
            "sign_readings_source": "tests_archive_v09.zip -> MEAN-UNIFORM_meaning_round/inputs/sign_readings_v0.6.csv + 3 v0.9 updates (370/371 katir, 072 kaṭampu)",
            "indus_complete_texts": len(indus_all),
            "raj_readings_count": len(raj_readings),
            "raj_distinct_words": t1["raj_distinct_words"],
        },
        "test1_entropy_partition": t1,
        "test2_heaps_vocabulary_growth": t2,
        "test3_complement_and_substitution": t3,
        "test4_kober_vs_raj_readings": t4,
        "test5_site_holdout_pos_null": t5,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"\n=== Test 2 Heaps V@2500 & V@1500 ===")
    for k in (
        "indus_seals_only",
        "indus_all_complete",
        "ur3_sumerian_indus_lengths_head",
        "ur3_sumerian_indus_lengths_random",
        "raj_old_tamil_morphemes",
        "raj_old_tamil_clean_len_ge2",
    ):
        d = t2["corpora"][k]
        print(f"  {k:36s}: b15={d['heaps_beta_to_1500']}  b25={d['heaps_beta_to_2500']}  V@1500={d['v_at_1500']}  V@2500={d['v_at_2500']}  Top150={d['top150_cov_pct']}%")
    print(f"\n=== Test 3 Indus Jaccard & Counts ===")
    print("  metrics:", t3["indus_all_complete"]["metrics"])
    print("  top_comp_by_jaccard:", t3["indus_all_complete"]["top_complement_by_jaccard"][:3])
    print(f"\n=== Test 4 Distinct-Word Paradigmatic Check (p-values) ===")
    d4g = t4["distinct_word_top100_global_perm"]
    d4s = t4["distinct_word_top100_pos_stratified_perm"]
    print(f"  global perm  : onset p={d4g['onset_phoneme_match_pct']['p']}  final p={d4g['final_phoneme_match_pct']['p']}  unclip={d4g['unclipped_phoneme_similarity']['raj']}(p={d4g['unclipped_phoneme_similarity']['p']})  cat={d4g['tamil_category_match_pct']['raj']}%(p={d4g['tamil_category_match_pct']['p']})")
    print(f"  pos-strat    : onset p={d4s['onset_phoneme_match_pct']['p']}  final p={d4s['final_phoneme_match_pct']['p']}  unclip={d4s['unclipped_phoneme_similarity']['raj']}(p={d4s['unclipped_phoneme_similarity']['p']})  cat={d4s['tamil_category_match_pct']['raj']}%(p={d4s['tamil_category_match_pct']['p']})")
    print(f"\n=== Test 5 Site Holdout (MD {t5['n_train_mohenjo_daro']} -> Provenanced Other {t5['n_test_other_provenanced_sites']}; excl Unknown {t5['n_excluded_unknown_site']}) ===")
    for arm, lang_map in t5["arms"].items():
        u = " ".join(f"{l.replace('old_','').replace('vedic_','')[:4]}={lang_map[l]['uniform_null_mean']:+5.1f}" for l in LANGS)
        pp = " ".join(f"{l.replace('old_','').replace('vedic_','')[:4]}={lang_map[l]['pos_pres_null_mean']:+5.1f}" for l in LANGS)
        print(f"  {arm}:\n    uni: {u}\n    pos: {pp}")
    print(f"\nWrote {args.out} in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
