#!/usr/bin/env python3
"""quantized_index_sweep.py - equal-memory test of quantized dense indexes (amendment 34,
research/PREREG_20day_agent_plan.md).

Question: at equal or smaller index memory, does a dense index that covers the whole repository with
int8 or 1-bit embeddings retrieve better than a full-precision (fp32) index restricted to a chunk budget?

Reused unchanged from the committed code, imported, not reimplemented: question miner and corpus loader
(conceptual_semantic_vs_lexical), BM25 and the 8-line chunker (compare_algorithms via confound_sweep),
FastSem (confound_sweep; the committed SemanticRetriever with a numpy cosine ranking), m1/m2 metrics and
cosine (conceptual_fair_metrics), the gold-chunk definition-line pattern (copied from confound_sweep).
Only change: how the full-coverage embeddings are stored and scored.

Arms (dense, bge-small-en-v1.5, 384 dims, k=6):
  fp32_cap1000, fp32_cap3000, fp32_full : FastSem exactly as confound_sweep runs it (cap = even sample)
  int8_full    : the fp32_full embeddings (L2-normalised), per-dimension scalar quantization to uint8,
                 min/max calibrated on that repository's own embeddings; score = query . dequantized row
  int8_cap4000 : same quantizer on the even 4000-chunk sample (4000 x 384 B = 1000 x 1536 B: exactly the
                 memory of fp32_cap1000); secondary arm
  binary_full  : sign bit of each dimension of the fp32_full embeddings (48 B per chunk), query sign bits,
                 rank by Hamming distance ascending; ties keep chunk order (stable sort)
Query embeddings are fp32 from the same model in every arm except binary_full (query binarized too).
BM25 sees every chunk and is the internal control: its hits must equal the committed CONFOUND files.

Index memory = embedding storage only: n_indexed x bytes per chunk (fp32 1536, int8 384, binary 48),
plus 2 x 384 x 4 B calibration (min and step) per repository for int8. Chunk text is not counted.
"""
from __future__ import annotations
import os, sys, json, argparse, math, re

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from confound_sweep import CHUNKERS, FastSem, git_head, base, BM25, m1_substring, m2_defline, _cos
from semantic_retriever import available as sem_available

DIM_BYTES = {"fp32": 4.0, "int8": 1.0, "binary": 1.0 / 8}
METRICS = ("m1_substring", "m2_defline", "m3_sem_credit")
_POP = np.array([bin(i).count("1") for i in range(256)], dtype=np.uint8)


def even_sample_idx(n, cap):
    """Index list SemanticRetriever uses for its cap (even sample over the chunk list)."""
    if n <= cap:
        return list(range(n))
    step = n / cap
    return [int(i * step) for i in range(cap)]


class Int8Index:
    def __init__(self, chunks, Mn):
        self.chunks = chunks; self.n_indexed = len(chunks)
        lo = Mn.min(axis=0); hi = Mn.max(axis=0)
        self.lo = lo.astype(np.float32)
        self.step = np.maximum((hi - lo) / 255.0, 1e-12).astype(np.float32)
        self.codes = np.clip(np.round((Mn - self.lo) / self.step), 0, 255).astype(np.uint8)
        self._deq = self.lo + self.codes.astype(np.float32) * self.step  # scoring view of the codes
        self.bytes = self.codes.nbytes + self.lo.nbytes + self.step.nbytes

    def rank(self, qn, k):
        return np.argsort(-(self._deq @ qn), kind="stable")[:k]


class BinaryIndex:
    def __init__(self, chunks, Mn):
        self.chunks = chunks; self.n_indexed = len(chunks)
        self.bits = np.packbits(Mn > 0, axis=1)
        self.bytes = self.bits.nbytes

    def rank(self, qn, k):
        qb = np.packbits(qn > 0)
        ham = _POP[np.bitwise_xor(self.bits, qb)].sum(axis=1, dtype=np.int32)
        return np.argsort(ham, kind="stable")[:k]


class Fp32Index:
    def __init__(self, fs):
        self.chunks = fs.chunks; self.n_indexed = fs.n_indexed; self._Mn = fs._Mn
        self.bytes = self.n_indexed * 384 * 4

    def rank(self, qn, k):
        return np.argsort(-(self._Mn @ qn), kind="stable")[:k]


def mcnemar(a, b):
    """Exact two-sided McNemar on paired 0/1 lists: a_only, b_only, p."""
    a_only = sum(1 for x, y in zip(a, b) if x and not y)
    b_only = sum(1 for x, y in zip(a, b) if y and not x)
    n = a_only + b_only
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(min(a_only, b_only) + 1)) / 2 ** n) if n else 1.0
    return {"a_only": a_only, "b_only": b_only, "mcnemar_exact_p": p}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repos", nargs="+", required=True)
    ap.add_argument("--set-name", required=True, help="label for the output file, e.g. requests-click-black")
    ap.add_argument("--caps", type=int, nargs=2, default=[1000, 3000], help="fp32 budgets (chunks per repo)")
    ap.add_argument("--int8-cap", type=int, default=4000, help="int8 budget with the memory of fp32 at caps[0]")
    ap.add_argument("--full-cap", type=int, default=100000, help="cap meaning 'every chunk' (committed: 100000)")
    ap.add_argument("--n-per-repo", type=int, default=80)
    ap.add_argument("--k", type=int, default=6)
    ap.add_argument("--bootstrap", type=int, default=1000)
    ap.add_argument("--embed-model", default="BAAI/bge-small-en-v1.5")
    ap.add_argument("--sem-threshold", type=float, default=0.72)
    ap.add_argument("--expect", default=None,
                    help="JSON of committed hits {cap: {bm25: {metric: '0101..'}, semantic: {...}}}; BM25 is asserted")
    ap.add_argument("--out-dir", default=".")
    a = ap.parse_args()
    if not sem_available():
        print("fastembed unavailable"); sys.exit(1)

    repos = dict(p.split(":", 1) for p in a.repos)
    corpus = {n: base.load_repo_text(p) for n, p in repos.items()}
    Q = []
    for n, p in repos.items():
        for it in base.mine_conceptual(p, a.n_per_repo):
            if it["fact"].lower() in corpus[n].lower():
                it["project"] = n; Q.append(it)
    print(f"N={len(Q)} questions", flush=True)
    chunks = {n: CHUNKERS["lines8"](corpus[n]) for n in corpus}
    n_chunks = {n: len(c) for n, c in chunks.items()}
    print("chunks per repo:", n_chunks, flush=True)
    bm25 = {n: BM25(chunks[n]) for n in corpus}

    cap1, cap3, full = a.caps[0], a.caps[1], a.full_cap
    fs = {c: {n: FastSem(chunks[n], model_name=a.embed_model, max_chunks=c) for n in corpus} for c in (cap1, cap3, full)}
    print("fp32 indexes built", flush=True)
    arms = {f"fp32_cap{cap1}": {n: Fp32Index(fs[cap1][n]) for n in corpus},
            f"fp32_cap{cap3}": {n: Fp32Index(fs[cap3][n]) for n in corpus},
            "fp32_full": {n: Fp32Index(fs[full][n]) for n in corpus},
            "int8_full": {n: Int8Index(fs[full][n].chunks, fs[full][n]._Mn) for n in corpus},
            "binary_full": {n: BinaryIndex(fs[full][n].chunks, fs[full][n]._Mn) for n in corpus}}
    i8 = {}
    for n in corpus:
        idx = even_sample_idx(len(fs[full][n].chunks), a.int8_cap)
        i8[n] = Int8Index([fs[full][n].chunks[i] for i in idx], fs[full][n]._Mn[idx])
    arms[f"int8_cap{a.int8_cap}"] = i8

    model = fs[full][list(corpus)[0]]._model
    qv = list(model.embed([q["q"] for q in Q]))
    QN = [np.asarray(v, dtype=np.float32) / max(float(np.linalg.norm(v)), 1e-9) for v in qv]
    facts = sorted({q["fact"] for q in Q})
    fact_emb = dict(zip(facts, model.embed([f"definition of {f}" for f in facts])))

    def score(get):
        h = {m: [] for m in METRICS}
        for qi, q in enumerate(Q):
            ch = get(qi, q)
            f = q["fact"]; s1 = m1_substring(ch, f); s2 = m2_defline(ch, f)
            s3 = True if s1 else any(_cos(fact_emb[f], c) >= a.sem_threshold for c in model.embed(ch))
            h["m1_substring"].append(int(s1)); h["m2_defline"].append(int(s2)); h["m3_sem_credit"].append(int(s3))
        return h

    hits = {"bm25": score(lambda qi, q: bm25[q["project"]].topk(q["q"], a.k))}
    for arm, ix in arms.items():
        hits[arm] = score(lambda qi, q, ix=ix: [ix[q["project"]].chunks[i] for i in ix[q["project"]].rank(QN[qi], a.k)])
        print(arm, {m: round(sum(v) / len(v), 4) for m, v in hits[arm].items()}, flush=True)
    # Same check as confound_sweep for the committed path: fp32 arms via FastSem.topk must equal Fp32Index.rank.
    for c in (cap1, full):
        via_topk = score(lambda qi, q: fs[c][q["project"]].topk(q["q"], a.k))
        name = f"fp32_cap{c}" if c != full else "fp32_full"
        assert via_topk == hits[name], f"{name}: Fp32Index differs from FastSem.topk"
    print("fp32 arms equal FastSem.topk: True", flush=True)

    checks = {}
    if a.expect:
        E = json.load(open(a.expect))
        for c, arm in ((str(cap1), f"fp32_cap{cap1}"), (str(cap3), f"fp32_cap{cap3}"), (str(full), "fp32_full")):
            if c not in E:
                continue
            for m in METRICS:
                exp_b = [int(x) for x in E[c]["bm25"][m]]
                assert exp_b == hits["bm25"][m], f"BM25 {m} differs from the committed file at cap {c}"
                exp_s = [int(x) for x in E[c]["semantic"][m]]
                checks[f"{arm}_{m}_agree_with_committed"] = sum(int(x == y) for x, y in zip(exp_s, hits[arm][m]))
        checks["bm25_identical_to_committed"] = True
        print("BM25 identical to the committed CONFOUND files: True", flush=True)
        print("fp32 agreement with committed dense hits (of N):", checks, flush=True)

    gold_pat = {q["fact"]: re.compile(r"(?:def|class)\s+" + re.escape(q["fact"]) + r"\b") for q in Q}
    gold_in_corpus = [int(any(gold_pat[q["fact"]].search(c) for c in chunks[q["project"]])) for q in Q]
    per_arm = {}
    for arm, ix in arms.items():
        gi = [int(any(gold_pat[q["fact"]].search(c) for c in ix[q["project"]].chunks)) for q in Q]
        b = {n: int(ix[n].bytes) for n in corpus}
        per_arm[arm] = {"n_indexed": {n: ix[n].n_indexed for n in corpus}, "index_bytes": b,
                        "index_mb_total": round(sum(b.values()) / 1e6, 4),
                        "frac_gold_indexed": round(sum(gi) / len(Q), 4), "gold_indexed": gi,
                        "rate": {m: base.bootstrap_ci(hits[arm][m], a.bootstrap) for m in METRICS},
                        "rate_by_repo": {n: {m: round(sum(h for h, q in zip(hits[arm][m], Q) if q["project"] == n)
                                                      / max(1, sum(1 for q in Q if q["project"] == n)), 4) for m in METRICS}
                                         for n in corpus}}
    per_arm["bm25"] = {"rate": {m: base.bootstrap_ci(hits["bm25"][m], a.bootstrap) for m in METRICS}}

    ref = f"fp32_cap{cap1}"
    comparisons = {}
    for arm in ("int8_full", "binary_full", f"int8_cap{a.int8_cap}", "fp32_full", f"fp32_cap{cap3}"):
        comparisons[f"{arm}_vs_{ref}"] = {m: mcnemar(hits[arm][m], hits[ref][m]) for m in METRICS}
    for arm in ("int8_full", "binary_full"):
        comparisons[f"{arm}_vs_fp32_full"] = {m: mcnemar(hits[arm][m], hits["fp32_full"][m]) for m in METRICS}

    try:
        import fastembed; fe_ver = fastembed.__version__
    except Exception:
        fe_ver = None
    out = {"study": "amendment 34: equal-memory quantized dense index", "set": a.set_name, "N": len(Q), "k": a.k,
           "chunker": "lines8", "embed_model": a.embed_model, "sem_threshold": a.sem_threshold,
           "n_chunks": n_chunks, "arms": per_arm, "comparisons": comparisons, "checks": checks,
           "questions": [{"project": q["project"], "fact": q["fact"]} for q in Q], "gold_in_corpus": gold_in_corpus,
           "hits": hits, "provenance": {"repo_heads": {n: git_head(p) for n, p in repos.items()},
                                        "runner_head": git_head(os.path.dirname(HERE)), "fastembed": fe_ver,
                                        "numpy": np.__version__, "python": sys.version.split()[0]}}
    os.makedirs(a.out_dir, exist_ok=True)
    fn = os.path.join(a.out_dir, f"DENSE_QUANT_EQUALMEM_{a.set_name}_N{len(Q)}.json")
    json.dump(out, open(fn, "w"), indent=1)
    for arm in [ref, f"fp32_cap{cap3}", "fp32_full", "int8_full", f"int8_cap{a.int8_cap}", "binary_full"]:
        r = per_arm[arm]
        print(f"{arm:<14} MB {r['index_mb_total']:>8}  gold idx {r['frac_gold_indexed']:<6}  m1 {r['rate']['m1_substring']}  "
              f"m2 {r['rate']['m2_defline']}", flush=True)
    print("bm25          ", per_arm["bm25"]["rate"]["m1_substring"])
    for k_, v in comparisons.items():
        print(k_, "m1", v["m1_substring"], flush=True)
    print("wrote", fn, flush=True)


if __name__ == "__main__":
    main()
