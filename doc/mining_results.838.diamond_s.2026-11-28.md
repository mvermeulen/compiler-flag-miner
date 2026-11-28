# `cfm mine` results: 838.diamond_s on `chicago`, 2026-11-28

This is the tenth intspeed benchmark mined on `chicago` (see [`host_chicago.md`](host_chicago.md)). `838.diamond_s` is
DIAMOND, a protein sequence aligner (C++), tagged `pthread` (`@benchsets` `cxxthreads intspeed pthread specspeed`) and
run unpinned. It has no intrate counterpart. niwot's mine found `-O3 -flto -funroll-loops -march=znver5` at +34.49%,
almost all of it from `-march=znver5` in Phase 6 (+30.73%), after `-march=native` had measured -6.17% in Phase 4
([write-up](mining_results.838.diamond_s.2026-10-30.md); niwot opportunity #34). Its corpus shape is compute-bound
at 45.4%, under the 55% gate, so only `-mprefer-vector-width=256` was excluded (on `vectorization_density=low`).

## Headline result

**`-O3 -flto -funroll-loops -march=znver5`, +32.04% over plain `-O3`** (ratio 1.9793 → 2.6134).

| Step | Mean | Gain on the step before |
|---|---|---|
| `-O3` | 1.9793 | — |
| `-O3 -funroll-loops` | 2.0082 | +1.46% |
| `+ -flto` (pair tournament) | 2.0241 | +0.79% |
| `+ -march=znver5` (microarch multiplier) | 2.6134 | **+29.11%** |

- **niwot's puzzle reproduces exactly.** `-march=native` on plain `-O3` lost 5.97% (niwot -6.17%), and
  `-march=znver5` on `-O3 -flto -funroll-loops` gained +29.11% (niwot +30.73%). Both readings are tight (±0.21% and
  ±0.11%), both passed SPEC's validation, and package power was 85 W on every rep of both. The two targets differ
  only in a few ISA bits on these hosts, so the likely cause is still an interaction with LTO or unrolling, which
  neither mine measures ([opportunity #24](host_chicago.md#open-items), niwot #34).
- **`-mtune=znver5` on the same set lost 1.48%** (CI-clear below), so the gain comes from the instruction sets
  `-march=znver5` enables, not its tuning.
- **The same winning set as niwot**, reached in the other order: here `-funroll-loops` (+1.46%) was the greedy
  start and `-flto` (+1.35% alone) entered through the pair tournament, where on niwot LTO came first.
- **PGO lost 0.72%** (CI-clear below; niwot -0.62%), and the near-miss variant with `-fno-pie -no-pie` lost 0.82%.
- **Everything else was flat**: -0.33% (`-fipa-pta`, CI-clear below) to +0.25% (`-fno-pie -no-pie` and
  `-fprefetch-loop-arrays`, both CI-clear but under the bar).

## Run metadata

| | |
|---|---|
| Host | `chicago`: AMD Ryzen AI MAX+ 395 (16 Zen5 cores, 32 threads), 91 GB RAM, power profile `performance`, kernel 7.0.0-43 |
| Command | `python3 -m cfm.cli mine 838.diamond_s` (uncapped, defaults; started by `~/cfm-logs/queue/run_queue.sh`) |
| Code | `main` at `c8d328c` (no code changes since `3b15833`, PR #72) |
| SPEC config | `gcc_O3.cfg`, `threads = 32` |
| Thread placement | pthread, not pinned |
| Experiment id | 52 |
| Started / finished | 2026-11-28T09:21:15Z / 2026-11-28T22:51:40Z (13h30m) |
| Final status | `converged` |
| Trials | 82 (2888-2969), none skipped, no reruns |
| Candidates screened / confirmed | 13 / 13 (plus `-march=native` and `-fno-pie -no-pie` fast-tracked) |
| Excluded on shape (Phase 2) | `-mprefer-vector-width=256` (`vectorization_density=low`); none on `resource_dominance` (45.4% is under the gate) |
| Fast-tracked (M4) | `-march=native` (accepted 2 of 2, mean +19.27%), `-fno-pie -no-pie` (accepted 1 of 1, mean +4.78%) |
| Accepted in Phase 4 | `-funroll-loops` +1.46%, `-flto` +1.35% |
| Winning flags | `["-O3", "-flto", "-funroll-loops", "-march=znver5"]`, +32.04% |
| Guards | throttle stop not triggered; bandwidth gate waited 30 s before 72 of 82 timed runs; no reruns; baseline recheck not flagged (-0.03%) |
| Power | package power median 84.99 W on every trial; CPU temperature 88.0-92.8°C |

A trial took about 9.5 minutes, a PGO trial about 14, and a `-march=znver5` trial about 8.

## Baseline

Shape from the reference-matrix corpus (`amd-370-64gb`): compute-bound 45.4%, `vectorization_density=low`,
`allocation_pressure=low`.

| Trial | Role | Ratio |
|---|---|---|
| 2888 | warm-up | 1.9758 |
| 2889 | warm-up | 1.9796 |
| 2890 | calibration | 1.9797 |
| 2891 | calibration | 1.9797 |
| 2892 | calibration | 1.9785 |
| 2951 | recheck | 1.9787 (-0.03%) |

The calibration mean is 1.9793, with a 95% CI of [1.9776, 1.9810] (±0.087%). Warm-up settled after the minimum two
reps (1154 s). Every `-O3` build had the same code fingerprint (`b6a8e8a1`).

## Trials

| Trials | Phase | Flags (on `-O3`) | Mean ratio | Delta | Verdict |
|---|---|---|---|---|---|
| 2893-2905 | screening | 13 candidates | 1.9704-2.0108 | | all survived |
| 2906-2908 | confirmation | `-funroll-loops` | 2.0082 | +1.46% | **accept** (the greedy start) |
| 2909-2911 | confirmation | `-Ofast` | 1.9784 | -0.04% | reject |
| 2912-2914 | confirmation | `-ffast-math` | 1.9756 | -0.19% | reject |
| 2915-2917 | confirmation | `-fno-math-errno` | 1.9774 | -0.10% | reject |
| 2918-2920 | confirmation | `-flto` | 2.0060 | +1.35% | **accept** |
| 2921-2923 | confirmation | `-fno-stack-protector` | 1.9788 | -0.03% | reject |
| 2924-2926 | confirmation | `-fcf-protection=none` | 1.9822 | +0.15% | reject |
| 2927-2929 | confirmation | `-U_FORTIFY_SOURCE` | 1.9805 | +0.06% | reject |
| 2930-2932 | confirmation | `-fprefetch-loop-arrays` | 1.9842 | +0.25% | reject (CI-clear, under the 1% bar) |
| 2933-2935 | confirmation | `-fno-ipa-cp-clone` | 1.9814 | +0.11% | reject |
| 2936-2938 | confirmation | `-fno-unswitch-loops` | 1.9755 | -0.19% | reject |
| 2939-2941 | confirmation | `-fipa-pta` | 1.9727 | -0.33% | reject (CI-clear, below) |
| 2942-2944 | confirmation | `-fgraphite-identity` | 1.9776 | -0.08% | reject |
| 2945-2947 | confirmation (fast-tracked) | `-march=native` | 1.8611 | -5.97% | reject (CI-clear, below) |
| 2948-2950 | confirmation (fast-tracked) | `-fno-pie -no-pie` | 1.9843 | +0.25% | reject (CI-clear, under the 1% bar) |
| 2951 | baseline recheck | `-O3` | 1.9787 | -0.03% | not flagged |
| 2952-2954 | combination (greedy) | `-funroll-loops -flto` | 2.0235 | +0.76% | reject (CI-clear, under the 1% bar) |
| 2955-2957 | combination (pair) | `-flto -funroll-loops` | 2.0241 | +2.26% | **accept**, same code as the greedy step; replaces the `-funroll-loops` winner |
| 2958-2960 | PGO | winner `+ -fprofile-use` | 2.0096 | -0.72% | reject (CI-clear, below) |
| 2961-2963 | PGO (near-miss variant) | winner `+ -fno-pie -no-pie -fprofile-use` | 2.0076 | -0.82% | reject (CI-clear, below) |
| 2964-2966 | microarch | winner `+ -march=znver5` | 2.6134 | +29.11% | **accept** |
| 2967-2969 | microarch | winner `+ -mtune=znver5` | 1.9941 | -1.48% | reject (CI-clear, below) |

Phase 4 and pair deltas are against `-O3`, the greedy-step delta against `-O3 -funroll-loops`, and Phase 6 deltas
against `-O3 -flto -funroll-loops`. The greedy walk started from the Phase 4 `-funroll-loops` result rather than
re-measuring it. The PGO near-miss list was `-fno-pie -no-pie` and `-fprefetch-loop-arrays`; only the first was
tried. The vector-width multiplier had no candidate (the shape filter had excluded `256`).

## Observations

- **Two mines on two hosts now give the same pair of readings**: `-march=native` about -6% on `-O3`, and
  `-march=znver5` about +30% on `-O3 -flto -funroll-loops`. Only the microarch multiplier found the gain: Phase 4
  rejected `-march=native`, so it never reached Phase 5, and Phase 6 tried `-march=znver5` only because the
  winning set had no `-march=`. Whether `-O3 -march=znver5` alone also loses, and which of LTO and unrolling the
  gain needs, is open item #24. If the interaction is real, Phase 4's one-flag-at-a-time test can hide the largest
  gain a benchmark has.
- **The pair tournament re-measured the greedy step's code** (`7acc505e`: 2.0241 against 2.0235), three timed runs
  at about 10 minutes each (niwot opportunity #35). The two reads straddle the 1% bar on either side of the
  step's +0.76-0.79%, which is how the pair rule (#10) let `-flto` in.
- **diamond_s is very repeatable here.** The baseline CI is ±0.087%, and every flagset's reps were within 0.5%.
- **PGO built different code on every rep** (all six PGO builds had distinct fingerprints), as on most SPEC PGO
  mines here (CLAUDE.md, 2026-10-28). The reps still agreed within 0.1%.
- **Package power read 85 W on every trial**, so unlike vpr_s, gem5_s and flac_s, diamond's threads load the whole
  chip. The CPU ran at 88-93°C.
- **The bandwidth gate waited before 72 of 82 timed runs**, about 36 minutes in all. No rep was slow and no rerun
  fired.
