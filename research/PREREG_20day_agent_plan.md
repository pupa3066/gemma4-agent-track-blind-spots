# Pre-registration: carrying the coverage results to agent task success (Agent Track, 20 days)

Registered 2026-11-12, before any of the arms below has a leaderboard result. The commit time of this file is the
registration time. Companion to research/PREREG_agent_retrieval_order.md (amendments 1 to 7).

## Question

Does the share of the repository an agent's localizer can see change how many tasks the agent resolves?
Retrieval experiments (benchmark/CURRENT_STATE.md) show that a retriever cannot find code it never indexed, and
the competition's code index contains no async functions (benchmark/harness_audit/). This plan tests whether
those blind spots change task success.

## Design rule learned from the self-tests

Arms differ in what the agent has, not in what it is told: in the v8.1 self-test the agent ignored an instruction
to call the harness search tool first (amendment 6). Every arm below shares the v8.1 lexical files
(benchmark/gemma_agent/submission_v81_lexical) and changes one thing.

| Arm | Directory | The one change |
|---|---|---|
| L | submission_v81_lexical | none: BM25 skill over every non-test .py file |
| N | submission_v81_noskill | BM25 skill and its step-0 block removed; harness tools and grep remain |
| C50 | submission_v81_cov50 | BM25 skill indexes a fixed half of the files (SHA-256 of the path, even values) |
| A0 | submission_v81_noasync | BM25 skill skips every line inside an async function, as the harness index does |

## Two instruments

1. **Self-test on published tasks (paired, per task).** Each arm runs with benchmark/gemma_agent/diag_agent_selftest.ipynb
   on the same published tasks, drawn with random.Random(0).sample from tasks.jsonl, 32 tasks if GPU quota allows and
   16 otherwise, each arm's eval_config.yaml budget. Each arm must produce patches in the self-test before it is
   submitted. Outcome: resolved per task. Test: exact two-sided McNemar of each arm against L.
   Secondary analysis: the same test restricted to tasks whose reference patch edits an async function
   (benchmark/harness_audit/ task audit), where A0 and N are predicted to lose most.
2. **Leaderboard (hidden tasks, totals only).** One submission per team per UTC day, starting 2026-11-13.

## Leaderboard schedule

| Days (UTC, from 2026-11-13) | Submission |
|---|---|
| 1 to 4 | L, N, C50, A0 |
| 5 to 8 | L, N, C50, A0 (second replicate) |
| 9 to 12 | L, N, C50, A0 (third replicate) |
| 13 to 20 | replicates of the two arms with the largest mean difference, alternating; any day may be skipped |

An arm that fails its self-test is replaced in the schedule by the next arm and repaired before its slot.

## Analysis, fixed in advance

- Report every leaderboard score with its date and the commit of the submitted zip.
- Noise: the spread of the three replicates of each arm.
- Arm comparison on the leaderboard: exact one-sided permutation test on the three replicate scores of an arm against
  the three of L (smallest attainable p = 0.05). A difference is reported only if that test gives p of at most 0.05;
  otherwise it is reported as not detected.
- Self-test comparison: as in instrument 1.

## Predictions

- L resolves at least as many tasks as N, C50 and A0.
- The C50 and A0 deficits, if any, concentrate on tasks whose fix lies in code they cannot see (files outside the
  kept half, or async functions).
- With 58 hidden tasks and reported noise of about two tasks between identical submissions, only differences of
  several tasks are detectable; null results are reported as not detected, not as equivalence.

## Final selections

Up to two final leaderboard selections: the arm with the highest mean replicate score, and L if it is not that arm.

## Contingency: if the competition data or harness changes (registered before any change)

The audit in benchmark/harness_audit/ measured the competition data released on 13 October 2026.

- If a new data or harness version is released, the audit is re-run on it with the same script, and the version and
  date are recorded with every later result.
- If the code graph gains async functions, arm N is submitted once before the change takes effect (if a slot allows)
  and once after it, with no other change; the difference is reported as the effect of the index change on task
  success. Arm A0 is kept as a deliberate recreation of the old gap.
- Scores from different data versions are never pooled or compared without stating the versions.

## Amendment 1 (recorded 2026-11-12 16:08 MT, before any leaderboard result of this plan)

The organizers state (competition discussion "Note on Code Graphs for Async Functions", 5 October 2026) that none of
the private-repository tasks used for scoring touch an async function. On the leaderboard, A0 is therefore
reclassified as a negative control: it is predicted to match L, and a difference would point to something other
than async coverage. The async effect of A0 is tested only on published tasks with the self-test harness, using the
secondary analysis above. All other arms, tests and the schedule are unchanged.

## Amendment 2 (recorded 2026-11-12 16:40 MT, before any result of these arms)

Small-model arms for the organizers' small-model prize (Gemma E2B or E4B, one of a team's two final submissions):
L-E4B = submission_v81e4b_lexical and N-E4B = submission_v81e4b_noskill, identical to L and N except the model line
(gemma-4-e4b-it-qat-w4a16-ct). One change per arm, so model size is the only difference from L and N.

Self-test first, no leaderboard slot: both arms on the same 16 published tasks as L and N, with the same harness and
budgets. Predictions: (1) each E4B arm resolves no more tasks than its 31B counterpart; (2) exploratory, L-E4B
resolves at least as many tasks as N-E4B, on the view that a smaller model gains more from retrieval that reaches
every file. Tests: exact McNemar per pair; with 16 tasks only large differences are detectable and a null is reported
as not detected. Any use of a leaderboard slot for an E4B arm, and the choice of final submissions (intended: one 31B
and one E4B), is registered here before that submission.

## Amendment 3 (recorded 2026-11-12 16:47 MT, before any result of the E4B arms)

Decision rule for the E4B arms. After the 16-task self-tests of amendment 2 finish:
- If at least one E4B arm resolves one or more of the 16 tasks, the E4B arm that resolves more tasks (L-E4B on a
  tie) is called E. Otherwise no E4B arm is submitted and the schedule below reverts to the original.
- E takes three leaderboard slots, on days 2, 6 and 10, and the original rotation moves back by one day each time:

| Days | Arms |
|---|---|
| 1 | L (submitted 2026-11-13 00:00 UTC) |
| 2 to 5 | E, N, C50, A0 |
| 6 to 9 | E, L, N, C50 |
| 10 to 13 | E, A0, L, N |
| 14 to 15 | C50, A0 (third replicates complete) |
| 16 to 20 | replicate the largest registered difference, as in the original plan |

Final submissions: the 31B arm with the highest mean public score over its replicates, and E, so the team is eligible
for both the main ranking and the small-model prize. Ties go to the arm with more replicates. The choice is recorded
here before it is made on Kaggle.

## Outcome of amendments 2 and 3 (recorded 2026-11-12 17:05 MT)

16 published tasks, same harness and budgets: L-E4B resolved 2 (patches 16), N-E4B resolved 1 (patches 13); the 31B
arms L and N resolved 4 each. L-E4B vs N-E4B: one task only L-E4B, none only N-E4B, exact McNemar p = 1.0.
L-E4B vs L: p = 0.5; N-E4B vs N: p = 0.25. Prediction 1 (E4B resolves no more than 31B) holds; prediction 2
(L-E4B at least N-E4B) holds; no difference is detected at this size. Decision rule: both E4B arms resolve at
least one task and L-E4B resolves more, so E = L-E4B and takes the day-2 slot of the amendment 3 schedule.
Files: benchmark/gemma_agent/selftest_results/selftest16_v81e4b_lexical.csv and selftest16_v81e4b_noskill.csv.

## Amendment 4 (recorded 2026-11-12 17:09 MT, before the leaderboard score of arm L)

Defect found in the BM25 skill. The traces of every BM25 arm (L, C50, A0 on 31B; L-E4B) show the skill script ranked
its own skill folder (scripts/localize.py, scores 0.00) in 15 of 16 tasks, not the repository. The script searches
/workspace if that path exists, else its working directory; skill scripts run outside the agent's sandbox, where the
repository is not at /workspace (in the self-test it is under /tmp/swegemma_sandbox_*). So no BM25 arm searched the
repository: L, C50 and A0 differ from N only by one uninformative first call, and the 16-task comparisons of L, N,
C50, A0, L-E4B and N-E4B do not test coverage. They stand as measurements of those configurations, not of BM25.
The leaderboard submission of L (ref 58287913) has the same defect and is reported as such.

Consequences: the E selection of amendment 3 is withdrawn, and no BM25 arm is submitted until a corrected
localizer is shown in the traces to rank repository files. The corrected design runs lexical search inside the
sandbox through run_command, where the repository is visible. Its arms are registered here before any result.

## Amendment 5 (recorded 2026-11-12 17:10 MT, before any result of these arms)

Corrected localizer. G = submission_v81_grep (31B) and G-E4B = submission_v81e4b_grep: identical to N and N-E4B except
the prompt, whose first step is a grep over every Python file run through run_command inside the sandbox, where the
repository is visible (full-coverage literal search), and whose step 1 no longer forbids repository-wide grep.
Gate before any leaderboard use: in the self-test traces, the first call is that grep and it prints repository paths
in most tasks. Tests: G vs N and G-E4B vs N-E4B, exact McNemar on the same 16 published tasks; a null is reported as
not detected. Small-model levers, each one change from the better E4B arm and registered before its result: a
prompt shortened for a small model, then a larger budget (the measured E4B runs used 7 to 26 of 28 tool calls and
1 to 7 of 8 minutes, so this lever is ranked last). A distillation LoRA (31B trajectories that resolved published
tasks, tested on held-out tasks) is considered only if these plateau, and registered before training.

## Outcome of amendment 5 (recorded 2026-11-12 19:10 MT)

Gate: the first call was the grep in 16 of 16 tasks for both arms, and its output listed repository .py paths in
12 of 16 (G) and 14 of 16 (G-E4B), so both pass. 16 published tasks: G resolved 5 (patches 13), N 4; G only
fastapi_5624 and rich_3777, N only rich_3480, exact McNemar p = 1.0. G-E4B resolved 1 (patches 15), N-E4B 1; each
resolved one task the other did not, p = 1.0. No difference is detected at this size.
Files: benchmark/gemma_agent/selftest_results/selftest16_v81_grep.csv and selftest16_v81e4b_grep.csv.

## Amendment 6 (recorded 2026-11-12 20:15 MT, before any result of this arm)

S-E4B = submission_v81e4b_short: identical to G-E4B except the prompt, rewritten for a small model (668 to 226
words, five numbered steps). G-E4B is the base because it tied N-E4B (1 of 16 each) and passes the trace gate. The
rewrite keeps the in-sandbox grep first step and adds one rule motivated by measured traces: edit existing files only
with edit_file, never write_file (G-E4B produced patches of 23,723 and 178,225 characters, consistent with whole-file
rewrites). Test: S-E4B vs G-E4B, exact McNemar on the same 16 published tasks; secondary, the number of patches over
10,000 characters. A null is reported as not detected.

## Outcome of amendment 6 (recorded 2026-11-12 20:53 MT)

S-E4B resolved 1 of 16 (fastapi_14077), G-E4B 1 (rich_2725); each resolved one the other did not, exact McNemar
p = 1.0, no difference detected. Secondary: patches over 10,000 characters fell from 2 to 0, so the edit_file rule
removed whole-file rewrites; patches 13 vs 15. Gate passed (grep first in 16 of 16, repository paths in 12).
File: benchmark/gemma_agent/selftest_results/selftest16_v81e4b_short.csv.

## Amendment 7 (recorded 2026-11-12 20:52 MT, before any result of these runs)

Full-set paired test. G and N run with the self-test harness on all 129 published tasks (same budgets, 4 tasks in
parallel). Primary: G vs N, exact McNemar over 129 paired tasks; prediction G resolves at least as many as N.
Secondary, fixed now: (a) the 113 tasks outside the 16-task set; (b) the 21 tasks whose reference patch edits an async
function (benchmark/harness_audit/TASK_AUDIT_all129.json): fastapi_15030, fastapi_14962, fastapi_15023, fastapi_14986, fastapi_14978, fastapi_14099, fastapi_14609, fastapi_14487, fastapi_14306, fastapi_14448, fastapi_14419, fastapi_14262, fastapi_14077, httpx_3672, fastapi_15800, fastapi_14371, fastapi_15745, fastapi_14303, fastapi_13537, fastapi_13786, fastapi_11194. A null is reported as not detected.
The resolved G trajectories are kept as candidate training data for the E4B distillation LoRA; its held-out split
is registered before any training.

## Outcome of amendment 7 and the first leaderboard score (recorded 2026-11-13 08:52 MT)

All 129 published tasks, no errors: G resolved 30 (0.233), N 28 (0.217); 5 only G, 3 only N, exact McNemar
p = 0.73. Registered subsets: the 113 tasks outside the 16-task set, G 27 vs N 25, 5 vs 3, p = 0.73; the 21 tasks
whose reference patch edits an async function, G 4 vs N 3, 1 vs 0, p = 1.0. No difference is detected; G is not worse.
By repository: fastapi G 18 vs N 14 of 67, rich 11 vs 13 of 48, requests 1 vs 1 of 13, httpx 0 vs 0 of 1.
Leaderboard: arm L (ref 58287913, the BM25 skill that searched its own folder, amendment 4) scored 0.17 public,
so a corrected skill name compiles and runs on the scorer and the skill call does not break the agent.
Files: benchmark/gemma_agent/selftest_results/selftest129_v81_grep.csv and selftest129_v81_noskill.csv.

## Amendment 8 (recorded 2026-11-13 09:05 MT, before any result of this arm)

T-E4B = submission_v81e4b_think: identical to S-E4B except sampling, thinking_budget 4096 to 8192 and
max_output_tokens 8192 to 16384 (the harness default; limits are 32768). S-E4B is the base because it tied G-E4B
(1 of 16 each) and removed whole-file rewrites. Rationale: E4B finds the files (grep output listed repository paths
in 12 to 14 of 16 tasks) but writes wrong fixes, so more reasoning per turn is the cheapest relevant lever.
Test: T-E4B vs S-E4B, exact McNemar on the same 16 published tasks; a null is reported as not detected.
LoRA groundwork (no GPU): the 129-task runs give 33 unique resolved 31B trajectories (fastapi 18, rich 14,
requests 1). Any distillation LoRA, its data, held-out split and test are registered before training.

## Outcome of amendment 8 (recorded 2026-11-13 13:47 MT)

T-E4B resolved 1 of 16 (fastapi_14077, patches 14), the same task as S-E4B; no discordant tasks, p = 1.0. Doubling
the reasoning budget changed nothing detectable. E4B stays at 1 to 2 of 16 across every non-training lever.
File: benchmark/gemma_agent/selftest_results/selftest16_v81e4b_think.csv.

## Amendment 9 (recorded 2026-11-13 15:36 MT, before any result of these runs or submissions)

(a) Fastapi replicate. The 129-task outcome showed, in an analysis not registered beforehand, that all of G's net
gain was on fastapi (G only 4, N only 0, exact p = 0.125), the repository whose index omits 914 async functions;
on rich it was G only 1, N only 3. To test that lead, G and N run again with the self-test harness on the 67 fastapi
published tasks, fresh runs, same arms and budgets. Primary: G vs N on these 67 new paired runs, exact McNemar,
two-sided; prediction G resolves more. Secondary: the 20 fastapi tasks whose reference patch edits an async function.
The earlier 129-task fastapi results are not pooled into the primary test. A null is reported as not detected.

(b) Leaderboard schedule. L, C50 and A0 are withdrawn (amendment 4). From 2026-11-14 00:00 UTC the daily slots
alternate G and N (G first), giving paired replicates of a working full-coverage search against no search step on
the hidden set; E4B arms enter only if one resolves more than 2 of 16 published tasks. Final picks per amendment 3,
recorded before selection.

## Outcome of amendment 9 (recorded 2026-11-13 23:13 MT)

(a) Fastapi replicate, 67 fresh paired runs, no errors: G resolved 14, N 15; G only 2, N only 3, exact McNemar
p = 1.0. Secondary, 20 async-fix tasks: G 2, N 3, 0 vs 1, p = 1.0. The prediction (G resolves more) is not
supported: the fastapi lead from the 129-task runs (4 vs 0) did not replicate and is treated as noise. Across all
paired self-tests, a mandatory full-coverage search step does not change task success detectably for the 31B agent.
(b) Arm G submitted to the leaderboard 2026-11-14 00:00:47 UTC (ref 58324271); score pending.
Files: benchmark/gemma_agent/selftest_results/selftest67fa_v81_grep.csv and selftest67fa_v81_noskill.csv.

## Amendment 10 (recorded 2026-11-13 23:18 MT, before any training or result)

Distillation LoRA for E4B, triggered because every non-training lever plateaued at 1 to 2 of 16 (amendments 2, 5, 6, 8).
Data: resolved trajectories of the 31B arm G from the 129-task and 67-task fastapi self-tests, converted to chat
records with the harness's nine tools (benchmark/gemma_agent/lora/build_sft.py). Training split: fastapi and
requests, 33 trajectories over 19 tasks. Held out: every rich task (48); the 11 resolved rich trajectories are never
trained on. Base for training: google/gemma-4 Transformers gemma-4-e4b-it; the adapter is served on
gemma-4-e4b-it-qat-w4a16-ct. LoRA rank 16, alpha 32, attention and MLP projections of the language model, loss on
assistant turns only, 2 epochs, learning rate 1e-4, sequences truncated at 16,384 tokens.
Arm LG-E4B = G-E4B plus the adapter (same prompt as the training trajectories).
Gate: a smoke run on 4 held-out rich tasks must show tool calls in every task; otherwise the adapter is reported as a
format failure and not tested further.
Test: LG-E4B vs G-E4B on all 48 rich tasks, fresh paired runs, exact McNemar, two-sided; prediction LG-E4B resolves
more. A null is reported as not detected. Leaderboard use only if LG-E4B resolves more than G-E4B on the rich tasks.

## Leaderboard record (recorded 2026-11-14 07:57 MT)

Arm G (ref 58324271, submitted 2026-11-14 00:00:47 UTC) scored 0.15 public; arm L (ref 58287913, effectively N plus
one uninformative skill call) scored 0.17. One replicate each; the reported noise between identical submissions is
about two tasks of 58, so no difference is inferred. Arm N follows on 2026-11-15 00:00 UTC per amendment 9.

## Amendment 11 (recorded 2026-11-14 08:09 MT, before any token count of these runs was computed)

Token use as an outcome of the thesis approach (index everything the agent may need, hand it small in-window pieces).
(a) Existing runs, not yet analysed for tokens: total_prompt_tokens and total_completion_tokens from final_metrics of
every trace. Pairs: G vs N on 129 tasks and on the 67 fastapi replicate (31B); G-E4B vs N-E4B on 16 tasks (E4B).
Primary: paired Wilcoxon signed-rank on per-task total tokens, two-sided; secondary, tokens per resolved task. No
prediction is made for G vs N, since G adds a search step but may shorten exploration.
(b) New arms W (31B) and W-E4B: identical to G and G-E4B except one prompt rule, read at most 40 lines per read_file
call, centred on a grep match (start_line and end_line), the agent-level form of chunking to the window. Test on the
same 16 published tasks: W vs G and W-E4B vs G-E4B. Primary: per-task total tokens, paired Wilcoxon; prediction W
uses fewer. Co-primary: resolved tasks, exact McNemar; prediction W is not worse. Nulls are reported as not detected.

### Outcome of amendment 11 (a) (recorded 2026-11-14 08:12 MT)

Total tokens per task (prompt plus completion), paired Wilcoxon signed-rank, normal approximation:
G vs N, 129 tasks: median 214,792 vs 243,611, total -2.7 percent, z = -0.92, p = 0.36.
G vs N, 67 fastapi: median 253,677 vs 235,088, total +7.0 percent, z = +1.22, p = 0.22.
G-E4B vs N-E4B, 16 tasks: median 126,561 vs 132,583, total +1.5 percent, z = +0.26, p = 0.80.
A full-coverage search step does not change token use detectably; the two 31B samples point in opposite directions.

### Outcome of amendment 11 (b) (recorded 2026-11-14 08:53 MT)

Total tokens per task, paired Wilcoxon (normal approximation), same 16 published tasks:
W vs G (31B): median 238,452 vs 248,902, total -1.2 percent, z = -0.72, p = 0.47. Resolved 4 vs 5 (only G rich_3777),
McNemar p = 1.0. Compliance: whole-file reads fell from 56 to 22 of about 160 read_file calls; median ranged read 22
vs 28.5 lines.
W-E4B vs G-E4B: median 91,284 vs 126,561, total -19.1 percent, z = -1.81, p = 0.07. Resolved 2 vs 1 (only W
fastapi_14077), McNemar p = 1.0. Compliance partial: whole-file reads fell from 33 to 18; median ranged read 100.5
vs 91 lines, so the 40-line rule was mostly not followed.
Neither token prediction reaches p < 0.05; W is not worse on resolution in either model. The E4B saving is the
largest token effect measured in this plan and is treated as a lead for a registered replication, not a result.
Files: benchmark/gemma_agent/selftest_results/selftest16_v81_window.csv and selftest16_v81e4b_window.csv.

## Amendment 12 (recorded 2026-11-14 08:54 MT, before any result of these runs)

(a) Replication of the windowed-read lead. Fresh paired runs of W-E4B and G-E4B (unchanged arms) on 56 published
tasks: all 48 rich tasks plus the 8 fastapi tasks of the 16-task set. Primary: total tokens per task, paired
Wilcoxon signed-rank, two-sided; prediction W-E4B uses fewer. Co-primary: resolved tasks, exact McNemar; prediction
W-E4B is not worse. The 16-task results of amendment 11 are not pooled. Nulls are reported as not detected.
(b) Budget. GPU: about 2 hours of the 20.6 left before the 2026-11-21 reset. Leaderboard: one submission per day
and one pending at a time; 18 slots remain (2026-11-15 to 2026-12-02).
(c) Slot schedule, replacing amendment 9 (b) from 2026-11-16: 15 Nov N (already armed), 16 Nov G, 17 Nov N. If (a)
supports both predictions (token p < 0.05, W-E4B not worse), 18 to 23 Nov alternate W-E4B and G-E4B (three each,
W-E4B first) as hidden-set replicates of the small-model pair; otherwise G and N keep alternating. 24 Nov to 2 Dec:
further replicates of the pair with the largest difference in mean public score. Final picks: the 31B arm and the
E4B arm with the highest mean public score, recorded here before selection.

### Outcome of amendment 12 (a) (recorded 2026-11-14 09:40 MT)

56 fresh paired tasks, no errors. Tokens: median 117,678 vs 119,676, total -3.6 percent, W-E4B lower on 31 of 56,
Wilcoxon z = -0.33, p = 0.74. Resolved: W-E4B 3, G-E4B 4 (only W rich_3006; only G rich_3518, rich_3894), McNemar
p = 1.0. The token prediction is not supported and the 19.1 percent saving seen on 16 tasks did not replicate; the
co-primary (not worse) is not contradicted. Per (c), 18 to 23 Nov keep the G/N alternation; W-E4B and G-E4B are
not submitted. Not registered and not a result: on the 8 fastapi tasks the saving was -18.9 percent (on rich -0.8).
Files: benchmark/gemma_agent/selftest_results/selftest56_v81e4b_window.csv and selftest56_v81e4b_grep.csv.

## Amendment 13 (recorded 2026-11-14 11:56 MT, before any result of the runs named here)

On the author's instruction, no leaderboard submission and no new Kaggle notebook until the running self-tests are complete:
the tiered-context study runs (research/PREREG_tiered_context_gemma_harness.md, cck-ctx-monolithic-129 and
cck-ctx-tiered-129) and then the new-files test below. The N upload armed for 2026-11-15 00:00 UTC was disarmed at
11:55 MT; that slot is skipped, leaving at most 17. The amendment 12 schedule resumes, in order, from the first slot
after these self-tests finish.
New-files arm, registered now, launched only after the current runs: F = submission_v81_grep plus one prompt rule,
"if the fix needs a new module, example or documentation file, create it with write_file, following the naming of
existing files in that folder". Motivation (CPU analysis of existing traces): 11 of 129 published tasks need new
files (8 under fastapi docs_src); G and N created none of them and resolved none, 9 with test-collection errors.
Test: F vs G on those 11 tasks (primary, exact McNemar, prediction F resolves more) and on the 16-task set (not worse).

## Amendment 14 (recorded 2026-11-14 12:19 MT, before any result of this arm; launched only after the running self-tests, per amendment 13)

CPU analysis of G's 129-task traces (no new runs). Among the 67 fixes in the right file that failed: 57 never ran
pytest; the agent's patch was a median 2.75 times the reference patch's added lines; 21 skipped other files the reference fix
changes (89 source files and 24 docs_src examples across those tasks). Observationally, runs that ran pytest resolved
11 of 21 (0.52) and runs that did not resolved 18 of 89 (0.20); this is not causal, since easier tasks may invite testing.
Arm V = G plus one rule: "Before submit_patch, run the existing test file for the code you changed
(pytest <file> -q -x) and fix any failure your change caused; if no test file exists, import the changed module with
python -c." Test: V vs G on the same 16 published tasks; primary resolved tasks, exact McNemar, prediction V resolves
more; secondary, share of runs that ran a test. A null is reported as not detected.

## Amendment 15 (recorded 2026-11-14 12:34 MT, before any result of these arms)

Score priority, on the author's instruction. The tiered-context runs (cck-ctx-monolithic-129, cck-ctx-tiered-129) were
stopped at 12:34 MT, unanalysed; they rerun after a quota reset as registered (recommendation R36). This supersedes
amendment 13's order. Three one-change arms from G, each aimed at a measured failure cause of G's 129-task run:
- V = submission_v81_verify (amendment 14): test the changed code before submit_patch.
- F = submission_v81_newfiles (amendment 13): create new files the fix needs.
- B = submission_v81_budget: eval budget 28 to 50 tool calls, 8 to 15 minutes, 80 to 140 turns (scorer defaults are
  100 calls and 60 minutes). 42 of G's 99 failures used all 28 calls.
Self-tests: V and B on the 16-task set; F on the 11 tasks whose reference fix creates files (fastapi_15661, 15030, 15280,
14978, 14099, 14262, 14186, 15800, 14953, 13786, rich_3930) plus the 16-task set. Each vs G's runs on the same tasks
(G's 16-task run; G's 129-task results for the 11). Primary: resolved, exact McNemar, prediction arm resolves more.
Combination rule, fixed now: every arm whose resolved count exceeds G's on its primary set joins one combined arm,
confirmed on as many tasks as quota allows before any submission. Risk noted: B raises per-task time on the scorer.

## Amendment 16 (recorded 2026-11-14 12:42 MT, before any result of the amendment 15 arms)

From the harness source (swegemma 0.2.11, harness/verification.py), read to explain failures:
- A task is resolved only if pytest exits 0 on every test file the hidden test patch touches (whole files, not only
  the new tests), with no failures or errors in the JUnit report and every required test passing. A change that
  breaks any other test in those files fails the task. Exit code 2 is a collection error, typically a failed import.
- Before verification the harness drops every agent edit to protected paths: any test_*.py or *_test.py, any .py
  under a tests, test or testing directory, conftest.py, pyproject.toml, setup.cfg, tox.ini, pytest.ini and .pth
  files. In G's 129-task run, 28 runs edited protected files (19 unresolved), almost all scratch test files; no reference
  patch touches a protected path.
- Our self-test notebooks recorded only the exit code. From now on each run also saves the harness's test output,
  its error reason and the agent's patch (test_output/ in the notebook output). The V and B self-tests were
  restarted at 12:45 MT to capture this (about 16 GPU minutes lost); no outcome had been recorded.
Candidate rule for the combined arm, decided by the amendment 15 rule only if it is tested first: "Edits to test
files, conftest.py, pyproject.toml, setup.cfg and tox.ini are discarded by the grader; put the whole fix in source
files, and keep every existing test in the module's test file passing."

## Amendment 17 (recorded 2026-11-14 13:43 MT, before any result of this control)

Reference-fix control, from a senior-review recommendation. In B's self-test, 4 of 10 failures were tests that could
not import dirty_equals or inline_snapshot, packages absent from the self-test environment and from the organizers'
wheelhouse, so some self-test failures are unsolvable by any agent. Notebook harness-gold-patch-control-129tasks
runs the harness's own verify_task, with no model, on every published task twice: with the reference patch and with an
empty patch. A task is scorable here only if reference patch resolves and empty does not. From now on every agent self-test rate
is also reported over scorable tasks, and the failure analysis of amendment 14 is redone on them. Smoke run on 3
tasks first. Arm outcomes of amendment 15 so far: V 4 of 16, B 6 of 16 vs G 5 (p = 1.0 both); by the registered
rule B joins the combined arm and V does not; F pending.

### Outcome of amendment 17 (recorded 2026-11-14 14:12 MT)

Reference-fix control on all 129 published tasks, harness verify_task, no model, no errors: the reference patch resolves 75;
an empty patch resolves 3 (fastapi_14077, fastapi_14851, requests_6644); 72 tasks are scorable (reference patch passes, empty
fails): fastapi 29 of 67, rich 43 of 48, requests 0 of 13, httpx 0 of 1. Every earlier agent rate therefore counted
57 tasks no agent could solve here and 3 tasks any agent solves with no change; G's 30 of 129 included all 3 free
tasks. Recomputed over the 72 scorable tasks: G 27 vs N 26 (38 vs 36 percent, p = 1.0); fastapi replicate G 12 vs N
14 of 29 (p = 0.62); B 5 vs G 4 of 9, V 3 vs G 4 of 9 (16-task set). Conclusions are unchanged (no difference
detected), but the 31B agent resolves about 37 percent of solvable published tasks, not 22 percent. Failure analysis
on scorable tasks, G: of 45 failures, 3 never found the right file, 6 read it but edited elsewhere, 26 edited the
right file with a wrong fix (23 never ran pytest), 10 produced no patch. E4B (grep first, 46 scorable of its 56): of 43
failures, 13 never found the right file (30 percent), 5 edited elsewhere, 25 wrong fixes (1 never ran pytest).
From now on all self-tests use the 72 scorable tasks as the task set or report rates over them.
Files: benchmark/harness_audit/gold_patch_control_129.csv, benchmark/harness_audit/scorable_tasks_72.txt.

## Amendment 18 (recorded 2026-11-14 14:46 MT, before any result of this run)

Outcome of F (amendment 15): 0 of 11 new-file tasks for F and for G; F created 0 of the 49 new files the reference fixes add,
so the rule was not followed; on the 16-task set F 4 vs G 5 (p = 1.0). Only 4 of the 11 new-file tasks are scorable
locally, so the statement in amendment 14 that these tasks failed because the agent never created the files is
corrected: 7 of them cannot be solved in this environment. By the amendment 15 rule only B exceeded G, so the combined
arm is B alone. Confirmation, as that rule requires, on the 72 scorable tasks (benchmark/harness_audit/scorable_tasks_72.txt):
B vs G, where G is its 129-task run restricted to the same 72 tasks (27 resolved), declared as a non-concurrent
comparison; primary exact McNemar, prediction B resolves more; a null is reported as not detected. Quota: about 5 GPU
hours remain before 2026-11-21; B on 72 tasks is estimated at about 3.5 hours. No submission until this result is in
and the author gives the go.

## Amendment 19 (recorded 2026-11-14 15:01 MT, before any result of this run)

Task-grounded retrieval questions. Query: each published task's problem statement (first 4,000 characters). Target:
the 8-line chunks overlapping the lines the reference patch changes, in existing non-test .py files outside docs_src. All
eligible tasks (every task whose reference patch edits such a file), not the 38-task subset of the earlier audit.
Retrievers: committed BM25 over all chunks; dense bge-small-en-v1.5 at full coverage and at 25 percent of chunks;
the share of questions whose target is in the 25 percent index is recorded. k = 6. CPU only, no model.
Primary (retrieval): BM25 vs dense at full coverage, paired, exact McNemar and bootstrap interval. Secondary:
dense full vs dense 25 percent (the coverage effect on real queries).
Bridge test, computed afterwards from existing agent runs without new runs: on the scorable tasks
(benchmark/harness_audit/scorable_tasks_72.txt), the association between a BM25 hit and the agent resolving the task,
separately for 31B (G and N, 129-task runs) and E4B (G-E4B, 56-task run): resolved rate among hits vs misses, Fisher
exact test, two-sided. Prediction: the association is stronger for E4B than for 31B. Nulls are reported as not detected.

## Amendment 20 (recorded 2026-11-14 15:42 MT, before any result of this arm)

R-E4B = submission_v81e4b_rank: identical to G-E4B except step 0. Instead of a grep, the first call runs a 741-character
BM25 ranker inside the sandbox through run_command: it splits every non-test Python file into 8-line chunks, scores
them against keywords taken from the problem statement, and prints the top 10 as file and line ranges. This is the
writeup's method (full coverage, small chunks) at the agent level, aimed at E4B's measured weakness: on scorable tasks
G-E4B never found the right file in 13 of 43 failures.
Gate (3-task smoke run first): the first call is the ranker and prints repository file:line ranges in at least 2 of 3.
Test: R-E4B vs G-E4B on E4B's 46 scorable tasks of its 56-task set (G-E4B from its 56-task run, declared non-concurrent).
Primary: resolved, exact McNemar, prediction R-E4B resolves more. Secondary: tasks whose failure is "never found the
right file" (prediction fewer) and total tokens per task (paired Wilcoxon, prediction fewer). A null is reported as not
detected. Leaderboard use only if R-E4B resolves more than G-E4B, and only on the author's decision.

### Amendment 20, smoke-run correction (recorded 2026-11-14 15:52 MT, before any outcome)

The first smoke run (3 tasks) had 0 tool calls: the agent framework fills {name} in the instruction from session state,
and the ranker's f-string made it look for a variable named p, so the agent never started. The ranker now uses no
braces (same logic and output); the validator now reads the included prompt and rejects template variables the harness
cannot fill. The gate and test are unchanged; the smoke run is repeated.

### Amendment 18, run stopped (recorded 2026-11-14 16:19 MT)

On the author's decision, B's 72-task confirmation run was stopped at 16:18 MT, unanalysed, so the remaining GPU quota could
complete R-E4B (amendment 20). Kaggle returns outputs only after a run ends, so no partial results were kept. B is
rerun in full after the 2026-11-21 quota reset, as registered.

### Outcome of amendment 20 (recorded 2026-11-14 17:29 MT)

R-E4B vs G-E4B on E4B's 46 scorable tasks, no errors. Gate: the ranker's output listed repository chunks in 44 of 46.
Primary, resolved: 3 vs 3 (each solved 3 the other did not), exact McNemar p = 1.0; not detected.
Secondary, localization: tasks whose failure is "never found the right file" fell from 13 to 5; tasks in which the agent
read or edited a file the reference fix changes rose from 33 to 38 of 46 (7 only R-E4B, 2 only G-E4B, exact McNemar p = 0.18).
Secondary, tokens: median 143,106 vs 113,059 per task, total +15.8 percent, paired Wilcoxon z = +2.23, p = 0.025; the
prediction (fewer tokens) is contradicted: the ranked search led to more reading. Interpretation, labelled as such:
better localization did not turn into solved tasks because E4B's remaining failures are wrong fixes (26) in the right
file. Per the registered rule R-E4B is not submitted.
File: benchmark/gemma_agent/selftest_results/selftest46_v81e4b_rank.csv.

## Amendment 21 (recorded 2026-11-14 17:52 MT, before any result of this arm)

RC-E4B = submission_v81e4b_rankcheck: identical to R-E4B except one rule before submit_patch: run py_compile on every
changed file and the module's test file, fix any error the change caused, and submit only when the latest run shows no
failure the change caused, covering every behavior the issue asks for. Motivation (CPU analysis of R-E4B's 38 non-empty
failed patches): its own last pytest run was failing at submission in 21; 10 hidden-test failures were syntax,
indentation, import or name errors; patches were a median 0.3 times the reference patch size. Test: RC-E4B vs R-E4B on the
same tasks, run in the same environment (Kaggle after the 2026-11-21 quota reset, or a local machine running both arms;
results from different environments are not pooled). Primary: resolved, exact McNemar, prediction RC-E4B resolves more.
Secondary: submissions whose own last test run was failing (prediction fewer). A null is reported as not detected.

### Outcome of amendment 21 (recorded 2026-11-14 21:11 MT)

Run by Akshay Upadhyay on his Kaggle quota, version 369731910 of notebook agent-e4b-fix-check-vs-ranked-search-46tasks:
both arms in the same run, 46 scorable tasks each, no errors.
Primary, resolved: RC-E4B 5 vs R-E4B 4 (only RC rich_3067 and rich_3535, only R rich_3471), exact McNemar p = 1.0; not
detected. Secondary, failed submissions whose own last pytest run was failing: R-E4B 15 of 38, RC-E4B 25 of 37; the
prediction (fewer) is contradicted: the rule made the agent test more, but it still submitted after failing runs.
Both arms used a median of 11 tool calls of 28, so the budget is not what stops the repair. Run-to-run check: R-E4B
resolved 3 of these 46 tasks in its earlier run and 4 here. RC-E4B's 5 of 46 is the highest E4B count so far, within noise.
File: benchmark/gemma_agent/selftest_results/selftest46_e4b_rank_vs_rankcheck.csv.

## Amendment 22 (recorded 2026-11-14 21:29 MT, before any result of this run)

D1, retrieval ceiling for the small model (recommendation R33). Same agent as R-E4B (submission_v81e4b_rank, files
unchanged); each task's problem statement gets one appended line naming the non-test files its reference patch changes. A
diagnostic only, never submitted, since the scorer gives no such line. Tasks: E4B's 46 scorable tasks. Comparison:
R-E4B's two earlier runs on the same tasks (3 and 4 resolved), declared non-concurrent. Primary: resolved with the files
named. Decision rule fixed now: if D1 resolves 10 or more of 46, the limit includes localization the agent could still
gain, and the distillation LoRA (R34) is registered and run after the 2026-11-21 reset; if D1 resolves 7 or fewer, the
limit is fix-writing by the model, and the LoRA is not run on the current data (37 tasks, 7 repair examples); 8 or 9 is
reported as inconclusive. Run by Akshay Upadhyay on his Kaggle quota, as in amendment 21.

### Outcome of amendment 22 (recorded 2026-11-14 23:21 MT)

D1 run by Akshay Upadhyay on his Kaggle quota; the files line reached the agent in 46 of 46 task messages; no errors, no
zero-tool-call runs. Primary: told which files the fix changes, E4B resolved 5 of 46 (R-E4B, not told: 3 and 4 in two
runs; vs run 1, 3 only D1 and 1 only R, p = 0.62; vs run 2, 2 and 1, p = 1.0). Failures: 39 edited the right file with a
wrong fix, 2 produced no patch, none failed to find the right file. By the registered rule (7 or fewer), the small model's
limit is writing the fix, not finding it: even perfect localization adds at most about one task, and the distillation
LoRA is not run on the current data.
File: benchmark/gemma_agent/selftest_results/selftest46_e4b_retrieval_ceiling_d1.csv.

### Outcome of amendment 18 (recorded 2026-11-15 01:17 MT)

B on the 72 scorable tasks, run by Akshay Upadhyay on his Kaggle quota; no errors, no zero-tool-call runs.
Primary: B resolved 30 vs G 27 (G from its 129-task run, declared non-concurrent); 6 only B, 3 only G; exact McNemar
p = 0.51; not detected. Mechanism: runs that used every tool call fell from 18 to 10 and runs with no patch from 10 to 4;
median time per task 9.5 vs 6.5 minutes, longest 20.1 minutes, 2 verification timeouts vs 1. B's total task time was
643 minutes for 72 tasks, about 2.7 hours at 4 in parallel; on 58 hidden tasks that is about 2.2 hours, so runtime is
not expected to fail the scorer. B is the strongest 31B arm measured, within noise of G.
File: benchmark/gemma_agent/selftest_results/selftest72_v81_budget.csv.

## Amendment 23 (recorded 2026-11-15 01:22 MT, before the leaderboard result)

On the author's go, arm B (submission_v81_budget, sha256 prefix e5defcd7def3510b, byte-identical to the files self-tested
on 72 scorable tasks) takes the 2026-11-15 UTC leaderboard slot. Basis: B 30 vs G 27 of 72 (p = 0.51), the strongest
31B arm measured; runtime on the scorer estimated at about 2.2 hours. Comparison on the hidden set: G 0.15, L 0.17.
A single score is within reported noise of about two tasks of 58; no difference will be inferred from one replicate.

### Outcome of amendment 19 (recorded 2026-11-15 09:40 MT)

Task-grounded retrieval on 125 competition tasks (eligible: reference patch edits an existing non-test .py file), k = 6.
Hit rates: BM25 0.184 [0.112, 0.256]; dense full 0.312 [0.232, 0.392]; dense at 25 percent 0.248 [0.176, 0.320]; the
answer was in the 25 percent index for 0.680. Primary, BM25 vs dense at full coverage: 10 vs 26 discordant, exact
McNemar p = 0.011, dense leads, as on SWE-bench Lite django. Secondary, coverage: dense full vs 25 percent, 17 vs 9,
p = 0.17: same direction as django, not significant at this N. Bridge test, on scorable tasks, Fisher exact two-sided,
resolved when retrieval hit vs miss: 31B grep-first with a BM25 hit 4 of 8 vs 22 of 61 (p = 0.46), with a dense hit 6 of
17 vs 20 of 52 (p = 1.0); E4B with a BM25 hit 0 of 3 vs 3 of 43 (p = 1.0), with a dense hit 1 of 12 vs 2 of 34 (p = 1.0).
The prediction (stronger association for E4B than 31B) is not supported; a retrieval hit on the problem statement
does not predict a solved task for either model at these sample sizes.
SWE-bench Lite shards: sympy stopped at 39 of 77 tasks and scientific-libs at 40 of 61 (session cancelled);
partial results are saved in benchmark/swebench_lite/ and are not pooled until the shards are completed.
Files: benchmark/harness_audit/TASK_GROUNDED_retrieval.json.

### Outcome of amendment 23 (recorded 2026-11-15 20:10 MT)

Submission 58376497 (arm B) received no score. Scorer message: the submission exceeded the allowed runtime. The
competition allows 12 hours for the agent to submit patches for all hidden tasks, including sandbox setup. The
estimate in the amendment 18 outcome (about 2.2 hours) assumed 58 hidden tasks and 4 tasks in parallel; neither number
is published, and the estimate was wrong. Arms L and G (8 minutes, 28 tool calls, 80 turns per task) finished; B
(15 minutes, 50 calls, 140 turns; self-test mean 8.9 vs 6.2 minutes per task for G) did not. No hidden-set comparison
of B is possible. Gate added: benchmark/gemma_agent/validate_submission.py now rejects any eval_config.yaml budget above
the largest that finished on the scorer. Best leaderboard score stays 0.17 (arm L).

### Outcome of amendment 10 (recorded 2026-11-16 13:29 MT)

Not completed; no result exists. Training run 1 failed before training: the base image's transformers 5.0.0 has no
Gemma 4 support (fixed with the organizers' wheelhouse, 5.13.1). Run 2 was queued on 2026-11-14 (commit 088294b) and
the LoRA work was paused at 08:56 MT that day to give the GPU quota to the amendment 12 replication. The training
notebook (cck-e4b-lora-train) is no longer on the account, no adapter was kept, and the gate and the test never ran.
Amendment 22's rule (D1 resolved 5, so no LoRA on the current 37-task data) then stood. A new LoRA design with
external training data is registered separately in a later amendment after a data audit; it states which
parts of amendment 10 it reuses.

## Amendment 24 (recorded 2026-11-16 14:39 MT): analysis rules for all later tests

Reason: none of the 20 registered agent tests detected a difference, several used controls from a different run, and
the Holm families were chosen after the results (research/RESULTS_LEDGER.md, Holm section). From now on:
1. Families, declared now. Retrieval family: the pooled SWE-bench Lite tests (coverage; BM25 vs dense at full
   coverage) and the registered equal-text chunk-length test. Agent family: every agent test registered after this
   amendment. Holm is applied within each family and, as before, across all primary tests; both are reported.
2. Detectable effect stated before any agent run. With exact McNemar, two-sided, p < 0.05 needs at least 6 net wins with
   no losses, 8 with 1, or 10 with 2, at any task count. Each agent amendment states its expected effect in tasks and
   runs only if that effect reaches this size, or it uses replicates and says so.
3. Same-run controls only. Both arms of an agent test run in the same session on the same tasks; results from
   different runs or environments are not paired.
4. Scorer runtime. Submission budgets stay within the largest that finished on the scorer (8 minutes, 28 tool calls,
   80 turns per task), enforced by benchmark/gemma_agent/validate_submission.py.
5. Scope. The thesis tests are retrieval tests; agent tests are reported as task-completion evidence. A fix-writing
   LoRA for the small model is prize engineering, outside the thesis, registered separately only after the author decides
   on the training data's terms (SWE-smith trajectories, generated with third-party models; audit in
   benchmark/gemma_agent/lora/swesmith_audit_result.txt).
Next thesis work, in order: the equal-text chunk-length analysis and the remaining SWE-bench Lite shards (CPU), then the
pooled SWE-bench Lite result.

## Amendment 25 (recorded 2026-11-16 22:49 MT, before this submission)

Slot of 2026-11-17 UTC, by the registered schedule: amendment 12 (c) gives N, G, N from its first slot; the N slot of
15 Nov was skipped (amendment 13) and that day went to B (amendment 23), so the next slot in order is N. Arm N =
submission_v81_noskill, the official sample prompt with no search step; its four files are byte-identical (SHA-256) to
those self-tested in cck-all129-noskill (26 of 72 scorable tasks). Budget 8 minutes, 28 tool calls, 80 turns per task,
the largest that finished on the scorer (amendment 24, rule 4); the validator passes. Zip sha256 prefix ccebd7de700cfb6c,
one root agent.yaml, one model line. Pre-submission smoke test (4 scorable tasks N solved before, notebook
agent-31b-arm-n-zip-smoke-4tasks-pinned-env, run on a second account's GPU quota): pass = every task makes tool calls and a
non-empty patch, no errors. Submitted only if the smoke test passes and the author says go. Purpose: the first hidden-set score
of N, a replicate against G 0.15 and L 0.17 (L was effectively N plus one uninformative skill call). One score is within
reported noise (about 2 tasks of 58; other teams report identical bundles ranging 0.12 to 0.17), so no difference
will be inferred from it.

## Amendment 26 (recorded 2026-11-17 11:57 MT, before any run of this arm)

Edit-deadline arm ED = submission_v81_editby15: arm N plus one prompt line in its implementation step, "make your best
source edit with edit_file by your 15th tool call, even if you are not yet certain; then test and refine it" (wording
from the author), and the agent name. Same budget as N (8 minutes, 28 calls, 80 turns), so the scorer runtime gate holds.
Motivation (measured): the harness already grades unsubmitted edits on disk, so N's 9 and G's 10 no-patch runs on the 72
scorable tasks never edited source; forum topic 749198 reports no-edit tasks falling from 25 to 7 under an
edit-by-call-12 prompt, with solved tasks 26 to 30 in a comparison confounded by nine differences.
Test: ED vs N on the 72 scorable tasks, both arms in the same session (amendment 24, rule 3), run on a second account's GPU.
Primary: resolved, exact McNemar, two-sided; prediction ED resolves more. Expected effect 1 to 3 tasks, below the 6 net
wins this test needs (amendment 24, rule 2), so a null is expected even if the effect is real and is reported as not
detected. Secondary: runs with no source change (prediction fewer); tool-call index of the first applied source edit
(paired Wilcoxon, prediction earlier); runs that change only wrong files (watched, since forcing edits may add them).
Leaderboard rule, fixed now: ED takes the next slot if it resolves at least as many tasks as N in this run; otherwise G
does (amendment 12). That is a slot decision, not a claim that ED is better.

### Amendment 25, submission record (recorded 2026-11-17 15:36 MT)

Smoke test passed on a second account's GPU run of agent-31b-arm-n-zip-smoke-4tasks-pinned-env: 4 of 4 tasks made tool calls
(11 to 20 steps), produced non-empty source-only patches, and passed their tests (9, 2, 8 and 39 tests). Arm N submitted
on the author's decision: ref 58483761, 2026-11-17 22:36 UTC, zip sha256 prefix ccebd7de700cfb6c. The first attempt was refused
because the file must be named submission.zip; the same bytes were resubmitted under that name. Score pending.

## Amendment 27 (recorded 2026-11-17 17:37 MT, before any E4B leaderboard submission; used only on the author's decision)

Proposed use of the 2026-11-18 UTC slot: the first small-model entry, replacing that day's G slot of amendment 12 (c).
Reason: no E2B or E4B submission exists, the small-model prize ranks only those, and a second G score would add one
degree of freedom to the noise estimate. Arm, by the registered rule "best E4B arm by measured self-test" (R35):
RC-E4B (submission_v81e4b_rankcheck), 5 of 46 scorable tasks in one run; R-E4B solved 3 and 4 in two runs, G-E4B 3,
W-E4B 2; no difference is detected (p = 1.0), so the choice rests on the rule, not on evidence that RC-E4B is better.
Files byte-identical (SHA-256) to those run in agent-e4b-fix-check-vs-ranked-search-46tasks; validator and runtime gate
pass (8 minutes, 28 calls, 80 turns); measured mean 2.3 minutes per task, below G's 6.2, which finished on the scorer.
Zip sha256 prefix 694c2049087854d9. No GPU smoke test is possible before the 21 Nov quota reset; the files are the ones
already run on 46 tasks. Expected hidden-set score, labelled as an estimate: the 31B agent scores about 0.4 times its
local scorable rate (0.15 to 0.17 vs 0.37), which puts E4B (0.11 locally) near 0.05, consistent with other teams' E4B
entries (0.01 to 0.10).

### Amendment 25 outcome and the 18 Nov slot (recorded 2026-11-18 14:14 MT)

Arm N (ref 58483761) scored 0.17 public, after about 21.5 hours in the scoring queue; arm L, effectively N plus one
uninformative skill call, also scored 0.17, and arm G 0.15. One replicate each, within the reported noise of two to
three tasks of 58, so no difference is inferred. The 18 Nov UTC slot went to arm G by the registered schedule
(amendment 12) on the author's instruction to submit a prepared entry: zip sha256 prefix ff1c2bd926a23752, files
byte-identical to its 129-task self-test, submitted automatically once N finished scoring (ref 58524103). Amendment 27
(first E4B entry) stays a proposal until a GPU smoke test is possible after the 21 Nov quota reset.

## Amendment 28 (recorded 2026-11-19 09:40 MT, before any run of these arms): E4B, thinking off x unpublished search skill

Why: the small-model prize ranks only E2B/E4B entries. Our best measured E4B arm, RC-E4B, solved 5 of 46 scorable
tasks with thinking budget 4096, as all our E4B arms did. Another team reports E4B solving 16 of 114 with thinking off
against 10 of 114 at 4096 (Kaggle forum topic 760014), on their own prompt; it is untested on ours. E4B also misses the
right file far more often than 31B (15 of 56 tasks against 3), and an unpublished search method beat plain BM25 in a separate private evaluation. The two changes are tested together and
apart, so the result shows whether each helps and whether they add up.
Design: 2 x 2 in one session on the 72 locally scorable tasks, same budget (8 minutes, 28 calls, 80 turns). Arms:
E4B-RC-4096 = submission_v81e4b_rankcheck unchanged (control); E4B-RC-0 = the same with thinking_budget 0 and
include_thoughts false (the harness maps budget 0 to enable_thinking false; organizer range 0..32768);
E4B-US-4096 = RC-E4B with step 0 replaced by the unpublished search skill (details withheld pending a protection decision; no
editing rules, so search is the only change); E4B-US-0 = E4B-US-4096 with thinking off. Notebook:
a private notebook; about 3 to 4 GPU hours.
Tests: primary (1) thinking: resolved, thinking 0 vs 4096, pooled over the two search levels, exact McNemar on paired
tasks (prediction more with thinking off). Primary (2) search: resolved, unpublished search skill vs keyword ranker, pooled over the two
thinking levels (prediction more with the unpublished search). Holm over the two. Secondary, uncorrected: never touched a file the
reference fix changes (prediction fewer with the unpublished search), tokens, the four cells separately, and the interaction (whether the
combination beats the better single change). A null on resolved is likely at 72 tasks and is reported as a null.
Entry rule for the small-model pick: the cell with the most resolved tasks; ties go to the control.
Validator fix made for this amendment: validate_submission.py allowed thinking_budget 1..32768, stricter than the
organizers' 0..32768; now 0..32768.

## Amendment 29 (recorded 2026-11-19 11:20 MT, before submission): 19 Nov slot goes to SK31, on the author's instruction

the author asked to use the 19 Nov UTC slot for an attempt to raise the score. The registered schedule (amendment 12 (c))
gave the slot to N; a second N score would only repeat 0.17. Chosen arm: SK31 (a private submission folder,
registered in a separate private registration), which combines the two untested changes aimed at
the 31B agent's measured failures: the unpublished search as a submission skill (input details withheld) and the two editing rules (name the exact lines before the first edit; change approach after a
failed edit call). Deviation stated plainly: SK31 has had no GPU run. Checks done: CPU self-test on the competition
image (compiles, 72 of 72 tasks found), skill run through the real harness with a scripted model on 11 tasks,
validator and runtime gate pass (8 minutes, 28 calls, 80 turns, the caps of arms that finished on the scorer). Files
byte-identical (SHA-256) to the arm in a private notebook; zip sha256 prefix
d24ce79ebafbcd56. One score is one draw: a difference of two or three tasks from 0.17 is within the noise already seen
(G 0.15 and 0.17), so no conclusion is drawn from this score alone.

### Amendment 28 correction (recorded 2026-11-19 12:30 MT, before any run of these arms)

The two thinking-off arms keep include_thoughts true; only thinking_budget changes (4096 to 0). Reason: the outside
report behind this test (forum topic 760014) found that turning include_thoughts off raised tool-call JSON errors from
3 to 132, and our own note R67 said to keep it on. The first build set it to false; caught in review before any run.
The harness maps budget 0 to enable_thinking false either way. Notebook rebuilt and its CPU self-test re-run.

## Amendment 30 (recorded 2026-11-19 13:10 MT, before any run of this arm): 31B thinking off vs on

Exploratory finding that motivates it (benchmark/harness_audit/time_budget_analysis.py, TIME_BUDGET_31b.txt; not
registered): on the 72 scorable tasks, 24 of 45 grep-first failures and 24 of 46 no-search failures ran to the
8-minute limit. Agent time is almost all model time (tools take about 1 to 2 seconds per run). Runs with at least one
turn of 3,500 or more completion tokens, close to the 4,096 thinking budget, were 16 of 48 among failures at the time
limit against 4 of 53 among solved runs (Fisher p = 0.002, pooled, exploratory); such a turn takes about 300 seconds,
most of the budget. Failed runs at the limit used a median of 8,500 to 8,800 completion tokens against about 4,600
for solved runs, with the same number of tool calls.
Test: arm N (submission_v81_noskill, thinking 4096) vs N-think0 (submission_31b_n_think0: identical except
thinking_budget 0; include_thoughts stays true), same session, 72 scorable tasks. Primary: resolved, exact McNemar,
two-sided (no direction predicted: thinking off saves time but may lower fix quality). Secondary: runs that end at the
8-minute limit (prediction fewer), completion tokens, failure stage. Notebook: agent-31b-thinking-off-vs-on-72tasks,
about 3.5 GPU hours. If N-think0 resolves more, it becomes a candidate for the 31B final pick by the measured rule.

### Amendment 30 addendum (recorded 2026-11-19 13:45 MT, before any run): third arm CP31, fix-completeness check

Exploratory finding (benchmark/harness_audit/fix_completeness_analysis.py, FIX_COMPLETENESS_31b.txt; not registered):
among 31B failures that wrote a wrong fix at the right lines, the reference fix had more than one hunk in 12 of 17
(grep-first) and 9 of 11 (no search), and the agent's edits touched every hunk in only 2 and 1 of those. Among solved
multi-hunk tasks, every hunk was touched in 7 of 11 and 6 of 9. Tasks whose reference fix has 4 or more hunks were
solved 2 of 18 times in each run, against 16 and 17 of 33 for one-hunk tasks.
Arm CP31 (submission_cp31_completeness) = arm N plus one step before submitting: grep for the name of each function,
class or value changed and update every place the issue requires. Added to the amendment 30 notebook, renamed
agent-31b-thinking-off-completeness-vs-n-72tasks before any run (the two-arm version was pushed for its CPU self-test
only and is superseded). Primary for CP31, mechanism first because 72 tasks cannot detect a few-task change in resolved
(R46): among runs on tasks whose reference fix has more than one hunk, the share with every hunk touched, CP31 vs N
(prediction higher; exact McNemar on paired tasks). Secondary: resolved vs N; tool calls and time used. Holm over the
two primary tests of the notebook (N-think0 resolved; CP31 every-hunk share).

### Amendment 29 outcome (recorded 2026-11-20 11:40 MT)

SK31 (ref 58573815) scored 0.10 public after about 24.5 hours in a queue that had roughly quadrupled. Our other
scores: N 0.17, G 0.15 and 0.17, L 0.17. 0.10 is about 6 of 58 scored tasks against about 10, a drop larger than the
spread seen between repeats of one arm (two tasks). One draw, no GPU run behind it, and two changes at once, so the
cause is not known: the skill call, the two editing rules (which add generation in a time-bound agent: 24 of 45 local
failures already hit the 8-minute limit), or chance. The registered four-arm notebook separates K31, LC31 and SK31
against N on 72 tasks. Until it runs, no unpublished-search or editing-rule arm is used for a submission.
On the author's instruction (2026-11-20 11:50 MT) the editing rules are removed from the skill arm before any GPU run; the
four-arm notebook now runs N, K31, LC31 and SK31 (skill only). The two editing rules are tested only by LC31.

## Amendment 31 (recorded 2026-11-20 16:07 MT, before submission): 20 Nov slot to N, best measured arm

the author asked for the entry with the best score the data supports. Measured hidden scores: N 0.17 (one draw), L 0.17
(N plus an uninformative skill call), G 0.15 and 0.17 (mean 0.16), SK31 0.10, B no score (runtime). Locally on the 72
scorable tasks: G 27, N 26, B 30 (B cannot be used: it exceeded the 12-hour scorer runtime). No arm differs
detectably; N has the highest measured hidden mean and has had only one draw against G's two, so N goes in. Files
byte-identical (SHA-256) to the N that scored 0.17 and ran 129 tasks; validator and runtime gate pass.

### Amendment 30, second addendum (recorded 2026-11-20 16:20 MT, before any run, on the author's decision): fourth arm N-think1024

Arm N-think1024 (submission_31b_n_think1024) = arm N with thinking_budget 1024 (include_thoughts true). Why: budget 0
may lower fix quality; 1024 caps the longest thinking turn near 80 seconds at the measured 12 to 13 tokens per second
while keeping some reasoning. Added to agent-31b-thinking-off-completeness-vs-n-72tasks (now four arms, about 7.5 GPU
hours). Primary tests of the notebook, Holm over three: N-think0 resolved vs N; N-think1024 resolved vs N (both exact
McNemar, two-sided); CP31 every-hunk share vs N. Secondary: runs ending at the 8-minute limit, completion tokens, and
N-think1024 vs N-think0. Entry rule for the 31B pick: the thinking arm with the most resolved tasks replaces N only
if it resolves more than N in this session.

### Outside evidence on skills at the scorer (recorded 2026-11-20 18:20 MT, found while checking the forum)

Forum topics 750350, 750887 and 758547 report skill-based submissions scoring 0.00 to 0.10 on the leaderboard while
the same bundles resolve tasks locally (one team: a skill-only bundle scored 0.00 twice but resolves about 40 percent
locally in both sandbox modes; another: the same 0.15 zip re-submitted with a skill scored 0.10; another: anything
beyond a plain root agent fell from 0.18 to 0.03 to 0.05). No organizer answer is posted. This was not checked before
the SK31 submission; it is a third candidate cause of SK31's 0.10 beside the editing rules and chance. Consequence:
a skill arm's local result may not carry to the scorer, so no skill arm (SK31, E4B-US) becomes a submission on local
evidence alone; K31 (search pasted into run_command, no skill) is the only unpublished-search arm that avoids the skill path.

### Amendment 30 outcome (recorded 2026-11-21 08:20 MT; notebook agent-31b-thinking-off-completeness-vs-n-72tasks)

Empirical result for thinking off: registered before the run, 72 scorable tasks, paired, reproducible from the
notebook output (analysis benchmark/harness_audit/analyze_amendment30.py, AMENDMENT30_RESULTS.txt).
- N (thinking 4096) resolved 28 of 72. N-think0 resolved 17: 0 tasks only N-think0, 11 only N, exact McNemar
  p = 0.001, Holm p = 0.003. Turning thinking off hurts the 31B agent. It did free the clock (runs ending at the
  8-minute limit fell from 34 to 8; median completion tokens 6,621 to 1,637), but the extra time did not become fixes.
- N-think1024 resolved 25 (4 vs 7, p = 0.55, Holm 1.0): not detected. Against N-think0 it resolved 10 vs 2 more
  (p = 0.039, secondary).
- CP31 (completeness check): every reference-fix hunk touched on 9 of 39 multi-hunk tasks against 7 for N (2 vs 0,
  p = 0.5, Holm 1.0); resolved 27 vs 28 (p = 1.0). Not detected.
Reading: the time-budget analysis was right that thinking uses most of the clock, but wrong that the clock is the
constraint to relieve; reasoning is what produces the fixes. N stays the 31B entry; no arm in this notebook replaces
it by the registered rule. For the E4B 2x2, the 31B result is a reason to expect less from thinking off than the
outside report suggests, though E4B may differ.

## Amendment 32 (recorded 2026-11-22 20:40 UTC, before any run of these arms, on the author's instruction): thinking budget 8192, and edit_file argument order, vs N

Notebook agent-31b-think8192-edit-order-vs-n-72tasks, Gemma 4 31B, the 72 scorable tasks, three arms in one session,
same budget as N (8 minutes, 28 calls, 80 turns). N = submission_v81_noskill unchanged (thinking budget 4096 tokens,
output cap 8192). N-think8192 = N with thinking budget 8192 tokens and output cap 16384 (the harness default; with
the 8192 cap a full thinking turn would leave no room for the tool call, so the two settings change together).
N-editorder = N plus one prompt line: "When you call edit_file, write its arguments in this order: filepath, then
old_string, then new_string."

Why. Amendment 30 (same tasks, one session): thinking budget 0, 1024 and 4096 tokens resolved 17, 25 and 28 of 72.
the author asked for the next point, 8192, on 72 tasks (amendment 8 tested 8192 only on E4B, 16 tasks: 1 vs 1). Exploratory
trace analysis of amendment 30, not registered: in N, 43 of 168 edit_file calls lacked old_string; 166 of 168 calls
were written new_string first, including all 43 broken ones, in 4 tasks (3 unresolved). The same signature (new_string
ending in a backtick and the text ",old_string:") was reported earlier by other teams: Kaggle forum topics 756051 and
747923; topic 744272 reports the double JSON encoding of tool results; topic 756607 reports a one-line fix without
publishing it. This arm tests one candidate line, ours.

Stated expectations (amendment 24, rule 2). Detectable with exact McNemar, two-sided: 6 net wins with no losses.
N-think8192: in amendment 30, only 18 of 1,543 N turns reached 90 percent of the 4096 cap, in 17 tasks (14
unresolved). At most those tasks can change, and at about 21 tokens per second a full 8192-token turn takes about 390
of the 480 seconds, so more of them may end at the time limit. Prediction: no detectable difference; the arm completes
the thinking-budget curve (0, 1024, 4096, 8192) for the writeup, not an expected score gain. N-editorder: broken calls
hit 4 tasks in N, so resolved can rise by about 3 at most; the primary test is therefore the mechanism.

Primary tests (Holm over two): (1) resolved, N-think8192 vs N, exact McNemar on 72 paired tasks; (2) share of
edit_file calls lacking old_string, N-editorder vs N, Fisher exact over calls, with the task-level count (tasks with at
least one broken call) reported beside it because calls cluster within tasks. Manipulation check (reported, not
tested): share of N-editorder edit_file calls written old_string first. Secondary: N-editorder resolved vs N; runs
ending at the 8-minute limit; mean minutes per task; completion tokens; broken-call share in N-think8192.

Entry rule for the leaderboard. An arm replaces N only if it resolves more tasks than N in this session and its mean
minutes per task stays at or below N's in the same session (N finished on the scorer twice; B, at 1.4 times G's mean,
did not). Otherwise N stays. Correction before any run (20:55 UTC): a dry run of the analysis script on amendment 30's
output gave N a mean of 6.62 minutes, above the 6.2 first written here, so the fixed 6.2 would have excluded N itself;
the threshold is N's same-session mean instead. Analysis script: benchmark/harness_audit/analyze_amendment32.py, written before the outputs are read.

## Amendment 33 (recorded 2026-11-22 20:25 UTC, submission record, on the author's decision): 22 Nov slot to N, third draw

Submission 58740563, arm N, zip SHA-256 c9f069b70a83c1a0 (byte-identical to the N entries 58483761 and 58638819, both
0.17, and to the amendment 30 N arm, 28 of 72 locally). Reason: no other arm has more resolved tasks in a same-session
local run (amendment 30: N 28, CP31 27, N-think1024 25, N-think0 17), and identical zips on this leaderboard have
scored from 0.00 to 0.20 (forum topics 760924, 761004), so a third draw also measures our own spread. Amendment 32
cannot finish before the slot closes; its arms enter only by its own rule.

## Amendment 34 (recorded 2026-11-22, before any run of these arms; retrieval study, not an agent test): equal-memory quantized dense index

Retrieval family (amendment 24, rule 1). No agent, no leaderboard slot. Runner benchmark/quantized_index_sweep.py and
analysis script benchmark/quantized_index_analysis.py are committed with this amendment, before any output exists.

Why. The coverage study (CONFOUND_lines8_gold_cap*.json and CONFOUND_lines8_gold-newrepos_cap*.json, bge-small-en-v1.5,
8-line chunks, k=6, N=240 per set) states the dense index budget in chunks. On hardware the budget is bytes. bge-small
has 384 dimensions: fp32 stores 1536 bytes per chunk, int8 384, one bit per dimension 48. Example: black has 7946
chunks; all of them take 12.2 MB in fp32, 3.1 MB in int8 and 0.38 MB in bits, while fp32 at the 1,000-chunk budget
takes 1.5 MB.

Hypothesis (a prediction, not a result). At equal or smaller index memory, a dense index that covers the whole
repository with int8 or 1-bit embeddings retrieves the answer more often than an fp32 index restricted to 1,000 chunks
per repository.

Arms. Same questions, corpus, 8-line chunker, embedder (bge-small-en-v1.5), k=6 and metrics as the committed coverage
study, imported from the committed code; only how embeddings are stored and scored changes.
- fp32_cap1000, fp32_cap3000, fp32_full: the committed dense retriever (even sample of the chunk list at the cap).
- int8_full: the fp32_full embeddings (L2-normalised), per-dimension scalar quantization to 256 levels, minimum and
  maximum of each dimension calibrated on that repository's own embeddings; score = fp32 query times dequantized row.
- binary_full: the sign of each dimension of the fp32_full embeddings; query signs; rank by Hamming distance,
  ties in chunk order.
- int8_cap4000 (secondary): the int8 quantizer on the even 4,000-chunk sample; 4,000 x 384 bytes equals
  1,000 x 1536 bytes, so per repository it uses exactly the memory of fp32_cap1000.
- BM25 over every chunk: internal control. Its per-question hits must equal the committed CONFOUND files; the runner
  asserts this and stops otherwise.

Memory, computed before the run from the committed chunk counts (embedding storage only, chunk text not counted, int8
adds 3,072 bytes of calibration per repository). Set 1 (requests, click, black; 1509, 3825, 7946 chunks): fp32_cap1000
4.61 MB, int8_full 5.11 MB, binary_full 0.64 MB. Set 2 (flask, httpx, rich; 2310, 2227, 6486): fp32_cap1000 4.61 MB,
int8_full 4.24 MB, binary_full 0.53 MB. binary_full is smaller than fp32_cap1000 in every repository. int8_full is
smaller in total for set 2 and in requests, click, flask and httpx, but larger for black (3.05 vs 1.54 MB) and rich
(2.49 vs 1.54 MB) and for set 1 in total (1.11 times). So int8_full tests full coverage at about equal memory, not
strictly equal or smaller; int8_cap4000 is the strictly equal-memory int8 arm and is reported beside it.

Primary tests. Metric m1. Exact two-sided McNemar on the 240 paired questions: int8_full vs fp32_cap1000 and
binary_full vs fp32_cap1000, in each set: 4 tests, Holm over the 4 at alpha 0.05. A comparison supports the hypothesis
when its Holm-adjusted p is below 0.05 and the quantized arm wins more discordant questions than it loses. The 4 tests
are also added to the retrieval family (amendment 24) when the ledger is updated.

Secondary, descriptive, no correction: the same comparisons on m2; int8_cap4000 vs fp32_cap1000; int8_full and
binary_full vs fp32_full (cost of quantization at full coverage); m1 and m2 against index MB for every arm (figure);
fraction of questions whose gold chunk is in each index. m3 is recorded but not analysed.

Expected direction, stated now. The coverage study measured dense m1 0.894 (set 1) and 0.903 (set 2) on questions
whose gold chunk was indexed at the 1,000-chunk budget, and 0.454 and 0.575 overall, with 35.4 and 38.8 percent of gold
chunks indexed. Full coverage therefore has room for a large gain unless quantization loses most of it.

Run. Private Kaggle CPU notebook dense-index-int8-binary-vs-fp32-equal-memory-n240 (no GPU), committed code at
5a83318 (the runner_head of the committed coverage files) plus this runner, the six repositories checked out at the
repo_heads recorded in those files. Smoke test first (3 questions per repository); the real run uses 80 per
repository. Outputs: benchmark/DENSE_QUANT_EQUALMEM_requests-click-black_N240.json and
benchmark/DENSE_QUANT_EQUALMEM_flask-httpx-rich_N240.json, with per-question hits for every arm.

## Amendment 35 (recorded 2026-11-22 23:19 UTC, commit dated 2026-11-22 23:19:45 UTC; the first commit said 23:25, written before the commit; before any training, adapter or scoring result, on the author's instruction): edit-writing LoRA on 31B vs N

Agent family (amendment 24, rule 1). Prize engineering, not a thesis test (amendment 24, rule 5); the author asked for it.
No GPU session runs until amendment 32 has finished and the author approves the GPU plan; no leaderboard use without the author's decision.
Pipeline: benchmark/lora_edit_writing/ (README there), configs committed with this amendment.

Why. Amendment 30, arm N, 72 scorable tasks: of 44 failures, 8 failed at search, 1 at reading and 35 at the edit (18
wrong target, 17 wrong fix at the right place; AMENDMENT30_RESULTS.txt). 43 of 168 N edit_file calls lacked old_string,
all written new_string first (amendment 32). The served chat template renders tool arguments in alphabetical order
(dictsort), so every edit_file call in history reads filepath, new_string, old_string; the tool-call parser loses
old_string when a string is closed with a backtick (forum topics 747923, 756051, 744272, 758968). A prompt line for the
argument order is already under test (amendment 32, N-editorder); this amendment tests training instead.

Arms, one session, 72 scorable tasks, budget of N (8 minutes, 28 tool calls, 80 turns). N = submission_v81_noskill
unchanged. NL = N plus `adapter: main_lora` in agent.yaml; prompt byte-identical. The model server restarts between the
arms so N is served without LoRA support and NL with it, as on the scorer. Notebook
lora-edit-writing-31b-score-vs-n-72tasks (built by build_notebooks.py from configs/full_31b.json).

Adapter. Base for training: google/gemma-4 transformers gemma-4-31b-it-qat-q4_0-unquantized v2 (the unquantized QAT
weights of the served gemma-4-31b-it-qat-w4a16-ct), bf16 across 4 L4 GPUs. LoRA rank 16, alpha 16 (scale 1.0; scale
2.0 was reported to make a 31B adapter loop, topic 750713), attention and MLP projections of the language model,
dropout 0, learning rate 1e-4 cosine with 10 percent warmup, 1 epoch, gradient accumulation 8, seed 20261122,
sequences up to 12,288 tokens. Loss only on the edit_file call tokens, written filepath, old_string, new_string, plus
the token that ends the call; the teacher's reasoning sits in the thinking channel of that turn as context, so the
adapter is not trained to skip thinking (topic 758968 reports that targets without reasoning silenced it).

Data. nebius/SWE-rebench-openhands-trajectories (CC BY 4.0; teacher Qwen3-Coder-480B-A35B-Instruct, open weights),
resolved runs only, revision recorded in data_card.json. One example per edit: arm N's served system prompt and tool
schemas, the harness user prompt with the source issue, one read_file of the lines around the edit in the harness's
read_file output format, then the reasoning and the edit_file call. Kept only if: non-test .py file, first change to
that file in the run, old_str occurs exactly once in the viewed text, reasoning text present (builder
benchmark/lora_edit_writing/lib/edit_data.py). At most 5 examples per repository; 5 percent of repositories held out
for a loss check. Exclusions: no competition task data; any run whose repository is one of the published competition
repositories (fastapi, rich, requests, httpx), and any repository-and-issue match with the published tasks, is dropped;
counts reported in data_card.json (leaderboard tasks come from private repositories, competition data page).

Training size rule, fixed now. A timing probe (configs/probe_31b_gpu.json, 10 optimizer steps, adapter discarded)
measures training tokens per second on L4 x4. The number of training examples is then
min(1200, floor(tokens_per_second x 18,000 / median tokens per example)), written into configs/full_31b.json and
committed before the full training run; training stops at 19,800 seconds in any case.

Gates before scoring, each reported: (a) every adapter module name is found in the served checkpoint's weight names
(run_card served_name_check); (b) held-out loss after training is below the loss before; (c) adapter probe: at
temperature 0 the adapter's output differs from the base model's (otherwise the adapter is not applied and NL is not
run). A gate failure is reported as a pipeline failure, not a result.

Primary tests (Holm over two, agent family). (1) Resolved, NL vs N, exact McNemar, two-sided, 72 paired tasks. (2) Share
of edit_file calls lacking old_string, NL vs N, Fisher exact over calls, with the task-level count beside it because
calls cluster within tasks. Checks reported, not tested: share of NL edit_file calls written old_string first; share of
agent steps with reasoning text (NL below 0.8 times N is reported as thinking silenced). Secondary: runs ending at the
8-minute limit; mean minutes per task; completion tokens; failure stages (failure_stages.py). Analysis script:
benchmark/lora_edit_writing/analyze_lora_vs_n.py, committed with this amendment.

Stated expectations (amendment 24, rule 2). Detectable with exact McNemar, two-sided, p < 0.05: 6 net wins with no
losses, 8 with 1, or 10 with 2. Broken calls hit 4 tasks in N (amendment 32), so the call-format mechanism can move at
most about 4 resolved tasks; other teams report LoRA adapters on this harness that lowered loss without raising solves
(topics 750713, 750961, 751596, 753793, 758968) and a decode slowdown of 10 to 25 percent with any adapter loaded
(topics 760309, 751596), which costs turns under a fixed clock. Prediction for (1): no detectable difference. The
mechanism test (2) carries the run: with N's 43 of 168 broken calls in amendment 30, about 27 or fewer of a similar
number of NL calls would be detectable at the call level (anti-conservative, calls cluster). Prediction for (2): fewer
broken calls in NL. A null on either is reported as not detected.

Entry rule for the leaderboard. NL replaces N only if it resolves more tasks than N in this session and its mean
minutes per task is at or below N's same-session mean (as in amendment 32). Otherwise N stays. Submission only on
the author's go.

### Amendment 34 outcome (recorded 2026-11-22 after the run; analysis script unchanged)

Notebook dense-index-int8-binary-vs-fp32-equal-memory-n240 (private, CPU), version 1. Results:
benchmark/DENSE_QUANT_EQUALMEM_requests-click-black_N240.json, benchmark/DENSE_QUANT_EQUALMEM_flask-httpx-rich_N240.json;
analysis output benchmark/DENSE_QUANT_EQUALMEM_RESULTS.txt. Controls: BM25 hits identical to the committed CONFOUND
files in both sets (asserted); the fp32 arms reproduced the committed dense hits on 240 of 240 questions for m1, m2
and m3 at all three budgets.

Primary (m1, N=240 per set, exact two-sided McNemar, Holm over 4): all four support the hypothesis.
- Set 1, int8_full (5.11 MB) vs fp32_cap1000 (4.61 MB): 0.892 vs 0.454; 107 vs 2 discordant; p = 1.8e-29, Holm 7.4e-29.
- Set 1, binary_full (0.64 MB) vs fp32_cap1000: 0.792 vs 0.454; 95 vs 14; p = 5.8e-16, Holm 1.2e-15.
- Set 2, int8_full (4.24 MB) vs fp32_cap1000 (4.61 MB): 0.892 vs 0.575; 80 vs 4; p = 2.1e-19, Holm 6.3e-19.
- Set 2, binary_full (0.53 MB) vs fp32_cap1000: 0.842 vs 0.575; 75 vs 11; p = 7.4e-13, Holm 7.4e-13.
Secondary: int8_full equals fp32_full on m1 in both sets (0 vs 0 discordant); binary_full loses to fp32_full (set 1
0.792 vs 0.892, 0 vs 24, p = 1.2e-7; set 2 0.842 vs 0.892, 1 vs 13, p = 0.0018). The strictly equal-memory int8_cap4000
beats fp32_cap1000 (set 1 0.804 vs 0.454, 87 vs 3; set 2 0.821 vs 0.575, 64 vs 5). m2 shows the same direction in
every comparison (RESULTS.txt). Scope: docstring questions, one embedder, six repositories; retrieval metrics, not
task success.

## Amendment 36 (recorded 2026-11-23; ADOPTED by the author 2026-11-23): two-stage task sets to cut GPU per arm

Why compute is large today (sources in brackets). The 31B agent decodes at about 23 tokens per second on long turns
[benchmark/harness_audit/TIME_BUDGET_31b.txt: 23.2 and 23.5], and N writes a median 6,621 completion tokens per task
[AMENDMENT30_RESULTS.txt], so most of each 8-minute task is generation. One 72-task arm sums 7.18 to 8.14 agent hours
[benchmark/harness_audit/COMPUTE_EFFICIENCY_RESULTS.txt, amendment 30 and 32 arms]; the three-arm amendment 32 session ran
from 19:32 to 01:12 UTC, 5.7 hours of wall time on 4x L4 (watcher log). Identical N configurations in different sessions
disagree on 4 to 10 of 72 tasks [COMPUTE_EFFICIENCY_RESULTS.txt], so every test needs a same-session paired control, and
a resolved-count difference needs about 8 net tasks to reach p < 0.05 at n = 72.
Measured (COMPUTE_EFFICIENCY_RESULTS.txt, script compute_efficiency_analysis.py, 11 31B runs in 6 sessions, committed
per-task files only): 12 tasks were solved in every run, 33 in none, 27 flip. The 33 never-solved tasks run close to the
limit (mean 427 s per task-run against 210 s for always-solved) and take 50 to 55 percent of each arm's agent hours
(44 percent with thinking off). McNemar uses only discordant tasks, so the always and never tasks add GPU time but no
paired information for that comparison.
Back-test (selection rule applied with every run from the compared arms' sessions left out):
- thinking off vs N, amendment 30: full 72, 0 vs 11, p = 0.00098; drop-never subset (37 tasks), 0 vs 10, p = 0.0020;
  flip-only subset (21 tasks), 0 vs 7, p = 0.016. Same conclusion.
- Every registered null stayed null: think1024, CP31, B vs G, N vs G, think8192, editorder.
- Cost of the subset: wins on tasks no other session solved are lost. B's only-B wins fall from 6 to 3, think1024's
  from 4 to 3, editorder's from 7 to 6. A change that helps hard tasks is the change we are looking for, so a subset
  can hide exactly that.
Proposed rule (adopt only on the author's decision):
1. Screening stage: new arms run with same-session N on a frozen subset, the 72 tasks minus the 33 never-solved in
   the 11 runs above (39 tasks; list in COMPUTE_EFFICIENCY_RESULTS.txt). Expected saving: about half of each arm's
   agent hours, roughly 3.5 to 4 of 7.2 to 8.1 per arm (estimate from the measured shares; wall time also depends on
   concurrency). An arm is dropped at screening only if it is worse than N on the subset (only-N wins exceed only-arm
   wins).
2. Confirmation stage, required: any arm kept after screening, and every candidate for a leaderboard entry or final
   pick, runs on all 72 tasks with same-session N. The 33 hard tasks are where a real improvement would show, and the
   leaderboard's hidden tasks are not our 72.
3. The frozen list is refreshed only from runs recorded before a screen starts, never from the screen itself.

## Amendment 32 outcome (recorded 2026-11-23, analysis benchmark/harness_audit/analyze_amendment32.py, output AMENDMENT32_RESULTS.txt)

Session: notebook agent-31b-think8192-edit-order-vs-n-72tasks, 19:32 to 01:12 UTC; 72 of 72 tasks paired in all three arms.
- Primary 1, resolved: N-think8192 25 of 72 vs N 26 of 72 (4 wins, 5 losses, exact McNemar p = 1.0; Holm p = 1). Not detected;
  prediction (null) confirmed. The 0 / 1024 / 4096 / 8192 thinking-budget curve on 31B is complete: 17, 25, 28, 25 resolved
  across sessions (budget 0 differs from 4096; no other difference detected; cross-session numbers are not paired).
- Primary 2, broken edit-call share: N-editorder 117 of 254 calls lacking old_string (46%) vs N 60 of 208 (29%), Fisher
  p = 0.00017, Holm p = 0.0003, in the OPPOSITE direction to the prediction (fewer). Task-level counts, registered beside it:
  broken calls in 8 tasks in both arms, so the call-level excess comes from more retries inside the same few tasks; the
  call-level Fisher treats clustered calls as independent and is anti-conservative, as stated at registration. Reading: the
  argument-order line did not reduce broken calls; old_string written first rose only from 3 of 208 to 10 of 254 calls.
- Secondary: N-editorder resolved 26 vs 26 (7 vs 7, p = 1.0). Ended at the 8-minute limit: N 23, think8192 20, editorder 25.
  Mean minutes per task: N 5.98, think8192 5.70, editorder 6.05.
- Entry rule: neither arm resolves more than N, so N stays.

Amendment 36 adoption note (2026-11-23): adopted on the author's instruction. The frozen screening set is
benchmark/harness_audit/screening_tasks_39.txt, written by compute_efficiency_analysis.py from the 11 31B runs listed in
COMPUTE_EFFICIENCY_RESULTS.txt (all recorded before any screen; the amendment 32 input is the committed copy
amendment32_diag_summary.csv). It holds the 72 scorable tasks minus the 33 never solved in those runs.

## Amendment 37 (recorded 2026-11-23, before any run of these arms): screening session, check every edit and lean output vs N, 39 tasks

Why: of N's failures, 35 of 44 are at the edit (amendment 30), 23 wrong-fix failures never ran pytest (amendment 17
records), and long output turns dominate failed runs (TIME_BUDGET_31b.txt). Outside evidence for both changes is in the
research report summarized in the project notes (SWE-agent edit linting 18.0 vs 15.0 percent, arXiv 2405.15793; forum
topics 760595 and 755291); it is moderate and mostly not on 31B.
Design: one session, the 39-task screening set of amendment 36, same budget as N (8 minutes, 28 calls, 80 turns),
thinking budget 4096 in every arm. Arms:
- N = submission_v81_noskill unchanged (control).
- V2 (check every edit) = N plus these lines, inserted after "edit executable code under docs_src/" in step 2:
  - After every `edit_file`, check the file with `run_command`: `python -m py_compile FILE && python -c "import MODULE"` (skip the import when the module cannot be imported on its own).
  - Then run ONE related test file, found with `git grep -ln NAME -- '*test*.py'`, as `pytest F -q -x > /tmp/t.log 2>&1; echo EXIT=$?; tail -n 30 /tmp/t.log`.
  - A test that already failed before your edit is not yours. A test that asserts the old behavior the issue asks to change is expected to fail; do not revert your fix for it.
  - Before `submit_patch`, run `git diff --stat` and `git status` and remove any stray files you created.
  - Make scratch files only under /tmp with a `run_command` heredoc; never use `write_file` for scratch files.
- LO (lean output) = N plus these lines, inserted after the Core Objective paragraph:
  - In each turn, write at most 2 sentences of visible text, then the tool call.
  - Never restate file contents you have already read.
  - Read files with `start_line` and `end_line` around the lines that `grep -n` finds, not whole files.
Primary tests, Holm over three:
(1) V2 resolved vs N, exact McNemar, two-sided; prediction V2 higher.
(2) V2 runs whose final patch leaves an edited source file failing py_compile, vs N, paired exact McNemar on tasks;
    prediction fewer. Correction before any run (the notebook saves patches but not repository checkouts): measured as the
    scorer's test output for the final patch (test_output/<arm>__<task>.txt) containing SyntaxError, IndentationError,
    "ImportError while importing" or "ERROR collecting".
(3) LO runs ending at the 8-minute limit vs N, paired exact McNemar; prediction fewer.
Secondary, uncorrected: LO resolved vs N; completion tokens per task; time to first edit; broken edit-call share with
task-level counts; mean minutes per task.
Detectable effects at n = 39 (exact two-sided McNemar): at alpha 0.05, 6 vs 0, 8 vs 1 or 10 vs 2; for the first test in a
Holm family of three (0.0167), 7 vs 0, 10 vs 1 or 12 vs 2. On the 39 tasks N resolved 26 in amendment 32, so a resolved
gain this large is unlikely; the mechanism tests (2) and (3) carry the screen.
Screening rule (amendment 36): an arm is dropped only if it is worse than N on the screen (only-N wins exceed only-arm
wins on resolved). A kept arm runs on all 72 tasks with same-session N after the 28 Nov quota reset before it can become
an entry; the entry rule of amendment 32 applies at that confirmation.
Notebook: agent-31b-check-every-edit-lean-output-vs-n-39tasks (CPU self-test first; GPU only on the author's decision).
GPU estimate (estimate, from amendment32_diag_summary.csv): N's agent time on the 39 tasks was 3.30 hours of 7.18 for all
72; three arms on 39 tasks sum about 10 agent hours, about 2.7 hours of wall time at amendment 32's ratio (21.3 agent hours
in 5.7 wall hours), plus model loading.
Amendment 37 analysis script, committed before any run: benchmark/harness_audit/analyze_amendment37.py. Dry run on the
amendment 32 output with its arms substituted (plumbing check only, not evidence): on the 39 tasks N resolved 26, ended at
the limit 8 times and left a compile/import-breaking final patch 0 times (the 3 such patches in the 72-task run were all on
never-solved tasks). So primary 2 has almost no room on the screen and primary 3 needs about 7 net fewer limit endings;
both are stated here so a null is read as a null.

### Amendment 37 outcome (recorded 2026-11-23 06:20 UTC, after the run)
Gemma 4 31B, official harness, 8-minute limit, 39 screening tasks, one same-session run (kernel agent-31b-check-edits-lean-output-vs-n-39tasks). All 39 tasks have a result in all three arms. Re-computed independently from diag_summary.csv; matches AMENDMENT37_RESULTS.txt.
- Resolved, check every edit (V2) vs N: 31/39 vs 25/39; only V2 7, only N 1; exact McNemar p = 0.0703, Holm p = 0.2109. Direction as predicted, not significant at N = 39.
- Final patch breaks compile/import, N vs V2: 0 vs 0; p = 1.0, Holm p = 1. The prediction (fewer with V2) could not be tested: N had none.
- Ended at the 8-minute limit (run time of at least 470 s), N vs write-less (LO): 7/39 vs 11/39; only N 1, only LO 5; p = 0.2188, Holm p = 0.4375. Direction opposite to the prediction: write-less did not reduce time-limit endings.
- Secondary, resolved LO vs N: 26/39 vs 25/39; only LO 3, only N 2; p = 1.
- Screening rule: both arms have more only-arm than only-N wins (V2 7 vs 1; LO 3 vs 2), so both are KEPT for the 72-task confirmation. Preliminary: screening only, N = 39, not a confirmation.

## Amendment 38 (recorded 2026-11-23, before any data build, training or scoring of this adapter): check-every-edit LoRA on 31B

Deviation, stated plainly: the behavior to train is chosen BEFORE amendment 37's screening result, on the author's instruction
to finish all five steps today ("do all steps 5 today, I have enough GPU"). If amendment 37 drops V2, this adapter is
still scored as registered here and the result is reported as a test of a behavior the prompt screen did not support.
Behavior: after an edit_file call, the next action is a verification run_command: a compile or import check
(py_compile, `python -c "import ..."`), running one test file (pytest or `python -m pytest`), or running a script
(`python FILE.py`); visible text in that turn stays empty.
Data (same pipeline as amendment 35, new target type verify_after_edit, lib/edit_data.py): from
nebius/SWE-rebench-openhands-trajectories (CC-BY-4.0, revision pinned and recorded in the data card), resolved runs only,
same overlap exclusions (any published competition repository, and any repository-and-issue match with the 129 published
and 72 scorable tasks), every str_replace edit of a non-test .py file whose NEXT tool call (skipping think calls) is an
execute_bash command matching the verification patterns above and whose edit applies to a viewed window (as amendment
35). One example = arm N's served system prompt and tools, the harness user prompt, one read_file of the window, the
edit_file call with the harness's own success observation (diff), then the target turn: the teacher's reasoning in the
thinking channel and one run_command call with the teacher's command (workspace paths made relative). Loss on the
run_command call tokens only; the reasoning is rendered before the call in the same turn and is not trained on, so the
adapter is never trained to skip thinking (forum 758968: targets without reasoning silenced thinking). At most 5
examples per repository; repository-level held-out split 5 percent. Counts and the overlap report go in data_card.json.
Training: 31B unquantized QAT checkpoint, LoRA rank 16, alpha 16 (alpha/r = 1; forum 750713: alpha/r = 2 looped),
attention and MLP projections, lr 1e-4, 1 epoch or the time cap sized from a 10-step GPU timing probe so the run
finishes inside one Kaggle session. Gates as amendment 35: held-out loss after training lower than before; adapter
module names found in the served checkpoint; at scoring, a probe shows the adapter changes the output.
Scoring arms: N vs NV (N plus this adapter; agent.yaml adds one adapter line; prompt byte-identical to N), same session,
72 scorable tasks, model server restarted between arms. If timing allows, the same session also runs amendment 37's
surviving prompt arm (N vs prompt arm vs NV), which then serves as amendment 37's 72-task confirmation.
Primary tests, Holm over two:
(1) NV resolved vs N, exact McNemar, two-sided; prediction NV higher.
(2) Verification after edits: per task, the share of edit_file calls followed within the next 2 tool calls by a
    verification run_command (patterns above); tasks with at least one edit_file call in both arms; paired Wilcoxon
    signed-rank, two-sided; prediction NV higher.
Secondary, uncorrected: runs ending at the 8-minute limit; mean minutes per task; completion tokens; broken edit-call share
with task-level counts; agent steps with reasoning text (thinking kept).
Detectable effects at n = 72 for (1): 6 vs 0, 8 vs 1 or 10 vs 2 at 0.05; as the first test of a Holm pair (0.025), 7 vs 0,
9 vs 1 or 11 vs 2. Prediction for (1): not detectable (a 1 to 4 task effect is the realistic range); (2) carries the test.
Entry rule: as amendment 32 (more resolved than N and mean minutes per task no higher than N's same-session mean).
Amendment 37 launch (2026-11-23): GPU run approved by the author ("do all steps 5 today, I have enough GPU"). CPU self-test PASS
(3 arms compile; 39 of 39 tasks found; budget 8 minutes, 28 calls, 80 turns). GPU session (L4 x4, private, pinned image)
pushed at 2026-11-23 01:58:40 UTC as version 2 of agent-31b-check-edits-lean-output-vs-n-39tasks; status RUNNING. Watcher
/tmp/launch_a37.sh collects the outputs and writes AMENDMENT37_RESULTS.txt with analyze_amendment37.py.
Amendment 38 correction (recorded 2026-11-23, after a CPU smoke build of the data and before any training): in the first
smoke build (1,500 source rows) 270 of 277 examples were the teacher running a script it had written itself
(reproduce_issue.py, test_*.py at the top level), which is not in the example's context, so the trained call would name a
file that does not exist. The data rule now keeps only verification commands that exist without the teacher's own files:
py_compile, `python -c` with an import, pytest, `python -m unittest`, and scripts inside the repository tree (a path with a
folder, not under /tmp). The registered behavior and both primary tests are unchanged; primary 2 still counts any
`python FILE.py` after an edit, as registered.
Amendment 38 training-size rule (recorded 2026-11-23, before the full data build finished and before any training): the
corrected smoke build kept 23 examples from 6,000 source rows, so the full set is expected to hold a few hundred examples
(estimate). Rule fixed now: if the full training split has fewer than 600 examples, train 3 epochs, otherwise 1; the time
cap (max_train_seconds 19,800) and all other settings are unchanged. The 10-step timing probe runs first on the full data.
Amendment 38 data correction 2 (recorded 2026-11-23, after the full build of 252 train and 7 held-out examples and before
any training; on the author's request to improve the data): (a) pairing: the verification may come within the next 2 tool calls
after the edit (one read in between, a file view or a read-only shell command), and the rendered example shows the edit
followed directly by the verification; (b) verification forms add a multi-line `python -c` snippet that imports from the
repository (no file the teacher created) and tox or nox runs naming a test; the earlier exclusion of the teacher's own
scripts stays; (c) loop examples: when the verification output shows a failure (non-zero exit code, FAILED, Error or
Traceback), the next action is also trained when it is an edit of the same file whose old text is unique in the edited
window (rendered with the harness's run_command observation and the reordered edit call); (d) held-out: split by
repository, at least 10 percent of examples and at least 30, the held-out fraction raised in steps of 0.02 from 0.10 until
both hold (cap 0.30), the fraction used recorded in the data card; (e) per-repository cap stays 5, and the data card
reports how many examples it drops. Behavior, arms, primary tests, epochs rule and all overlap exclusions are unchanged.
Amendment 38 correction 3 (recorded 2026-11-23, before any training; on the author's instruction to make one data set for both
behaviors): the adapter now targets write-less plus check-every-edit (arms LO and V2 of amendment 37 together). Write-less
is taught by selection and labels, never by editing the teacher's words: (a) labels start at the end of the reasoning
block, so every trained turn goes from thought straight to the call with no visible text (teacher text stays rendered as
reasoning, untrained; nothing is trimmed; tool-call arguments are unchanged); (b) windowed reads: one example per
trajectory where the teacher ran grep -n and then viewed a range of at most 150 lines of a non-test source file containing
a hit; trained as read_file with start_line and end_line. The data card reports counts per behavior (check after edit,
fix after a failing check, windowed read, read between edit and check) and how many teacher turns had at most 2
sentences of visible text. This behavior choice also precedes amendment 37's screening result. Primary tests, Holm over
three: (1) NV resolved vs N, exact McNemar; (2) verification after edits, paired Wilcoxon, as registered; (3) runs ending
at the 8-minute limit, NV vs N, paired exact McNemar, prediction fewer with NV. Run name:
write-less-check-every-edit-31b-r16-a16-<N>epoch, N from the epochs rule (3 if fewer than 600 training examples, else 1);
the model instance takes the same name (fixing the earlier "1epoch" mismatch). Existing Kaggle item slugs are kept so
links do not break.
Amendment 38 correction 4 (recorded 2026-11-23, after the CPU smoke build of correction 3 and before any training): in
that smoke build windowed reads were 1,074 of 1,140 training examples and the shared per-repository cap dropped check
examples (104 converted, 65 kept). Rule now: the per-repository cap (5 in the full run) applies within each behavior group
(check examples: check after edit and fix after a failing check; windowed reads), and windowed reads are limited to as many
as the check examples (1:1, chosen by a seeded hash). Check-every-edit stays the main behavior.

## Amendment 39 (recorded 2026-11-23 23:21 UTC, before any result of the 72-task confirmation; on the author's instruction): the confirmation decision rests on the 33 tasks outside the screen

Checked before writing: no GPU output of notebook agent-31b-check-every-edit-write-less-vs-n-72tasks exists (only its CPU
self-test, SELFTEST PASS; no result folder), and this plan records no result of it.
Why. The 72-task confirmation of amendment 37 repeats the 39 screening tasks on which check every edit was kept, so 39 of its
72 tasks are the same tasks that selected the arm. A result there is not independent of the screen. Session noise is also
large: identical N runs in different sessions disagree on 4 to 10 of 72 tasks, and the minimum detectable net difference at
72 tasks with that noise is 11 to 14 tasks at 80 percent power (benchmark/harness_audit/FAMILY_WISE_RESULTS.txt).
Task sets. The notebook's SEL list holds the 72 scorable tasks. The 33 tasks not in
benchmark/harness_audit/screening_tasks_39.txt are listed in benchmark/harness_audit/confirmation_only_tasks_33.txt
(fastapi 11, rich 22). They are the 33 tasks no 31B run solved in the 11 runs of amendment 36 (3 of them N runs).
Primary test (one test): check every edit vs N, resolved, on the 33 confirmation-only tasks, same session, exact McNemar,
two-sided, alpha 0.05, as in earlier amendments; prediction: check every edit resolves more. Detectable: 6 vs 0, 8 vs 1
or 10 vs 2. With N at 0 of 33 in its earlier runs, the test is close to asking whether check every edit solves at least 6
of these tasks while N solves none; 80 percent power needs about 7.6 expected net wins with no noise (FAMILY_WISE_RESULTS.txt).
A null is reported as not detected. The Holm-adjusted p is also reported within the amendment 24 agent family and across
every registered primary test (benchmark/harness_audit/family_wise_all_amendments.py, with this test added).
Reported separately, not part of the decision: (a) the 39 screening tasks, labelled non-independent of the screen; (b) all
72 tasks; (c) write less vs N on the 33, on the 39 and on all 72, uncorrected; (d) the secondaries of amendment 37.
Pooled estimate (descriptive, not a test, since runs from different sessions are not paired, amendment 24 rule 3): N's
resolved count on the 33 and on the 72 in this session, beside N's earlier replicates on the same tasks (N 129-task run,
amendment 30 N, amendment 32 N on the 72; amendment 37 N on the 39), pooled as one rate over all N runs; check every
edit's resolved rate is reported against both the same-session N and the pooled N rate.
Leaderboard. A replicate session (check every edit and N, same session, the 72 tasks) is required before any leaderboard
entry from this arm, whatever the primary result; the entry rule of amendment 32 still applies.
No new arm is registered before 2026-12-02.

### Amendment 39 correction 1 (recorded 2026-11-24, before any result of the 72-task run exists)
The 33 tasks outside the screening set are exactly the 33 that no 31B run solved in 11 earlier runs, so a primary test on them asks whether check every edit solves never-solved tasks; its power is 0.34 even if the screening effect (7 vs 1 of 39) holds (FAMILY_WISE_RESULTS.txt). The screening bias to remove is the screening session's noise, not the task set: the 72-task run is a new session, so all 72 of its tasks are a fresh draw.
- Primary (replaces the primary above): check every edit vs N, resolved, all 72 tasks, this session only, exact two-sided McNemar, alpha 0.05, predicted higher. Power 0.82 if the screening effect holds, at the pooled session noise of 0.111.
- Reported separately, not tested for the decision: the 39 screening tasks and the 33 never-solved tasks.
- Unchanged: write less vs N as an uncorrected secondary; pooled N rate descriptive only; a replicate session before any leaderboard entry from this arm; no new arms before 2 Dec.

## Amendment 40 (recorded 2026-11-24, before any result of the 72-task run exists): entry schedule, LoRA status, scope to the deadline
Why. Amendment 39 requires the 72-task session plus a replicate session before an entry from check every edit; each 31B session of three arms takes about 5.5 GPU hours on a second account, the deadline is 2 Dec 23:59 UTC, and leaderboard scoring has taken more than 30 hours (submission 58740563). Measured session noise (FAMILY_WISE_RESULTS.txt): identical N sessions disagree on 4 to 10 of 72 tasks; the minimum detectable net gain at 72 tasks is 13.1 tasks.
1. Entry rule for check every edit. If the 72-task session's primary (amendment 39 correction 1) has p < 0.05 in the predicted direction and its result is available by 28 Nov 12:00 UTC, run one replicate session (both arms, same 72 tasks); submit if the replicate's resolved count for check every edit is at least N's. If the primary result arrives later than 28 Nov 12:00 UTC, submit from the single session when p < 0.05, and record the entry as single-session evidence. If p >= 0.05, no entry from this arm.
2. LoRA (amendment 38) is research only, not a submission path before 2 Dec: the data hold 9 fix-after-a-failed-check examples, and confirming an adapter needs its own 72-task sessions, whose detectable difference (13 tasks) exceeds the gap to the top score (about 5 tasks on this proxy). Training and held-out evaluation continue as registered.
3. No new arm, benchmark task or model is registered before 2 Dec. Remaining work: the 72-task decision above, the writeup correction, and publishing the evidence.

## Amendment 33 outcome (recorded 2026-11-24, leaderboard record)

Submission 58740563 (arm N, third draw, files byte-identical to 58483761 and 58638819) scored 0.13 public. Arm N on the
hidden set, three draws of identical files: 0.17, 0.17, 0.13 (mean 0.157, range 0.04). Other arms: G 0.15 and 0.17,
L 0.17, SK31 0.10, one draw each except G. The spread of identical files (0.04) is as large as every gap between our
arms, so no arm differs detectably on the leaderboard; SK31's 0.10 is 0.03 below N's lowest draw. Hidden-set size: the
observed scores 0.17, 0.15, 0.13 and 0.10 cannot all be whole-task fractions of 58 (7/58 = 0.12, 8/58 = 0.14); sizes
that fit all four include 48, 52, 60 and 72, so the 58 used in this plan is unverified, and score gaps are stated here
in score units, not tasks. Consequence: a single leaderboard draw cannot confirm or reject an arm; entries follow
amendment 40 only, and no further replicate of N is entered.

## Amendment 41 (recorded 2026-11-30, before any run or submission of the arms below): last leaderboard slots as unconfirmed draws

Why. Amendment 40 allows no entry from check every edit, because its 72-task session produced no result before the deadline (the notebook ran only its CPU self-test). Two leaderboard slots remain (30 Nov and 1 Dec UTC), and an unused slot carries no information. Arm G used all 28 tool calls in 42 of its 99 failures (amendment 18); arm B (50 calls, 15 minutes) exceeded the 12-hour runtime limit, so the time limit stays at 8 minutes. Arm ED (amendment 26, edit by the 15th call) was registered on 17 Nov and never run.
1. Arms, each a single leaderboard draw. S = submission_check_edits_edit_by_15_fast_exit_40_tool_calls: arm N with the check-every-edit lines of amendment 37, the ED line of amendment 26, the reply "Done" after submit_patch in place of a summary, and max_tool_calls 40 (8 minutes, 80 turns, thinking budget 4096 unchanged). N40 = submission_n_plus_40_tool_calls: arm N with max_tool_calls 40 only.
2. Order: S on 30 Nov, N40 on 1 Dec. Each enters only after a CPU check of its exact zip on the competition image passes (SHA-256 match, compile, model files, eval config).
3. Interpretation. Identical files of arm N have scored 0.17, 0.17 and 0.13 (amendment 33), so a single draw cannot confirm or reject an arm. These entries are reported as unconfirmed draws, never as tested improvements.
4. Final selections: the two highest public scores among all our entries, recorded here before selection.
Amendment 41 CPU check (2026-11-30, private notebook agent-31b-edit-by-15-40-calls-zips-cpu-check v1, CPU only, no GPU, no submission): PASS for both zips. S sha256 7daa14c35abacce1..., N40 sha256 dbf57966d0908956...; both compile with the competition harness, model files found, budget read as 40 calls, 8 minutes, 80 turns. Measured from amendment 37 (check every edit, 39 tasks): 10 of 39 runs ended at the 8-minute limit and 7 reached 28 calls; only 5 reached 28 calls without the time limit, 3 of them resolved, so at most 2 of 39 runs could gain from more calls. The time limit, not the call limit, binds most often.
Amendment 41 entry: S submitted 2026-11-30 20:05:26 UTC on the author's decision, ref 59173336 (zip sha256 7daa14c35abacce1...)
Amendment 41 entry 2: on the author's decision (2026-12-01 ~14:40 UTC), submits N40 (sha256 dbf57966d0908956...) once S (59173336) leaves PENDING, cutoff 2026-12-02 23:00 UTC

## Amendment 42 (recorded 2026-12-01, before any run of these arms; replaces the N40 entry of amendment 41)

Why. A public notebook bundle (bliverrigpdoge/lb-0-22-3-tweaks-40-tool-calls-no-training, bundle digest a6c6460094d8) scored 0.22 in one public leaderboard draw (stated in its title, 14 Nov 2026); its rules include 40 tool calls, an edit by the 12th call, the reply Done, and the task statement repeated at the end of the system prompt. N40 (amendment 41) is not entered; its watcher was stopped before any submission.
1. One GPU session, Gemma 4 31B, the same 72 locally scorable tasks as amendment 39, arms run one after another: P = the public bundle byte for byte; P+ = P plus the five check-every-edit lines of amendment 37 in its implementation step, with its budget line "one compile check or one targeted test" replaced by "the checks in step 2"; S = the submitted arm of amendment 41 (ref 59173336; leaderboard records are visible to the team only), unchanged.
2. Entry rule for the last leaderboard submission: the arm with the most resolved tasks of 72; ties go to P+, then P, then S. If S wins it is entered again as a second draw. Any entry is a single draw, reported as unconfirmed; the public bundle is credited to its author in the description.
3. Reported, not used for the decision: exact McNemar for P+ vs P and P vs S, no-patch runs, runs ending at the time and call limits.
Amendment 42 run: CPU self-test PASS (v1, 72 of 72 tasks, three arms compile); GPU session pushed 2026-12-01 14:39 UTC (v2, NvidiaL4). No entry without the author's decision.
Amendment 42 outcome (recorded 2026-12-01 21:25 UTC, notebook agent-31b-public-022-vs-plus-checks-vs-s-72tasks v2, one session, Gemma 4 31B, 72 scorable tasks, 40 calls, 8 minutes): P+ resolved 27 of 72, S 26 of 72, P (public bundle) 23 of 72; no harness errors. P+ vs P: 7 vs 3, exact McNemar p = 0.344; P vs S: 3 vs 6, p = 0.508; P+ vs S: 6 vs 5, p = 1.0. No difference is detected. Runs at the 8-minute limit (at least 470 s): P 37, S 33, P+ 31 of 72. No-patch runs: P 13, S 18, P+ 18. By rule 2, P+ gets the last entry (zip sha256 a0b77154143e9a65...), on the author's decision, after S (59173336) leaves PENDING.
Amendment 42 entry: on the author's decision (2026-12-01 ~21:30 UTC), submits P+ (sha256 a0b77154143e9a65...) once S (59173336) leaves PENDING; cutoff 2026-12-02 23:00 UTC
Amendment 42 outcome, correction 1 (2026-12-01, review): every arm resolved 0 of the 33 tasks outside the frozen screening set (benchmark/harness_audit/screening_tasks_39.txt), so all resolved counts come from the 39 screening tasks: P 23, S 26, P+ 27 of 39. The check-every-edit lines were selected on those same 39 tasks (amendment 37: 31 of 39 at 28 calls), so P+ vs P is not an independent test. Arm S (check every edit plus the edit-by-15 line, the Done reply and 40 calls) resolved 26 of 39 in this session against 31 of 39 for check every edit in the screen (28 calls, another session); the drop is consistent with selection but cannot be separated from the arm changes or from session noise (identical N sessions disagree on 4 to 10 of 72 tasks). Median run time per task was 433 to 477 s (P+ 433, S 447, P 477) against a 480 s limit.

### Amendment 26 outcome (recorded 2026-12-01): not run
Arm ED (edit by the 15th tool call vs N, 72 scorable tasks) passed its CPU self-test (notebook agent-31b-edit-by-15-vs-n-72tasks-pinned-env); no GPU result was received from the second-account session, so the registered test has no outcome. The ED line was later used inside arm S (amendment 41), which does not test it alone.

### Post hoc analysis, not registered (2026-12-01): where the 8 minutes go
Per-step timings and token counts derived from the traces are in benchmark/gemma_agent/amendment42/step_timings.csv (the traces themselves are not published); every number below except the model/tool split is computed from that file. Amendment 42, three arms, 1,805 to 1,832 agent steps per arm: the median step takes 5.1 to 5.6 s, steps longer than 20 s take 65 to 67 percent of agent time, and steps longer than 60 s take 31 to 33 percent. Cached prompt tokens: 0 of 16.2 to 16.6 million per arm. From the traces only: model time is 97 percent of agent time and tool execution 3 percent. Hypotheses for after the deadline, untested: long thinking steps and uncached prefill of about 9,000-token prompts, not tool calls, consume the time budget. Amendment 30 measured thinking budget 1024 tokens vs 4096 at 25 vs 28 of 72 (p = 0.55, not detected).