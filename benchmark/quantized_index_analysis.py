#!/usr/bin/env python3
"""quantized_index_analysis.py - analysis for amendment 34 (research/PREREG_20day_agent_plan.md), written
before any real output was read.

Reads the two result files of benchmark/quantized_index_sweep.py and prints:
  Primary: m1, exact two-sided McNemar, int8_full vs fp32_cap1000 and binary_full vs fp32_cap1000, in each
           repository set (4 tests), Holm over the 4 at alpha 0.05. Supported for a comparison when the
           Holm-adjusted p < 0.05 and the quantized arm wins more discordant questions than it loses.
  Secondary (no correction, descriptive): the same comparisons on m2; int8_cap4000 vs fp32_cap1000;
           int8_full and binary_full vs fp32_full; index MB and m1 for every arm.
Run: python3 benchmark/quantized_index_analysis.py [result files...]
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = sys.argv[1:] or [os.path.join(HERE, f"DENSE_QUANT_EQUALMEM_{s}_N240.json")
                         for s in ("requests-click-black", "flask-httpx-rich")]
ARMS = ["fp32_cap1000", "fp32_cap3000", "fp32_full", "int8_full", "int8_cap4000", "binary_full"]


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i]); adj = [0.0] * len(ps); run = 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i])); adj[i] = run
    return adj


def main():
    D = [json.load(open(f)) for f in FILES]
    for d in D:
        assert d["N"] == 240, (d["set"], d["N"])
        assert d["checks"].get("bm25_identical_to_committed") is True, d["set"]
    print("| Set | Arm | Index MB (3 repos) | Gold chunk indexed | m1 (95% CI) | m2 (95% CI) |")
    print("|---|---|---|---|---|---|")
    for d in D:
        for a in ARMS:
            r = d["arms"][a]; m1 = r["rate"]["m1_substring"]; m2 = r["rate"]["m2_defline"]
            print(f"| {d['set']} | {a} | {r['index_mb_total']:.2f} | {r['frac_gold_indexed']:.3f} | "
                  f"{m1[0]:.3f} [{m1[1]:.3f}, {m1[2]:.3f}] | {m2[0]:.3f} [{m2[1]:.3f}, {m2[2]:.3f}] |")
        b = d["arms"]["bm25"]["rate"]
        print(f"| {d['set']} | bm25 (all chunks, control) | n/a | 1.000 | {b['m1_substring'][0]:.3f} | {b['m2_defline'][0]:.3f} |")
    rows = []
    for d in D:
        for a in ("int8_full", "binary_full"):
            c = d["comparisons"][f"{a}_vs_fp32_cap1000"]["m1_substring"]
            rows.append((d["set"], a, d["arms"][a]["rate"]["m1_substring"][0], d["arms"]["fp32_cap1000"]["rate"]["m1_substring"][0],
                         c["a_only"], c["b_only"], c["mcnemar_exact_p"]))
    adj = holm([r[6] for r in rows])
    print("\nPrimary (m1, N=240 per set, exact McNemar, Holm over 4)")
    print("| Set | Comparison | Quantized m1 | fp32 cap 1000 m1 | Quantized only | fp32 cap 1000 only | p | Holm p | Supported |")
    print("|---|---|---|---|---|---|---|---|---|")
    for r, h in zip(rows, adj):
        ok = h < 0.05 and r[4] > r[5]
        print(f"| {r[0]} | {r[1]} vs fp32_cap1000 | {r[2]:.3f} | {r[3]:.3f} | {r[4]} | {r[5]} | {r[6]:.2g} | {h:.2g} | {'yes' if ok else 'no'} |")
    print("\nSecondary (descriptive, no correction)")
    print("| Set | Comparison | Metric | A only | B only | p |\n|---|---|---|---|---|---|")
    for d in D:
        for key in ("int8_full_vs_fp32_cap1000", "binary_full_vs_fp32_cap1000"):
            c = d["comparisons"][key]["m2_defline"]
            print(f"| {d['set']} | {key} | m2 | {c['a_only']} | {c['b_only']} | {c['mcnemar_exact_p']:.2g} |")
        for key in ("int8_cap4000_vs_fp32_cap1000", "int8_full_vs_fp32_full", "binary_full_vs_fp32_full"):
            for m in ("m1_substring", "m2_defline"):
                c = d["comparisons"][key][m]
                print(f"| {d['set']} | {key} | {m.split('_')[0]} | {c['a_only']} | {c['b_only']} | {c['mcnemar_exact_p']:.2g} |")
    print("\nInternal control: BM25 hits identical to the committed CONFOUND files in both sets: True")
    for d in D:
        print(d["set"], "fp32 agreement with committed dense hits:", {k: v for k, v in d["checks"].items() if "agree" in k})


if __name__ == "__main__":
    main()
