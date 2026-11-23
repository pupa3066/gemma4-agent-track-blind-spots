"""Registered analysis of amendment 37 (31B screening session on the 39-task set: N vs check every edit vs lean output),
written before any run. Run from the folder holding the notebook output of agent-31b-check-edits-lean-output-vs-n-39tasks.
Usage: python analyze_amendment37.py [N_arm V2_arm LO_arm]  (arm names default to this session's; the override exists only
for the dry run on an earlier session's output)."""
import csv, glob, json, os, re, statistics as st, sys
from math import comb
N, V2, LO = sys.argv[1:4] if len(sys.argv) >= 4 else ("arm_N_noskill", "arm_N_check_every_edit", "arm_N_lean_output")
HERE = os.path.dirname(os.path.abspath(__file__))
SCREEN = [t.strip() for t in open(os.path.join(HERE, "screening_tasks_39.txt")) if t.strip()]
R = list(csv.DictReader(open("diag_summary.csv"))); A = {}
for r in R: A.setdefault(r["agent"], {})[r["task"]] = r
T = [t for t in SCREEN if all(t in A.get(a, {}) for a in (N, V2, LO))]
print(f"screening tasks with a result in all three arms: {len(T)} of {len(SCREEN)} "
      f"(missing per arm: { {a: sorted(set(SCREEN) - set(A.get(a, {}))) for a in (N, V2, LO)} })")
def mcnemar(a, b, keys):
    x = sum(1 for t in keys if a[t] and not b[t]); y = sum(1 for t in keys if b[t] and not a[t]); n = x + y
    return x, y, (1.0 if n == 0 else min(1, 2 * sum(comb(n, k) for k in range(min(x, y) + 1)) / 2 ** n))
BREAK = re.compile(r"SyntaxError|IndentationError|ImportError while importing|ERROR collecting")
def broken_final(a, t):  # the scorer's test run on the final patch shows a compile or import/collection error
    f = os.path.join("test_output", f"{a}__{t}.txt")
    return bool(os.path.exists(f) and BREAK.search(open(f, errors="replace").read()))
def edits(a):
    tot = brk = 0; tasks = set()
    for f in glob.glob(f"results_{a}/traces/*.json"):
        t = f.split("trace_")[1][:-5]
        if t not in T: continue
        for s in json.load(open(f))["steps"]:
            for tc in s.get("tool_calls") or []:
                if tc.get("function_name") != "edit_file": continue
                g = tc.get("arguments") or {}; g = g if isinstance(g, dict) else {}; tot += 1
                if not ("old_string" in g and "new_string" in g): brk += 1; tasks.add(t)
    return tot, brk, len(tasks)
def tokens(a):
    out = []
    for t in T:
        f = glob.glob(f"results_{a}/traces/trace_{t}.json")
        if f: out.append(json.load(open(f[0])).get("final_metrics", {}).get("total_completion_tokens", 0))
    return st.median(out) if out else None
res = {a: {t: A[a][t]["resolved"] == "True" for t in T} for a in (N, V2, LO)}
lim = {a: {t: float(A[a][t]["seconds"] or 0) >= 470 for t in T} for a in (N, V2, LO)}
brk = {a: {t: broken_final(a, t) for t in T} for a in (N, V2, LO)}
for a in (N, V2, LO):
    secs = [float(A[a][t]["seconds"] or 0) for t in T]; tot, b, bt = edits(a)
    print(f"{a:24s} resolved {sum(res[a].values()):2d}/{len(T)} | ended at the 8-minute limit {sum(lim[a].values()):2d} | "
          f"final patch breaks compile/import {sum(brk[a].values()):2d} | mean minutes {st.mean(secs)/60:.2f} | "
          f"median completion tokens {tokens(a)} | edit_file calls {tot}, lacking old_string {b} in {bt} tasks")
p1 = mcnemar(res[V2], res[N], T)
x, y, p2 = mcnemar(brk[N], brk[V2], T)  # x = only N broken (V2 fixed), y = only V2 broken
p3x, p3y, p3 = mcnemar(lim[N], lim[LO], T)  # only N at limit vs only LO at limit
print(f"\nPrimary 1, resolved V2 vs N (only V2, only N, p): {p1}")
print(f"Primary 2, final patch breaks compile/import, N vs V2 (only N, only V2, p): {(x, y, p2)}  prediction: fewer with V2")
print(f"Primary 3, ended at the 8-minute limit, N vs LO (only N, only LO, p): {(p3x, p3y, p3)}  prediction: fewer with LO")
ps = [p1[2], p2, p3]; o = sorted(range(3), key=lambda i: ps[i]); adj = [0] * 3; run = 0
for r, i in enumerate(o): run = max(run, min(1, (3 - r) * ps[i])); adj[i] = run
print("Holm-adjusted p (V2 resolved, V2 broken final patch, LO time limit):", [round(v, 4) for v in adj])
print("Secondary, resolved LO vs N:", mcnemar(res[LO], res[N], T))
for a in (V2, LO):
    w, l, _ = mcnemar(res[a], res[N], T)
    print(f"Screening rule {a}: only-arm wins {w}, only-N wins {l} -> {'DROPPED (worse than N)' if l > w else 'KEPT for the 72-task confirmation'}")
