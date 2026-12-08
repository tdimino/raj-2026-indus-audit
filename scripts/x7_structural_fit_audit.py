#!/usr/bin/env python3
"""Independent replication and circularity audit of Raj 2026 §8.3 ('Structural Fit', X6/X7).

Reproduces Raj's deposited scored_runs/x6_real/*.json bit-for-bit (0.000000 max abs diff
across all 203,732 (sign, word) scores), then audits what drives the X7 'strong' (<=1%)
and 'line' (<=7.5%) pass rates:

  1. Zero-neighbor ablation (CTX = GAP): removing pre-filled neighbor readings CUR collapses
     Raj's pass rate from 25.0% (<=1%) / 52.4% (<=7.5%) down to 4.0% / 13.7% (27 -> 5 strong words).
  2. Position-preserving shuffle decomposition (20 seeds 9700..9719): confirms 28.2% of total
     gain is I/M/F boundary position and 71.8% comes from CTX = CUR neighbor collocations.
  3. Circularity & negative-corpus controls: fitting a simple 2-sweep greedy assignment of
     Raj's own 91 Tamil words (zero pictures) onto BACKWARDS Indus texts or UR III SUMERIAN
     clay tablets—even when fit on half 1 and scored on held-out half 2—achieves higher X7
     pass rates than Raj's forward Indus table (both vs global shuffles and vs position-preserving
     shuffles). Even 3 random Tamil words per sign yield ~42-49% pass rates at <=7.5%.

Prints and writes aggregate statistics only (no raw corpus sign sequences).

Usage:
    python3 -I scripts/x7_structural_fit_audit.py \
        --v06 <path/to/v06_lines> \
        --lipi <path/to/inscriptions.csv> \
        --sumerian data/ur3_gdl_sequences.json.gz \
        --out data/x7_audit_summary.json
"""
import argparse
import collections
import csv
import glob
import gzip
import json
import os
import random
import re
import statistics
import sys
from functools import lru_cache
from pathlib import Path

NUMSIGN = {
    "032": 2, "033": 3, "031": 1, "001": 1, "003": 3, "017": 7,
    "004": 4, "055": 12, "005": 5, "013": 3, "016": 6,
}
NUMW = {1: "oru", 2: "iru", 3: "mū", 4: "nāl", 5: "ai", 6: "aṟu", 7: "ēḻu", 12: "pattu"}
MAP1 = {"iyaṉ": ["aṉ"], "aiyaṉ": ["aṉ"], "yaṉ": ["aṉ"], "iyar": ["ar"], "yar": ["ar"], "aṉār": ["aṉ", "ār"]}


def global_shuffle(texts, seed):
    rng = random.Random(seed)
    out = [list(t) for t in texts]
    coords = [(i, j) for i, t in enumerate(out) for j in range(len(t))]
    toks = [out[i][j] for i, j in coords]
    rng.shuffle(toks)
    for (i, j), x in zip(coords, toks):
        out[i][j] = x
    return out


def pos_shuffle(texts, seed):
    rng = random.Random(seed)
    out = [list(t) for t in texts]
    buckets = {"I": [], "M": [], "F": []}
    for i, t in enumerate(out):
        L = len(t)
        for j in range(L):
            b = "I" if j == 0 else ("F" if j == L - 1 else "M")
            buckets[b].append((i, j))
    for coords in buckets.values():
        toks = [out[i][j] for i, j in coords]
        rng.shuffle(toks)
        for (i, j), x in zip(coords, toks):
            out[i][j] = x
    return out


def summarize_x7_exact(signs, target_run, null_runs, swap_map, cnt_map):
    """Matches Raj's X7/analyze.py ranking and status thresholds exactly."""
    G = {}
    for s in signs:
        d = target_run[s]
        cl = [w for w in d["T"] if all(s in f and w in f[s]["T"] for f in null_runs)]
        G[s] = {w: d["T"][w] - statistics.mean(f[s]["T"][w] for f in null_runs) for w in cl}

    def pct(g, x, excl=()):
        base = [w for w in g if w not in excl or w == x]
        return (1 + sum(1 for w in base if g[w] > g[x] and w != x)) / len(base)

    O, W = [], []
    for s in signs:
        own = target_run[s]["reading"]
        sw = [x for x in swap_map[s] if x in G[s]]
        O.append(pct(G[s], own, set(sw)))
        W.extend(pct(G[s], x, set(sw)) for x in sw)

    groups = collections.defaultdict(list)
    for s in signs:
        groups[target_run[s]["reading"]].append(s)

    counts = collections.Counter()
    pass_1 = pass_75 = 0
    for w, ss in groups.items():
        excl = set(x for s in ss for x in swap_map[s]) - {w}
        cand = None
        for s in ss:
            c = {x for x in G[s] if x not in excl}
            cand = c if cand is None else cand & c
        g = {x: sum(G[s][x] for s in ss) for x in cand}
        p = pct(g, w)
        cnt = cnt_map.get(w, 0)
        if p <= 0.01:
            pass_1 += 1
        if p <= 0.075:
            pass_75 += 1
        st = "cannot judge" if cnt < 5 else ("strong" if p <= 0.01 else ("line" if p <= 0.075 else "no line"))
        counts[st] += 1

    return {
        "n_signs": len(signs),
        "signs_le_1pct": round(100 * sum(p <= 0.01 for p in O) / len(O), 1),
        "signs_le_7p5pct": round(100 * sum(p <= 0.075 for p in O) / len(O), 1),
        "swapped_le_7p5pct": round(100 * sum(p <= 0.075 for p in W) / len(W), 1),
        "n_words": len(groups),
        "words_strong": counts["strong"],
        "words_line": counts["line"],
        "words_no_line": counts["no line"],
        "words_cannot_judge": counts["cannot judge"],
        "words_all_le_1pct": pass_1,
        "words_all_le_7p5pct": pass_75,
    }


def main():
    ap = argparse.ArgumentParser(description="Audit Raj 2026 §8.3 Structural Fit (X6/X7).")
    ap.add_argument("--v06", type=Path, required=True, help="Path to statistics/v06_lines directory")
    ap.add_argument("--lipi", type=Path, required=True, help="Path to pinned lipi inscriptions.csv")
    ap.add_argument("--sumerian", type=Path, required=True, help="Path to data/ur3_gdl_sequences.json.gz")
    ap.add_argument("--out", type=Path, default=None, help="Optional JSON output path")
    args = ap.parse_args()

    v06 = args.v06
    sys.path.insert(0, str(v06 / "scorer" / "code" / "sim"))
    sys.path.insert(0, str(v06 / "scorer" / "code" / "fair"))
    import decoder
    import nphon

    fixed = {s: NUMW[v] for s, v in NUMSIGN.items()}
    sc_in = v06 / "scorer" / "inputs" / "scratchpad"
    ind_in = v06 / "scorer" / "inputs" / "indus"

    info, loans = {}, {"tiru", "aiyaṉ"}
    for x in map(json.loads, open(sc_in / "morphemes.jsonl", encoding="utf-8")):
        if x.get("category") == "sanskrit_loan":
            loans.add(nphon.norm(x["m"]))
        info[nphon.norm(x["m"])] = x

    def clean(ms):
        ms = [nphon.norm(m) for m in ms if m]
        ms = [m for i, m in enumerate(ms) if m and not (m in loans and not (m == "aiyaṉ" and i > 0))]
        out = []
        for i, m in enumerate(ms):
            out.extend(MAP1[m] if (i > 0 and m in MAP1) else [m])
        return out

    named = []
    for n in map(json.loads, open(sc_in / "names_model_clean.jsonl", encoding="utf-8")):
        ms = clean(n["morphemes"])
        if ms:
            named.append((ms, n.get("weight", 1)))
    pn = json.loads((ind_in / "pn_clean.json").read_text(encoding="utf-8"))
    for g in ("occ", "sangam_kuti", "places", "cmp"):
        for n in pn[g]:
            ms = clean(n["morphemes"])
            if not ms:
                continue
            named.append((ms, n["weight"]))
            for i, m in enumerate(ms):
                if m in info:
                    continue
                cat = n.get("cat") or (
                    "place_word" if g == "places" and i == len(ms) - 1 else
                    "grammar_suffix" if g == "occ" and i > 0 else
                    "artefact" if g == "occ" else
                    "deity" if g == "deities" else
                    "place_name" if g in ("places", "sangam_kuti") else "other"
                )
                info[m] = {"category": cat, "stability": 2}
    info["aṉ"] = info.get("aṉ") or {"category": "grammar_suffix", "stability": 3}
    info["ar"] = info.get("ar") or {"category": "grammar_suffix", "stability": 3}

    def scramble(nms, seed):
        pm = [m for n, _ in nms for m in n]
        r = random.Random(seed)
        r.shuffle(pm)
        it = iter(pm)
        return [([next(it) for _ in n], w) for n, w in nms]

    def mk_model(nms):
        nm = decoder.NameModel(nms, info)
        nm.breaks = True
        nm.break_p = 0.3
        nm.lp = lru_cache(maxsize=None)(nm.logp)
        return nm

    M0 = mk_model(named)
    BASE = [mk_model(scramble(named, 6000 + i)) for i in range(8)]
    voc = collections.Counter(m for n, _ in named for m in n)
    pool = [m for m, c in voc.items() if c >= 3 and len(m) >= 2 and m not in fixed.values()]

    @lru_cache(maxsize=None)
    def delta_lp(a, b):
        return M0.lp(a, b) - statistics.mean(m.lp(a, b) for m in BASE)

    rows = list(csv.DictReader(open(args.lipi, encoding="utf-8")))
    seen_s, S = set(), []
    for r in rows:
        t = r["text"].strip()
        ss = [s for s in re.findall(r"\d{3}", t) if s != "999"]
        if not ss or any(c in t for c in "[]/") or r["dir."] not in ("R/L", "L/R") or "000" in ss or len(ss) < 2 or not r["type"].startswith("SEAL") or tuple(ss) in seen_s:
            continue
        seen_s.add(tuple(ss))
        S.append(ss[::-1])
    seen_all = {tuple(t) for t in S}
    tabs = []
    for r in rows:
        t = r["text"].strip()
        ss = [x for x in re.findall(r"\d{3}", t) if x != "999"]
        if not ss or any(c in t for c in "[]/") or r["dir."] not in ("R/L", "L/R") or "000" in ss or len(ss) < 2 or not r["type"].startswith("TAB"):
            continue
        k = tuple(ss[::-1])
        if k in seen_all:
            continue
        seen_all.add(k)
        tabs.append(list(k))
    S_real = list(S) + tabs

    CUR = json.loads((v06 / "X4b" / "current_v05.json").read_text(encoding="utf-8"))
    CAND = json.loads((v06 / "X4b" / "cand_v05.json").read_text(encoding="utf-8"))
    SW = json.loads((v06 / "X6" / "swaps_x6_real.json").read_text(encoding="utf-8"))
    SWAP, CNT = SW["swap"], SW["count"]

    def load_dep(tag):
        return {
            os.path.basename(f)[:-5]: json.loads(Path(f).read_text(encoding="utf-8"))
            for f in glob.glob(str(v06 / "scored_runs" / tag / "[0-9]*.json"))
        }

    dep_real = load_dep("x6_real")
    dep_full = [load_dep(f"x6_full_{9700 + k}") for k in range(20)]
    signs = [s for s in sorted(dep_real) if s in SWAP and dep_real[s]["reading"] in dep_real[s]["T"] and all(s in f for f in dep_full)]

    def score_corpus_exact(texts, use_ctx=True):
        allseals = [[x if (x in CUR or x in fixed or x in CAND) else "GAP" for x in t] for t in texts]
        out = {}
        for s in signs:
            CTX = {k: v.split() for k, v in CUR.items() if k != s and all(tok in voc for tok in v.split())} if use_ctx else {}
            left_c, right_c, double_n = collections.Counter(), collections.Counter(), 0
            n_fs = 0
            for t in allseals:
                if s not in t:
                    continue
                n_fs += 1
                sq = ["<s>"]
                for x in t:
                    if x == s:
                        sq.append(None)
                    elif x in CTX:
                        sq.extend(CTX[x])
                    elif x in fixed:
                        sq.append(fixed[x])
                    else:
                        sq.append("GAP")
                sq.append("</s>")
                for a, b in zip(sq, sq[1:]):
                    if a is None and b is None:
                        double_n += 1
                    elif b is None:
                        left_c[a] += 1
                    elif a is None:
                        right_c[b] += 1
            own = CUR.get(s, "").replace(" ", "")
            other = {w for k, v in CUR.items() if k != s for w in v.split()}
            cands = [m for m in pool if m not in other]
            for w in CUR.get(s, "").split() + [own] + SWAP.get(s, []):
                if w in voc and w not in cands:
                    cands.append(w)
            cs = [w for w in cands if w in voc]

            def eval_w(w):
                tot = sum(cnt * delta_lp(a, w) for a, cnt in left_c.items()) + sum(cnt * delta_lp(w, b) for b, cnt in right_c.items())
                if double_n:
                    tot += double_n * delta_lp(w, w)
                return tot

            z0 = eval_w("GAP")
            out[s] = {"reading": CUR.get(s), "n": n_fs, "T": {w: round(eval_w(w) - z0, 1) for w in cs}}
        return out

    repro_real = score_corpus_exact(S_real, use_ctx=True)
    max_diff, n_scores = 0.0, 0
    for s in signs:
        for w, v in dep_real[s]["T"].items():
            max_diff = max(max_diff, abs(repro_real[s]["T"][w] - v))
            n_scores += 1
    assert max_diff == 0.0, f"Mismatch vs deposited x6_real: {max_diff}"
    print(f"Verified exact reproduction of x6_real: {n_scores:,} (sign, word) scores, max |diff| = {max_diff:.6f}", flush=True)

    # Part A: Exact X7 decomposition (20 seeds 9700..9719)
    pos_runs = [score_corpus_exact(pos_shuffle(S_real, 9700 + k), use_ctx=True) for k in range(20)]
    gap_real = score_corpus_exact(S_real, use_ctx=False)
    gap_full = [score_corpus_exact(global_shuffle(S_real, 9700 + k), use_ctx=False) for k in range(20)]
    S_rev = [t[::-1] for t in S_real]
    rev_real = score_corpus_exact(S_rev, use_ctx=True)

    decomp = {
        "headline_real_vs_global20": summarize_x7_exact(signs, dep_real, dep_full, SWAP, CNT),
        "zero_neighbors_gap_vs_global20": summarize_x7_exact(signs, gap_real, gap_full, SWAP, CNT),
        "collocations_only_real_vs_posshuf20": summarize_x7_exact(signs, repro_real, pos_runs, SWAP, CNT),
        "backwards_fixed_cur_vs_global20": summarize_x7_exact(signs, rev_real, dep_full, SWAP, CNT),
    }
    pos_strongs, pos_lines = [], []
    for k in range(20):
        rk = summarize_x7_exact(signs, pos_runs[k], dep_full, SWAP, CNT)
        pos_strongs.append(rk["words_strong"])
        pos_lines.append(rk["words_strong"] + rk["words_line"])
    decomp["fake_collocations_posshuf20_vs_global20"] = {
        "words_strong_mean": round(statistics.mean(pos_strongs), 1),
        "words_strong_sd": round(statistics.stdev(pos_strongs), 1),
        "words_strong_plus_line_mean": round(statistics.mean(pos_lines), 1),
        "words_strong_plus_line_sd": round(statistics.stdev(pos_lines), 1),
    }

    tot_raj = sum(repro_real[s]["T"][dep_real[s]["reading"]] - statistics.mean(f[s]["T"][dep_real[s]["reading"]] for f in dep_full) for s in signs)
    tot_pos = sum(statistics.mean(f[s]["T"][dep_real[s]["reading"]] for f in pos_runs) - statistics.mean(f[s]["T"][dep_real[s]["reading"]] for f in dep_full) for s in signs)
    tot_gap = sum(gap_real[s]["T"][dep_real[s]["reading"]] - statistics.mean(f[s]["T"][dep_real[s]["reading"]] for f in gap_full) for s in signs)
    decomp["own_gain_totals"] = {
        "raj_total": round(tot_raj, 1),
        "pure_imf_position": round(tot_pos, 1),
        "pure_imf_pct": round(100 * tot_pos / tot_raj, 1),
        "zero_neighbors_gap": round(tot_gap, 1),
        "zero_neighbors_pct": round(100 * tot_gap / tot_raj, 1),
        "residual_collocations": round(tot_raj - tot_pos, 1),
        "residual_collocations_pct": round(100 * (tot_raj - tot_pos) / tot_raj, 1),
    }
    for k, v in decomp.items():
        print(f"  {k}: {v}", flush=True)

    # Part B: Circularity controls on Backwards Indus and Ur III Sumerian
    raj_words = sorted({CUR[s] for s in signs if " " not in CUR[s] and CUR[s] in voc})
    sdata = json.loads(gzip.open(args.sumerian, "rt", encoding="utf-8").read())
    raw_ur3 = [seq for tid in sorted(sdata["texts"]) for seq in [sdata["texts"][tid]] if len(seq) >= 2]
    random.Random(20261130).shuffle(raw_ur3)
    ur3_sliced, idx = [], 0
    for t in S_real:
        L = len(t)
        while len(raw_ur3[idx]) < L:
            idx += 1
        ur3_sliced.append(raw_ur3[idx][-L:])
        idx += 1
    ur3_freq = collections.Counter(x for t in ur3_sliced for x in t)
    ind_freq = collections.Counter(x for t in S_real for x in t if x in set(signs))
    ind_ranked = sorted(signs, key=lambda s: (-ind_freq[s], s))
    ur3_map = dict(zip([x for x, _ in ur3_freq.most_common(len(ind_ranked))], ind_ranked))
    S_ur3 = [[ur3_map.get(x, "GAP") for x in t] for t in ur3_sliced]

    def greedy_fit_cur(texts, cand_per_sign, sweeps=2):
        occ = collections.Counter(x for t in texts for x in t)
        order = sorted(signs, key=lambda s: -occ[s])
        cur, used = {}, set()
        for _ in range(sweeps):
            for s in order:
                old = cur.pop(s, None)
                if old:
                    used.discard(old)
                left_c, right_c, double_n = collections.Counter(), collections.Counter(), 0
                for t in texts:
                    if s not in t:
                        continue
                    sq = ["<s>"] + [None if x == s else (cur[x] if x in cur else (fixed[x] if x in fixed else "GAP")) for x in t] + ["</s>"]
                    for a, b in zip(sq, sq[1:]):
                        if a is None and b is None:
                            double_n += 1
                        elif b is None:
                            left_c[a] += 1
                        elif a is None:
                            right_c[b] += 1

                def eval_w(w):
                    tot = sum(cnt * delta_lp(a, w) for a, cnt in left_c.items()) + sum(cnt * delta_lp(w, b) for b, cnt in right_c.items())
                    if double_n:
                        tot += double_n * delta_lp(w, w)
                    return tot

                best_v, best_w = eval_w("GAP"), None
                for w in cand_per_sign[s]:
                    if w in used:
                        continue
                    v = eval_w(w)
                    if v > best_v:
                        best_v, best_w = v, w
                if best_w:
                    cur[s] = best_w
                    used.add(best_w)
        return cur

    def eval_circularity_arm(texts, cur_map, n_shuf=10):
        active = [s for s in signs if s in cur_map and cur_map[s] in voc and any(s in t for t in texts)]

        def score_one(txts):
            out = {}
            for s in active:
                left_c, right_c, double_n = collections.Counter(), collections.Counter(), 0
                for t in txts:
                    if s not in t:
                        continue
                    sq = ["<s>"] + [None if x == s else (cur_map[x] if x in cur_map else (fixed[x] if x in fixed else "GAP")) for x in t] + ["</s>"]
                    for a, b in zip(sq, sq[1:]):
                        if a is None and b is None:
                            double_n += 1
                        elif b is None:
                            left_c[a] += 1
                        elif a is None:
                            right_c[b] += 1
                other = {cur_map[k] for k in active if k != s}
                cs = [m for m in pool if m not in other]
                if cur_map[s] not in cs:
                    cs.append(cur_map[s])

                def eval_w(w):
                    tot = sum(cnt * delta_lp(a, w) for a, cnt in left_c.items()) + sum(cnt * delta_lp(w, b) for b, cnt in right_c.items())
                    if double_n:
                        tot += double_n * delta_lp(w, w)
                    return tot

                z0 = eval_w("GAP")
                out[s] = {w: eval_w(w) - z0 for w in cs}
            return out

        real_T = score_one(texts)
        glob_Ts = [score_one(global_shuffle(texts, 9700 + k)) for k in range(n_shuf)]
        pos_Ts = [score_one(pos_shuffle(texts, 9700 + k)) for k in range(n_shuf)]

        def stats_vs(null_Ts):
            pcts = []
            for s in active:
                own = cur_map[s]
                g = {w: real_T[s][w] - statistics.mean(f[s][w] for f in null_Ts) for w in real_T[s]}
                pcts.append((1 + sum(1 for w in g if g[w] > g[own] and w != own)) / len(g))
            return {
                "le_1pct": round(100 * sum(p <= 0.01 for p in pcts) / len(pcts), 1),
                "le_7p5pct": round(100 * sum(p <= 0.075 for p in pcts) / len(pcts), 1),
                "n_le_1pct": sum(p <= 0.01 for p in pcts),
                "n_le_7p5pct": sum(p <= 0.075 for p in pcts),
            }

        return {"n_active_signs": len(active), "vs_global": stats_vs(glob_Ts), "vs_posshuf": stats_vs(pos_Ts)}

    cand_raj91 = {s: raj_words for s in signs}
    rng3 = random.Random(4242)
    top300 = [m for m, _ in voc.most_common(350) if m in set(pool)][:300]
    cand_rand3 = {s: rng3.sample(top300, 3) for s in signs}

    h_idx = list(range(len(S_real)))
    random.Random(800).shuffle(h_idx)
    half = len(h_idx) // 2

    circ = {
        "reference_raj_cur_real_indus": eval_circularity_arm(S_real, {s: CUR[s] for s in signs}),
        "backwards_indus_greedy_raj91": eval_circularity_arm(S_rev, greedy_fit_cur(S_rev, cand_raj91)),
        "ur3_sumerian_greedy_raj91": eval_circularity_arm(S_ur3, greedy_fit_cur(S_ur3, cand_raj91)),
        "real_indus_greedy_3rand": eval_circularity_arm(S_real, greedy_fit_cur(S_real, cand_rand3)),
        "ur3_sumerian_greedy_3rand": eval_circularity_arm(S_ur3, greedy_fit_cur(S_ur3, cand_rand3)),
        "ur3_sumerian_heldout_50_50": eval_circularity_arm(
            [S_ur3[i] for i in h_idx[half:]],
            greedy_fit_cur([S_ur3[i] for i in h_idx[:half]], cand_raj91),
        ),
        "backwards_indus_heldout_50_50": eval_circularity_arm(
            [S_rev[i] for i in h_idx[half:]],
            greedy_fit_cur([S_rev[i] for i in h_idx[:half]], cand_raj91),
        ),
    }
    print("\n=== X7 CIRCULARITY CONTROLS (n_shuf=10) ===", flush=True)
    for k, v in circ.items():
        print(f"  {k:<34} n={v['n_active_signs']:3d} | glob={v['vs_global']} | pos={v['vs_posshuf']}", flush=True)

    # Part C: Audit picture-line support (p=0 vs p=1) in Raj's own X7/groups.json
    pic_audit = {}
    groups_path = v06 / "X7" / "groups.json"
    if groups_path.is_file():
        grows = json.loads(groups_path.read_text(encoding="utf-8"))
        judged = [r for r in grows if r.get("st") in ("strong", "line", "no line")]
        p0 = [r for r in judged if r.get("p") == 0]
        p1 = [r for r in judged if r.get("p") == 1]
        p0_strong = [r["w"] for r in p0 if r["st"] == "strong"]
        p1_strong = [r["w"] for r in p1 if r["st"] == "strong"]
        p0_pass = sum(1 for r in p0 if r["st"] in ("strong", "line"))
        p1_pass = sum(1 for r in p1 if r["st"] in ("strong", "line"))
        pic_audit = {
            "total_rows": len(grows),
            "judged_words": len(judged),
            "strong_total": len(p0_strong) + len(p1_strong),
            "strong_no_picture_p0": len(p0_strong),
            "strong_no_picture_pct": round(100 * len(p0_strong) / (len(p0_strong) + len(p1_strong)), 1),
            "strong_with_picture_p1": len(p1_strong),
            "p0_judged": len(p0),
            "p0_strong_rate_pct": round(100 * len(p0_strong) / len(p0), 1),
            "p0_strong_plus_line_rate_pct": round(100 * p0_pass / len(p0), 1),
            "p1_judged": len(p1),
            "p1_strong_rate_pct": round(100 * len(p1_strong) / len(p1), 1),
            "p1_strong_plus_line_rate_pct": round(100 * p1_pass / len(p1), 1),
            "strong_rate_ratio_p0_over_p1": round((len(p0_strong) / len(p0)) / (len(p1_strong) / len(p1)), 2),
            "x7_control_words_p_flags": {
                r["w"]: r["p"] for r in grows if r["w"] in ("valai", "kuṭa", "kaṭal")
            },
        }
        print("\n=== X7 PICTURE-LINE AUDIT (X7/groups.json: p=0 vs p=1) ===", flush=True)
        print(f"  Strong (<=1%) words: {len(p0_strong)}/{len(p0_strong)+len(p1_strong)} ({pic_audit['strong_no_picture_pct']}%) have p=0 (no picture support)", flush=True)
        print(f"  Judged p=0 (n={len(p0)}): strong={pic_audit['p0_strong_rate_pct']}%, strong+line={pic_audit['p0_strong_plus_line_rate_pct']}%", flush=True)
        print(f"  Judged p=1 (n={len(p1)}): strong={pic_audit['p1_strong_rate_pct']}%, strong+line={pic_audit['p1_strong_plus_line_rate_pct']}% (ratio={pic_audit['strong_rate_ratio_p0_over_p1']}x)", flush=True)

    summary = {
        "meta": {
            "seals": len(S),
            "tablets": len(tabs),
            "total_texts": len(S_real),
            "pool_size": len(pool),
            "active_x7_signs": len(signs),
            "x6_real_scores_checked": n_scores,
            "x6_real_max_abs_diff": max_diff,
        },
        "decomposition": decomp,
        "circularity_controls": circ,
        "picture_line_audit": pic_audit,
    }
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\nWrote X7 audit summary to {args.out}", flush=True)


if __name__ == "__main__":
    main()
