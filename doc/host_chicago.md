# Mining host: `chicago`

Index of `cfm mine` results for this host. `chicago` is a Strix Halo mini PC with about twice the cores and
memory bandwidth of [`niwot`](host_niwot.md) and [`erie`](host_erie.md). It's where fprate mining moved after
`782.lbm_r` hit niwot's memory-bandwidth throttle ([note](lbm_swing_investigation.2026-10-23.md)).
Neither of those hosts' results or `cfm.db` knowledge priors carry over: this host's `cfm.db` started empty on
2026-11-03.

The `doc/mining_results.*.md` write-ups dated 2026-08 came from this machine (then described as "a Strix Halo
host, 91 GB RAM, 32 copies"). They predate `cfm`'s warm-up, bandwidth-gate and rerun guards, so treat
them as history, not as this host's baselines.

## Host

| | |
|---|---|
| CPU | AMD Ryzen AI MAX+ 395 w/ Radeon 8060S (family 1a model 70): 16 Zen5 cores, 32 threads, 2 x 32 MB L3 |
| Clocks | every CPU max 5.19 GHz (no Zen5c cores, so `fastest_cpus()` returns all 32) |
| Memory | 91 GB, 8 GB swap |
| Chassis | mini PC: GMKtec NucBox EVO-X2 (DMI chassis type 35) |
| OS / compiler | Ubuntu 26.04.1 LTS, Linux 7.0.0-43-generic (from 2026-11-18; -42 before), GCC 15.2.0 (Ubuntu 15.2.0-16ubuntu1) |
| SPEC | CPU2026 1.0.1 at `/home/mev/cpu2026`, `gcc_O3.cfg` (label `gcc_O3`, `copies = 32`, `threads = 32`) |
| Phoronix Test Suite | `~/.phoronix-test-suite`, 35 tests installed (coremark and c-ray among them); none mined here yet |
| Power | **profile `performance` since 2026-11-03** (`powerprofilesctl set performance`; governor and EPP follow to `performance`). amd-pstate `active`. It shipped in `balanced` (governor `powersave`, EPP `balance_performance`) |
| Microarch detection | `-march=znver5` / `-mtune=znver5` (every core reports `Zen5`) |
| Sensors | `k10temp` (CPU temp), `amdgpu` `power1_average` (package power; ~8 W idle, 84.99 W median on every 32-copy lbm trial) |
| Memory bandwidth | 101.8-103.2 GB/s on `cfm/bandwidth.py`'s 32-thread triad (three probes from idle under `balanced`, 101.5 under `performance`, 2026-11-03), against about 45 GB/s (fast state) on niwot |

## Running here

`cfm`'s defaults fit this host: `gcc_O3.cfg` exists, so no `CFM_SPEC_CONFIG` is needed. There's no `.venv`, so
run the package from the repo directly:

```
python3 -m cfm.cli mine 782.lbm_r
python3 -m pytest -q
```

## Results

| Date | Benchmark | Shape (source) | Winning flags | Gain vs `-O3` | Write-up |
|---|---|---|---|---|---|
| 2026-11-03 | `782.lbm_r` | memory-bound 94.9% (corpus) | `-O3 -march=native` | **+2.92%** | [link](mining_results.782.lbm_r.2026-11-03b.md) |
| 2026-11-04 | `782.lbm_r` (`--no-shape-filter`) | memory-bound 94.9% (corpus) | `-O3 -march=native` | **+3.52%** | [link](mining_results.782.lbm_r.2026-11-04.md) (`-Ofast` +1.03%, rejected on CI overlap) |
| 2026-11-05 | `709.cactus_r` | memory-bound 71.6% (corpus) | `-O3 -march=native` | **+16.51%** | [link](mining_results.709.cactus_r.2026-11-05.md) (11 of 15 candidates excluded on shape) |
| 2026-11-05 | `749.fotonik3d_r` | memory-bound 97.3% (corpus) | `-O3 -march=native -mprefer-vector-width=256` | **+7.04%** | [link](mining_results.749.fotonik3d_r.2026-11-05.md) (PGO -4.5%, LTO -2.4%) |
| 2026-11-05 | `765.roms_r` | memory-bound 95.0% (corpus) | `-O3 -march=native` | **+7.19%** | [link](mining_results.765.roms_r.2026-11-05.md) (`-mprefer-vector-width=256` -4.0%, PGO +0.8% rejected) |
| 2026-11-06 | `722.palm_r` | memory-bound 69.2% (corpus) | `-O3 -march=native -fprofile-use` | **+5.20%** | [link](mining_results.722.palm_r.2026-11-06.md) (first PGO accept here, +1.03%; `-flto` +1.04% rejected on CI overlap) |
| 2026-11-06 | `731.astcenc_r` | frontend-bound 44.3% (corpus, under the 55% gate) | `-O3 -march=native -Ofast` | **+29.49%** | [link](mining_results.731.astcenc_r.2026-11-06.md) (same winner, gain and code fingerprints as niwot's +29.64%) |
| 2026-11-07 | `736.ocio_r` | memory-bound 58.5% (corpus) | `-O3 -march=native -flto` | **+22.04%** | [link](mining_results.736.ocio_r.2026-11-07.md) (first LTO accept here; PGO -5.1%; 11 of 14 excluded on shape) |
| 2026-11-07 | `737.gmsh_r` | memory-bound 42.7% (corpus, under the 55% gate) | `-O3 -flto` | **+2.40%** | [link](mining_results.737.gmsh_r.2026-11-07.md) (first `-march=native` reject here, -0.42%; PGO +0.68% under the 1% bar) |
| 2026-11-07 | `748.flightdm_r` | frontend-bound 42.0% (corpus, under the 55% gate) | `-O3 -flto -fno-stack-protector -fprofile-use` | **+26.48%** | [link](mining_results.748.flightdm_r.2026-11-07.md) (LTO +10.7%, PGO +12.6%, both as on niwot; first hardening-flag accept here) |
| 2026-11-07 | `766.femflow_r` | memory-bound 69.4% (corpus) | `-O3 -flto -march=native` | **+132.01%** | [link](mining_results.766.femflow_r.2026-11-07.md) (`-march=native` alone +130.5%, AVX-512 autovectorization; `-mprefer-vector-width=256` -15.7%) |
| 2026-11-08 | `767.nest_r` | memory-bound 47.9% (corpus, under the 55% gate) | `-O3 -fno-stack-protector` | **+1.34%** | [link](mining_results.767.nest_r.2026-11-08.md) (`-march=native` +0.43% rejected; PGO -6.1% as on niwot) |
| 2026-11-08 | `772.marian_r` | memory-bound 63.1% (corpus) | `-O3 -march=native` | **+72.43%** | [link](mining_results.772.marian_r.2026-11-08.md) (AVX-512 autovectorization; `-fprefetch-loop-arrays` +15.2% alone, nothing on top; 11 of 14 excluded on shape) |
| 2026-11-08 | `800.pot3d_s` | memory-bound 52.0% (corpus, under the 55% gate) | (`-O3 -fno-unswitch-loops`) | (+115.71%) | [link](mining_results.800.pot3d_s.2026-11-08.md) (**not usable**: every trial pinned to one CPU, `doconcurrent` classed single-threaded; fixed in PR #70, re-mine pending) |
| 2026-11-09 | `803.sph_exa_s` | memory-bound 67.4% (corpus) | `-O3 -march=native -fprofile-use` | **+12.73%** | [link](mining_results.803.sph_exa_s.2026-11-09.md) (`-march=native` +9.1%, PGO +3.4% on top; 11 of 14 excluded on shape) |
| 2026-11-10 | `809.cactus_s` | memory-bound 70.9% (corpus) | `-O3 -march=native` | **+14.53%** | [link](mining_results.809.cactus_s.2026-11-10.md) (as cactus_r's +16.5%; LTO, PGO flat; 11 of 14 excluded on shape) |
| 2026-11-10 | `811.tealeaf_s` | memory-bound 70.7% (corpus) | `-O3` | 0.00% | [link](mining_results.811.tealeaf_s.2026-11-10.md) (clean reject: every candidate within ±0.16%, `-march=native` +0.02%; PGO trials 88 min each) |
| 2026-11-10 | `800.pot3d_s` (re-mine) | memory-bound 52.0% (corpus, under the 55% gate) | `-O3 -Ofast` | **+28.25%** | [link](mining_results.800.pot3d_s.2026-11-10.md) (OpenMP placement; baseline 4.1× the pinned run's; `-ffast-math` +27.8%, likely more parallelized reductions; `-fno-unswitch-loops` now -31.8%) |
| 2026-11-10 | `816.nab_s` | memory-bound 46.6% (corpus, under the 55% gate) | `-O3 -ffast-math -march=native -fprofile-use` | **+15.10%** | [link](mining_results.816.nab_s.2026-11-10.md) (`-ffast-math` +4.6%; `-march=native` +1.4% alone, +6.4% on top of fast-math; PGO about +3.4% on top) |
| 2026-11-11 | `820.cloverleaf_s` | memory-bound 88.2% (corpus) | `-O3` | 0.00% | [link](mining_results.820.cloverleaf_s.2026-11-11.md) (clean reject: `-march=native` +0.55% and `-march=native -fprofile-use` +0.80%, both CI-clear but under the 1% bar; 8 excluded on shape) |
| 2026-11-11 | `822.palm_s` | memory-bound 56.2% (corpus) | `-O3 -march=native -fprofile-use` | **+23.54%** | [link](mining_results.822.palm_s.2026-11-11.md) (`-march=native` +19.2% against palm_r's +4.1%; PGO +3.6% on top; `-flto` +0.84% rejected on CI overlap; 8 excluded on shape) |
| 2026-11-11 | `849.fotonik3d_s` | memory-bound 92.7% (corpus) | `-O3` | 0.00% | [link](mining_results.849.fotonik3d_s.2026-11-11.md) (`-march=native` -0.71% against fotonik3d_r's +5.4%; PGO -1.25%; 8 excluded on shape) |
| 2026-11-11 | `857.namd_s` | memory-bound 41.2% (corpus, under the 55% gate) | `-O3 -march=native` | **+17.52%** | [link](mining_results.857.namd_s.2026-11-11.md) (first fast-math loss here, `-Ofast` -2.8%; PGO +0.47% for 37-minute trials) |
| 2026-11-12 | `865.roms_s` | memory-bound 95.1% (corpus) | `-O3 -march=native` | **+1.95%** | [link](mining_results.865.roms_s.2026-11-12.md) (against roms_r's +7.2%; PGO -0.35%, `-mprefer-vector-width=256` -0.52% on top; 8 excluded on shape) |
| 2026-11-12 | `867.nest_s` | memory-bound 65.6% (corpus) | `-O3` | 0.00% | [link](mining_results.867.nest_s.2026-11-12.md) (noisy: `-O3` runs spread 4.2%, baseline CI ±3.65%; `-march=native` +3.67% rejected on CI overlap, about +2.7% over six runs; 10 excluded on shape) |
| 2026-11-12 | `872.marian_s` | memory-bound 86.9% (corpus) | `-O3 -march=native` | **+56.38%** | [link](mining_results.872.marian_s.2026-11-12.md) (`-mprefer-vector-width=256` -15.1% on top; `-fprefetch-loop-arrays` about +1.8% on top, rejected on CI overlap as on marian_r; PGO -1.0% at 1h42m a trial; 10 excluded on shape) |
| 2026-11-13 | `881.neutron_s` | memory-bound 67.0% (corpus) | `-O3 -flto -march=native` | **+10.89%** | [link](mining_results.881.neutron_s.2026-11-13.md) (`-flto` +6.2%, `-march=native` +2.0% alone, +4.4% on top of LTO; PGO -25.4% at 15% lower package power; 10 excluded on shape) |
| 2026-11-19 | `706.stockfish_r` | memory-bound 45.3% (corpus, under the 55% gate) | `-O3 -march=native -fno-pie -no-pie` | **+54.65%** | [link](mining_results.706.stockfish_r.2026-11-19.md) (`-march=native` +52.8%, non-PIE +1.2% on top; `-flto` -18%, `-fipa-pta` -41% at screening; first intrate mine here) |
| 2026-11-19 | `707.ntest_r` | compute-bound 40.6% (corpus, under the 55% gate) | `-O3 -march=native -fno-pie -no-pie -fprofile-use` | **+26.22%** | [link](mining_results.707.ntest_r.2026-11-19.md) (`-march=native` +14.8%, non-PIE +6.5% on top, PGO +3.2%; `-flto` +0.96% on top, rejected on CI overlap) |
| 2026-11-20 | `708.sqlite_r` | memory-bound 39.7% (corpus, under the 55% gate) | `-O3 -U_FORTIFY_SOURCE -fno-pie -no-pie -fprofile-use` | **+15.66%** | [link](mining_results.708.sqlite_r.2026-11-20.md) (PGO +12.1%; five hardening/layout opt-outs accepted alone, overlapping; `-march=native` -0.5%) |
| 2026-11-20 | `710.omnetpp_r` | frontend-bound 45.9% (corpus, under the 55% gate) | `-O3 -flto -fno-stack-protector -fprofile-use` | **+36.42%** | [link](mining_results.710.omnetpp_r.2026-11-20.md) (LTO +12.8%, PGO +17.3%; non-PIE +2.9% alone, +0.2% on top of LTO; baseline recheck +1.26%) |
| 2026-11-20 | `714.cpython_r` | frontend-bound 65.8% (corpus, over the 55% gate) | `-O3 -flto -fprofile-use -mtune=znver5` | **+30.37%** | [link](mining_results.714.cpython_r.2026-11-20.md) (LTO +3.7%, PGO +22.0%, `-mtune=znver5` +3.1% on top, the first microarch accept here; seven flags excluded on shape) |
| 2026-11-21 | `721.gcc_r` | memory-bound 45.2% (corpus, under the 55% gate) | `-O3 -flto -fno-pie -no-pie -fprofile-use` | **+12.68%** | [link](mining_results.721.gcc_r.2026-11-21.md) (LTO +2.2%, non-PIE +1.6%, PGO +8.5%; the first accept on gcc_r, whose earlier mines never tried LTO or PGO) |
| 2026-11-22 | `723.llvm_r` | frontend-bound 61.6% (corpus, over the 55% gate) | `-O3 -fno-pie -no-pie -fno-stack-protector -fprofile-use` | **+16.95%** | [link](mining_results.723.llvm_r.2026-11-22.md) (non-PIE +4.6%, stack protector +1.4%, PGO +10.3%; `-flto` -1.26%, so no LTO, unlike both earlier mines (+32.2%, +24.8%); open item 19) |
| 2026-11-22 | `727.cppcheck_r` | frontend-bound 71.0% (corpus, over the 55% gate) | `-O3 -fno-stack-protector -fprofile-use` | **+8.76%** | [link](mining_results.727.cppcheck_r.2026-11-22.md) (stack protector +3.6%, PGO +5.0%; `-flto` +1.3% rejected on overlap; non-PIE flat; loose baseline, ±1.23%) |
| 2026-11-22 | `729.abc_r` | memory-bound 38.2% (corpus, under the 55% gate) | `-O3 -flto` | **+2.26%** | [link](mining_results.729.abc_r.2026-11-22.md) (LTO +2.3%, matching niwot's follow-up; PGO -8.6% on top, as on niwot; `-fgraphite-identity` and `-U_FORTIFY_SOURCE` accepted alone, nothing on top of LTO) |
| 2026-11-23 | `734.vpr_r` | memory-bound 45.4% (corpus, under the 55% gate) | `-O3 -flto -fprofile-use` | **+17.95%** | [link](mining_results.734.vpr_r.2026-11-23.md) (LTO +13.2%, PGO +4.2%; both earlier mines never tried them and found `-march=native` at about +1%, which read +0.77% here) |
| 2026-11-23 | `735.gem5_r` | frontend-bound 60.3% (corpus, over the 55% gate) | `-O3 -flto -fno-pie -no-pie -fno-stack-protector -march=znver5` | **+13.05%** | [link](mining_results.735.gem5_r.2026-11-23.md) (LTO +6.7%, non-PIE +2.8%, stack protector +1.4%, `-march=znver5` +1.7% on top; PGO -9.4%, as on both earlier mines; six excluded on shape) |
| 2026-11-23 | `750.sealcrypto_r` | compute-bound 55.1% (corpus, over the 55% gate) | `-O3 -march=native -fprofile-use` | **+34.93%** | [link](mining_results.750.sealcrypto_r.2026-11-23.md) (`-march=native` +23.7%, PGO +9.0% on top, matching niwot's follow-up; `-flto` -1.8%; nine excluded on shape, non-PIE among them) |
| 2026-11-23 | `753.ns3_r` | frontend-bound 60.7% (corpus, over the 55% gate) | `-O3 -flto -fno-pie -no-pie -fno-stack-protector -fprofile-use` | **+32.13%** | [link](mining_results.753.ns3_r.2026-11-23.md) (LTO +17.0%, non-PIE +6.8% on top (+11.7% alone, the largest here), stack protector +3.0%, PGO +2.8%; six excluded on shape) |
| 2026-11-24 | `777.zstd_r` | memory-bound 64.0% (corpus, over the 55% gate) | `-O3 -march=native` | **+1.18%** | [link](mining_results.777.zstd_r.2026-11-24.md) (between August's +0.7% and niwot's +1.72%; PGO -3.3%, `-flto` flat; ten excluded on shape; last intrate mine here) |
| 2026-11-24 | `801.xz_s` | memory-bound 56.3% (corpus, over the 55% gate) | `-O3 -fprofile-use` | **+1.10%** | [link](mining_results.801.xz_s.2026-11-24.md) (PGO +1.1%, where niwot's +0.7% overlapped; `-march=znver5` +0.8% more on top, CI-clear but under the bar; ten excluded on shape; first intspeed mine here) |
| 2026-11-24 | `807.ntest_s` | memory-bound 41.9% (corpus, under the 55% gate) | `-O3 -march=native -flto -fno-pie -no-pie -fprofile-use` | **+25.53%** | [link](mining_results.807.ntest_s.2026-11-24.md) (`-march=native` +11.7%, LTO +4.3%, non-PIE +3.1%, PGO +4.6%; niwot's three steps reproduce, plus non-PIE) |
| 2026-11-24 | `817.flac_s` | memory-bound 65.1% (corpus, over the 55% gate) | `-O3 -march=native` | **+135.47%** | [link](mining_results.817.flac_s.2026-11-24.md) (`-march=native` +135.5%, the largest single-flag gain here; 256-bit vectors -4.4% on top, where niwot gained +7.6%; PGO -2.0%; ran at about 28 W) |
| 2026-11-25 | `821.gcc_s` | frontend-bound 59.7% (corpus, over the 55% gate) | `-O3 -fno-pie -no-pie -flto -fprofile-use` | **+16.66%** | [link](mining_results.821.gcc_s.2026-11-25.md) (non-PIE +2.6%, LTO +2.3%, PGO +11.2%; niwot's steps reproduce, but `-fno-stack-protector`, +0.9% on top and under the bar, never met PGO; 21h mine) |
| 2026-11-26 | `823.llvm_s` | frontend-bound 58.5% (corpus, over the 55% gate) | `-O3 -flto -fno-stack-protector -fprofile-use` | **+28.96%** | [link](mining_results.823.llvm_s.2026-11-26.md) (LTO +5.1%, stack protector +1.0% via the pair rule, PGO +21.5%; LTO+PGO pays far more than on llvm_r, open item 19) |
| 2026-11-27 | `827.cppcheck_s` | frontend-bound 74.1% (corpus, over the 55% gate) | `-O3 -fno-stack-protector -fprofile-use` | **+9.67%** | [link](mining_results.827.cppcheck_s.2026-11-27.md) (stack protector +2.6%, PGO +6.9%; the same set as niwot and cppcheck_r; three other accepts each lost on top of the stack protector; `-flto` -1.3%) |
| 2026-11-27 | `829.abc_s` | memory-bound 72.9% (corpus, over the 55% gate) | `-O3 -flto` | **+2.53%** | [link](mining_results.829.abc_s.2026-11-27.md) (LTO +2.5%, as on abc_r and niwot's follow-up, found by the mine itself through the `-flto` shape exemption; PGO +0.4% on top, CI overlap; eleven excluded on shape; pinned, 20 W) |
| 2026-11-27 | `834.vpr_s` | memory-bound 35.9% (corpus, under the 55% gate) | `-O3 -flto -funroll-loops -fprofile-use -march=znver5` | **+24.66%** | [link](mining_results.834.vpr_s.2026-11-27.md) (LTO +16.6%, PGO +4.9%, `-march=znver5` +1.3%, as on niwot; `-funroll-loops` +0.65% through the pair tournament; four more accepts lost on top of LTO; 24 W) |
| 2026-11-28 | `835.gem5_s` | frontend-bound 40.4% (corpus, under the 55% gate) | `-O3 -flto -march=znver5` | **+5.46%** | [link](mining_results.835.gem5_s.2026-11-28.md) (LTO +4.3%, as on niwot; `-march=znver5` +1.1% on top; PGO -8.8%, as on gem5_r and niwot; non-PIE +1.1% alone on CI overlap, #23; recheck flagged -0.60%) |
| 2026-11-28 | `838.diamond_s` | compute-bound 45.4% (corpus, under the 55% gate) | `-O3 -flto -funroll-loops -march=znver5` | **+32.04%** | [link](mining_results.838.diamond_s.2026-11-28.md) (niwot's winner; `-march=native` -6.0% on `-O3` but `-march=znver5` +29.1% on `-O3 -flto -funroll-loops`, as on niwot, #24; PGO -0.7%) |
| 2026-11-29 | `846.minizinc_s` | memory-bound 36.9% (corpus, under the 55% gate) | `-O3` | 0.00% | [link](mining_results.846.minizinc_s.2026-11-29.md) (nothing accepted, as on niwot; PGO -2.9%, `-march=znver5` -2.8%, `-flto` -2.7%, all CI-clear below; nine low-power reruns) |
| 2026-11-29 | `853.ns3_s` | frontend-bound 39.4% (corpus, under the 55% gate) | `-O3 -flto -fno-stack-protector -fprofile-use` | **+16.98%** | [link](mining_results.853.ns3_s.2026-11-29.md) (niwot's winner plus the stack protector; LTO +10.9%, stack protector +2.0%, PGO +3.5%; non-PIE +1.8% alone on CI overlap, never tried on LTO, #25) |
| 2026-11-29 | `854.graph500_s` | frontend-bound 48.6% (corpus, under the 55% gate) | `-O3 -funroll-loops` | **+1.56%** | [link](mining_results.854.graph500_s.2026-11-29.md) (niwot's winner at a tenth of its +15.85%: no two-state `-O3` here (CI ±0.16%); `-fcf-protection=none` +1.5% alone but cancels unrolling's gain; `-march=native` -2.3%; last intspeed mine) |

## Summary by suite

The method is the same as [niwot's](host_niwot.md#summary-by-suite). Each row is the latest converged `cfm mine`
experiment on this host for that benchmark. *Base* is the plain `-O3` calibration mean, *best* is the winning
flag set's confirmed mean, and *gain* is best / base. Ratios come from single-iteration `--action=validate` runs
with 32 copies, so they aren't reportable SPEC scores and can't be compared with niwot's 16-copy ratios.

- **Suite geomean gain** is the geomean of every benchmark's gain, with each unmined benchmark counted as 1.00×.
  It rises as mining finds wins, and once every row is mined it is the suite-level gain.
- **Mined-only geomean** covers only the benchmarks mined so far. Its gain is geomean(best) / geomean(base), the
  typical win per mined benchmark, not a suite score.

### fprate (12 of 12 mined)

| Benchmark | Base (`-O3`) | Best | Winning flags | Gain | Write-up |
|---|---|---|---|---|---|
| `709.cactus_r` | 91.446 | 106.547 | `-O3 -march=native` | **+16.51%** | [2026-11-05](mining_results.709.cactus_r.2026-11-05.md) |
| `722.palm_r` | 76.561 | 80.540 | `-O3 -march=native -fprofile-use` | **+5.20%** | [2026-11-06](mining_results.722.palm_r.2026-11-06.md) |
| `731.astcenc_r` | 77.592 | 100.477 | `-O3 -march=native -Ofast` | **+29.49%** | [2026-11-06](mining_results.731.astcenc_r.2026-11-06.md) |
| `736.ocio_r` | 83.802 | 102.273 | `-O3 -march=native -flto` | **+22.04%** | [2026-11-07](mining_results.736.ocio_r.2026-11-07.md) |
| `737.gmsh_r` | 59.371 | 60.796 | `-O3 -flto` | **+2.40%** | [2026-11-07](mining_results.737.gmsh_r.2026-11-07.md) |
| `748.flightdm_r` | 96.219 | 121.701 | `-O3 -flto -fno-stack-protector -fprofile-use` | **+26.48%** | [2026-11-07](mining_results.748.flightdm_r.2026-11-07.md) |
| `749.fotonik3d_r` | 38.726 | 41.452 | `-O3 -march=native -mprefer-vector-width=256` | **+7.04%** | [2026-11-05](mining_results.749.fotonik3d_r.2026-11-05.md) |
| `765.roms_r` | 36.618 | 39.250 | `-O3 -march=native` | **+7.19%** | [2026-11-05](mining_results.765.roms_r.2026-11-05.md) |
| `766.femflow_r` | 89.074 | 206.665 | `-O3 -flto -march=native` | **+132.01%** | [2026-11-07](mining_results.766.femflow_r.2026-11-07.md) |
| `767.nest_r` | 89.606 | 90.811 | `-O3 -fno-stack-protector` | **+1.34%** | [2026-11-08](mining_results.767.nest_r.2026-11-08.md) |
| `772.marian_r` | 121.729 | 209.894 | `-O3 -march=native` | **+72.43%** | [2026-11-08](mining_results.772.marian_r.2026-11-08.md) |
| `782.lbm_r` | 16.033 | 16.598 | `-O3 -march=native` | **+3.52%** | [2026-11-04](mining_results.782.lbm_r.2026-11-04.md) (`--no-shape-filter`) |
| **Suite geomean gain (12, unmined = 1.00×)** | | | | +23.08% | |
| Mined-only geomean (12 of 12) | 65.054 | 80.066 | | +23.08% | |

### fpspeed (13 of 13 mined)

SPECspeed runs one copy with `threads = 32`. The config's `-ftree-parallelize-loops`, which auto-parallelizes Fortran
loops in every fpspeed build, was raised from 24 to 32 on 2026-11-06 to match, before the first fpspeed mine.

| Benchmark | Base (`-O3`) | Best | Winning flags | Gain | Write-up |
|---|---|---|---|---|---|
| `800.pot3d_s` | 1.4446 | 1.8526 | `-O3 -Ofast` | **+28.25%** | [2026-11-10](mining_results.800.pot3d_s.2026-11-10.md) (the [2026-11-08](mining_results.800.pot3d_s.2026-11-08.md) mine ran pinned to one CPU and isn't counted) |
| `803.sph_exa_s` | 3.3481 | 3.7743 | `-O3 -march=native -fprofile-use` | **+12.73%** | [2026-11-09](mining_results.803.sph_exa_s.2026-11-09.md) |
| `809.cactus_s` | 4.2796 | 4.9012 | `-O3 -march=native` | **+14.53%** | [2026-11-10](mining_results.809.cactus_s.2026-11-10.md) |
| `811.tealeaf_s` | 1.4308 | 1.4308 | `-O3` | 0.00% | [2026-11-10](mining_results.811.tealeaf_s.2026-11-10.md) |
| `816.nab_s` | 3.3639 | 3.8717 | `-O3 -ffast-math -march=native -fprofile-use` | **+15.10%** | [2026-11-10](mining_results.816.nab_s.2026-11-10.md) |
| `820.cloverleaf_s` | 1.8570 | 1.8570 | `-O3` | 0.00% | [2026-11-11](mining_results.820.cloverleaf_s.2026-11-11.md) |
| `822.palm_s` | 3.1325 | 3.8698 | `-O3 -march=native -fprofile-use` | **+23.54%** | [2026-11-11](mining_results.822.palm_s.2026-11-11.md) |
| `849.fotonik3d_s` | 1.9366 | 1.9366 | `-O3` | 0.00% | [2026-11-11](mining_results.849.fotonik3d_s.2026-11-11.md) |
| `857.namd_s` | 2.4912 | 2.9276 | `-O3 -march=native` | **+17.52%** | [2026-11-11](mining_results.857.namd_s.2026-11-11.md) |
| `865.roms_s` | 2.6194 | 2.6705 | `-O3 -march=native` | **+1.95%** | [2026-11-12](mining_results.865.roms_s.2026-11-12.md) |
| `867.nest_s` | 4.3744 | 4.3744 | `-O3` | 0.00% | [2026-11-12](mining_results.867.nest_s.2026-11-12.md) |
| `872.marian_s` | 4.4193 | 6.9108 | `-O3 -march=native` | **+56.38%** | [2026-11-12](mining_results.872.marian_s.2026-11-12.md) |
| `881.neutron_s` | 2.0946 | 2.3227 | `-O3 -flto -march=native` | **+10.89%** | [2026-11-13](mining_results.881.neutron_s.2026-11-13.md) |
| **Suite geomean gain (13, unmined = 1.00×)** | | | | +12.99% | |
| Mined-only geomean (13 of 13) | 2.636 | 2.978 | | +12.99% | |

### intrate (14 of 14 mined)

Started 2026-11-18, in suite order, and finished 2026-11-24. SPECrate runs 32 copies, as for fprate.

| Benchmark | Base (`-O3`) | Best | Winning flags | Gain | Write-up |
|---|---|---|---|---|---|
| `706.stockfish_r` | 112.742 | 174.353 | `-O3 -march=native -fno-pie -no-pie` | **+54.65%** | [2026-11-19](mining_results.706.stockfish_r.2026-11-19.md) |
| `707.ntest_r` | 62.642 | 79.069 | `-O3 -march=native -fno-pie -no-pie -fprofile-use` | **+26.22%** | [2026-11-19](mining_results.707.ntest_r.2026-11-19.md) |
| `708.sqlite_r` | 49.712 | 57.498 | `-O3 -U_FORTIFY_SOURCE -fno-pie -no-pie -fprofile-use` | **+15.66%** | [2026-11-20](mining_results.708.sqlite_r.2026-11-20.md) |
| `710.omnetpp_r` | 54.317 | 74.099 | `-O3 -flto -fno-stack-protector -fprofile-use` | **+36.42%** | [2026-11-20](mining_results.710.omnetpp_r.2026-11-20.md) |
| `714.cpython_r` | 80.440 | 104.869 | `-O3 -flto -fprofile-use -mtune=znver5` | **+30.37%** | [2026-11-20](mining_results.714.cpython_r.2026-11-20.md) |
| `721.gcc_r` | 47.358 | 53.365 | `-O3 -flto -fno-pie -no-pie -fprofile-use` | **+12.68%** | [2026-11-21](mining_results.721.gcc_r.2026-11-21.md) |
| `723.llvm_r` | 57.671 | 67.447 | `-O3 -fno-pie -no-pie -fno-stack-protector -fprofile-use` | **+16.95%** | [2026-11-22](mining_results.723.llvm_r.2026-11-22.md) |
| `727.cppcheck_r` | 47.535 | 51.698 | `-O3 -fno-stack-protector -fprofile-use` | **+8.76%** | [2026-11-22](mining_results.727.cppcheck_r.2026-11-22.md) |
| `729.abc_r` | 59.809 | 61.162 | `-O3 -flto` | **+2.26%** | [2026-11-22](mining_results.729.abc_r.2026-11-22.md) |
| `734.vpr_r` | 46.645 | 55.016 | `-O3 -flto -fprofile-use` | **+17.95%** | [2026-11-23](mining_results.734.vpr_r.2026-11-23.md) |
| `735.gem5_r` | 75.832 | 85.729 | `-O3 -flto -fno-pie -no-pie -fno-stack-protector -march=znver5` | **+13.05%** | [2026-11-23](mining_results.735.gem5_r.2026-11-23.md) |
| `750.sealcrypto_r` | 60.902 | 82.178 | `-O3 -march=native -fprofile-use` | **+34.93%** | [2026-11-23](mining_results.750.sealcrypto_r.2026-11-23.md) |
| `753.ns3_r` | 85.800 | 113.367 | `-O3 -flto -fno-pie -no-pie -fno-stack-protector -fprofile-use` | **+32.13%** | [2026-11-23](mining_results.753.ns3_r.2026-11-23.md) |
| `777.zstd_r` | 41.682 | 42.172 | `-O3 -march=native` | **+1.18%** | [2026-11-24](mining_results.777.zstd_r.2026-11-24.md) |
| **Suite geomean gain (14, unmined = 1.00×)** | | | | +20.84% | |
| Mined-only geomean (14 of 14) | 60.680 | 73.326 | | +20.84% | |

### intspeed (13 of 13 mined)

Started 2026-11-24, in suite order. SPECspeed runs one copy with `threads = 32`, placed by threading model as for
fpspeed (`thread_placement()`).

| Benchmark | Base (`-O3`) | Best | Winning flags | Gain | Write-up |
|---|---|---|---|---|---|
| `801.xz_s` | 1.8575 | 1.8779 | `-O3 -fprofile-use` | **+1.10%** | [2026-11-24](mining_results.801.xz_s.2026-11-24.md) |
| `807.ntest_s` | 1.9921 | 2.5006 | `-O3 -march=native -flto -fno-pie -no-pie -fprofile-use` | **+25.53%** | [2026-11-24](mining_results.807.ntest_s.2026-11-24.md) |
| `817.flac_s` | 3.4422 | 8.1055 | `-O3 -march=native` | **+135.47%** | [2026-11-24](mining_results.817.flac_s.2026-11-24.md) |
| `821.gcc_s` | 2.6975 | 3.1470 | `-O3 -fno-pie -no-pie -flto -fprofile-use` | **+16.66%** | [2026-11-25](mining_results.821.gcc_s.2026-11-25.md) |
| `823.llvm_s` | 1.9593 | 2.5268 | `-O3 -flto -fno-stack-protector -fprofile-use` | **+28.96%** | [2026-11-26](mining_results.823.llvm_s.2026-11-26.md) |
| `827.cppcheck_s` | 2.1307 | 2.3367 | `-O3 -fno-stack-protector -fprofile-use` | **+9.67%** | [2026-11-27](mining_results.827.cppcheck_s.2026-11-27.md) |
| `829.abc_s` | 2.1917 | 2.2472 | `-O3 -flto` | **+2.53%** | [2026-11-27](mining_results.829.abc_s.2026-11-27.md) |
| `834.vpr_s` | 4.0891 | 5.0976 | `-O3 -flto -funroll-loops -fprofile-use -march=znver5` | **+24.66%** | [2026-11-27](mining_results.834.vpr_s.2026-11-27.md) |
| `835.gem5_s` | 5.3897 | 5.6841 | `-O3 -flto -march=znver5` | **+5.46%** | [2026-11-28](mining_results.835.gem5_s.2026-11-28.md) |
| `838.diamond_s` | 1.9793 | 2.6134 | `-O3 -flto -funroll-loops -march=znver5` | **+32.04%** | [2026-11-28](mining_results.838.diamond_s.2026-11-28.md) |
| `846.minizinc_s` | 5.0581 | 5.0581 | `-O3` | 0.00% | [2026-11-29](mining_results.846.minizinc_s.2026-11-29.md) |
| `853.ns3_s` | 6.7497 | 7.8956 | `-O3 -flto -fno-stack-protector -fprofile-use` | **+16.98%** | [2026-11-29](mining_results.853.ns3_s.2026-11-29.md) |
| `854.graph500_s` | 1.8398 | 1.8685 | `-O3 -funroll-loops` | **+1.56%** | [2026-11-29](mining_results.854.graph500_s.2026-11-29.md) |
| **Suite geomean gain (13, unmined = 1.00×)** | | | | +19.76% | |
| Mined-only geomean (13 of 13) | 2.8612 | 3.4267 | | +19.76% | |

### Suite geomean progression

Suite geomean gain (unmined = 1.00×), recorded after each mine: fprate over 12 benchmarks, fpspeed over 13, intrate
over 14, intspeed over 13.

| After | fprate (12) | fpspeed (13) | intrate (14) | intspeed (13) |
|---|---|---|---|---|
| `782.lbm_r` | +0.24% | — | — | — |
| `782.lbm_r` `--no-shape-filter` re-mine | +0.29% | — | — | — |
| `709.cactus_r` | +1.57% | — | — | — |
| `749.fotonik3d_r` | +2.15% | — | — | — |
| `765.roms_r` | +2.74% | — | — | — |
| `722.palm_r` | +3.18% | — | — | — |
| `731.astcenc_r` | +5.43% | — | — | — |
| `736.ocio_r` | +7.19% | — | — | — |
| `737.gmsh_r` | +7.40% | — | — | — |
| `748.flightdm_r` | +9.53% | — | — | — |
| `766.femflow_r` | +17.48% | — | — | — |
| `767.nest_r` | +17.61% | — | — | — |
| `772.marian_r` | +23.08% | — | — | — |
| `803.sph_exa_s` | +23.08% | +0.93% | — | — |
| `809.cactus_s` | +23.08% | +1.98% | — | — |
| `811.tealeaf_s` | +23.08% | +1.98% | — | — |
| `800.pot3d_s` re-mine | +23.08% | +3.95% | — | — |
| `816.nab_s` | +23.08% | +5.09% | — | — |
| `820.cloverleaf_s` | +23.08% | +5.09% | — | — |
| `822.palm_s` | +23.08% | +6.81% | — | — |
| `849.fotonik3d_s` | +23.08% | +6.81% | — | — |
| `857.namd_s` | +23.08% | +8.14% | — | — |
| `865.roms_s` | +23.08% | +8.30% | — | — |
| `867.nest_s` | +23.08% | +8.30% | — | — |
| `872.marian_s` | +23.08% | +12.09% | — | — |
| `881.neutron_s` | +23.08% | +12.99% | — | — |
| `706.stockfish_r` | +23.08% | +12.99% | +3.16% | — |
| `707.ntest_r` | +23.08% | +12.99% | +4.89% | — |
| `708.sqlite_r` | +23.08% | +12.99% | +5.99% | — |
| `710.omnetpp_r` | +23.08% | +12.99% | +8.37% | — |
| `714.cpython_r` | +23.08% | +12.99% | +10.44% | — |
| `721.gcc_r` | +23.08% | +12.99% | +11.39% | — |
| `723.llvm_r` | +23.08% | +12.99% | +12.64% | — |
| `727.cppcheck_r` | +23.08% | +12.99% | +13.32% | — |
| `729.abc_r` | +23.08% | +12.99% | +13.50% | — |
| `734.vpr_r` | +23.08% | +12.99% | +14.84% | — |
| `735.gem5_r` | +23.08% | +12.99% | +15.85% | — |
| `750.sealcrypto_r` | +23.08% | +12.99% | +18.36% | — |
| `753.ns3_r` | +23.08% | +12.99% | +20.74% | — |
| `777.zstd_r` | +23.08% | +12.99% | +20.84% | — |
| `801.xz_s` | +23.08% | +12.99% | +20.84% | +0.08% |
| `807.ntest_s` | +23.08% | +12.99% | +20.84% | +1.85% |
| `817.flac_s` | +23.08% | +12.99% | +20.84% | +8.79% |
| `821.gcc_s` | +23.08% | +12.99% | +20.84% | +10.08% |
| `823.llvm_s` | +23.08% | +12.99% | +20.84% | +12.26% |
| `827.cppcheck_s` | +23.08% | +12.99% | +20.84% | +13.06% |
| `829.abc_s` | +23.08% | +12.99% | +20.84% | +13.28% |
| `834.vpr_s` | +23.08% | +12.99% | +20.84% | +15.21% |
| `835.gem5_s` | +23.08% | +12.99% | +20.84% | +15.68% |
| `838.diamond_s` | +23.08% | +12.99% | +20.84% | +18.18% |
| `846.minizinc_s` | +23.08% | +12.99% | +20.84% | +18.18% |
| `853.ns3_s` | +23.08% | +12.99% | +20.84% | +19.62% |
| `854.graph500_s` | +23.08% | +12.99% | +20.84% | +19.76% |

## Standing facts about this host

- **Experiment 1 (`782.lbm_r`, 2026-11-03) was stopped during its first warm-up rep** to switch the power
  profile to `performance`, and marked failed. Experiment 2 is the real mine.
- **SPECrate runs 32 copies here**, twice niwot's and erie's 16, so ratios aren't comparable across hosts.
- **No memory-bandwidth throttle seen under lbm.** Over 34 trials (11 hours), the pre-run probe read 89-99 GB/s and
  the gate never waited after the first trial. lbm's `-O3` reps spread 0.08% (CI ±0.11%), against 17% (CI ±12.6%) on
  niwot the same night ([write-up](mining_results.782.lbm_r.2026-11-03.md)).
- **Under 32 copies of lbm, package power sits at about 85 W** for the whole run, and the CPU at 91-95°C.
- **A SPECrate trial of lbm takes about 19 minutes**, so a full mine is about 11 hours (21 with `--no-shape-filter`).
- **Package power sits at 85.0 W under every 32-copy rate mine so far** (stockfish_r too) (lbm, cactus, fotonik3d, roms, palm, astcenc, ocio, gmsh, flightdm, femflow, nest, marian): the sustained package limit.
- **SPECspeed runs use 32 threads**, and `-ftree-parallelize-loops=32` (raised from 24 on 2026-11-06).
- **A speed benchmark drawing far under 85 W is mis-placed**: pot3d_s, pinned to one CPU, drew 24.6 W.
- **The bandwidth gate sometimes catches the tail of the previous run.** In experiment 3 it waited 30 s before
  10 of 66 runs, and each re-probe read the session best (~105 GB/s).

## Open items

| # | Pri | Opportunity | How | What would change |
|---|---|---|---|---|
| 1 | ~~H~~ | ~~**Does fprate mine cleanly here?**~~ niwot's memory side halved its bandwidth for minutes at a time under lbm. | Mine `782.lbm_r` with the bandwidth gate on. | **Done 2026-11-04:** yes. No reruns, the gate waited once (30 s, first trial), baseline CI ±0.11%. |
| 2 | ~~M~~ | ~~**lbm without the shape filter.**~~ | Re-mine with `--no-shape-filter`. | **Done 2026-11-05:** nothing new accepted. `-Ofast` (+1.03%) and `-ffast-math` (same code) came closest; every other flag was within ±0.55%. |
| 3 | H | **The rest of fprate.** | Mine the other fprate benchmarks here, starting with the three niwot holds back (cactus, fotonik3d, roms). | fprate coverage, which niwot couldn't give. |
| 4 | L | **`-march=native -Ofast` on lbm.** Phase 5 never combined them because `-Ofast` was rejected alone, on a CI widened by one low baseline rep. | `cfm measure` both, interleaved with `-O3 -march=native`. | Whether fast-math adds ~1% on top of AVX-512 here. |
| 5 | M | **A 0.7%-low calibration rep widened lbm's CI ninefold** (experiment 3, trial 39). Too small for either rerun rule. | Five calibration reps, or rerun a rep outside its siblings' spread by a smaller factor when the spread is tiny. | Tighter verdicts on ~1% effects. |
| 6 | M | **cactus without the shape filter.** The 71.6% memory-bound read excluded `-Ofast`, `-ffast-math` and `-funroll-loops`. | Re-mine with `--no-shape-filter` (about 6 hours). | Whether fast-math adds to `-march=native`'s +16.5%. |
| 7 | M | **`-flto` on palm.** It read +1.04% alone but was rejected on CI overlap (baseline ±0.73%), so it was never tried with `-march=native -fprofile-use`, which won (+5.20%). | `cfm measure` `-O3 -march=native -flto -fprofile-use`, interleaved with the winner (3 rounds). | Whether LTO adds ~1% on top of PGO here, as it did for intrate on niwot. |
| 8 | M | **ocio without the shape filter.** Its 58.5% memory-bound read, just over the 55% gate, excluded 11 of 14 candidates, `-Ofast` and `-ffast-math` among them; on astcenc (under the gate) `-Ofast` added +7.6% on top of `-march=native`. | Re-mine with `--no-shape-filter` (about 8 hours). | Whether fast-math adds to `-march=native -flto`'s +22.0%. |
| 9 | L | **PGO on gmsh.** `-flto -fprofile-use` read +0.68% on top of `-flto`, CI-clear of it, and was rejected only on the 1% bar. | Nothing unless the bar changes; the measurement stands. | About +3.1% over `-O3` instead of +2.4%. |
| 10 | L | **The pair tournament skips the 1% bar for its marginal flag.** A pair replaces the greedy winner on a clear CI and a higher mean alone (`greedy_combine()`), so on femflow it added `-flto` on +0.5% over `-march=native`, which the greedy step had just rejected under the bar; on flightdm it recovered a step a single low rep had sunk. | Apply `MIN_PRACTICAL_SIGNIFICANCE_PCT` to a replacing pair's gain over the greedy winner too. | Winning sets carry only flags the evidence supports. |
| 11 | M | **marian without the shape filter.** Its 63.1% memory-bound read excluded 11 of 14 candidates, `-Ofast` and `-ffast-math` among them, on a neural-network decoder that `-march=native` sped up 72%. | Re-mine with `--no-shape-filter` (about 10 hours; PGO trials alone take an hour each). | Whether fast-math adds to the +72%. |
| 12 | ~~H~~ | ~~**Re-mine `800.pot3d_s` with correct thread placement**~~ (PR #70 merged 2026-11-10). Experiment 15 pinned all 32 auto-parallel threads to CPU 1 (`doconcurrent` was classed single-threaded). | Merge PR #70, then re-mine. | **Done 2026-11-10:** +28.25% with `-Ofast`; `-fno-unswitch-loops` reads -31.8% with correct placement. |
| 13 | L | **Experiment 15's knowledge rows came from the pinned run.** `-fno-unswitch-loops` now reads accepted 1 of 4, mean +29.2%, in the memory-bound cluster; `-march=native` gained a +2.8% accept. | Leave them (one accept of four doesn't fast-track) or remove experiment 15's contributions after the re-mine. | Cleaner memory-bound priors. |
| 14 | M | **Fast-math on the shape-filtered fpspeed benchmarks.** On pot3d_s (52.0%, under the gate) `-Ofast` gained +28.3%, probably by letting GCC parallelize floating-point reductions; on nab_s (46.6%) `-ffast-math` gained +4.6% alone and made `-march=native` worth +6.4% instead of +1.4%. sph_exa_s, cactus_s, tealeaf_s (67-71% memory-bound) and cloverleaf_s (88.2%) never measured it. | Re-mine them with `--no-shape-filter`, or `cfm measure` `-Ofast` on top of each winner. | Whether the fpspeed geomean is missing large fast-math wins. |
| 15 | L | **`-march=native -mprefer-vector-width=256` on fotonik3d_s.** `-march=native` read -0.71% there, so the vector-width multiplier (which needs an `-march=` in the winning set) never ran; on fotonik3d_r 256-bit vectors added +1.5% on top of `-march=native`. | `cfm measure` `-O3 -march=native -mprefer-vector-width=256`, interleaved with `-O3` (3 rounds). | Whether the rate result's vector-width effect carries to speed. |
| 16 | M | **`-march=native` on nest_s, under the noise.** `-O3` runs spread 4.2% (4.302-4.483), so the baseline CI was ±3.65% and `-march=native`'s +3.67% was rejected on overlap; six runs of its code (with the same-code `-march=znver5`) average +2.69%. | `cfm measure` `-O3` and `-O3 -march=native` interleaved, 6+ rounds each. | Whether nest_s has a ~2.7% win the 3-rep CI test can't see, and how to mine a benchmark this noisy. |
| 17 | L | **`-fprefetch-loop-arrays` on top of `-march=native` on marian.** Rejected on CI overlap on both marian_r (+1.68%) and marian_s (+1.63%), and both times the pair tournament measured the same code higher; on marian_s the six runs pool to +1.77%, CI clear. | `cfm measure` `-O3 -march=native` and `-O3 -march=native -fprefetch-loop-arrays` interleaved (3+ rounds each), on both. | Whether marian's winner is missing a real ~1.7% step; also bears on item 10's pair rule. |
| 18 | L | **`-fipa-pta` lost 40.7% on stockfish_r** in its one screening trial (66.86 against 112.70), and `-flto` 18.1% (as on niwot, niwot open item 4). | `cfm measure` `-O3 -fipa-pta`, interleaved with `-O3` (2 rounds), then `perf` both binaries if it holds. | Whether a points-to analysis flag really costs 41%, and what it blocks. |
| 19 | M | **`-flto` with PGO on llvm_r (and cppcheck_r).** `-flto` lost 1.26% alone (CI-clear), so the winning set has no LTO, and PGO added only +10.3% where both earlier mines got about +24% on top of `-flto`. On niwot's gcc_r follow-up LTO and PGO together beat the sum of their separate gains. The mine never re-tries a rejected flag on top of PGO. cppcheck_r is the same case: `-flto` +1.31% rejected on overlap, PGO +5.0% on top of `-fno-stack-protector`. | `cfm measure` the winner + PGO with and without `-flto`, interleaved, 3 rounds. | If LTO + PGO wins here, Phase 6 should also try PGO with Phase 4's LTO reject added, as it does for near-misses. |
| 20 | M | **Non-PIE on sealcrypto_r.** Its 55.1% compute-bound read, 0.1 points over the gate, excluded `-fno-pie -no-pie` with eight other flags. On ntest, the other compute-bound intrate benchmark, non-PIE added +6.53% on top of `-march=native`; it has never been measured on sealcrypto on either host. | `cfm measure` `-O3 -march=native -fno-pie -no-pie -fprofile-use`, interleaved with the winner (3 rounds). | Whether non-PIE adds to sealcrypto's +34.93%. |
| 21 | L | **`-march=znver5` with PGO on xz_s.** On top of `-O3 -fprofile-use` it read +0.82%, CI-clear but under the 1% bar, for +1.92% over `-O3` against PGO's accepted +1.10%. `-march=native` alone read -0.20%. | `cfm measure` `-O3 -fprofile-use -march=znver5` and `-O3 -march=znver5`, interleaved with the winner (3 rounds). | Whether the gain is real, and whether it needs PGO. |
| 22 | M | **`-fno-stack-protector` with PGO on gcc_s.** It was accepted alone (+1.44%), then rejected as a greedy step on top of non-PIE and LTO (+0.88%, CI-clear, under the bar). The PGO near-miss list takes only Phase 4 rejects, so it was never tried with PGO; on niwot it was a Phase 4 near-miss and added +1.07% on top of PGO. | `cfm measure` the winner with and without `-fno-stack-protector`, interleaved, 3 rounds. | Whether gcc_s's winner is missing about 1%, and whether the near-miss list should also take CI-clear greedy-step rejects. |
| 23 | M | **Non-PIE and `-fno-stack-protector` on top of LTO on gem5_s.** Non-PIE read +1.10% alone, rejected on CI overlap (two reps at +1.68%, one at -0.05%), and `-fno-stack-protector` +0.57%. With `-flto` the only Phase 4 accept, neither was tried on top of it; on gem5_r here they added +2.84% and +1.38% on top of LTO. | `cfm measure` `-O3 -flto -march=znver5` with and without `-fno-pie -no-pie` (and then `-fno-stack-protector`), interleaved, 3 rounds. | Whether gem5_s's winner is missing 2-4%, and whether a single-accept mine should still try CI-overlapping Phase 4 near-wins on top of its winner. |
| 24 | H | **`-march=native` -5.97% on `-O3`, `-march=znver5` +29.11% on `-O3 -flto -funroll-loops`, on diamond_s.** The same pair of readings as niwot's mine (-6.17%, +30.73%; niwot #34, still open there). `-mtune=znver5` on the winner lost 1.48%, so the gain is from the ISA. Only the microarch multiplier found it, because the winning set happened to have no `-march=`. | Interleaved `cfm measure`, 3 rounds: `-O3 -march=znver5`, `-O3 -march=native`, `-O3 -flto -march=znver5`, `-O3 -funroll-loops -march=znver5`, and the winner with `-march=native` in place of `-march=znver5`. About 10 min each. | Whether an ISA flag can lose alone and win big in combination, which Phase 4's per-flag test would miss elsewhere too; whether `-march=native` and `-march=znver5` really differ here. Answers niwot #34 for both hosts if they agree. niwot's interleaved follow-up (2026-11-28) found the interaction real there: `-march=znver5` -6.46% on `-O3` alone, +35.99% with `-flto -funroll-loops`. |
| 25 | M | **Non-PIE, and the near-misses over PGO, on ns3_s.** Non-PIE read +1.79% alone, rejected on CI overlap (one rep at +1.02%, two at +2.1%); on ns3_r here it was +11.7% alone and +6.75% on top of LTO. As a Phase 4 reject it was never tried on top of LTO. Over plain PGO, the `-ffast-math` variant read +0.96%, `-mtune=znver5` +0.90% and `-march=znver5` +0.62%, all CI-overlapping with plain PGO's wide CI (±0.78%). | `cfm measure` the winner with and without `-fno-pie -no-pie`, and with `-ffast-math` and `-mtune=znver5`, interleaved, 3 rounds. About 12.5 min each. | Whether ns3_s's winner is missing 2-7%, as #23 asks for gem5_s; whether a Phase 4 reject should still be tried on top of the greedy start. |
