"""Registered analysis of amendment 32 (31B: N vs thinking budget 8192 vs edit_file argument order), written before
the outputs were read. Run from the folder holding the notebook output of agent-31b-think8192-edit-order-vs-n-72tasks."""
import ast, csv, glob, json, statistics as st
from math import comb
R = list(csv.DictReader(open("diag_summary.csv"))); A = {}
for r in R: A.setdefault(r["agent"], {})[r["task"]] = r
N, T8, EO = "arm_N_noskill", "arm_N_think8192", "arm_N_editorder"
T = sorted(set.intersection(*(set(A[a]) for a in (N, T8, EO))))
print(f"paired tasks with a result in all three arms: {len(T)} (missing per arm: "
      f"{ {a: sorted((set(A[N]) | set(A[T8]) | set(A[EO])) - set(A[a])) for a in (N, T8, EO)} })")
res = {a: {t: A[a][t]["resolved"] == "True" for t in T} for a in (N, T8, EO)}
def mcnemar(a, b, keys):
    x = sum(1 for t in keys if a[t] and not b[t]); y = sum(1 for t in keys if b[t] and not a[t]); n = x + y
    return x, y, (1.0 if n == 0 else min(1, 2 * sum(comb(n, k) for k in range(min(x, y) + 1)) / 2 ** n))
def fisher(a, b, c, d):  # two-sided Fisher exact for [[a, b], [c, d]]
    n1, n2, k, n = a + b, c + d, a + c, a + b + c + d
    p = lambda x: comb(n1, x) * comb(n2, k - x) / comb(n, k)
    p0 = p(a); return min(1.0, sum(p(x) for x in range(max(0, k - n2), min(k, n1) + 1) if p(x) <= p0 * (1 + 1e-9)))
def edits(a):
    tot = brk = oldfirst = 0; tasks = set()
    for f in glob.glob(f"results_{a}/traces/*.json"):
        t = f.split("trace_")[1][:-5]
        for s in json.load(open(f))["steps"]:
            for tc in s.get("tool_calls") or []:
                if tc.get("function_name") != "edit_file": continue
                g = tc.get("arguments") or {}; g = g if isinstance(g, dict) else {}; tot += 1
                ks = [k for k in g if k in ("old_string", "new_string")]
                oldfirst += bool(ks) and ks[0] == "old_string"
                if not ("old_string" in g and "new_string" in g): brk += 1; tasks.add(t)
    return tot, brk, oldfirst, len(tasks)
info = {}
for a in (N, T8, EO):
    secs = [float(A[a][t]["seconds"] or 0) for t in T]; tot, brk, of, bt = edits(a); info[a] = (tot, brk)
    print(f"{a:18s} resolved {sum(res[a].values()):2d}/{len(T)} | ended at the 8-minute limit {sum(s >= 470 for s in secs):2d} | "
          f"mean minutes per task {st.mean(secs)/60:.2f} | edit_file calls {tot}, lacking old_string {brk} "
          f"({brk/max(tot,1):.0%}), in {bt} tasks | written old_string first {of}/{tot}")
p1 = mcnemar(res[T8], res[N], T)
(tn, bn), (te, be) = info[N], info[EO]; p2 = fisher(be, te - be, bn, tn - bn)
print("\nPrimary 1, resolved N-think8192 vs N (wins, losses, p):", p1)
print(f"Primary 2, broken edit-call share N-editorder {be}/{te} vs N {bn}/{tn}: Fisher p = {p2:.4g}")
ps = [p1[2], p2]; o = sorted(range(2), key=lambda i: ps[i]); adj = [0, 0]; run = 0
for r, i in enumerate(o): run = max(run, min(1, (2 - r) * ps[i])); adj[i] = run
print("Holm-adjusted p (think8192 resolved, editorder broken share):", [round(v, 4) for v in adj])
print("Secondary, resolved N-editorder vs N:", mcnemar(res[EO], res[N], T))
mn = st.mean(float(A[N][t]["seconds"] or 0) for t in T) / 60
for a in (T8, EO):
    m = st.mean(float(A[a][t]["seconds"] or 0) for t in T) / 60
    ok = sum(res[a].values()) > sum(res[N].values()) and m <= mn
    print(f"Entry rule {a}: more resolved than N and mean minutes {m:.2f} <= N's {mn:.2f} -> {'REPLACES N' if ok else 'N stays'}")
