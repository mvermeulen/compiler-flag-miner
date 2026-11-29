# `cfm mine` results: 846.minizinc_s on `chicago`, 2026-11-29

This is the eleventh intspeed benchmark mined on `chicago` (see [`host_chicago.md`](host_chicago.md)).
`846.minizinc_s` is the MiniZinc constraint solver (C++), tagged `pthread` (`@benchsets`
`cxxthreads intspeed pthread specspeed`) and run unpinned. It has no intrate counterpart. niwot's mine accepted
nothing: `-flto` read -1.66% and PGO -2.42%, both CI-clear below baseline
([write-up](mining_results.846.minizinc_s.2026-10-24.md)). Its corpus shape is memory-bound at 36.9%, under the
55% gate, so only `-mprefer-vector-width=256` was excluded (on `vectorization_density=low`).

## Headline result

**Nothing accepted: plain `-O3` stays the best (ratio 5.0581)**, as on niwot. A clean reject.

- **Every candidate read below baseline or flat.** The best was `-fno-math-errno` at 0.00% and
  `-fno-stack-protector` at -0.11%; nothing came near the 1% bar.
- **Three flagsets lost clearly** (CI-clear below baseline): PGO -2.85% (niwot -2.42%), `-march=znver5` -2.82%,
  and `-flto` -2.67% (niwot -1.66%). `-mtune=znver5` read -0.93%, so most of `-march=znver5`'s loss is from the
  instruction sets, as `-march=native`'s -1.29% (CI overlap) also suggests.
- **`-funroll-loops` (-1.67%), `-Ofast` (-1.62%) and `-fipa-pta` (-1.59%) also lost**, CI-overlapping only because
  the baseline CI is wide (±1.49%).
- **Nine reps were re-run for low package power** (below 42.8 W against the baseline's 46.5 W median),
  five of them on PGO and `-march=znver5`. The replacements didn't change any verdict.

## Run metadata

| | |
|---|---|
| Host | `chicago`: AMD Ryzen AI MAX+ 395 (16 Zen5 cores, 32 threads), 91 GB RAM, power profile `performance`, kernel 7.0.0-43 |
| Command | `python3 -m cfm.cli mine 846.minizinc_s` (uncapped, defaults; started by `~/cfm-logs/queue/run_queue.sh`) |
| Code | `main` at `c56b492` (no code changes since `3b15833`, PR #72) |
| SPEC config | `gcc_O3.cfg`, `threads = 32` |
| Thread placement | pthread, not pinned |
| Experiment id | 53 |
| Started / finished | 2026-11-28T22:52:40Z / 2026-11-29T04:38:59Z (5h46m) |
| Final status | `converged` |
| Trials | 84 (2970-3053), none skipped, 9 low-power reruns |
| Candidates screened / confirmed | 14 / 0 (plus `-march=native` fast-tracked, rejected) |
| Excluded on shape (Phase 2) | `-mprefer-vector-width=256` (`vectorization_density=low`); none on `resource_dominance` (36.9% is under the gate) |
| Fast-tracked (M4) | `-march=native` (accepted 23 of 36, mean +16.50%) |
| Accepted in Phase 4 | none |
| Winning flags | `["-O3"]`, 0.00% |
| Guards | throttle stop not triggered; bandwidth gate waited 30 s before 43 of 84 timed runs; 9 low-power reruns; baseline recheck not flagged (-0.37%) |
| Power | package power median 38.7-57.0 W per trial (baseline reference 46.5 W); CPU temperature 81.8-88.4°C |

A trial took about 3.5-4 minutes, an LTO trial about 5, and a PGO trial about 8.

## Baseline

Shape from the reference-matrix corpus (`amd-370-64gb`): memory-bound 36.9%, `vectorization_density=low`,
`allocation_pressure=moderate`.

| Trial | Role | Ratio |
|---|---|---|
| 2970 | warm-up | 5.0190 |
| 2971 | warm-up | 5.0702 |
| 2972 | warm-up | 5.0516 |
| 2973 | calibration (replaced, 42.7 W) | 5.0029 |
| 2974 | calibration | 5.0397 |
| 2975 | calibration | 5.0415 |
| 2976 | calibration (re-run of 2973) | 5.0932 |
| 3039 | recheck | 5.0392 (-0.37%) |

The calibration mean is 5.0581, with a 95% CI of [4.9827, 5.1336] (±1.49%). Warm-up took three reps (659 s): the
first read 1.0% below the second. Every minizinc build had a different code fingerprint, `-O3` included.

## Trials

| Trials | Phase | Flags (on `-O3`) | Mean ratio | Delta | Verdict |
|---|---|---|---|---|---|
| 2977-2990 | screening | 14 candidates | 4.9367-5.0743 | | all survived |
| 2991-2993 | confirmation | `-fprefetch-loop-arrays` | 5.0299 | -0.56% | reject |
| 2994-2996 | confirmation | `-fgraphite-identity` | 5.0401 | -0.36% | reject |
| 2997-2999 | confirmation | `-flto` | 4.9230 | -2.67% | reject (CI-clear, below) |
| 3000-3002 | confirmation | `-fno-pie -no-pie` | 5.0163 | -0.83% | reject |
| 3003-3005 | confirmation | `-fno-stack-protector` | 5.0523 | -0.11% | reject |
| 3006-3008 | confirmation | `-fcf-protection=none` | 5.0368 | -0.42% | reject |
| 3009-3011 | confirmation | `-U_FORTIFY_SOURCE` | 5.0354 | -0.45% | reject |
| 3012-3014 | confirmation | `-funroll-loops` | 4.9738 | -1.67% | reject |
| 3015-3017 | confirmation | `-Ofast` | 4.9760 | -1.62% | reject |
| 3018-3020 | confirmation | `-ffast-math` | 5.0178 | -0.80% | reject |
| 3021-3023 | confirmation | `-fno-math-errno` | 5.0582 | 0.00% | reject |
| 3024-3027 | confirmation | `-fno-ipa-cp-clone` | 5.0324 | -0.51% | reject (one low-power rerun) |
| 3028-3031 | confirmation | `-fno-unswitch-loops` | 5.0393 | -0.37% | reject (one low-power rerun) |
| 3032-3034 | confirmation | `-fipa-pta` | 4.9779 | -1.59% | reject |
| 3035-3038 | confirmation (fast-tracked) | `-march=native` | 4.9927 | -1.29% | reject (one low-power rerun) |
| 3039 | baseline recheck | `-O3` | 5.0392 | -0.37% | not flagged |
| 3040-3044 | PGO | `+ -fprofile-use` | 4.9141 | -2.85% | reject (CI-clear, below; two low-power reruns) |
| 3045-3050 | microarch | `+ -march=znver5` | 4.9153 | -2.82% | reject (CI-clear, below; three low-power reruns) |
| 3051-3053 | microarch | `+ -mtune=znver5` | 5.0109 | -0.93% | reject |

All deltas are against `-O3`; means are over the three kept reps. With no accept there was no greedy walk or pair
tournament, and Phase 6 layered on plain `-O3`. The PGO near-miss list was empty (no Phase 4 reject was CI-clear
above baseline), so only plain PGO was tried. The vector-width multiplier had no candidate.

## Observations

- **Two hosts, the same reject.** niwot's minizinc_s also accepted nothing and also lost on LTO and PGO, by a
  little less (-1.66%, -2.42%). Here `-march=znver5` also lost 2.82%, where on niwot it read -0.24% (CI overlap), and
  `-march=native` -1.29% against niwot's -0.34%: the ISA flags cost minizinc more on this chip.
- **The `-march=native` prior didn't transfer.** M4 fast-tracked it on the memory-bound cluster's 23-of-36 record
  (last seen on vpr_s); it lost 1.29% here. That record will fold this reject in.
- **minizinc_s draws variable power.** Package power medians ran 38.7-57.0 W across trials, against 85 W for
  diamond_s and 25 W for gem5_s, so it loads only part of the chip, and how much varies from run to run (the
  solver's work-stealing threads take different search paths; its `object.pm` allows a small output tolerance for
  this). The low-power rule fired nine times; the replaced reps read 1.8% below to 0.7% above their
  replacements. Only the baseline's replacement moved a mean much (5.044 → 5.058, which makes every delta about
  0.27% more negative); no verdict would have changed. They cost about 35 minutes.
- **The baseline CI is wide (±1.49%)**, mostly from rep 2976 at 5.093 against 5.040 and 5.042. That made
  `-funroll-loops`, `-Ofast` and `-fipa-pta` (about -1.6% each) CI-overlapping rejects rather than clear losses;
  no positive candidate was near the bar, so it didn't hide a win.
- **The bandwidth gate waited before 43 of 84 timed runs**, about 21 minutes in all. No slow-rep rerun fired.
