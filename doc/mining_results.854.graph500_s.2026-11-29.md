# `cfm mine` results: 854.graph500_s on `chicago`, 2026-11-29

This is the thirteenth and last intspeed benchmark mined on `chicago` (see [`host_chicago.md`](host_chicago.md)).
`854.graph500_s` is Graph500 (a BFS followed by an all-pairs shortest path, C), tagged `openmp` (`@benchsets`
`specspeed openmp intspeed`) and placed with `OMP_PLACES=threads OMP_PROC_BIND=close`. It has no intrate
counterpart. niwot's mine found `-O3 -funroll-loops` at +15.85%, but its `-O3` binary ran in a fast or a slow state
(reps spread 8.1%), and against the fast-state runs the gain was about +8-11%
([write-up](mining_results.854.graph500_s.2026-11-02.md)). Its corpus shape is frontend-bound at 48.6%, under the
55% gate, so only `-mprefer-vector-width=256` was excluded (on `vectorization_density=low`).

## Headline result

**`-O3 -funroll-loops`, +1.56% over plain `-O3`** (ratio 1.8398 → 1.8685).

| Step | Mean | Gain on the step before |
|---|---|---|
| `-O3` | 1.8398 | — |
| `-O3 -funroll-loops` | 1.8685 | +1.56% |

- **niwot's winning set, at a tenth of its gain.** chicago's `-O3` showed no fast and slow states: the five `-O3`
  reps (warm-ups included) spread 0.47% and the calibration CI is ±0.16%. So whatever made niwot's non-unrolled
  code noisy and slow doesn't happen here, and unrolling has only its ordinary effect.
- **`-fcf-protection=none` was accepted alone (+1.52%), but the two don't combine.** `-funroll-loops
  -fcf-protection=none` read 1.8406 as the greedy step (-1.49% against unrolling alone, CI-clear below) and 1.8399
  as a pair (0.00% against `-O3`), the same code both times. Each flag's gain disappears with the other one present.
- **`-march=native` lost 2.32%** (CI-clear below), while `-march=znver5` on the winner read +0.49% and
  `-mtune=znver5` +0.36% (both CI-overlapping). That's a smaller version of diamond_s's `-march=native` /
  `-march=znver5` split ([opportunity #24](host_chicago.md#open-items)), though here on different base sets.
- **PGO lost 1.87%** (CI overlap; niwot -3.1%), `-Ofast` lost 1.41% (CI-clear below), and `-flto` (-0.26%) and
  `-fno-stack-protector` (-0.58%) were fast-tracked and rejected.
- **The baseline recheck was flagged** (-0.71%, 1.8267, below the baseline CI [1.8369, 1.8427]). Against the
  recheck the deltas read about 0.7% higher; the verdicts don't change.

## Run metadata

| | |
|---|---|
| Host | `chicago`: AMD Ryzen AI MAX+ 395 (16 Zen5 cores, 32 threads), 91 GB RAM, power profile `performance`, kernel 7.0.0-43 |
| Command | `python3 -m cfm.cli mine 854.graph500_s` (uncapped, defaults; started by `~/cfm-logs/queue/run_queue.sh`) |
| Code | `main` at `5afced1` (no code changes since `3b15833`, PR #72) |
| SPEC config | `gcc_O3.cfg`, `threads = 32` |
| Thread placement | OpenMP, `OMP_PLACES=threads OMP_PROC_BIND=close` |
| Experiment id | 55 |
| Started / finished | 2026-11-29T13:59:01Z / 2026-11-29T23:46:18Z (9h47m) |
| Final status | `converged` |
| Trials | 76 (3145-3220), one skipped as unchanged code (`-fno-ipa-cp-clone`), no reruns |
| Candidates screened / confirmed | 13 / 12 (plus `-flto` and `-fno-stack-protector` fast-tracked) |
| Excluded on shape (Phase 2) | `-mprefer-vector-width=256` (`vectorization_density=low`); none on `resource_dominance` (48.6% is under the gate) |
| Fast-tracked (M4) | `-flto` (accepted 9 of 13, mean +5.51%), `-fno-stack-protector` (10 of 13, +1.78%) |
| Accepted in Phase 4 | `-funroll-loops` +1.56%, `-fcf-protection=none` +1.52% |
| Winning flags | `["-O3", "-funroll-loops"]`, +1.56% |
| Guards | throttle stop not triggered; bandwidth gate waited 30 s before 71 of 75 timed runs; no reruns; baseline recheck **flagged** (-0.71%) |
| Power | package power median 85.0 W on every trial; CPU temperature 89.5-94.8°C |

A trial took about 7.5 minutes, and a PGO trial about 13.

## Baseline

Shape from the reference-matrix corpus (`amd-370-64gb`): frontend-bound 48.6%, `vectorization_density=low`,
`allocation_pressure=moderate`.

| Trial | Role | Ratio |
|---|---|---|
| 3145 | warm-up | 1.8395 |
| 3146 | warm-up | 1.8322 |
| 3147 | calibration | 1.8386 |
| 3148 | calibration | 1.8401 |
| 3149 | calibration | 1.8408 |
| 3205 | recheck | 1.8267 (-0.71%, flagged) |

The calibration mean is 1.8398, with a 95% CI of [1.8369, 1.8427] (±0.16%). Warm-up settled after the minimum two
reps (861 s). Every `-O3` build had the same code fingerprint (`f58898fc`).

## Trials

| Trials | Phase | Flags (on `-O3`) | Mean ratio | Delta | Verdict |
|---|---|---|---|---|---|
| 3150-3162 | screening | 13 candidates | 1.7989-1.8762 | | 12 survived; `-fno-ipa-cp-clone` skipped (same code as `-O3`) |
| 3163-3165 | confirmation | `-fno-pie -no-pie` | 1.8279 | -0.65% | reject |
| 3166-3168 | confirmation | `-fcf-protection=none` | 1.8678 | +1.52% | **accept** |
| 3169-3171 | confirmation | `-U_FORTIFY_SOURCE` | 1.8421 | +0.12% | reject |
| 3172-3174 | confirmation | `-fno-unswitch-loops` | 1.8370 | -0.15% | reject |
| 3175-3177 | confirmation | `-funroll-loops` | 1.8685 | +1.56% | **accept** (the greedy start) |
| 3178-3180 | confirmation | `-fprefetch-loop-arrays` | 1.8309 | -0.48% | reject |
| 3181-3183 | confirmation | `-march=native` | 1.7971 | -2.32% | reject (CI-clear, below) |
| 3184-3186 | confirmation | `-Ofast` | 1.8138 | -1.41% | reject (CI-clear, below) |
| 3187-3189 | confirmation | `-ffast-math` | 1.8258 | -0.76% | reject |
| 3190-3192 | confirmation | `-fno-math-errno` | 1.8307 | -0.50% | reject |
| 3193-3195 | confirmation | `-fipa-pta` | 1.8317 | -0.44% | reject |
| 3196-3198 | confirmation | `-fgraphite-identity` | 1.8323 | -0.41% | reject |
| 3199-3201 | confirmation (fast-tracked) | `-flto` | 1.8350 | -0.26% | reject |
| 3202-3204 | confirmation (fast-tracked) | `-fno-stack-protector` | 1.8292 | -0.58% | reject |
| 3205 | baseline recheck | `-O3` | 1.8267 | -0.71% | **flagged** |
| 3206-3208 | combination (greedy) | `-funroll-loops -fcf-protection=none` | 1.8406 | -1.49% | reject (CI-clear, below) |
| 3209-3211 | combination (pair) | `-fcf-protection=none -funroll-loops` | 1.8399 | 0.00% | reject, same code as the greedy step |
| 3212-3214 | PGO | winner `+ -fprofile-use` | 1.8335 | -1.87% | reject |
| 3215-3217 | microarch | winner `+ -march=znver5` | 1.8776 | +0.49% | reject |
| 3218-3220 | microarch | winner `+ -mtune=znver5` | 1.8752 | +0.36% | reject |

Phase 4 and pair deltas are against `-O3`, and greedy-step and Phase 6 deltas against `-O3 -funroll-loops`. The
greedy walk started from the Phase 4 `-funroll-loops` result rather than re-measuring it. The PGO near-miss list was
empty (no Phase 4 reject was CI-clear above baseline), so only plain PGO was tried. The vector-width multiplier had
no candidate.

## Observations

- **No sign of niwot's two-state `-O3`.** niwot's `-O3` reps spread 8.1% even with a 3-minute settle delay; here
  the six `-O3` runs spread 0.77% (0.47% without the recheck), with no settle delay, at a steady 85 W. niwot tied its slow state to the APSP phase of
  non-unrolled code; on chicago that code runs at one speed, so most of niwot's +15.85% likely came from
  escaping that slow state, not from anything unrolling would give on any host.
- **Two single-flag gains that cancel.** `-funroll-loops` and `-fcf-protection=none` each gained about 1.5%, with
  CIs well clear of baseline, and together read exactly `-O3`. Both change code size and layout (unrolled loop
  bodies; no `endbr64` landing pads), which suggests the 1.5% is a placement effect either can produce, not two
  separate savings. cppcheck_s showed the same pattern with three flags. This run doesn't measure layout.
- **PGO built different code on every rep** (three distinct fingerprints), as on most SPEC PGO mines here; the
  reps read 1.8232-1.8410.
- **The bandwidth gate waited before 71 of 75 timed runs**, about 36 minutes in all. No rep was slow and no rerun
  fired.
