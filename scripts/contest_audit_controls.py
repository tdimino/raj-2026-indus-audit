"""Extended audit controls for Raj 2026's language contest (REP-1, register M1).

di Mino & Claude (2026-11-29). Reproduces Raj's contest.py math exactly (verified 0.0 diff on
all 40 deposited REP-1 and 40 deposited REP-3 real/null headline files), then runs seven diagnostic suites:

  1. Baseline ablations: NUMSIGN-only (zero picture signs read), NO-NUMSIGN (fixed={}),
     backwards seals (reversed reading order), boundary vs internal bigram decomposition,
     and category-table ablation (info={}).
  2. Large-N picture and option-count controls: N=30 full picture derangements, N=20 random
     name-part subsets (no picture words), and N=20 Tamil PIC downsampled to Sanskrit's
     exact per-sign option counts (1.06/sign).
  3. Clean symmetrization: fixes the three confounds in contest_controls.py's unsplit_names()
     and separates 31 Sanskrit prefixes mislabeled as grammar_suffix in parts_sanskrit.jsonl.
  4. Third-language Bronze Age control (optional; requires local Monti 2017 JSONL, which is
     all-rights-reserved and not redistributed): 1,026 distinct clean Hurrian personal names
     under identical no-NUMSIGN and matched-option conditions.
  5. Non-Indus logographic negative control: Ur III Sumerian administrative texts from
     ORACC ePSD2 (data/ur3_gdl_sequences.json.gz or sumerian_control.json), length-matched
     to the 951 Indus seals (both opening ledger windows and closing colophon windows).

Prints and writes aggregate statistics only (no raw corpus sign sequences).

Usage:
    python3 -I contest_audit_controls.py --rep1 <REP-1 folder> --lipi <inscriptions.csv> \
        [--rep3 <REP-3 folder>] [--munda <X-MUNDA folder>] \
        [--sumerian data/ur3_gdl_sequences.json.gz] [--hurrian monti_2017.jsonl] \
        [--out work/audit_controls_summary.reproduced.json]
"""

import argparse
import collections
import csv
import gzip
import json
import random
import re
import statistics
import sys
from functools import lru_cache
from pathlib import Path

SEEDS = range(10)
NUMSIGN = {
    "032": 2, "033": 3, "031": 1, "001": 1, "003": 3, "017": 7,
    "004": 4, "055": 12, "005": 5, "013": 3, "016": 6,
}


def load_rep1_inputs(rep1: Path, lipi_csv: Path, cfg_name: str, decoder_mod, nphon_mod, fix_lr: bool = False):
    cfg_path = rep1 / "inputs" / cfg_name
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    base = cfg_path.parent

    def P(k: str) -> Path:
        p = base / cfg[k]
        return p if p.exists() else base / Path(cfg[k]).name

    rows = list(csv.DictReader(open(lipi_csv, encoding="utf-8")))
    seen = set()
    S = []
    dirs = collections.Counter()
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
        dirs[r["dir."]] += 1
        if fix_lr and r["dir."] == "L/R":
            S.append(ss)
        else:
            S.append(ss[::-1])

    numw = {int(k): v for k, v in cfg["number_words"].items()}
    jl = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]

    info = {}
    loans = set(cfg.get("drop_parts", []))
    for x in jl(P("parts")):
        if x.get("category") == cfg.get("loan_category", "sanskrit_loan"):
            loans.add(nphon_mod.norm(x["m"]))
        info[nphon_mod.norm(x["m"])] = x

    keep_noninit = set(cfg.get("keep_noninitial", []))
    named = []
    for n in jl(P("names")):
        ms = [nphon_mod.norm(m) for m in n["morphemes"] if m]
        ms = [m for i, m in enumerate(ms) if m and not (m in loans and not (m in keep_noninit and i > 0))]
        if ms:
            named.append((ms, n.get("weight", 1) if cfg.get("weights", "stored") == "stored" else 1))

    pw = collections.defaultdict(set)
    for s, d in json.loads(P("words").read_text(encoding="utf-8")).items():
        for ws in d.values():
            pw[s] |= {nphon_mod.norm(w) for w in ws}
    for s in NUMSIGN:
        pw.pop(s, None)

    fixed = {s: numw[v] for s, v in NUMSIGN.items()}
    top = set(pw) | set(NUMSIGN)
    corpus = [[x if x in top else "GAP" for x in t] for t in S]
    seals = [t for t in corpus if t.count("GAP") <= 1 and len(t) - t.count("GAP") >= 2]
    signs = sorted(s for s in pw if any(s in t for t in seals))

    voc = collections.Counter(m for n, _ in named for m in n)
    celems = sorted(m for m, c in voc.items() if len(m) >= 2 and c >= 2 and m not in fixed.values())
    pc = lru_cache(maxsize=None)(nphon_mod.pun_cost)
    eset = set(celems)
    punmax = float(cfg.get("punmax", 0.5))
    pic = {}
    exact_pic = {}
    for s in signs:
        c = set()
        ce = set()
        for w in pw[s]:
            if w in eset:
                c.add(w)
                ce.add(w)
            for m in celems:
                if abs(len(m) - len(w)) <= 3 and m[:1] == w[:1] and pc(m, w) <= punmax:
                    c.add(m)
        pic[s] = sorted(c)
        exact_pic[s] = sorted(ce)

    return {
        "lang": cfg["lang"],
        "cfg": cfg,
        "seals": seals,
        "signs": signs,
        "info": info,
        "fixed": fixed,
        "named": named,
        "celems": celems,
        "pw": dict(pw),
        "pic": pic,
        "exact_pic": exact_pic,
        "dirs": dirs,
    }


def scramble_names(names, seed: int):
    pool = [m for n, _ in names for m in n]
    r = random.Random(seed)
    r.shuffle(pool)
    it = iter(pool)
    return [([next(it) for _ in n], w) for n, w in names]


class PreparedContest:
    """Precomputes train/test seal splits and name models (MA, MB) once per (seals, named, info).

    Matches Raj's contest.py bit-for-bit while making multi-draw PIC/derangement sweeps ~10x faster.
    """

    def __init__(self, seals, signs, named, info, decoder_mod, seeds=SEEDS):
        self.signs = signs
        self.sign_set = set(signs)
        self.seeds = list(seeds)
        self.cache = {}

        def make_model(nms):
            nm = decoder_mod.NameModel(nms, info)
            nm.breaks = True
            nm.break_p = 0.3
            nm.lp = lru_cache(maxsize=None)(nm.logp)
            return nm

        def slots_of(sl):
            sl_ = collections.defaultdict(collections.Counter)
            for t in sl:
                seq = ["<s>"] + t + ["</s>"]
                for j in range(len(seq) - 1):
                    a, b = seq[j], seq[j + 1]
                    for s in {a, b} & self.sign_set:
                        sl_[s][(a, b)] += 1
            return sl_

        for seed in self.seeds:
            si = list(range(len(seals)))
            random.Random(800 + seed).shuffle(si)
            S1 = [seals[i] for i in si[: len(si) // 2]]
            S2 = [seals[i] for i in si[len(si) // 2 :]]
            SL1 = slots_of(S1)
            nocc = collections.Counter(x for t in S1 for x in t)
            ordered = sorted(signs, key=lambda s: -nocc[s])

            mode_models = {}
            for mode in ("real", "null"):
                FULL = scramble_names(named, 7000 + seed) if mode == "null" else named
                idx = list(range(len(FULL)))
                random.Random(500 + seed).shuffle(idx)
                A = [FULL[i] for i in idx[: len(idx) // 2]]
                B = [FULL[i] for i in idx[len(idx) // 2 :]]
                MA = [make_model(A)] + [make_model(scramble_names(A, 3000 + i)) for i in range(8)]
                MB = [make_model(B)] + [make_model(scramble_names(B, 4000 + i)) for i in range(8)]
                mode_models[mode] = (MA, MB)

            self.cache[seed] = (S2, SL1, ordered, mode_models)

    def evaluate(self, pic, fixed, disable_pic=False, decompose=False):
        diffs, reals, nulls = [], [], []
        b_diffs, i_diffs = [], []

        def val(x, a):
            v = a.get(x)
            if v and v != "GAP":
                return v
            fv = fixed.get(x)
            if fv:
                return fv
            return "GAP" if x not in ("<s>", "</s>") else x

        def gain(s, m, a, models, slots):
            pairs = []
            for (l, r), n in slots[s].items():
                l1 = m if l == s else val(l, a)
                r1 = m if r == s else val(r, a)
                l0 = "GAP" if l == s else val(l, a)
                r0 = "GAP" if r == s else val(r, a)
                pairs.append((n, l1, r1, l0, r0))
            out = [sum(n * (mm.lp(l1, r1) - mm.lp(l0, r0)) for n, l1, r1, l0, r0 in pairs) for mm in models]
            return out[0] - statistics.mean(out[1:])

        def score(a, sl, models):
            tot, btot, itot = 0.0, 0.0, 0.0
            for t in sl:
                seq = ["<s>"] + [val(x, a) for x in t] + ["</s>"]
                if not decompose:
                    v = [sum(mm.lp(p, q) for p, q in zip(seq, seq[1:])) for mm in models]
                    tot += v[0] - statistics.mean(v[1:])
                else:
                    for p, q in zip(seq, seq[1:]):
                        v = [mm.lp(p, q) for mm in models]
                        dv = v[0] - statistics.mean(v[1:])
                        tot += dv
                        if p == "<s>" or q == "</s>":
                            btot += dv
                        else:
                            itot += dv
            return tot, btot, itot

        for seed in self.seeds:
            S2, SL1, ordered, mode_models = self.cache[seed]
            out_mode = {}
            for mode in ("real", "null"):
                MA, MB = mode_models[mode]
                a = {s: "GAP" for s in self.signs}
                if not disable_pic:
                    for _ in range(2):
                        for s in ordered:
                            used = {v for k, v in a.items() if k != s and v != "GAP"}
                            best, bm = 0.0, "GAP"
                            for m in pic.get(s, []):
                                if m in used:
                                    continue
                                g = gain(s, m, a, MA, SL1)
                                if g > best:
                                    best, bm = g, m
                            a[s] = bm
                out_mode[mode] = score(a, S2, MB)
            reals.append(out_mode["real"][0])
            nulls.append(out_mode["null"][0])
            diffs.append(out_mode["real"][0] - out_mode["null"][0])
            if decompose:
                b_diffs.append(out_mode["real"][1] - out_mode["null"][1])
                i_diffs.append(out_mode["real"][2] - out_mode["null"][2])

        res = {
            "mean": round(statistics.mean(diffs), 1),
            "sd": round(statistics.stdev(diffs), 1),
            "above_control": sum(d > 0 for d in diffs),
            "real_mean": round(statistics.mean(reals), 1),
            "null_mean": round(statistics.mean(nulls), 1),
            "per_seed": [round(d, 1) for d in diffs],
            "per_seed_real": [round(r, 2) for r in reals],
            "per_seed_null": [round(n, 2) for n in nulls],
        }
        if decompose:
            res["boundary_mean"] = round(statistics.mean(b_diffs), 1)
            res["internal_mean"] = round(statistics.mean(i_diffs), 1)
        return res


def load_hurrian_monti(monti_path: Path, nphon_mod, split_mode: str = "morph"):
    """Load distinct clean Bronze Age Hurrian personal names from Monti 2017 JSONL."""
    rows = [json.loads(l) for l in open(monti_path, encoding="utf-8") if l.strip()]
    seen = set()
    named = []
    suffix_votes = collections.Counter()
    stem_votes = collections.Counter()

    for r in rows:
        if r.get("mark") not in (None, "H"):
            continue
        norm_str = (r.get("normalisation") or "").strip()
        name = (r.get("name") or "").strip()
        if not norm_str or not name or name in seen:
            continue
        if any(ch in norm_str for ch in "[]?()/, "):
            continue
        seen.add(name)

        if split_mode == "compound":
            parts = [nphon_mod.norm(p.replace("=", "")) for p in norm_str.split("-") if p.replace("=", "")]
            parts = [p for p in parts if p]
            if parts:
                named.append((parts, 1))
                for p in parts:
                    stem_votes[p] += 1
        else:
            parts = []
            tags = []
            for chunk in norm_str.split("-"):
                subs = [nphon_mod.norm(s) for s in chunk.split("=") if nphon_mod.norm(s)]
                for idx_s, s in enumerate(subs):
                    if len(s) == 1 and parts:
                        parts[-1] += s
                    else:
                        parts.append(s)
                        tags.append("suffix" if idx_s > 0 else "stem")
            if parts:
                named.append((parts, 1))
                for p, t in zip(parts, tags):
                    if t == "suffix":
                        suffix_votes[p] += 1
                    else:
                        stem_votes[p] += 1

    mech_info = {}
    for m in set(suffix_votes) | set(stem_votes):
        if suffix_votes[m] > stem_votes[m]:
            mech_info[m] = {"m": m, "category": "grammar_suffix", "stability": 3}
        else:
            mech_info[m] = {"m": m, "category": "other", "stability": 2}

    voc = collections.Counter(m for n, _ in named for m in n)
    celems = sorted(m for m, c in voc.items() if len(m) >= 2 and c >= 2)
    return named, celems, mech_info


def build_sumerian_control_seals(sumerian_path: Path, indus_seals, indus_signs, window: str = "tail",
                                 mapping_mode: str = "rank", seed: int = 20261129):
    """Build 951 Ur III Sumerian sign sequences matched to the exact length distribution of the
    951 Indus seals, reading either compact ur3_gdl_sequences.json.gz or full sumerian_control.json."""
    if sumerian_path.suffix == ".gz":
        sdata = json.loads(gzip.open(sumerian_path, "rt", encoding="utf-8").read())
    else:
        sdata = json.loads(sumerian_path.read_text(encoding="utf-8"))

    indus_lens = [len(t) for t in indus_seals]
    indus_freq = collections.Counter(x for t in indus_seals for x in t if x in set(indus_signs))
    indus_ranked = sorted(indus_signs, key=lambda s: (-indus_freq[s], s))

    raw_seqs = []
    for tid in sorted(sdata["texts"]):
        rec = sdata["texts"][tid]
        if isinstance(rec, list):
            seq = [s for s in rec if s]
        else:
            seq = [s for tok in rec["tokens"] for s in tok.get("gdl_signs", []) if s]
        if len(seq) >= 2:
            raw_seqs.append(seq)

    rng = random.Random(seed)
    rng.shuffle(raw_seqs)
    sliced = []
    idx = 0
    for L in indus_lens:
        while idx < len(raw_seqs) and len(raw_seqs[idx]) < L:
            idx += 1
        seq = raw_seqs[idx]
        idx += 1
        sliced.append(seq[-L:] if window == "tail" else seq[:L])

    sum_freq = collections.Counter(s for t in sliced for s in t)
    top69 = [s for s, _ in sum_freq.most_common(len(indus_ranked))]
    if mapping_mode == "rank":
        smap = {sum_s: ind_s for sum_s, ind_s in zip(top69, indus_ranked)}
    else:
        dest = indus_ranked[:]
        random.Random(seed).shuffle(dest)
        smap = {sum_s: ind_s for sum_s, ind_s in zip(top69, dest)}

    return [[smap.get(s, "GAP") for s in t] for t in sliced]


def summarize_draws(means, extra=None):
    out = {
        "n_draws": len(means),
        "mean": round(statistics.mean(means), 1),
        "sd": round(statistics.stdev(means), 1) if len(means) > 1 else 0.0,
        "median": round(statistics.median(means), 1),
        "min": round(min(means), 1),
        "max": round(max(means), 1),
    }
    if extra:
        out.update(extra)
    return out


def build_synthetic_gibberish(tam_named, seed: int = 20261130):
    """Build 1,125 pure synthetic gibberish names (zero real words, Tamil length distribution).

    100% open, zero-private-data companion to the Monti 2017 Hurrian control (Suite 4).
    """
    rng = random.Random(seed)
    tam_lens = [len(ms) for ms, _ in tam_named]
    stems = [f"st{i:03d}" for i in range(280)]
    stem_w = [1.0 / (i + 1.5) ** 0.85 for i in range(280)]
    finals = [f"fn{i:02d}" for i in range(15)]
    final_w = [1.0 / (i + 1.0) ** 0.8 for i in range(15)]
    inits = [f"in{i:02d}" for i in range(25)]
    init_w = [1.0 / (i + 1.0) ** 0.8 for i in range(25)]

    syn_info = {}
    for m in stems:
        syn_info[m] = {"m": m, "category": "stem", "stability": 2}
    for m in finals:
        syn_info[m] = {"m": m, "category": "suffix", "stability": 3}
    for m in inits:
        syn_info[m] = {"m": m, "category": "modifier", "stability": 2}

    syn_named = []
    for L in tam_lens:
        if L == 1:
            ms = [rng.choices(stems, stem_w, k=1)[0]]
        elif L == 2:
            first = rng.choices(inits, init_w, k=1)[0] if rng.random() < 0.35 else rng.choices(stems, stem_w, k=1)[0]
            ms = [first, rng.choices(finals, final_w, k=1)[0]]
        else:
            ms = (
                [rng.choices(inits, init_w, k=1)[0]]
                + rng.choices(stems, stem_w, k=L - 2)
                + [rng.choices(finals, final_w, k=1)[0]]
            )
        syn_named.append((ms, 1))

    voc = collections.Counter(m for ms, _ in syn_named for m in ms)
    celems = sorted(m for m, c in voc.items() if c >= 2)
    return syn_named, celems, syn_info


def run_generic_contest(
    ctx,
    seeds,
    decoder_mod,
    nphon_mod,
    seals_override=None,
    fixed_override=None,
    punmax_override=None,
    disable_pic: bool = False,
    derang_seed=None,
    drop_sign_words=None,
):
    """Exact runner for REP-3_akkadian and X-MUNDA-CONTEST (supporting sample_n rounds)."""
    seals = seals_override if seals_override is not None else ctx["seals"]
    signs = ctx["signs"]
    sign_set = set(signs)
    fixed = fixed_override if fixed_override is not None else ctx["fixed"]
    info = ctx["info"]
    named_all = ctx["named"]
    sample_n = ctx["cfg"].get("sample_n")
    punmax = float(ctx["cfg"].get("punmax", 0.5)) if punmax_override is None else float(punmax_override)

    pw = {s: set(ctx["pw"].get(s, set())) for s in signs}
    if derang_seed is not None:
        rng = random.Random(derang_seed)
        while True:
            dest = signs[:]
            rng.shuffle(dest)
            if all(a != b for a, b in zip(signs, dest)):
                break
        pw = {d: set(ctx["pw"].get(s, set())) for s, d in zip(signs, dest)}

    pc = lru_cache(maxsize=None)(nphon_mod.pun_cost)

    def make_model(nms):
        nm = decoder_mod.NameModel(nms, info)
        nm.breaks = True
        nm.break_p = 0.3
        nm.lp = lru_cache(maxsize=None)(nm.logp)
        return nm

    def slots_of(sl):
        sl_ = collections.defaultdict(collections.Counter)
        for t in sl:
            seq = ["<s>"] + t + ["</s>"]
            for j in range(len(seq) - 1):
                a, b = seq[j], seq[j + 1]
                for s in {a, b} & sign_set:
                    sl_[s][(a, b)] += 1
        return sl_

    def val(x, a):
        v = a.get(x)
        if v and v != "GAP":
            return v
        fv = fixed.get(x)
        if fv:
            return fv
        return "GAP" if x not in ("<s>", "</s>") else x

    def gain(s, m, a, models, slots):
        pairs = []
        for (l, r), n in slots[s].items():
            l1 = m if l == s else val(l, a)
            r1 = m if r == s else val(r, a)
            l0 = "GAP" if l == s else val(l, a)
            r0 = "GAP" if r == s else val(r, a)
            pairs.append((n, l1, r1, l0, r0))
        out = [sum(n * (mm.lp(l1, r1) - mm.lp(l0, r0)) for n, l1, r1, l0, r0 in pairs) for mm in models]
        return out[0] - statistics.mean(out[1:])

    def score(a, sl, models):
        tot = 0.0
        for t in sl:
            seq = ["<s>"] + [val(x, a) for x in t] + ["</s>"]
            v = [sum(mm.lp(p, q) for p, q in zip(seq, seq[1:])) for mm in models]
            tot += v[0] - statistics.mean(v[1:])
        return tot

    diffs, reals, nulls, exact_cnts, fuzzy_cnts = [], [], [], [], []
    for seed in seeds:
        named = random.Random(100 + seed).sample(named_all, sample_n) if (sample_n and sample_n < len(named_all)) else named_all
        voc = collections.Counter(m for n, _ in named for m in n)
        celems = sorted(m for m, c in voc.items() if len(m) >= 2 and c >= 2 and m not in fixed.values())
        eset = set(celems)
        pic = {}
        ex_c = fz_c = 0
        for s in signs:
            c, ex = set(), set()
            for w in pw[s]:
                if w in eset:
                    c.add(w)
                    ex.add(w)
                if punmax > 0.0:
                    for m in celems:
                        if abs(len(m) - len(w)) <= 3 and m[:1] == w[:1] and pc(m, w) <= punmax:
                            c.add(m)
            if drop_sign_words and s in drop_sign_words:
                c -= drop_sign_words[s]
                ex -= drop_sign_words[s]
            pic[s] = sorted(c)
            ex_c += len(ex)
            fz_c += len(c - ex)
        exact_cnts.append(ex_c)
        fuzzy_cnts.append(fz_c)

        si = list(range(len(seals)))
        random.Random(800 + seed).shuffle(si)
        S1 = [seals[i] for i in si[: len(si) // 2]]
        S2 = [seals[i] for i in si[len(si) // 2 :]]
        SL1 = slots_of(S1)
        nocc = collections.Counter(x for t in S1 for x in t)
        ordered = sorted(signs, key=lambda s: -nocc[s])

        out_mode = {}
        for mode in ("real", "null"):
            FULL = scramble_names(named, 7000 + seed) if mode == "null" else named
            idx = list(range(len(FULL)))
            random.Random(500 + seed).shuffle(idx)
            A = [FULL[i] for i in idx[: len(idx) // 2]]
            B = [FULL[i] for i in idx[len(idx) // 2 :]]
            MA = [make_model(A)] + [make_model(scramble_names(A, 3000 + i)) for i in range(8)]
            MB = [make_model(B)] + [make_model(scramble_names(B, 4000 + i)) for i in range(8)]
            a = {s: "GAP" for s in signs}
            if not disable_pic:
                for _ in range(2):
                    for s in ordered:
                        used = {v for k, v in a.items() if k != s and v != "GAP"}
                        best, bm = 0.0, "GAP"
                        for m in pic[s]:
                            if m in used:
                                continue
                            g = gain(s, m, a, MA, SL1)
                            if g > best:
                                best, bm = g, m
                        a[s] = bm
            out_mode[mode] = score(a, S2, MB)
        reals.append(out_mode["real"])
        nulls.append(out_mode["null"])
        diffs.append(out_mode["real"] - out_mode["null"])

    return {
        "n_seeds": len(diffs),
        "mean": round(statistics.mean(diffs), 1),
        "sd": round(statistics.stdev(diffs), 1),
        "se": round(statistics.stdev(diffs) / (len(diffs) ** 0.5), 1),
        "above_control": sum(d > 0 for d in diffs),
        "exact_opts_mean": round(statistics.mean(exact_cnts), 1),
        "fuzzy_opts_mean": round(statistics.mean(fuzzy_cnts), 1),
        "per_seed_real": [round(r, 2) for r in reals],
        "per_seed_null": [round(n, 2) for n in nulls],
    }


def parse_args():
    p = argparse.ArgumentParser(description="Extended audit controls for Raj 2026 REP-1, REP-3, and X-MUNDA-CONTEST.")
    p.add_argument("--rep1", type=Path, required=True, help="Path to REP-1_tamil_vs_sanskrit folder")
    p.add_argument("--lipi", type=Path, required=True, help="Path to pinned lipi inscriptions.csv")
    p.add_argument("--sumerian", type=Path, default=None, help="Path to ur3_gdl_sequences.json.gz or sumerian_control.json")
    p.add_argument("--hurrian", type=Path, default=None, help="Optional path to local Monti 2017 JSONL")
    p.add_argument("--rep3", type=Path, default=None, help="Optional path to REP-3_akkadian folder")
    p.add_argument("--munda", type=Path, default=None, help="Optional path to X-MUNDA-CONTEST_tamil_vs_munda folder")
    p.add_argument("--out", type=Path, default=None, help="Optional output JSON path")
    return p.parse_args()


def main():
    args = parse_args()
    rep1, lipi_csv = args.rep1, args.lipi
    monti_path, sumerian_path, out_json = args.hurrian, args.sumerian, args.out

    sys.path.insert(0, str(rep1 / "code_surviving"))
    import decoder
    import nphon

    tam = load_rep1_inputs(rep1, lipi_csv, "cfg_headline_tamil.json", decoder, nphon)
    skt = load_rep1_inputs(rep1, lipi_csv, "cfg_headline_sanskrit.json", decoder, nphon)
    signs = tam["signs"]
    tam_sizes = [len(tam["pic"][s]) for s in signs]
    skt_sizes = [len(skt["pic"][s]) for s in signs]

    summary = {"meta": {
        "indus_seals": len(tam["seals"]),
        "seal_dirs_unconditionally_reversed": dict(tam["dirs"]),
        "tamil_names": len(tam["named"]),
        "tamil_celems": len(tam["celems"]),
        "tamil_pic_mean_opts": round(statistics.mean(tam_sizes), 2),
        "sanskrit_names": len(skt["named"]),
        "sanskrit_celems": len(skt["celems"]),
        "sanskrit_pic_mean_opts": round(statistics.mean(skt_sizes), 2),
    }}

    print("=== SUITE 1: HEADLINE VERIFICATION & ABLATIONS ===", flush=True)
    pc_tam = PreparedContest(tam["seals"], signs, tam["named"], tam["info"], decoder)
    pc_skt = PreparedContest(skt["seals"], signs, skt["named"], skt["info"], decoder)

    hl_tam = pc_tam.evaluate(tam["pic"], tam["fixed"], decompose=True)
    hl_skt = pc_skt.evaluate(skt["pic"], skt["fixed"], decompose=True)
    max_diff = 0.0
    for lang, hl in [("tamil", hl_tam), ("sanskrit", hl_skt)]:
        for s in SEEDS:
            r0 = json.loads((rep1 / "outputs" / "headline" / f"{lang}_real_{s}.json").read_text(encoding="utf-8"))["heldout"]
            n0 = json.loads((rep1 / "outputs" / "headline" / f"{lang}_null_{s}.json").read_text(encoding="utf-8"))["heldout"]
            max_diff = max(max_diff, abs(r0 - hl["per_seed_real"][s]), abs(n0 - hl["per_seed_null"][s]))
    assert max_diff == 0.0, f"Mismatch vs deposited headline: {max_diff}"

    num_tam = pc_tam.evaluate(tam["pic"], tam["fixed"], disable_pic=True)
    num_skt = pc_skt.evaluate(skt["pic"], skt["fixed"], disable_pic=True)
    nonum_tam = pc_tam.evaluate(tam["pic"], {}, decompose=True)
    nonum_skt = pc_skt.evaluate(skt["pic"], {}, decompose=True)

    rev_seals = [t[::-1] for t in tam["seals"]]
    pc_tam_rev = PreparedContest(rev_seals, signs, tam["named"], tam["info"], decoder)
    pc_skt_rev = PreparedContest(rev_seals, signs, skt["named"], skt["info"], decoder)
    rev_tam = pc_tam_rev.evaluate(tam["pic"], tam["fixed"])
    rev_skt = pc_skt_rev.evaluate(skt["pic"], skt["fixed"])
    rev_tam_nonum = pc_tam_rev.evaluate(tam["pic"], {})
    rev_skt_nonum = pc_skt_rev.evaluate(skt["pic"], {})

    pc_tam_nocat = PreparedContest(tam["seals"], signs, tam["named"], {}, decoder)
    pc_skt_nocat = PreparedContest(skt["seals"], signs, skt["named"], {}, decoder)
    nocat_tam = pc_tam_nocat.evaluate(tam["pic"], tam["fixed"])
    nocat_tam_nonum = pc_tam_nocat.evaluate(tam["pic"], {})
    nocat_skt_nonum = pc_skt_nocat.evaluate(skt["pic"], {})

    suite1 = {
        "headline_tamil": hl_tam,
        "headline_sanskrit": hl_skt,
        "numsign_only_tamil": num_tam,
        "numsign_only_sanskrit": num_skt,
        "no_numsign_tamil": nonum_tam,
        "no_numsign_sanskrit": nonum_skt,
        "backwards_seals_tamil": rev_tam,
        "backwards_seals_sanskrit": rev_skt,
        "backwards_seals_no_numsign_tamil": rev_tam_nonum,
        "backwards_seals_no_numsign_sanskrit": rev_skt_nonum,
        "no_categories_tamil": nocat_tam,
        "no_categories_no_numsign_tamil": nocat_tam_nonum,
        "no_categories_no_numsign_sanskrit": nocat_skt_nonum,
    }
    summary["suite1_ablations"] = suite1
    for k, v in suite1.items():
        extra = f" (boundary={v['boundary_mean']:+.1f}, internal={v['internal_mean']:+.1f})" if "boundary_mean" in v else ""
        print(f"  {k:<38} {v['mean']:>+7.1f} ± {v['sd']:<5.1f}  >0: {v['above_control']:>2}/10{extra}", flush=True)

    print("\n=== SUITE 2: LARGE-N DERANGEMENTS & OPTION-COUNT PARITY ===", flush=True)
    derang_with_num, derang_no_num = [], []
    for p in range(30):
        rng = random.Random(9100 + p)
        while True:
            dest = signs[:]
            rng.shuffle(dest)
            if all(a != b for a, b in zip(signs, dest)):
                break
        shuf_pic = {d: tam["pic"][s] for s, d in zip(signs, dest)}
        derang_with_num.append(pc_tam.evaluate(shuf_pic, tam["fixed"])["mean"])
        derang_no_num.append(pc_tam.evaluate(shuf_pic, {})["mean"])

    rand_tam_num, rand_tam_nonum, rand_tam_nocat_nonum = [], [], []
    down_tam_num, down_tam_nonum = [], []
    rand_skt_num, rand_skt_nonum, rand_skt_nocat_nonum = [], [], []
    for r in range(20):
        rng = random.Random(50000 + r)
        rpic_t = {s: sorted(rng.sample(tam["celems"], k)) for s, k in zip(signs, tam_sizes)}
        rand_tam_num.append(pc_tam.evaluate(rpic_t, tam["fixed"])["mean"])
        rand_tam_nonum.append(pc_tam.evaluate(rpic_t, {})["mean"])
        rand_tam_nocat_nonum.append(pc_tam_nocat.evaluate(rpic_t, {})["mean"])

        rng_d = random.Random(60000 + r)
        dpic_t = {
            s: (sorted(rng_d.sample(tam["pic"][s], min(len(tam["pic"][s]), len(skt["pic"][s]))))
                if min(len(tam["pic"][s]), len(skt["pic"][s])) > 0 else [])
            for s in signs
        }
        down_tam_num.append(pc_tam.evaluate(dpic_t, tam["fixed"])["mean"])
        down_tam_nonum.append(pc_tam.evaluate(dpic_t, {})["mean"])

        rng_s = random.Random(70000 + r)
        rpic_s = {s: sorted(rng_s.sample(skt["celems"], min(k, len(skt["celems"])))) for s, k in zip(signs, tam_sizes)}
        rand_skt_num.append(pc_skt.evaluate(rpic_s, skt["fixed"])["mean"])
        rand_skt_nonum.append(pc_skt.evaluate(rpic_s, {})["mean"])
        rand_skt_nocat_nonum.append(pc_skt_nocat.evaluate(rpic_s, {})["mean"])

    suite2 = {
        "derangements_N30_with_numsign": summarize_draws(derang_with_num, {"ge_headline": sum(m >= hl_tam["mean"] for m in derang_with_num)}),
        "derangements_N30_no_numsign": summarize_draws(derang_no_num, {"ge_nonum_headline": sum(m >= nonum_tam["mean"] for m in derang_no_num)}),
        "tamil_random_celems_2p5_with_numsign": summarize_draws(rand_tam_num),
        "tamil_random_celems_2p5_no_numsign": summarize_draws(rand_tam_nonum),
        "tamil_random_celems_2p5_nocat_no_numsign": summarize_draws(rand_tam_nocat_nonum),
        "tamil_pic_downsampled_1p1_with_numsign": summarize_draws(down_tam_num),
        "tamil_pic_downsampled_1p1_no_numsign": summarize_draws(down_tam_nonum),
        "sanskrit_random_celems_2p5_with_numsign": summarize_draws(rand_skt_num),
        "sanskrit_random_celems_2p5_no_numsign": summarize_draws(rand_skt_nonum),
        "sanskrit_random_celems_2p5_nocat_no_numsign": summarize_draws(rand_skt_nocat_nonum),
    }
    summary["suite2_picture_and_options"] = suite2
    for k, v in suite2.items():
        print(f"  {k:<44} mean={v['mean']:>+7.1f} ± {v['sd']:<5.1f}  med={v['median']:>+7.1f}  [{v['min']:+.1f}, {v['max']:+.1f}]", flush=True)

    print("\n=== SUITE 3: CLEAN SYMMETRIZATION ===", flush=True)
    skt_info_fixed = {m: dict(v) for m, v in skt["info"].items()}
    gs_pos = collections.defaultdict(collections.Counter)
    for ms, _ in skt["named"]:
        if len(ms) >= 2:
            for i, m in enumerate(ms):
                if (skt_info_fixed.get(m) or {}).get("category") == "grammar_suffix":
                    gs_pos[m]["I" if i == 0 else "F" if i == len(ms) - 1 else "M"] += 1
    retagged_prefixes = 0
    for m, cnt in gs_pos.items():
        if cnt["I"] > cnt["F"]:
            skt_info_fixed[m]["category"] = "grammar_prefix"
            retagged_prefixes += 1
    for numw in skt["fixed"].values():
        wn = nphon.norm(numw)
        if wn not in skt_info_fixed:
            skt_info_fixed[wn] = {"m": wn, "category": "number", "stability": 3}

    pc_skt_fix = PreparedContest(skt["seals"], signs, skt["named"], skt_info_fixed, decoder)
    skt_fix_pic_num = pc_skt_fix.evaluate(skt["pic"], skt["fixed"])
    skt_fix_pic_nonum = pc_skt_fix.evaluate(skt["pic"], {})
    skt_fix_rand_nonum = []
    for r in range(20):
        rng_s = random.Random(70000 + r)
        rpic_s = {s: sorted(rng_s.sample(skt["celems"], min(k, len(skt["celems"])))) for s, k in zip(signs, tam_sizes)}
        skt_fix_rand_nonum.append(pc_skt_fix.evaluate(rpic_s, {})["mean"])

    clean_unsplit_nonum, clean_unsplit_num = [], []
    for u in range(5):
        names_u = [list(ms) for ms, _ in tam["named"]]
        multi_idx = [i for i, ms in enumerate(names_u) if len(ms) > 1]
        single_cnt = len(names_u) - len(multi_idx)
        need = round(0.571 * len(names_u)) - single_cnt
        info_u = {m: dict(v) for m, v in tam["info"].items()}
        for i in random.Random(9200 + u).sample(multi_idx, need):
            joined = "".join(names_u[i])
            if joined not in info_u:
                info_u[joined] = {"m": joined, "category": "personal_name", "stability": 1}
            names_u[i] = [joined]
        named_u = [(ms, 1) for ms in names_u]
        voc_u = collections.Counter(m for ms, _ in named_u for m in ms)
        celems_u = sorted(m for m, c in voc_u.items() if len(m) >= 2 and c >= 2 and m not in tam["fixed"].values())
        eset_u = set(celems_u)
        pic_u = {s: [m for m in tam["pic"][s] if m in eset_u] for s in signs}
        pc_u = PreparedContest(tam["seals"], signs, named_u, info_u, decoder)
        clean_unsplit_num.append(pc_u.evaluate(pic_u, tam["fixed"])["mean"])
        clean_unsplit_nonum.append(pc_u.evaluate(pic_u, {})["mean"])

    suite3 = {
        "sanskrit_retagged_prefixes_count": retagged_prefixes,
        "sanskrit_fixed_cats_and_nums_real_pic": skt_fix_pic_num,
        "sanskrit_fixed_cats_no_numsign_real_pic": skt_fix_pic_nonum,
        "sanskrit_fixed_cats_no_numsign_2p5_opts": summarize_draws(skt_fix_rand_nonum),
        "tamil_clean_unsplit_57pct_with_numsign": summarize_draws(clean_unsplit_num),
        "tamil_clean_unsplit_57pct_no_numsign": summarize_draws(clean_unsplit_nonum),
    }
    summary["suite3_symmetrization"] = suite3
    print(f"  Sanskrit prefixes retagged grammar_suffix -> grammar_prefix: {retagged_prefixes}")
    print(f"  sanskrit_fixed_cats_and_nums_real_pic        {skt_fix_pic_num['mean']:>+7.1f} ± {skt_fix_pic_num['sd']:<5.1f}  >0: {skt_fix_pic_num['above_control']:>2}/10")
    print(f"  sanskrit_fixed_cats_no_numsign_real_pic      {skt_fix_pic_nonum['mean']:>+7.1f} ± {skt_fix_pic_nonum['sd']:<5.1f}  >0: {skt_fix_pic_nonum['above_control']:>2}/10")
    for k in ("sanskrit_fixed_cats_no_numsign_2p5_opts", "tamil_clean_unsplit_57pct_with_numsign", "tamil_clean_unsplit_57pct_no_numsign"):
        v = suite3[k]
        print(f"  {k:<44} mean={v['mean']:>+7.1f} ± {v['sd']:<5.1f}  [{v['min']:+.1f}, {v['max']:+.1f}]", flush=True)

    if monti_path and monti_path.is_file():
        print("\n=== SUITE 4: THIRD LANGUAGE — ATTESTED BRONZE AGE HURRIAN (MONTI 2017) ===", flush=True)
        hur_m_named, hur_m_celems, hur_m_info = load_hurrian_monti(monti_path, nphon, split_mode="morph")
        hur_c_named, hur_c_celems, _ = load_hurrian_monti(monti_path, nphon, split_mode="compound")

        pc_hur_m_mech = PreparedContest(tam["seals"], signs, hur_m_named, hur_m_info, decoder)
        pc_hur_m_nocat = PreparedContest(tam["seals"], signs, hur_m_named, {}, decoder)
        pc_hur_c_nocat = PreparedContest(tam["seals"], signs, hur_c_named, {}, decoder)

        hur_m_mech_means, hur_m_nocat_means, hur_c_nocat_means = [], [], []
        hur_m_mech_above, hur_m_nocat_above = [], []
        for r in range(20):
            rng = random.Random(80000 + r)
            rpic_hm = {s: sorted(rng.sample(hur_m_celems, min(k, len(hur_m_celems)))) for s, k in zip(signs, tam_sizes)}
            res_hm = pc_hur_m_mech.evaluate(rpic_hm, {})
            res_hn = pc_hur_m_nocat.evaluate(rpic_hm, {})
            hur_m_mech_means.append(res_hm["mean"])
            hur_m_mech_above.append(res_hm["above_control"])
            hur_m_nocat_means.append(res_hn["mean"])
            hur_m_nocat_above.append(res_hn["above_control"])

            rng_c = random.Random(85000 + r)
            rpic_hc = {s: sorted(rng_c.sample(hur_c_celems, min(k, len(hur_c_celems)))) for s, k in zip(signs, tam_sizes)}
            hur_c_nocat_means.append(pc_hur_c_nocat.evaluate(rpic_hc, {})["mean"])

        suite4 = {
            "hurrian_morph_names": len(hur_m_named),
            "hurrian_morph_single_pct": round(100 * sum(1 for ms, _ in hur_m_named if len(ms) == 1) / len(hur_m_named), 1),
            "hurrian_morph_celems": len(hur_m_celems),
            "hurrian_compound_single_pct": round(100 * sum(1 for ms, _ in hur_c_named if len(ms) == 1) / len(hur_c_named), 1),
            "hurrian_compound_celems": len(hur_c_celems),
            "hurrian_morph_mech_2cat_no_numsign_2p5_opts": summarize_draws(hur_m_mech_means, {"mean_seeds_above": round(statistics.mean(hur_m_mech_above), 1)}),
            "hurrian_morph_nocat_no_numsign_2p5_opts": summarize_draws(hur_m_nocat_means, {"mean_seeds_above": round(statistics.mean(hur_m_nocat_above), 1)}),
            "hurrian_compound_nocat_no_numsign_2p5_opts": summarize_draws(hur_c_nocat_means),
        }
        summary["suite4_hurrian"] = suite4
        for k in ("hurrian_morph_mech_2cat_no_numsign_2p5_opts", "hurrian_morph_nocat_no_numsign_2p5_opts", "hurrian_compound_nocat_no_numsign_2p5_opts"):
            v = suite4[k]
            print(f"  {k:<46} mean={v['mean']:>+7.1f} ± {v['sd']:<5.1f}  med={v['median']:>+7.1f}  [{v['min']:+.1f}, {v['max']:+.1f}]", flush=True)
    else:
        print("\n=== SUITE 4: SKIPPED (pass --hurrian <monti_2017.jsonl>; all-rights-reserved, not redistributed) ===", flush=True)

    if sumerian_path and sumerian_path.is_file():
        print("\n=== SUITE 5: NON-INDUS LOGOGRAPHIC NEGATIVE CONTROL — UR III SUMERIAN ===", flush=True)
        suite5 = {}
        for window in ("tail", "head"):
            s_seals_rank = build_sumerian_control_seals(sumerian_path, tam["seals"], signs, window=window, mapping_mode="rank", seed=20261129)
            rt = PreparedContest(s_seals_rank, signs, tam["named"], tam["info"], decoder).evaluate(tam["pic"], {})
            rs = PreparedContest(s_seals_rank, signs, skt["named"], skt["info"], decoder).evaluate(skt["pic"], {})
            suite5[f"sumerian_{window}_rankmap_tamil_no_numsign"] = rt
            suite5[f"sumerian_{window}_rankmap_sanskrit_no_numsign"] = rs
            print(f"  Ur III ({window}, rank-map, no NUMSIGN) — Tamil:    {rt['mean']:>+7.1f} ± {rt['sd']:<5.1f}  >0: {rt['above_control']:>2}/10")
            print(f"  Ur III ({window}, rank-map, no NUMSIGN) — Sanskrit: {rs['mean']:>+7.1f} ± {rs['sd']:<5.1f}  >0: {rs['above_control']:>2}/10")

            t_rm, s_rm = [], []
            for mseed in range(10):
                s_seals_rnd = build_sumerian_control_seals(sumerian_path, tam["seals"], signs, window=window, mapping_mode="random", seed=9900 + mseed)
                t_rm.append(PreparedContest(s_seals_rnd, signs, tam["named"], tam["info"], decoder).evaluate(tam["pic"], {})["mean"])
                s_rm.append(PreparedContest(s_seals_rnd, signs, skt["named"], skt["info"], decoder).evaluate(skt["pic"], {})["mean"])
            suite5[f"sumerian_{window}_randmap_N10_tamil_no_numsign"] = summarize_draws(t_rm)
            suite5[f"sumerian_{window}_randmap_N10_sanskrit_no_numsign"] = summarize_draws(s_rm)
            vt, vs = suite5[f"sumerian_{window}_randmap_N10_tamil_no_numsign"], suite5[f"sumerian_{window}_randmap_N10_sanskrit_no_numsign"]
            print(f"  Ur III ({window}, 10 rand maps, no NUM) — Tamil:    mean={vt['mean']:>+7.1f} ± {vt['sd']:<5.1f}  [{vt['min']:+.1f}, {vt['max']:+.1f}]")
            print(f"  Ur III ({window}, 10 rand maps, no NUM) — Sanskrit: mean={vs['mean']:>+7.1f} ± {vs['sd']:<5.1f}  [{vs['min']:+.1f}, {vs['max']:+.1f}]", flush=True)
        summary["suite5_sumerian_control"] = suite5
    else:
        print("\n=== SUITE 5: SKIPPED (pass --sumerian data/ur3_gdl_sequences.json.gz) ===", flush=True)

    print("\n=== SUITE 6: EXACT PICTURE MATCHES (punmax=0), SYNTHETIC GIBBERISH & L/R FIX ===", flush=True)
    tam_ex_cnt = sum(len(tam["exact_pic"][s]) for s in signs)
    tam_tot_cnt = sum(len(tam["pic"][s]) for s in signs)
    skt_ex_cnt = sum(len(skt["exact_pic"][s]) for s in signs)
    skt_tot_cnt = sum(len(skt["pic"][s]) for s in signs)

    ex_tam_num = pc_tam.evaluate(tam["exact_pic"], tam["fixed"])
    ex_skt_num = pc_skt.evaluate(skt["exact_pic"], skt["fixed"])
    ex_tam_nonum = pc_tam.evaluate(tam["exact_pic"], {})
    ex_skt_nonum = pc_skt.evaluate(skt["exact_pic"], {})

    syn_named, syn_celems, syn_info = build_synthetic_gibberish(tam["named"], seed=20261130)
    pc_syn_3cat = PreparedContest(tam["seals"], signs, syn_named, syn_info, decoder)
    pc_syn_nocat = PreparedContest(tam["seals"], signs, syn_named, {}, decoder)
    syn_3cat_means, syn_nocat_means = [], []
    for r in range(20):
        rr = random.Random(42000 + r)
        rpic = {s: sorted(rr.sample(syn_celems, min(k, len(syn_celems)))) for s, k in zip(signs, tam_sizes)}
        syn_3cat_means.append(pc_syn_3cat.evaluate(rpic, {})["mean"])
        syn_nocat_means.append(pc_syn_nocat.evaluate(rpic, {})["mean"])

    tam_lr = load_rep1_inputs(rep1, lipi_csv, "cfg_headline_tamil.json", decoder, nphon, fix_lr=True)
    skt_lr = load_rep1_inputs(rep1, lipi_csv, "cfg_headline_sanskrit.json", decoder, nphon, fix_lr=True)
    lr_tam = PreparedContest(tam_lr["seals"], signs, tam_lr["named"], tam_lr["info"], decoder).evaluate(tam_lr["pic"], tam_lr["fixed"])
    lr_skt = PreparedContest(skt_lr["seals"], signs, skt_lr["named"], skt_lr["info"], decoder).evaluate(skt_lr["pic"], skt_lr["fixed"])
    lr_tam_rev = PreparedContest([t[::-1] for t in tam_lr["seals"]], signs, tam_lr["named"], tam_lr["info"], decoder).evaluate(tam_lr["pic"], tam_lr["fixed"])

    suite6 = {
        "tamil_pic_slots": {"exact": tam_ex_cnt, "fuzzy": tam_tot_cnt - tam_ex_cnt, "total": tam_tot_cnt},
        "sanskrit_pic_slots": {"exact": skt_ex_cnt, "fuzzy": skt_tot_cnt - skt_ex_cnt, "total": skt_tot_cnt},
        "exact_only_tamil_with_numsign": ex_tam_num,
        "exact_only_sanskrit_with_numsign": ex_skt_num,
        "exact_only_tamil_no_numsign": ex_tam_nonum,
        "exact_only_sanskrit_no_numsign": ex_skt_nonum,
        "gibberish_names": len(syn_named),
        "gibberish_celems": len(syn_celems),
        "gibberish_3cat_no_numsign_2p5_opts": summarize_draws(syn_3cat_means, {"draws_above_zero": sum(m > 0 for m in syn_3cat_means)}),
        "gibberish_nocat_no_numsign_2p5_opts": summarize_draws(syn_nocat_means, {"draws_above_zero": sum(m > 0 for m in syn_nocat_means)}),
        "lr_fixed_headline_tamil": lr_tam,
        "lr_fixed_headline_sanskrit": lr_skt,
        "lr_fixed_backwards_tamil": lr_tam_rev,
    }
    summary["suite6_exact_gibberish_and_lr"] = suite6
    print(f"  PIC slots — Tamil: {tam_ex_cnt} exact + {tam_tot_cnt - tam_ex_cnt} fuzzy ({tam_tot_cnt}); Sanskrit: {skt_ex_cnt} exact + {skt_tot_cnt - skt_ex_cnt} fuzzy ({skt_tot_cnt})")
    print(f"  Exact-only (punmax=0, no NUMSIGN) — Tamil:    {ex_tam_nonum['mean']:>+7.1f} ± {ex_tam_nonum['sd']:<5.1f}  >0: {ex_tam_nonum['above_control']:>2}/10")
    print(f"  Exact-only (punmax=0, no NUMSIGN) — Sanskrit: {ex_skt_nonum['mean']:>+7.1f} ± {ex_skt_nonum['sd']:<5.1f}  >0: {ex_skt_nonum['above_control']:>2}/10")
    g3, g0 = suite6["gibberish_3cat_no_numsign_2p5_opts"], suite6["gibberish_nocat_no_numsign_2p5_opts"]
    print(f"  Synthetic gibberish (N=20, 3 tags, no NUM):   mean={g3['mean']:>+7.1f} ± {g3['sd']:<5.1f}  >0: {g3['draws_above_zero']}/20  [{g3['min']:+.1f}, {g3['max']:+.1f}]")
    print(f"  Synthetic gibberish (N=20, 0 tags, no NUM):   mean={g0['mean']:>+7.1f} ± {g0['sd']:<5.1f}  >0: {g0['draws_above_zero']}/20  [{g0['min']:+.1f}, {g0['max']:+.1f}]")
    print(f"  L/R-fixed Headline Tamil / Sanskrit / Back:   {lr_tam['mean']:+.1f} / {lr_skt['mean']:+.1f} / {lr_tam_rev['mean']:+.1f}", flush=True)

    suite7 = {}
    if args.rep3 and args.rep3.is_dir():
        print("\n=== SUITE 7A: REP-3 AKKADIAN (SEEDS 20-29) ===", flush=True)
        akk_t = load_rep1_inputs(args.rep3, lipi_csv, "cfg_tamil.json", decoder, nphon)
        akk_a = load_rep1_inputs(args.rep3, lipi_csv, "cfg_akkadian.json", decoder, nphon)
        s20 = range(20, 30)
        rep3_res = {
            "headline_tamil": run_generic_contest(akk_t, s20, decoder, nphon),
            "headline_akkadian": run_generic_contest(akk_a, s20, decoder, nphon),
            "numsign_only_tamil": run_generic_contest(akk_t, s20, decoder, nphon, disable_pic=True),
            "numsign_only_akkadian": run_generic_contest(akk_a, s20, decoder, nphon, disable_pic=True),
            "no_numsign_tamil": run_generic_contest(akk_t, s20, decoder, nphon, fixed_override={}),
            "no_numsign_akkadian": run_generic_contest(akk_a, s20, decoder, nphon, fixed_override={}),
            "backwards_tamil": run_generic_contest(akk_t, s20, decoder, nphon, seals_override=[t[::-1] for t in akk_t["seals"]]),
            "exact_only_no_numsign_tamil": run_generic_contest(akk_t, s20, decoder, nphon, fixed_override={}, punmax_override=0.0),
            "exact_only_no_numsign_akkadian": run_generic_contest(akk_a, s20, decoder, nphon, fixed_override={}, punmax_override=0.0),
        }
        # Verify 0.00 bit-for-bit match against all 40 deposited REP-3 outputs!
        rep3_out = args.rep3 / "outputs"
        if rep3_out.is_dir():
            rep3_diff = 0.0
            for lang, key in [("tamil", "headline_tamil"), ("akkadian", "headline_akkadian")]:
                for idx_s, s in enumerate(s20):
                    r0 = json.loads((rep3_out / f"{lang}_real_{s}.json").read_text(encoding="utf-8"))["heldout"]
                    n0 = json.loads((rep3_out / f"{lang}_null_{s}.json").read_text(encoding="utf-8"))["heldout"]
                    rep3_diff = max(rep3_diff, abs(r0 - rep3_res[key]["per_seed_real"][idx_s]), abs(n0 - rep3_res[key]["per_seed_null"][idx_s]))
            assert rep3_diff == 0.0, f"Mismatch vs deposited REP-3 outputs: {rep3_diff}"
            print(f"  Verified REP-3 exact match vs 40 deposited files: max |diff| = {rep3_diff:.2f}", flush=True)
        for v in rep3_res.values():
            v.pop("per_seed_real", None)
            v.pop("per_seed_null", None)
        suite7["rep3_akkadian"] = rep3_res
        for k, v in rep3_res.items():
            print(f"  REP-3 {k:<34} {v['mean']:>+7.1f} ± {v['sd']:<5.1f}  >0: {v['above_control']:>2}/{v['n_seeds']}  (ex={v['exact_opts_mean']}, fz={v['fuzzy_opts_mean']})", flush=True)

    if args.munda and args.munda.is_dir():
        print("\n=== SUITE 7B: X-MUNDA-CONTEST (VILLAGE NAMES, 100 ROUNDS) ===", flush=True)
        mun_t = load_rep1_inputs(args.munda, lipi_csv, "cfg_tamil.json", decoder, nphon)
        mun_m = load_rep1_inputs(args.munda, lipi_csv, "cfg_munda.json", decoder, nphon)
        s100 = range(100)
        munda_res = {
            "headline_tamil": run_generic_contest(mun_t, s100, decoder, nphon),
            "headline_munda": run_generic_contest(mun_m, s100, decoder, nphon),
            "numsign_only_tamil": run_generic_contest(mun_t, s100, decoder, nphon, disable_pic=True),
            "numsign_only_munda": run_generic_contest(mun_m, s100, decoder, nphon, disable_pic=True),
            "no_numsign_tamil": run_generic_contest(mun_t, s100, decoder, nphon, fixed_override={}),
            "no_numsign_munda": run_generic_contest(mun_m, s100, decoder, nphon, fixed_override={}),
            "backwards_tamil": run_generic_contest(mun_t, s100, decoder, nphon, seals_override=[t[::-1] for t in mun_t["seals"]]),
            "backwards_munda": run_generic_contest(mun_m, s100, decoder, nphon, seals_override=[t[::-1] for t in mun_m["seals"]]),
            "exact_only_no_numsign_tamil": run_generic_contest(mun_t, s100, decoder, nphon, fixed_override={}, punmax_override=0.0),
            "exact_only_no_numsign_munda": run_generic_contest(mun_m, s100, decoder, nphon, fixed_override={}, punmax_override=0.0),
            "tamil_drop_sign740_fuzzy_kuti": run_generic_contest(mun_t, s100, decoder, nphon, drop_sign_words={"740": {nphon.norm("kuṭi")}}),
        }
        for v in munda_res.values():
            v.pop("per_seed_real", None)
            v.pop("per_seed_null", None)
        dm = [run_generic_contest(mun_t, range(20), decoder, nphon, derang_seed=9100 + p)["mean"] for p in range(10)]
        munda_res["derangements_N10_20rds_tamil"] = summarize_draws(dm)
        suite7["x_munda_contest"] = munda_res
        for k, v in munda_res.items():
            if "n_seeds" in v:
                print(f"  MUNDA {k:<34} {v['mean']:>+7.1f} ± {v['sd']:<5.1f}  >0: {v['above_control']:>3}/{v['n_seeds']}  (ex={v['exact_opts_mean']}, fz={v['fuzzy_opts_mean']})", flush=True)
            else:
                print(f"  MUNDA {k:<34} mean={v['mean']:>+7.1f} ± {v['sd']:<5.1f}  [{v['min']:+.1f}, {v['max']:+.1f}]", flush=True)

    if suite7:
        summary["suite7_other_contests"] = suite7

    if out_json:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\nWrote summary to {out_json}", flush=True)


if __name__ == "__main__":
    main()
