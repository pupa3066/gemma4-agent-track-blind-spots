"""Family-wise error across every registered primary test of research/PREREG_20day_agent_plan.md that has an outcome
(amendments 1 to 38; outcome of 37 recorded), plus session noise between identical-arm runs and the minimum detectable
difference it implies.

Every resolved-task McNemar test is recomputed from the committed per-task files where they exist; tests whose per-task
data are not in the repository are marked "as recorded" and use the counts or p-value written in the plan (or in the
committed analysis output named in SRC). Holm and Benjamini-Hochberg are applied across ALL tests together, then within
the sensitivity families listed at the end.

Run from the repository root:  python3 benchmark/harness_audit/family_wise_all_amendments.py > benchmark/harness_audit/FAMILY_WISE_RESULTS.txt
Pure standard library (no scipy).
"""
import csv
import json
import os
from math import comb

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SR = os.path.join(ROOT, "benchmark/gemma_agent/selftest_results")
HA = os.path.join(ROOT, "benchmark/harness_audit")
SCORABLE = [l.strip() for l in open(os.path.join(HA, "scorable_tasks_72.txt")) if l.strip()]
SCREEN = [l.strip() for l in open(os.path.join(HA, "screening_tasks_39.txt")) if l.strip()]


# ---------------------------------------------------------------- exact tests
def mcnemar(b, c):
    """Exact two-sided McNemar: binomial test of b vs c discordant pairs at 0.5."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def fisher_two_sided(a, b, c, d):
    """Fisher exact, two-sided (sum of tables no more likely than the observed), for [[a, b], [c, d]]."""
    r1, r2, c1, n = a + b, c + d, a + c, a + b + c + d

    def pr(x):
        return comb(c1, x) * comb(n - c1, r1 - x) / comb(n, r1)

    p0 = pr(a)
    lo, hi = max(0, r1 - (n - c1)), min(r1, c1)
    return min(1.0, sum(pr(x) for x in range(lo, hi + 1) if pr(x) <= p0 * (1 + 1e-7)))


# ---------------------------------------------------------------- per-task data
def load(path, agent=None):
    out = {}
    for r in csv.DictReader(open(path)):
        if agent is None or r["agent"] == agent:
            out[r["task"]] = r
    return out


def resolved(rows):
    return {t: r["resolved"] == "True" for t, r in rows.items()}


def f(name):
    return os.path.join(SR, name)


R = {
    "L": resolved(load(f("selftest16_v81_lexical.csv"))),
    "N16": resolved(load(f("selftest16_v81_noskill.csv"))),
    "C50": resolved(load(f("selftest16_v81_cov50.csv"))),
    "A0": resolved(load(f("selftest16_v81_noasync.csv"))),
    "G16": resolved(load(f("selftest16_v81_grep.csv"))),
    "W16": resolved(load(f("selftest16_v81_window.csv"))),
    "L-E4B": resolved(load(f("selftest16_v81e4b_lexical.csv"))),
    "N-E4B": resolved(load(f("selftest16_v81e4b_noskill.csv"))),
    "G-E4B16": resolved(load(f("selftest16_v81e4b_grep.csv"))),
    "S-E4B": resolved(load(f("selftest16_v81e4b_short.csv"))),
    "T-E4B": resolved(load(f("selftest16_v81e4b_think.csv"))),
    "W-E4B16": resolved(load(f("selftest16_v81e4b_window.csv"))),
    "G129": resolved(load(f("selftest129_v81_grep.csv"))),
    "N129": resolved(load(f("selftest129_v81_noskill.csv"))),
    "G67": resolved(load(f("selftest67fa_v81_grep.csv"))),
    "N67": resolved(load(f("selftest67fa_v81_noskill.csv"))),
    "W-E4B56": resolved(load(f("selftest56_v81e4b_window.csv"))),
    "G-E4B56": resolved(load(f("selftest56_v81e4b_grep.csv"))),
    "B72": resolved(load(f("selftest72_v81_budget.csv"))),
    "R-E4B_run1": resolved(load(f("selftest46_v81e4b_rank.csv"))),
    "R-E4B_run2": resolved(load(f("selftest46_e4b_rank_vs_rankcheck.csv"), "v81e4b_rank")),
    "RC-E4B": resolved(load(f("selftest46_e4b_rank_vs_rankcheck.csv"), "v81e4b_rankcheck")),
    "D1": resolved(load(f("selftest46_e4b_retrieval_ceiling_d1.csv"))),
}
A30 = os.path.join(HA, "amendment30_diag_summary.csv")
A32 = os.path.join(HA, "amendment32_diag_summary.csv")
A37 = os.path.join(HA, "amendment37_diag_summary.csv")  # committed copy of the amendment 37 notebook's diag_summary.csv
for key, path, agent in [
    ("A30_N", A30, "arm_N_noskill"), ("A30_think0", A30, "arm_N_think0"), ("A30_think1024", A30, "arm_N_think1024"),
    ("A32_N", A32, "arm_N_noskill"), ("A32_think8192", A32, "arm_N_think8192"),
    ("A37_N", A37, "arm_N_noskill"), ("A37_V2", A37, "arm_N_check_every_edit"), ("A37_LO", A37, "arm_N_lean_output"),
]:
    R[key] = resolved(load(path, agent))
LIMIT = {k: {t: float(r["seconds"] or 0) >= 470 for t, r in load(A37, a).items()}
         for k, a in [("A37_N", "arm_N_noskill"), ("A37_LO", "arm_N_lean_output")]}


def pair(a, b, tasks=None, src=R):
    """Counts for arm a vs arm b over shared tasks (optionally restricted). Returns n, a_res, b_res, only_a, only_b."""
    T = sorted(set(src[a]) & set(src[b]) & (set(tasks) if tasks else set(src[a])))
    ra, rb = src[a], src[b]
    return (len(T), sum(ra[t] for t in T), sum(rb[t] for t in T),
            sum(ra[t] and not rb[t] for t in T), sum(rb[t] and not ra[t] for t in T))


E4B46 = sorted(set(R["R-E4B_run1"]))

# ---------------------------------------------------------------- the test table
# Each row: amendment, model, arms (a vs b), metric, test, data source, and either computed counts or recorded values.
ROWS = []


def mc_row(amend, model, arms, a, b, tasks=None, recorded_p=None, note="", src=R):
    n, ra, rb, oa, ob = pair(a, b, tasks, src)
    ROWS.append(dict(amend=amend, model=model, arms=arms, metric="resolved", test="exact McNemar", n=n,
                     a=ra, b=rb, da=oa, db=ob, p=mcnemar(oa, ob), recorded=recorded_p,
                     source="recomputed", note=note))


def rec_row(amend, model, arms, metric, test, n, a, b, da, db, p, note=""):
    ROWS.append(dict(amend=amend, model=model, arms=arms, metric=metric, test=test, n=n, a=a, b=b, da=da, db=db,
                     p=p, recorded=p, source="as recorded", note=note))


# Instrument 1 (plan registered 2026-11-12): each arm vs L, 16 tasks. Outcome never written into the plan beyond
# "L and N resolved 4 each"; amendment 4 found the BM25 skill searched its own folder, so these do not test coverage.
mc_row("1 (instr. 1)", "31B", "L vs N", "L", "N16", note="BM25 skill defective (amendment 4)")
mc_row("1 (instr. 1)", "31B", "L vs C50", "L", "C50", note="BM25 skill defective (amendment 4); outcome only in file")
mc_row("1 (instr. 1)", "31B", "L vs A0", "L", "A0", note="BM25 skill defective (amendment 4); outcome only in file")
mc_row("2", "E4B", "L-E4B vs N-E4B", "L-E4B", "N-E4B", recorded_p=1.0, note="BM25 skill defective (amendment 4)")
mc_row("2", "E4B vs 31B", "L-E4B vs L", "L-E4B", "L", recorded_p=0.5, note="BM25 skill defective (amendment 4)")
mc_row("2", "E4B vs 31B", "N-E4B vs N", "N-E4B", "N16", recorded_p=0.25)
mc_row("5", "31B", "G vs N", "G16", "N16", recorded_p=1.0)
mc_row("5", "E4B", "G-E4B vs N-E4B", "G-E4B16", "N-E4B", recorded_p=1.0)
mc_row("6", "E4B", "S-E4B vs G-E4B", "S-E4B", "G-E4B16", recorded_p=1.0)
mc_row("7", "31B", "G vs N (129 published)", "G129", "N129", recorded_p=0.73)
mc_row("8", "E4B", "T-E4B vs S-E4B", "T-E4B", "S-E4B", recorded_p=1.0)
mc_row("9", "31B", "G vs N (67 fastapi, fresh)", "G67", "N67", recorded_p=1.0)
rec_row("11a", "31B", "G vs N (129)", "total tokens per task", "Wilcoxon signed-rank", 129, "", "", "", "", 0.36)
rec_row("11a", "31B", "G vs N (67 fastapi)", "total tokens per task", "Wilcoxon signed-rank", 67, "", "", "", "", 0.22)
rec_row("11a", "E4B", "G-E4B vs N-E4B", "total tokens per task", "Wilcoxon signed-rank", 16, "", "", "", "", 0.80)
rec_row("11b", "31B", "W vs G", "total tokens per task", "Wilcoxon signed-rank", 16, "", "", "", "", 0.47)
mc_row("11b", "31B", "W vs G", "W16", "G16", recorded_p=1.0)
rec_row("11b", "E4B", "W-E4B vs G-E4B", "total tokens per task", "Wilcoxon signed-rank", 16, "", "", "", "", 0.07)
mc_row("11b", "E4B", "W-E4B vs G-E4B", "W-E4B16", "G-E4B16", recorded_p=1.0)
rec_row("12a", "E4B", "W-E4B vs G-E4B (56, fresh)", "total tokens per task", "Wilcoxon signed-rank", 56, "", "", "", "", 0.74)
mc_row("12a", "E4B", "W-E4B vs G-E4B (56, fresh)", "W-E4B56", "G-E4B56", recorded_p=1.0)
rec_row("13/15/18", "31B", "F vs G (11 new-file tasks)", "resolved", "exact McNemar", 11, 0, 0, 0, 0, 1.0,
        note="F per-task file not in repository")
rec_row("13/15/18", "31B", "F vs G (16-task set)", "resolved", "exact McNemar", 16, 4, 5, "?", "?", 1.0,
        note="F per-task file not in repository")
rec_row("14/15/17", "31B", "V vs G (16-task set)", "resolved", "exact McNemar", 16, 4, 5, "?", "?", 1.0,
        note="V per-task file not in repository")
rec_row("15/17", "31B", "B vs G (16-task set)", "resolved", "exact McNemar", 16, 6, 5, "?", "?", 1.0,
        note="B 16-task per-task file not in repository")
mc_row("18", "31B", "B vs G (72 scorable; G non-concurrent)", "B72", "G129", tasks=SCORABLE, recorded_p=0.51)
# Amendment 19, retrieval: per-question hits in TASK_GROUNDED_retrieval.json
tg = json.load(open(os.path.join(HA, "TASK_GROUNDED_retrieval.json")))
rows = tg["rows"]
bo = sum(r["bm25"] and not r["bge-small-en-v1.5_full"] for r in rows)
do = sum(r["bge-small-en-v1.5_full"] and not r["bm25"] for r in rows)
ROWS.append(dict(amend="19", model="retrieval (bge-small)", arms="BM25 vs dense, full coverage", metric="hit@6",
                 test="exact McNemar", n=len(rows), a=sum(r["bm25"] for r in rows),
                 b=sum(r["bge-small-en-v1.5_full"] for r in rows), da=bo, db=do, p=mcnemar(bo, do), recorded=0.011,
                 source="recomputed", note="125 real problem statements"))
mc_row("20", "E4B", "R-E4B vs G-E4B (46 scorable; G non-concurrent)", "R-E4B_run1", "G-E4B56", tasks=E4B46,
       recorded_p=1.0)
mc_row("21", "E4B", "RC-E4B vs R-E4B (same run)", "RC-E4B", "R-E4B_run2", recorded_p=1.0)
mc_row("22", "E4B", "D1 (files named) vs R-E4B run 1", "D1", "R-E4B_run1", recorded_p=0.62,
       note="decision-rule study; comparison non-concurrent")
mc_row("22", "E4B", "D1 (files named) vs R-E4B run 2", "D1", "R-E4B_run2", recorded_p=1.0,
       note="decision-rule study; comparison non-concurrent")
mc_row("30", "31B", "thinking off (0) vs N (4096)", "A30_think0", "A30_N", recorded_p=0.001)
mc_row("30", "31B", "thinking 1024 vs N (4096)", "A30_think1024", "A30_N", recorded_p=0.55)
rec_row("30", "31B", "CP31 vs N (39 multi-hunk tasks)", "every reference hunk touched", "exact McNemar", 39, 9, 7, 2, 0,
        mcnemar(2, 0), note="counts from AMENDMENT30_RESULTS.txt (needs traces)")
mc_row("32", "31B", "thinking 8192 vs N (4096)", "A32_think8192", "A32_N", recorded_p=1.0)
rec_row("32", "31B", "edit-order line vs N", "edit_file calls lacking old_string", "Fisher exact (calls)", "254/208 calls",
        117, 60, "", "", fisher_two_sided(117, 254 - 117, 60, 208 - 60),
        note="counts from AMENDMENT32_RESULTS.txt; OPPOSITE to prediction; calls cluster (anti-conservative)")
for setname, fname in [("set 1", "DENSE_QUANT_EQUALMEM_requests-click-black_N240.json"),
                       ("set 2", "DENSE_QUANT_EQUALMEM_flask-httpx-rich_N240.json")]:
    comp = json.load(open(os.path.join(ROOT, "benchmark", fname)))["comparisons"]
    for arm in ("int8_full", "binary_full"):
        c = comp[f"{arm}_vs_fp32_cap1000"]["m1_substring"]
        ROWS.append(dict(amend="34", model="retrieval (bge-small)", arms=f"{arm} vs fp32_cap1000, {setname}",
                         metric="m1 hit@6", test="exact McNemar", n=240, a="", b="", da=c["a_only"], db=c["b_only"],
                         p=mcnemar(c["a_only"], c["b_only"]), recorded=c["mcnemar_exact_p"], source="recomputed",
                         note="docstring questions"))
mc_row("37", "31B", "check every edit (V2) vs N (39 screening)", "A37_V2", "A37_N", recorded_p=0.0703,
       note="screening set")
rec_row("37", "31B", "check every edit (V2) vs N (39 screening)", "final patch breaks compile/import",
        "exact McNemar", 39, 0, 0, 0, 0, 1.0, note="from AMENDMENT37_RESULTS.txt (test_output)")
mc_row("37", "31B", "write less (LO) vs N (39 screening)", "A37_LO", "A37_N", src=LIMIT, recorded_p=0.2188,
       note="metric: ended at the 8-minute limit (>= 470 s); OPPOSITE to prediction")
ROWS[-1]["metric"] = "ended at 8-minute limit"

# ---------------------------------------------------------------- corrections
def holm(ps):
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    adj, run = [0.0] * m, 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[i]))
        adj[i] = run
    return adj


def bh(ps):
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i], reverse=True)
    adj, run = [0.0] * m, 1.0
    for k, i in enumerate(order):
        rank = m - k
        run = min(run, ps[i] * m / rank)
        adj[i] = min(1.0, run)
    return adj


def fmt(p):
    if p == "" or p is None:
        return ""
    return f"{p:.2g}" if p < 0.001 else f"{p:.4g}"


def report_family(title, idx):
    ps = [ROWS[i]["p"] for i in idx]
    h, b = holm(ps), bh(ps)
    sh = sum(x < 0.05 for x in h)
    sb = sum(x < 0.05 for x in b)
    print(f"\n{title}: m = {len(idx)}; raw p < 0.05: {sum(p < 0.05 for p in ps)}; "
          f"Holm < 0.05: {sh}; BH (FDR 0.05) < 0.05: {sb}")
    for i, hh, bb in sorted(zip(idx, h, b), key=lambda z: ROWS[z[0]]["p"]):
        if ROWS[i]["p"] < 0.2:
            print(f"  A{ROWS[i]['amend']:<10} {ROWS[i]['arms'][:52]:<52} {ROWS[i]['metric'][:28]:<28} "
                  f"p {fmt(ROWS[i]['p']):>8}  Holm {fmt(hh):>8}  BH {fmt(bb):>8}")
    return h, b


if __name__ == "__main__":
    ps = [r["p"] for r in ROWS]
    H, B = holm(ps), bh(ps)
    print("FAMILY-WISE ERROR ACROSS THE AMENDMENT SERIES (research/PREREG_20day_agent_plan.md, amendments 1 to 38)")
    print("Script: benchmark/harness_audit/family_wise_all_amendments.py. Exact two-sided McNemar unless stated.")
    print("Inclusion: every registered primary or co-primary test with an outcome. Excluded: registered secondaries,")
    print("decision rules without a test (amendment 3), amendments with no outcome (10, 26, 28, 29 four-arm, 35, 38),")
    print("leaderboard permutation tests (never reached three replicates). 'counts a / b' = resolved (or metric) per arm;")
    print("'only a / only b' = discordant tasks. 'recorded' = value written in the plan or its analysis output.\n")
    hdr = ("#", "amend", "model", "arms (a vs b)", "metric", "test", "N", "a", "b", "only a", "only b", "p",
           "recorded", "source", "Holm", "BH")
    print(" | ".join(hdr))
    mism = []
    for k, (r, h, b) in enumerate(zip(ROWS, H, B), 1):
        rec = r["recorded"]
        if r["source"] == "recomputed" and rec is not None and abs(r["p"] - rec) > max(0.01 * rec, 0.006):
            mism.append((k, r["arms"], r["p"], rec))
        print(" | ".join(str(x) for x in (k, "A" + r["amend"], r["model"], r["arms"], r["metric"], r["test"], r["n"],
                                           r["a"], r["b"], r["da"], r["db"], fmt(r["p"]),
                                           fmt(rec) if rec is not None else "-", r["source"], fmt(h), fmt(b)))
              + (f"  [{r['note']}]" if r["note"] else ""))
    print(f"\nRecomputed p vs recorded p mismatches (beyond rounding): {mism if mism else 'none'}")

    all_idx = list(range(len(ROWS)))
    report_family("ALL registered primary tests together (rows with raw p < 0.2 listed)", all_idx)
    agent_idx = [i for i, r in enumerate(ROWS) if not r["model"].startswith("retrieval")]
    report_family("Sensitivity 1, agent tests only", agent_idx)
    mc_res = [i for i in agent_idx if ROWS[i]["metric"] == "resolved"]
    report_family("Sensitivity 2, agent resolved-task McNemar tests only", mc_res)
    post24 = [i for i in agent_idx if ROWS[i]["amend"] in ("30", "32", "37")]
    report_family("Sensitivity 3, agent family declared in amendment 24 (tests registered after it)", post24)

    # Extended: add the retrieval primaries from the companion pre-registrations, as recorded in
    # research/RESULTS_LEDGER.md (research/holm_primary_tests.py). Not recomputed here.
    EXT = [1.8e-20, 1.2e-14, 1.7e-13, 7.07e-6, 0.0115, 2.30e-5]
    ext_ps = ps + EXT
    eh, eb = holm(ext_ps), bh(ext_ps)
    print(f"\nSensitivity 4, all of the above plus the 6 companion-registration retrieval primaries as recorded in "
          f"RESULTS_LEDGER.md: m = {len(ext_ps)}; Holm < 0.05: {sum(x < 0.05 for x in eh)}; "
          f"BH < 0.05: {sum(x < 0.05 for x in eb)}")
    for i in all_idx:
        if ROWS[i]["p"] < 0.2:
            print(f"  A{ROWS[i]['amend']:<10} {ROWS[i]['arms'][:52]:<52} Holm {fmt(eh[i]):>8}  BH {fmt(eb[i]):>8}")

    # ------------------------------------------------------------ session noise
    print("\nSESSION NOISE: identical arm configurations run in different sessions (resolved, paired by task)")
    print("pair | tasks | resolved a / b | only a / only b | discordant | rate")
    NOISE = [
        ("N (v81_noskill)", ["N16", "N129", "N67", "A30_N", "A32_N", "A37_N"]),
        ("G (v81_grep)", ["G16", "G129", "G67"]),
        ("R-E4B (v81e4b_rank)", ["R-E4B_run1", "R-E4B_run2"]),
        ("G-E4B (v81e4b_grep)", ["G-E4B16", "G-E4B56"]),
        ("W-E4B (v81e4b_window)", ["W-E4B16", "W-E4B56"]),
    ]
    n72 = []
    for label, runs in NOISE:
        print(f"{label}")
        for i in range(len(runs)):
            for j in range(i + 1, len(runs)):
                n, ra, rb, oa, ob = pair(runs[i], runs[j])
                if n == 0:
                    continue
                print(f"  {runs[i]} vs {runs[j]} | {n} | {ra} / {rb} | {oa} / {ob} | {oa + ob} | {(oa + ob) / n:.3f}")
                if label.startswith("N") and n == 72:
                    n72.append((runs[i], runs[j], oa + ob))
    # Scorable-only view of the N pairs (the 72-task design).
    print("N pairs restricted to the 72 scorable tasks:")
    allN = []
    runs = ["N16", "N129", "N67", "A30_N", "A32_N", "A37_N"]
    for i in range(len(runs)):
        for j in range(i + 1, len(runs)):
            n, ra, rb, oa, ob = pair(runs[i], runs[j], SCORABLE)
            if n:
                allN.append((n, oa + ob))
                print(f"  {runs[i]} vs {runs[j]} | {n} | {ra} / {rb} | {oa} / {ob} | {oa + ob} | {(oa + ob) / n:.3f}")
    d72 = sum(x[2] for x in n72) / (72 * len(n72))
    dall = sum(d for n, d in allN) / sum(n for n, d in allN)
    print(f"N pairs with all 72 scorable tasks: {[(a, b, d) for a, b, d in n72]}; pooled rate {d72:.4f} "
          f"({sum(x[2] for x in n72)} of {72 * len(n72)} task-pairs)")
    print(f"All N pairs, scorable overlap pooled: rate {dall:.4f} ({sum(d for n, d in allN)} of {sum(n for n, d in allN)})")

    # ------------------------------------------------------------ minimum detectable difference
    def power(n, p10, p01, alpha=0.05):
        """Exact power of the two-sided exact McNemar at level alpha: enumerate (only a, only b) ~ trinomial."""
        pc = 1 - p10 - p01
        tot = 0.0
        for b in range(n + 1):
            for c in range(n + 1 - b):
                if mcnemar(b, c) < alpha + 1e-12:
                    tot += (comb(n, b) * comb(n - b, c) * p10 ** b * p01 ** c * pc ** (n - b - c))
        return tot

    def mdd(n, d0, alpha=0.05, target=0.8):
        """Smallest effect delta (only-a minus only-b probability per task) with power >= target, when the arms
        also disagree by session noise d0 split evenly: p10 = d0/2 + delta, p01 = d0/2. Bisection on delta."""
        lo, hi = 0.0, 1 - d0
        if power(n, d0 / 2 + hi, d0 / 2, alpha) < target:
            return None
        for _ in range(40):
            mid = (lo + hi) / 2
            if power(n, d0 / 2 + mid, d0 / 2, alpha) >= target:
                hi = mid
            else:
                lo = mid
        return hi

    print("\nMINIMUM DETECTABLE DIFFERENCE (exact two-sided McNemar, alpha 0.05, power 0.80, exact enumeration)")
    print("Model: per task, arm a wins with probability d0/2 + delta and loses with d0/2, where d0 is the observed")
    print("between-session discordance rate of identical N runs (noise floor). MDD = n x delta in expected net tasks.")
    same = [("A30_think1024", "A30_N"), ("A30_think0", "A30_N"), ("A32_think8192", "A32_N")]
    print("Reference, same-session arm pairs (different arms, one session): " +
          "; ".join(f"{a} vs {b} {pair(a, b)[3] + pair(a, b)[4]} of 72 discordant" for a, b in same) +
          ". Within-session noise is not measured directly (no session ran N twice).")
    for label, d0 in [("pooled, the three 72-task N pairs", d72), ("lowest N pair (4 of 72)", 4 / 72),
                      ("highest N pair (10 of 72)", 10 / 72), ("all N pairs, scorable overlap", dall),
                      ("no noise (d0 = 0)", 0.0)]:
        out = []
        for n in (72, 39, 33):
            dl = mdd(n, d0)
            out.append(f"n={n}: net {n * dl:.2f} tasks (wins {n * (d0 / 2 + dl):.2f} vs losses {n * d0 / 2:.2f})"
                       if dl is not None else f"n={n}: not reachable")
        print(f"  d0 = {d0:.4f} ({label}): " + "; ".join(out))
    print("  Power at the observed amendment 37 effect, V2 vs N (7 vs 1 of 39, i.e. p10 = 7/39, p01 = 1/39):")
    for n in (33, 39, 72):
        print(f"    n = {n}: power {power(n, 7 / 39, 1 / 39):.3f}")
