"""Compute-efficiency analysis of the 72 locally scorable tasks (offline; uses only committed per-task results).
Run from benchmark/harness_audit. Inputs: ../gemma_agent/selftest_results/*.csv and amendment30_diag_summary.csv.
1. Task x run matrix of resolved for 31B (and E4B on its subsets).
2. Per-task stability: always solved, never solved, flipping.
3. GPU seconds per task and the share spent on tasks that were never discordant in any 31B run.
4. Back-test: each registered comparison re-tested on a subset chosen WITHOUT that comparison's session
   (leave-one-session-out), under two selection rules: keep flipping tasks only; drop never-solved only."""
import csv, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); SR = os.path.join(HERE, "..", "gemma_agent", "selftest_results")
T72 = [t.strip() for t in open(os.path.join(HERE, "scorable_tasks_72.txt")) if t.strip()]
def load(path, agent=None):
    out = {}
    for r in csv.DictReader(open(path)):
        if agent and r["agent"] != agent: continue
        out[r["task"]] = (r["resolved"] == "True", float(r["seconds"] or 0))
    return out
A30 = os.path.join(HERE, "amendment30_diag_summary.csv")
RUNS31 = [  # name, session, data
    ("G129_grep", "S_all129_grep", load(os.path.join(SR, "selftest129_v81_grep.csv"))),
    ("N129_noskill", "S_all129_noskill", load(os.path.join(SR, "selftest129_v81_noskill.csv"))),
    ("G67_grep", "S_67fa", load(os.path.join(SR, "selftest67fa_v81_grep.csv"))),
    ("B72_budget", "S_budget72", load(os.path.join(SR, "selftest72_v81_budget.csv"))),
    ("A30_N", "S_a30", load(A30, "arm_N_noskill")),
    ("A30_think0", "S_a30", load(A30, "arm_N_think0")),
    ("A30_think1024", "S_a30", load(A30, "arm_N_think1024")),
    ("A30_CP31", "S_a30", load(A30, "arm_CP31_completeness")),
]
A32 = os.path.join(HERE, "amendment32_diag_summary.csv")  # committed copy of the amendment 32 notebook output
if os.path.exists(A32):
    for arm in ("arm_N_noskill", "arm_N_think8192", "arm_N_editorder"):
        RUNS31.append(("A32_" + arm.replace("arm_", ""), "S_a32", load(A32, arm)))
for name, s, d in RUNS31:
    print(f"{name:18s} session {s:17s} scorable tasks present {sum(t in d for t in T72):2d}  resolved {sum(d[t][0] for t in T72 if t in d):2d}")
full = [t for t in T72 if all(t in d for _, _, d in RUNS31)]
print(f"\ntasks present in every 31B run: {len(full)} of {len(T72)}")
def status(t, runs):
    v = [d[t][0] for _, _, d in runs if t in d]
    return "always" if all(v) else "never" if not any(v) else "flip"
st = {t: status(t, RUNS31) for t in T72}
for k in ("always", "never", "flip"):
    print(f"  {k:6s} solved across all {len(RUNS31)} runs: {sum(v == k for v in st.values())}")
# GPU seconds
tot = sum(d[t][1] for _, _, d in RUNS31 for t in T72 if t in d)
unin = sum(d[t][1] for _, _, d in RUNS31 for t in T72 if t in d and st[t] != "flip")
never_s = sum(d[t][1] for _, _, d in RUNS31 for t in T72 if t in d and st[t] == "never")
print(f"\nagent seconds over all 31B runs: {tot:.0f}; on always/never tasks {unin:.0f} ({unin/tot*100:.1f}%); on never-solved tasks {never_s:.0f} ({never_s/tot*100:.1f}%)")
for k in ("always", "never", "flip"):
    xs = [d[t][1] for _, _, d in RUNS31 for t in T72 if t in d and st[t] == k]
    print(f"  mean seconds per task-run, {k}: {sum(xs)/len(xs):.0f} (n = {len(xs)})")
def mcn(a, b, keys):
    x = sum(a[t][0] and not b[t][0] for t in keys); y = sum(b[t][0] and not a[t][0] for t in keys); n = x + y
    return x, y, (1.0 if n == 0 else min(1, 2 * sum(math.comb(n, k) for k in range(min(x, y) + 1)) / 2 ** n))
R = {n: d for n, _, d in RUNS31}; S = {n: s for n, s, _ in RUNS31}
COMPS = [("A30_think0", "A30_N"), ("A30_think1024", "A30_N"), ("A30_CP31", "A30_N"), ("B72_budget", "G129_grep"), ("N129_noskill", "G129_grep")]
if os.path.exists(A32):
    COMPS += [("A32_N_think8192", "A32_N_noskill"), ("A32_N_editorder", "A32_N_noskill")]
print("\nBack-test (selection excludes every run from the compared arms' sessions):")
print("comparison | full 72: only-a, only-b, p | rule flip-only: tasks, only-a, only-b, p | rule drop-never: tasks, only-a, only-b, p")
for a, b in COMPS:
    keys = [t for t in T72 if t in R[a] and t in R[b]]
    others = [r for r in RUNS31 if r[1] not in (S[a], S[b])]
    sel = {t: status(t, others) for t in keys if any(t in d for _, _, d in others)}
    flip = [t for t in keys if sel.get(t, "flip") == "flip"]; dn = [t for t in keys if sel.get(t, "flip") != "never"]
    f0, f1, f2 = mcn(R[a], R[b], keys); g = mcn(R[a], R[b], flip); h = mcn(R[a], R[b], dn)
    print(f"{a} vs {b} | {len(keys)}: {f0}, {f1}, {f2:.3g} | {len(flip)}: {g[0]}, {g[1]}, {g[2]:.3g} | {len(dn)}: {h[0]}, {h[1]}, {h[2]:.3g}")
# E4B
E = [("E4B_rank", load(os.path.join(SR, "selftest46_v81e4b_rank.csv"))),
     ("E4B_rank_b", load(os.path.join(SR, "selftest46_e4b_rank_vs_rankcheck.csv"), "v81e4b_rank")),
     ("E4B_rankcheck", load(os.path.join(SR, "selftest46_e4b_rank_vs_rankcheck.csv"), "v81e4b_rankcheck")),
     ("E4B_grep56", load(os.path.join(SR, "selftest56_v81e4b_grep.csv"))),
     ("E4B_window56", load(os.path.join(SR, "selftest56_v81e4b_window.csv")))]
common = [t for t in T72 if all(t in d for _, d in E)]
est = {t: status(t, [(n, "", d) for n, d in E]) for t in common}
print(f"\nE4B: {len(E)} runs, tasks common to all {len(common)}; always {sum(v=='always' for v in est.values())}, never {sum(v=='never' for v in est.values())}, flip {sum(v=='flip' for v in est.values())}")
print("31B never-solved tasks:", sorted(t for t, v in st.items() if v == "never"))
# Noise: the same N configuration run in different sessions.
NOISE = [("A30_N", "N129_noskill")] + ([("A30_N", "A32_N_noskill"), ("A32_N_noskill", "N129_noskill")] if os.path.exists(A32) else [])
for x, y in NOISE:
    p = sum(R[x][t][0] and not R[y][t][0] for t in T72); q = sum(R[y][t][0] and not R[x][t][0] for t in T72)
    print(f"noise, same N config in two sessions: {x} vs {y}: resolved {sum(R[x][t][0] for t in T72)} vs {sum(R[y][t][0] for t in T72)}, discordant {p} + {q} = {p+q} of 72")
for name in [n for n in R if n.startswith(("A30_", "A32_"))]:
    s = [R[name][t][1] for t in T72]; ns = [R[name][t][1] for t in T72 if st[t] == "never"]
    print(f"{name}: agent hours over 72 tasks {sum(s)/3600:.2f}; on the {len(ns)} never-solved tasks {sum(ns)/3600:.2f} ({sum(ns)/sum(s)*100:.0f}%)")

# Amendment 36 (adopted): frozen screening set = the 72 scorable tasks minus the tasks never solved in the runs above.
SCREEN = [t for t in T72 if st[t] != "never"]
open(os.path.join(HERE, "screening_tasks_39.txt"), "w").write("\n".join(SCREEN) + "\n")
print(f"screening set written: {len(SCREEN)} tasks (screening_tasks_39.txt)")
