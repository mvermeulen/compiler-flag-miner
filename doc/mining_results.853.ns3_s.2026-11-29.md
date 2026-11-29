# `cfm mine` results: 853.ns3_s on `chicago`, 2026-11-29

This is the twelfth intspeed benchmark mined on `chicago` (see [`host_chicago.md`](host_chicago.md)). `853.ns3_s`
is the speed version of `753.ns3_r` (the ns-3 network simulator, C++). Its `@benchsets` are just
`intspeed specspeed` and it doesn't set `$multiprocess`, so it's single-threaded and was pinned with `taskset -c 1`.
niwot's mine found `-O3 -flto -fprofile-use` at +16.46% (LTO +10.30%, PGO +5.59%), before `-fno-stack-protector`
and non-PIE were in the catalog ([write-up](mining_results.853.ns3_s.2026-10-24.md)). This machine's `753.ns3_r`
found `-O3 -flto -fno-pie -no-pie -fno-stack-protector -fprofile-use` at +32.13%, with non-PIE adding +6.75% on top
of LTO ([write-up](mining_results.753.ns3_r.2026-11-23.md)). Its corpus shape is frontend-bound at 39.4%, under the
55% gate, so nothing was excluded.

## Headline result

**`-O3 -flto -fno-stack-protector -fprofile-use`, +16.98% over plain `-O3`** (ratio 6.7497 → 7.8956).

| Step | Mean | Gain on the step before |
|---|---|---|
| `-O3` | 6.7497 | — |
| `-O3 -flto` | 7.4846 | **+10.89%** |
| `+ -fno-stack-protector` | 7.6308 | +1.95% |
| `+ -fprofile-use` | 7.8956 | **+3.47%** |

- **niwot's winner plus `-fno-stack-protector`.** LTO's +10.89% matches niwot's +10.30%; PGO's +3.47% is under
  niwot's +5.59%. The stack protector (+2.35% alone, +1.95% on top of LTO) wasn't in niwot's catalog then.
- **The PGO variant with `-ffast-math` read 0.96% above plain PGO** (7.9711, +18.09% over `-O3`), but its CI
  overlapped plain PGO's by 0.009, so plain PGO stayed the winner. One plain-PGO rep read 7.924 against 7.885 and
  7.878, which widened its CI. On niwot the same variant matched plain PGO exactly.
- **Non-PIE read +1.79% alone but was rejected on CI overlap** (one rep at 6.819, two at 6.89-6.90). On ns3_r here
  it was the biggest single flag (+11.7% alone, +6.75% on top of LTO). Not being a Phase 4 accept, it was never tried
  on top of LTO ([opportunity #25](host_chicago.md#open-items)).
- **`-fcf-protection=none` was accepted alone (+1.14%) and lost its edge on top** (+0.25% on LTO and the stack
  protector, CI overlap).
- **`-march=znver5` (+0.62%) and `-mtune=znver5` (+0.90%) on the PGO winner were rejected on CI overlap.**
- **The baseline recheck was flagged** (+0.69%, 6.7965, above the baseline CI [6.7139, 6.7855]). Against the
  recheck every gain reads about 0.7% lower; no verdict changes.

## Run metadata

| | |
|---|---|
| Host | `chicago`: AMD Ryzen AI MAX+ 395 (16 Zen5 cores, 32 threads), 91 GB RAM, power profile `performance`, kernel 7.0.0-43 |
| Command | `python3 -m cfm.cli mine 853.ns3_s` (uncapped, defaults; started by `~/cfm-logs/queue/run_queue.sh`) |
| Code | `main` at `718f584` (no code changes since `3b15833`, PR #72) |
| SPEC config | `gcc_O3.cfg`, `threads = 32` (unused: single-threaded) |
| Thread placement | single-threaded, pinned with `taskset -c 1` |
| Experiment id | 54 |
| Started / finished | 2026-11-29T04:39:59Z / 2026-11-29T13:58:01Z (9h18m) |
| Final status | `converged` |
| Trials | 91 (3054-3144), none skipped, no reruns |
| Candidates screened / confirmed | 13 / 13 (plus `-flto` and `-fno-stack-protector` fast-tracked) |
| Excluded on shape (Phase 2) | none (frontend-bound 39.4% is under the gate) |
| Fast-tracked (M4) | `-flto` (accepted 8 of 12, mean +5.06%), `-fno-stack-protector` (9 of 12, +1.74%) |
| Accepted in Phase 4 | `-flto` +10.89%, `-fno-stack-protector` +2.35%, `-fcf-protection=none` +1.14% |
| Winning flags | `["-O3", "-flto", "-fno-stack-protector", "-fprofile-use"]`, +16.98% |
| Guards | throttle stop not triggered; bandwidth gate waited 30 s before 37 of 91 timed runs; no reruns; baseline recheck **flagged** (+0.69%) |
| Power | package power median 25.6-26.4 W on every trial (one pinned core); CPU temperature 76.6-83.4°C |

A trial took about 5 minutes, an LTO trial about 6.5, and an LTO+PGO trial about 12.5.

## Baseline

Shape from the reference-matrix corpus (`amd-370-64gb`): frontend-bound 39.4%, `vectorization_density=moderate`,
`allocation_pressure=moderate`.

| Trial | Role | Ratio |
|---|---|---|
| 3054 | warm-up | 6.7591 |
| 3055 | warm-up | 6.7417 |
| 3056 | calibration | 6.7333 |
| 3057 | calibration | 6.7554 |
| 3058 | calibration | 6.7604 |
| 3117 | recheck | 6.7965 (+0.69%, flagged) |

The calibration mean is 6.7497, with a 95% CI of [6.7139, 6.7855] (±0.53%). Warm-up settled after the minimum two
reps (586 s). Every `-O3` build had the same code fingerprint (`c9adc301`).

## Trials

| Trials | Phase | Flags (on `-O3`) | Mean ratio | Delta | Verdict |
|---|---|---|---|---|---|
| 3059-3071 | screening | 13 candidates | 6.7152-6.8991 | | all survived |
| 3072-3074 | confirmation | `-fno-pie -no-pie` | 6.8705 | +1.79% | reject (CI overlap) |
| 3075-3077 | confirmation | `-fcf-protection=none` | 6.8265 | +1.14% | **accept** |
| 3078-3080 | confirmation | `-U_FORTIFY_SOURCE` | 6.7724 | +0.34% | reject |
| 3081-3083 | confirmation | `-fno-ipa-cp-clone` | 6.7700 | +0.30% | reject |
| 3084-3086 | confirmation | `-fno-unswitch-loops` | 6.7769 | +0.40% | reject |
| 3087-3089 | confirmation | `-funroll-loops` | 6.7197 | -0.44% | reject |
| 3090-3092 | confirmation | `-fprefetch-loop-arrays` | 6.7733 | +0.35% | reject |
| 3093-3095 | confirmation | `-march=native` | 6.7684 | +0.28% | reject |
| 3096-3098 | confirmation | `-Ofast` | 6.8228 | +1.08% | reject (CI overlap) |
| 3099-3101 | confirmation | `-ffast-math` | 6.8113 | +0.91% | reject (CI-clear, under the 1% bar) |
| 3102-3104 | confirmation | `-fno-math-errno` | 6.7621 | +0.18% | reject |
| 3105-3107 | confirmation | `-fipa-pta` | 6.7414 | -0.12% | reject |
| 3108-3110 | confirmation | `-fgraphite-identity` | 6.7715 | +0.32% | reject |
| 3111-3113 | confirmation (fast-tracked) | `-flto` | 7.4846 | +10.89% | **accept** (the greedy start) |
| 3114-3116 | confirmation (fast-tracked) | `-fno-stack-protector` | 6.9084 | +2.35% | **accept** |
| 3117 | baseline recheck | `-O3` | 6.7965 | +0.69% | **flagged** |
| 3118-3120 | combination (greedy) | `-flto -fno-stack-protector` | 7.6308 | +1.95% | **accept** |
| 3121-3123 | combination (greedy) | `-flto -fno-stack-protector -fcf-protection=none` | 7.6496 | +0.25% | reject |
| 3124-3126 | combination (pair) | `-fcf-protection=none -flto` | 7.4900 | +10.97% | accept, not enough to replace the winner |
| 3127-3129 | combination (pair) | `-fcf-protection=none -fno-stack-protector` | 6.9430 | +2.86% | accept, not enough to replace the winner |
| 3130-3132 | combination (pair) | `-flto -fno-stack-protector` | 7.6213 | +12.91% | accept, same code as the greedy step |
| 3133-3135 | PGO | winner `+ -fprofile-use` | 7.8956 | +3.47% | **accept** |
| 3136-3138 | PGO (near-miss variant) | winner `+ -ffast-math -fprofile-use` | 7.9711 | +4.46% | accept, CI overlaps plain PGO, not the winner |
| 3139-3141 | microarch | PGO winner `+ -march=znver5` | 7.9443 | +0.62% | reject |
| 3142-3144 | microarch | PGO winner `+ -mtune=znver5` | 7.9667 | +0.90% | reject |

Phase 4 and pair deltas are against `-O3`, greedy-step deltas against the set before each step, PGO deltas against
`-O3 -flto -fno-stack-protector`, and microarch deltas against the PGO winner. The greedy walk started from the
Phase 4 `-flto` result rather than re-measuring it. The PGO near-miss list was `-ffast-math` only. The vector-width
multiplier was skipped (no `-march=` in the winning set).

## Observations

- **Three readings sit just above plain PGO, all CI-overlapping**: the `-ffast-math` variant (+0.96% over it),
  `-mtune=znver5` (+0.90%) and `-march=znver5` (+0.62%). All three have tight CIs (±0.1-0.3%) and plain PGO's is
  wider (±0.78%) from its one high rep, so plain PGO's true mean may sit nearer 7.88 and each of the three may be a
  real gain under 1%. They weren't combined with each other.
- **PGO built identical code on every rep** (`ecae0c0e`, and `268a239b` for the variant), as on abc_s, the other
  pinned single-threaded mine here; ns3_s's training run is deterministic. Every other flagset also reproduced its
  fingerprint, so the PGO spread is measurement noise, not different builds.
- **The pair tournament re-measured the greedy step's code** (`31519838`: 7.6213 against 7.6308), three timed runs
  at about 6.5 minutes each (niwot opportunity #35).
- **LTO's share is half ns3_r's**, as on niwot (+10.89% here against +17.0% on ns3_r; niwot +10.30% against
  +21.40%). The speed and rate workloads evidently exercise different parts of ns-3.
- **Package power read about 26 W**, a little above abc_s's 20 W for one pinned core, and the CPU ran at 77-83°C.
- **The bandwidth gate waited before 37 of 91 timed runs**, about 18 minutes in all. No rep was slow and no rerun
  fired.
