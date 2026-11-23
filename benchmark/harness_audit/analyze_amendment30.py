"""Registered analysis of amendment 30 and its addenda (31B: N vs thinking 0 vs thinking 1024 vs completeness check).
Run from the folder holding the notebook output of agent-31b-thinking-off-completeness-vs-n-72tasks."""
import csv, json, glob, importlib.util, os, statistics as st
from math import comb
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("fs", os.path.join(HERE, "failure_stages.py")); fs = importlib.util.module_from_spec(spec); spec.loader.exec_module(fs)
R = list(csv.DictReader(open("diag_summary.csv"))); A = {}
for r in R: A.setdefault(r["agent"], {})[r["task"]] = r
arms = list(A); T = sorted(A["arm_N_noskill"])
res = {a: {t: A[a][t]["resolved"] == "True" for t in T} for a in arms}
def mcnemar(a, b, keys):
    x = sum(1 for t in keys if a[t] and not b[t]); y = sum(1 for t in keys if b[t] and not a[t]); n = x + y
    return x, y, (1.0 if n == 0 else min(1, 2 * sum(comb(n, k) for k in range(min(x, y) + 1)) / 2 ** n))
def hunks(tid, tr):
    gf, _ = fs.gold(fs.TASKS[tid]["patch"]); allh = [(f, a, b) for f, r in gf.items() for a, b in r]; hit = set()
    for name, args, obs in fs.calls(tr):
        fp = (args.get("filepath") or "").lstrip("./")
        if fp not in gf: continue
        if name == "write_file": hit |= {h for h in allh if h[0] == fp}
        elif name == "edit_file":
            for m in fs.HUNK.finditer(obs.replace("\\n", "\n")):
                a = int(m.group(1)); n = int(m.group(2) or 1)
                hit |= {h for h in allh if h[0] == fp and fs.overlap(a, a + max(n, 1) - 1, [(h[1], h[2])])}
    return len(allh), len(hit)
info = {}
for a in arms:
    hk, tok, lim, stage = {}, [], 0, {}
    for t in T:
        f = glob.glob(f"results_{a}/traces/trace_{t}.json")
        if f:
            tr = json.load(open(f[0])); hk[t] = hunks(t, tr); tok.append(tr.get("final_metrics", {}).get("total_completion_tokens", 0))
            if not res[a][t]:
                c = fs.classify(t, tr); stage[t] = c["stage"] if c else None
        lim += float(A[a][t]["seconds"] or 0) >= 470
    info[a] = dict(hk=hk, lim=lim, tok=st.median(tok) if tok else None, stage=stage)
    from collections import Counter
    print(f"{a:26s} resolved {sum(res[a].values()):2d}/72 | ended at the 8-minute limit {lim:2d} | median completion tokens "
          f"{info[a]['tok']} | failure stages {dict(Counter(info[a]['stage'].values()))}")
print()
p_t0 = mcnemar(res["arm_N_think0"], res["arm_N_noskill"], T); p_t1 = mcnemar(res["arm_N_think1024"], res["arm_N_noskill"], T)
print("N-think0 vs N:", p_t0); print("N-think1024 vs N:", p_t1)
multi = [t for t in T if info["arm_N_noskill"]["hk"].get(t, (0, 0))[0] > 1 and t in info["arm_CP31_completeness"]["hk"]]
full = {a: {t: info[a]["hk"][t][1] == info[a]["hk"][t][0] for t in multi} for a in ("arm_N_noskill", "arm_CP31_completeness")}
p_cp = mcnemar(full["arm_CP31_completeness"], full["arm_N_noskill"], multi)
print(f"CP31 every-hunk touched, {len(multi)} multi-hunk tasks: CP31 {sum(full['arm_CP31_completeness'].values())} vs N {sum(full['arm_N_noskill'].values())}:", p_cp)
print("CP31 resolved vs N (secondary):", mcnemar(res["arm_CP31_completeness"], res["arm_N_noskill"], T))
ps = [p_t0[2], p_t1[2], p_cp[2]]; o = sorted(range(3), key=lambda i: ps[i]); adj = [0] * 3; run = 0
for r, i in enumerate(o): run = max(run, min(1, (3 - r) * ps[i])); adj[i] = run
print("Holm-adjusted p (think0, think1024, CP31 hunks):", [round(v, 4) for v in adj])
print("N-think1024 vs N-think0 (secondary):", mcnemar(res["arm_N_think1024"], res["arm_N_think0"], T))
