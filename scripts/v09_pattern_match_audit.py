#!/usr/bin/env python3
"""Independent replication & negative-control audit of Raj (2026) v0.9.1 Pattern Match Test.

Targets Zenodo DOI 10.5281/zenodo.24811580 (`tests_archive.zip` -> `pattern_match_test/`).
Python 3.9+ standard library only.

Reproduces all 6 deposited v0.9.1 language means to 0.0 absolute difference, then runs:
  1. Nine negative-control & ablation arms on the 951 Indus seals (20 shuffles x 10 seeds each):
     - baseline_v09 (exact reproduction + boundary/internal bigram split)
     - reversed_seals (with and without hardcoded NUMSIGN)
     - numsign_only (0 picture signs decoded)
     - no_numsign
     - no_cats_keep_numsign / no_cats_no_numsign (testing decoder.py l2=0.40 category weights)
     - exact_pun0_no_numsign / exact_pun0_no_cats_no_numsign
  2. External known-script positive/negative control on ORACC Ur III Sumerian tablets
     (head N=592 and tail N=576 length-matched slices, no NUMSIGN, 20 shuffles x 10 seeds).
  3. Input-hygiene diagnostics: nphon.phonemes() silent character-drop counts, NUMSIGN coverage,
     and grammar_suffix / place_word positional polarity across all 6 deposited lists.

Usage:
    python3 scripts/v09_pattern_match_audit.py \
        --pmt work/tests_archive_v09/pattern_match_test \
        --lipi work/inscriptions.csv \
        --sumerian data/ur3_gdl_sequences.json.gz \
        --out work/v09_pattern_match_summary.reproduced.json
"""
import argparse
import collections
import csv
import gzip
import json
import os
import random
import re
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

LANGS = ["old_tamil", "old_japanese", "finnish", "akkadian", "sumerian", "vedic_sanskrit"]
NUMSIGN = {
    "032": 2, "033": 3, "031": 1, "001": 1, "003": 3, "017": 7,
    "004": 4, "055": 12, "005": 5, "013": 3, "016": 6,
}


def load_indus_raw(lipi_path: Path):
    rows = list(csv.DictReader(lipi_path.open(encoding="utf-8")))
    seen = set()
    raw_s = []
    for r in rows:
        t = r["text"].strip()
        ss = [s for s in re.findall(r"\d{3}", t) if s != "999"]
        if (
            not ss
            or ("[" in t or "]" in t or "/" in t)
            or r["dir."] not in ("R/L", "L/R")
            or "000" in ss
            or len(ss) < 2
            or not r["type"].startswith("SEAL")
            or tuple(ss) in seen
        ):
            continue
        seen.add(tuple(ss))
        raw_s.append(ss[::-1])
    return raw_s


def parse_deposited_summary(pmt_dir: Path):
    summary_path = pmt_dir / "outputs" / "summary.txt"
    out = {}
    for line in summary_path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) >= 7 and parts[0] in LANGS and parts[-2] == "of":
            out[parts[0]] = {"mean": float(parts[1]), "pos": int(parts[-3])}
    return out


def load_lang_base(pmt_dir: Path, lang: str, nphon):
    cfg_path = pmt_dir / "configs" / f"{lang}__deal_00.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    cfg_dir = cfg_path.parent

    def p_of(k):
        return cfg_dir / cfg[k]

    def jl(p):
        return [json.loads(line) for line in Path(p).open(encoding="utf-8") if line.strip()]

    numw = {int(k): v for k, v in cfg["number_words"].items()}
    info = {}
    loans = set(cfg.get("drop_parts", []))
    for x in jl(p_of("parts")):
        if x.get("category") == cfg.get("loan_category", "sanskrit_loan"):
            loans.add(nphon.norm(x["m"]))
        info[nphon.norm(x["m"])] = x
    keep_noninitial = set(cfg.get("keep_noninitial", []))

    def clean(ms):
        ms = [nphon.norm(m) for m in ms if m]
        return [
            m for i, m in enumerate(ms)
            if m and not (m in loans and not (m in keep_noninitial and i > 0))
        ]

    named = []
    for n in jl(p_of("names")):
        ms = clean(n["morphemes"])
        if ms:
            w = n.get("weight", 1) if cfg.get("weights", "stored") == "stored" else 1
            named.append((ms, w))

    deals = []
    for k in range(20):
        wpath = pmt_dir / "lists" / lang / "deals" / f"words_deal_{k:02d}.json"
        pw = collections.defaultdict(set)
        for s, d in json.loads(wpath.read_text(encoding="utf-8")).items():
            for ws in d.values():
                pw[s] |= {nphon.norm(w) for w in ws}
        for s in NUMSIGN:
            pw.pop(s, None)
        deals.append(pw)
    return cfg, numw, info, named, deals


def scramble(names, seed):
    pool = [m for n, _ in names for m in n]
    r = random.Random(seed)
    r.shuffle(pool)
    it = iter(pool)
    return [([next(it) for _ in n], w) for n, w in names]


def make_model(nms, info, decoder):
    nm = decoder.NameModel(nms, info)
    nm.breaks = True
    nm.break_p = 0.3
    nm.lp = lru_cache(maxsize=None)(nm.logp)
    return nm


def _run_indus_worker(args):
    pmt_str, lipi_str, lang, arm_name, kw = args
    pmt_dir = Path(pmt_str)
    sys.path.insert(0, str(pmt_dir / "code"))
    import decoder, nphon  # noqa: E402

    pc_cached = lru_cache(maxsize=None)(nphon.pun_cost)
    raw_s = load_indus_raw(Path(lipi_str))
    cfg, numw, info, named, deals = load_lang_base(pmt_dir, lang, nphon)

    reverse_seals = kw.get("reverse_seals", False)
    no_numsign = kw.get("no_numsign", False)
    numsign_only = kw.get("numsign_only", False)
    no_cats = kw.get("no_cats", False)
    punmax_override = kw.get("punmax_override", None)

    seqs = [t[::-1] for t in raw_s] if reverse_seals else raw_s
    fixed = {} if no_numsign else {s: numw[v] for s, v in NUMSIGN.items()}
    use_info = {} if no_cats else info

    top = set(deals[0]) | set(NUMSIGN)
    corpus = [[x if x in top else "GAP" for x in t] for t in seqs]
    seals = [t for t in corpus if t.count("GAP") <= 1 and len(t) - t.count("GAP") >= 2]
    signs = sorted(s for s in deals[0] if any(s in t for t in seals))

    def slots_of(sl):
        sl_ = collections.defaultdict(collections.Counter)
        for t in sl:
            seq = ["<s>"] + t + ["</s>"]
            for j in range(len(seq) - 1):
                a, b = seq[j], seq[j + 1]
                for s in {a, b} & set(signs):
                    sl_[s][(a, b)] += 1
        return sl_

    seed_cache = {}
    for seed in range(10):
        si = list(range(len(seals)))
        random.Random(800 + seed).shuffle(si)
        s1 = [seals[i] for i in si[: len(si) // 2]]
        s2 = [seals[i] for i in si[len(si) // 2 :]]
        sl1 = slots_of(s1)
        nocc = collections.Counter(x for t in s1 for x in t)
        order_signs = sorted(signs, key=lambda s: -nocc[s])
        for mode in ("real", "null"):
            full = scramble(named, 7000 + seed) if mode == "null" else named
            idx = list(range(len(full)))
            random.Random(500 + seed).shuffle(idx)
            a_split = [full[i] for i in idx[: len(idx) // 2]]
            b_split = [full[i] for i in idx[len(idx) // 2 :]]
            ma = [make_model(a_split, use_info, decoder)] + [
                make_model(scramble(a_split, 3000 + i), use_info, decoder) for i in range(8)
            ]
            mb = [make_model(b_split, use_info, decoder)] + [
                make_model(scramble(b_split, 4000 + i), use_info, decoder) for i in range(8)
            ]
            voc = collections.Counter(m for n, _ in full for m in n)
            celems = sorted(m for m, c in voc.items() if len(m) >= 2 and c >= 2 and m not in fixed.values())
            seed_cache[(seed, mode)] = (s1, s2, sl1, order_signs, ma, mb, celems, set(celems))

    punmax = float(cfg.get("punmax", 0.5)) if punmax_override is None else float(punmax_override)

    def val(x, a):
        return a.get(x) or fixed.get(x) or ("GAP" if x not in ("<s>", "</s>") else x)

    deal_diffs, deal_bnd, deal_int, deal_opts = [], [], [], []
    deals_to_run = range(1) if numsign_only else range(20)
    for k in deals_to_run:
        pw = deals[k]
        s_diffs, s_bnd, s_int = [], [], []
        opts_recorded = False
        for seed in range(10):
            vals = {}
            for mode in ("real", "null"):
                s1, s2, sl1, order_signs, ma, mb, celems, eset = seed_cache[(seed, mode)]
                a = {s: "GAP" for s in signs}
                if not numsign_only:
                    pic = {}
                    for s in signs:
                        c = set()
                        for w in pw[s]:
                            if w in eset:
                                c.add(w)
                            if punmax > 0:
                                for m in celems:
                                    if abs(len(m) - len(w)) <= 3 and m[:1] == w[:1] and pc_cached(m, w) <= punmax:
                                        c.add(m)
                        pic[s] = sorted(c)
                    if not opts_recorded:
                        deal_opts.append(statistics.mean(len(v) for v in pic.values()))
                        opts_recorded = True
                    for _ in range(2):
                        for s in order_signs:
                            used = {v for kk, v in a.items() if kk != s and v != "GAP"}
                            best, bm = 0.0, "GAP"
                            for m in pic.get(s, []):
                                if m in used:
                                    continue
                                pairs = []
                                for (l, r), n in sl1[s].items():
                                    l1 = m if l == s else val(l, a)
                                    r1 = m if r == s else val(r, a)
                                    l0 = "GAP" if l == s else val(l, a)
                                    r0 = "GAP" if r == s else val(r, a)
                                    pairs.append((n, l1, r1, l0, r0))
                                out = [
                                    sum(n * (mm.lp(l1, r1) - mm.lp(l0, r0)) for n, l1, r1, l0, r0 in pairs)
                                    for mm in ma
                                ]
                                g = out[0] - statistics.mean(out[1:])
                                if g > best:
                                    best, bm = g, m
                            a[s] = bm
                tot = bnd = intl = 0.0
                for t in s2:
                    seq = ["<s>"] + [val(x, a) for x in t] + ["</s>"]
                    v = [sum(mm.lp(p, q) for p, q in zip(seq, seq[1:])) for mm in mb]
                    vb = [sum(mm.lp(p, q) for p, q in zip(seq, seq[1:]) if p == "<s>" or q == "</s>") for mm in mb]
                    vi = [sum(mm.lp(p, q) for p, q in zip(seq, seq[1:]) if p != "<s>" and q != "</s>") for mm in mb]
                    tot += v[0] - statistics.mean(v[1:])
                    bnd += vb[0] - statistics.mean(vb[1:])
                    intl += vi[0] - statistics.mean(vi[1:])
                vals[mode] = (tot, bnd, intl)
            s_diffs.append(vals["real"][0] - vals["null"][0])
            s_bnd.append(vals["real"][1] - vals["null"][1])
            s_int.append(vals["real"][2] - vals["null"][2])
        deal_diffs.append(statistics.mean(s_diffs))
        deal_bnd.append(statistics.mean(s_bnd))
        deal_int.append(statistics.mean(s_int))

    return lang, arm_name, {
        "mean": round(statistics.mean(deal_diffs), 1) + 0.0,
        "min": round(min(deal_diffs), 1) + 0.0,
        "max": round(max(deal_diffs), 1) + 0.0,
        "pos": sum(1 for x in deal_diffs if x > 0),
        "n_deals": len(deal_diffs),
        "bnd": round(statistics.mean(deal_bnd), 1) + 0.0,
        "int": round(statistics.mean(deal_int), 1) + 0.0,
        "pic_mean_opts": round(statistics.mean(deal_opts), 2) if deal_opts else 0.0,
    }


def build_ur3_corpus(pmt_dir: Path, lipi_path: Path, sumerian_gz: Path, mode: str, seed: int = 42):
    raw_s = load_indus_raw(lipi_path)
    w0 = json.loads((pmt_dir / "lists" / "old_tamil" / "deals" / "words_deal_00.json").read_text(encoding="utf-8"))
    pic_signs = sorted(s for s in w0 if s not in NUMSIGN)
    top_indus = set(pic_signs) | set(NUMSIGN)
    indus_seals = [
        t for t in [[x if x in top_indus else "GAP" for x in s] for s in raw_s]
        if t.count("GAP") <= 1 and len(t) - t.count("GAP") >= 2
    ]
    target_lens = [len(t) for t in indus_seals]
    indus_freq = collections.Counter(x for t in indus_seals for x in t if x in set(pic_signs))
    indus_top69 = [s for s, _ in indus_freq.most_common(69)]

    ur3 = json.loads(gzip.open(sumerian_gz, "rt", encoding="utf-8").read())["texts"]
    ur3_list = [v for _, v in sorted(ur3.items()) if len(v) >= 6]
    rng = random.Random(seed)
    rng.shuffle(ur3_list)

    slices = []
    seen_s = set()
    idx = 0
    for target_len in target_lens:
        while idx < len(ur3_list):
            t = ur3_list[idx]
            idx += 1
            if len(t) < target_len:
                continue
            sl = tuple(t[:target_len] if mode == "head" else t[-target_len:])
            if sl not in seen_s:
                seen_s.add(sl)
                slices.append(list(sl))
                break

    freq = collections.Counter(x for t in slices for x in t)
    top69 = [s for s, _ in freq.most_common(69)]
    smap = dict(zip(top69, indus_top69))
    mapped = [[smap.get(x, "GAP") for x in t] for t in slices]
    filtered = [t for t in mapped if t.count("GAP") <= 1 and len(t) - t.count("GAP") >= 2]
    return filtered


def _run_ur3_worker(args):
    pmt_str, seals, slice_name, lang = args
    pmt_dir = Path(pmt_str)
    sys.path.insert(0, str(pmt_dir / "code"))
    import decoder, nphon  # noqa: E402

    pc_cached = lru_cache(maxsize=None)(nphon.pun_cost)
    cfg, _, info, named, deals = load_lang_base(pmt_dir, lang, nphon)
    signs = sorted(s for s in deals[0] if any(s in t for t in seals))

    def slots_of(sl):
        sl_ = collections.defaultdict(collections.Counter)
        for t in sl:
            seq = ["<s>"] + t + ["</s>"]
            for j in range(len(seq) - 1):
                a, b = seq[j], seq[j + 1]
                for s in {a, b} & set(signs):
                    sl_[s][(a, b)] += 1
        return sl_

    seed_cache = {}
    for seed in range(10):
        si = list(range(len(seals)))
        random.Random(800 + seed).shuffle(si)
        s1 = [seals[i] for i in si[: len(si) // 2]]
        s2 = [seals[i] for i in si[len(si) // 2 :]]
        sl1 = slots_of(s1)
        nocc = collections.Counter(x for t in s1 for x in t)
        order_signs = sorted(signs, key=lambda s: -nocc[s])
        for mode in ("real", "null"):
            full = scramble(named, 7000 + seed) if mode == "null" else named
            idx = list(range(len(full)))
            random.Random(500 + seed).shuffle(idx)
            a_split = [full[i] for i in idx[: len(idx) // 2]]
            b_split = [full[i] for i in idx[len(idx) // 2 :]]
            ma = [make_model(a_split, info, decoder)] + [
                make_model(scramble(a_split, 3000 + i), info, decoder) for i in range(8)
            ]
            mb = [make_model(b_split, info, decoder)] + [
                make_model(scramble(b_split, 4000 + i), info, decoder) for i in range(8)
            ]
            voc = collections.Counter(m for n, _ in full for m in n)
            celems = sorted(m for m, c in voc.items() if len(m) >= 2 and c >= 2)
            seed_cache[(seed, mode)] = (s1, s2, sl1, order_signs, ma, mb, celems, set(celems))

    punmax = float(cfg.get("punmax", 0.5))

    def val(x, a):
        return a.get(x) or ("GAP" if x not in ("<s>", "</s>") else x)

    deal_diffs = []
    for k in range(20):
        pw = deals[k]
        s_diffs = []
        for seed in range(10):
            vals = {}
            for mode in ("real", "null"):
                s1, s2, sl1, order_signs, ma, mb, celems, eset = seed_cache[(seed, mode)]
                a = {s: "GAP" for s in signs}
                pic = {}
                for s in signs:
                    c = set()
                    for w in pw[s]:
                        if w in eset:
                            c.add(w)
                        for m in celems:
                            if abs(len(m) - len(w)) <= 3 and m[:1] == w[:1] and pc_cached(m, w) <= punmax:
                                c.add(m)
                    pic[s] = sorted(c)
                for _ in range(2):
                    for s in order_signs:
                        used = {v for kk, v in a.items() if kk != s and v != "GAP"}
                        best, bm = 0.0, "GAP"
                        for m in pic.get(s, []):
                            if m in used:
                                continue
                            pairs = []
                            for (l, r), n in sl1[s].items():
                                l1 = m if l == s else val(l, a)
                                r1 = m if r == s else val(r, a)
                                l0 = "GAP" if l == s else val(l, a)
                                r0 = "GAP" if r == s else val(r, a)
                                pairs.append((n, l1, r1, l0, r0))
                            out = [
                                sum(n * (mm.lp(l1, r1) - mm.lp(l0, r0)) for n, l1, r1, l0, r0 in pairs)
                                for mm in ma
                            ]
                            g = out[0] - statistics.mean(out[1:])
                            if g > best:
                                best, bm = g, m
                        a[s] = bm
                tot = 0.0
                for t in s2:
                    seq = ["<s>"] + [val(x, a) for x in t] + ["</s>"]
                    v = [sum(mm.lp(p, q) for p, q in zip(seq, seq[1:])) for mm in mb]
                    tot += v[0] - statistics.mean(v[1:])
                vals[mode] = tot
            s_diffs.append(vals["real"] - vals["null"])
        deal_diffs.append(statistics.mean(s_diffs))

    return slice_name, lang, {
        "mean": round(statistics.mean(deal_diffs), 1),
        "pos": sum(1 for x in deal_diffs if x > 0),
        "n_deals": len(deal_diffs),
    }


def run_input_diagnostics(pmt_dir: Path):
    sys.path.insert(0, str(pmt_dir / "code"))
    import nphon  # noqa: E402

    diag = {}
    for lang in LANGS:
        cfg = json.loads((pmt_dir / "configs" / f"{lang}__deal_00.json").read_text(encoding="utf-8"))
        names = [json.loads(l) for l in (pmt_dir / "lists" / lang / "names.jsonl").open(encoding="utf-8") if l.strip()]
        parts = [json.loads(l) for l in (pmt_dir / "lists" / lang / "parts.jsonl").open(encoding="utf-8") if l.strip()]
        p2c = {nphon.norm(p["m"]): p.get("category", "other") for p in parts}
        voc = collections.Counter(nphon.norm(m) for n in names for m in n["morphemes"])

        dropped = collections.Counter()
        total_chars = 0
        gs_pos = collections.Counter()
        pw_pos = collections.Counter()
        for n in names:
            ms = n["morphemes"]
            for m in ms:
                nm = nphon.norm(m)
                total_chars += len(nm)
                i = 0
                while i < len(nm):
                    for ph in nphon._PH:
                        if nm.startswith(ph, i):
                            i += len(ph)
                            break
                    else:
                        dropped[nm[i]] += 1
                        i += 1
            if len(ms) >= 2:
                for i, m in enumerate(ms):
                    pos = "I" if i == 0 else ("F" if i == len(ms) - 1 else "M")
                    c = p2c.get(nphon.norm(m), "other")
                    if c == "grammar_suffix":
                        gs_pos[pos] += 1
                    elif c == "place_word":
                        pw_pos[pos] += 1

        nw = cfg["number_words"]
        nw_present = sum(1 for v in nw.values() if voc.get(nphon.norm(v), 0) > 0)
        nw_tagged_number = sum(1 for v in nw.values() if p2c.get(nphon.norm(v)) == "number")
        diag[lang] = {
            "names": len(names),
            "nphon_dropped_chars": sum(dropped.values()),
            "nphon_total_chars": total_chars,
            "nphon_dropped_pct": round(100.0 * sum(dropped.values()) / max(1, total_chars), 1),
            "nphon_top_dropped": dropped.most_common(8),
            "numsign_words_present": nw_present,
            "numsign_words_tagged_number": nw_tagged_number,
            "numsign_words_total": len(nw),
            "grammar_suffix_pos": dict(gs_pos),
            "place_word_pos": dict(pw_pos),
        }
    return diag


def main():
    p = argparse.ArgumentParser(description="Audit Raj (2026) v0.9.1 Pattern Match Test.")
    p.add_argument("--pmt", type=Path, required=True, help="Path to extracted pattern_match_test/")
    p.add_argument("--lipi", type=Path, required=True, help="Path to pinned lipi inscriptions.csv")
    p.add_argument("--sumerian", type=Path, required=True, help="Path to ur3_gdl_sequences.json.gz")
    p.add_argument("--out", type=Path, required=True, help="Output JSON summary path")
    p.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 4))
    args = p.parse_args()

    t0 = time.time()
    deposited = parse_deposited_summary(args.pmt)
    print("Deposited v0.9.1 baseline means:", deposited)

    arms = [
        ("baseline_v09", {}),
        ("reversed_seals", {"reverse_seals": True}),
        ("reversed_seals_no_numsign", {"reverse_seals": True, "no_numsign": True}),
        ("numsign_only", {"numsign_only": True}),
        ("no_numsign", {"no_numsign": True}),
        ("no_cats_keep_numsign", {"no_cats": True}),
        ("no_cats_no_numsign", {"no_cats": True, "no_numsign": True}),
        ("exact_pun0_no_numsign", {"punmax_override": 0.0, "no_numsign": True}),
        ("exact_pun0_no_cats_no_numsign", {"punmax_override": 0.0, "no_cats": True, "no_numsign": True}),
    ]

    indus_tasks = [(str(args.pmt), str(args.lipi), lang, arm_name, kw) for arm_name, kw in arms for lang in LANGS]
    indus_results = collections.defaultdict(dict)
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for lang, arm_name, res in ex.map(_run_indus_worker, indus_tasks):
            indus_results[arm_name][lang] = res

    max_diff = 0.0
    for lang in LANGS:
        got = indus_results["baseline_v09"][lang]
        exp = deposited[lang]
        diff = abs(got["mean"] - exp["mean"])
        max_diff = max(max_diff, diff)
        assert diff <= 0.05 and got["pos"] == exp["pos"], f"Mismatch for {lang}: got {got}, expected {exp}"
    print(f"Verified exact v0.9.1 baseline reproduction across all 6 languages (max abs diff = {max_diff:.1f})")

    ur3_head = build_ur3_corpus(args.pmt, args.lipi, args.sumerian, "head", seed=42)
    ur3_tail = build_ur3_corpus(args.pmt, args.lipi, args.sumerian, "tail", seed=42)
    ur3_tasks = [
        (str(args.pmt), ur3_head, "ur3_sumerian_head_no_numsign", lang) for lang in LANGS
    ] + [
        (str(args.pmt), ur3_tail, "ur3_sumerian_tail_no_numsign", lang) for lang in LANGS
    ]
    ur3_results = {
        "ur3_sumerian_head_no_numsign": {"n_texts": len(ur3_head)},
        "ur3_sumerian_tail_no_numsign": {"n_texts": len(ur3_tail)},
    }
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for slice_name, lang, res in ex.map(_run_ur3_worker, ur3_tasks):
            ur3_results[slice_name][lang] = res

    diagnostics = run_input_diagnostics(args.pmt)
    tamil_base = indus_results["baseline_v09"]["old_tamil"]["mean"]
    tamil_clean = indus_results["exact_pun0_no_cats_no_numsign"]["old_tamil"]["mean"]
    drop_pct = round(100.0 * (tamil_base - tamil_clean) / tamil_base, 1)

    summary = {
        "provenance": {
            "target_paper": "Raj (2026), Indus Script Read as Early Dravidian, with AI Assistance, v0.9.1",
            "zenodo_doi": "10.5281/zenodo.24811580",
            "concept_doi": "10.5281/zenodo.23717285",
            "baseline_max_abs_diff": round(max_diff, 4),
            "deals": 20,
            "seeds_per_deal": 10,
        },
        "indus_arms": dict(indus_results),
        "clean_ablation_tamil_drop_pct": drop_pct,
        "ur3_sumerian": ur3_results,
        "input_diagnostics": diagnostics,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    short = lambda l: l.replace("old_", "").replace("vedic_", "")[:4]
    print(f"\n=== Indus v0.9.1 key arms ===")
    for arm_name, _ in arms:
        row = "  ".join(f"{short(l)}={indus_results[arm_name][l]['mean']:+6.1f}" for l in LANGS)
        print(f"  {arm_name:32s}: {row}")
    print(f"\n=== Ur III Sumerian (no NUMSIGN) ===")
    for sname in ("ur3_sumerian_head_no_numsign", "ur3_sumerian_tail_no_numsign"):
        d = ur3_results[sname]
        row = "  ".join(f"{short(l)}={d[l]['mean']:+5.1f}({d[l]['pos']}/20)" for l in LANGS)
        print(f"  {sname} (N={d['n_texts']}): {row}")
    print(f"\n=== nphon.phonemes() silent character drops (names.jsonl) ===")
    for l in LANGS:
        d = diagnostics[l]
        print(f"  {l:16s}: {d['nphon_dropped_chars']}/{d['nphon_total_chars']} ({d['nphon_dropped_pct']}%) | NUMSIGN {d['numsign_words_present']}/{d['numsign_words_total']} ({d['numsign_words_tagged_number']} tagged number)")
    print(f"\nWrote {args.out} in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
