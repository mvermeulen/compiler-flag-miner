# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working in this repository.

**Status: M0/M1's pipeline mechanics are real and working, M4's cross-benchmark knowledge transfer is
real-verified, M2's signature-aware candidate *ranking* is implemented and real-verified (2026-08-26 —
see the Non-obvious traps log for the two real bugs the first real-verification attempt caught and
fixed, and `doc/mining_results.707.ntest_r.2026-08-26.md` for the confirming run), and thirteen real
benchmarks have now been mined across three of the four `resource_dominance` clusters.**
`doc/mining_results.721.gcc_r.2026-08-28.md` mined GCC itself — a clean, genuine reject (0.0% gain,
matching `782.lbm_r`'s own original correct reject), including `-march=native`'s own real fast-tracked
prior (mean +13.14% before this run) landing essentially flat here (-0.15%), the fourth distinct real
effect size that flag has now shown in the memory-bound cluster alone (+48.75% → +1.79% reject → +1.04%
accept → -0.15% reject) — the knowledge table's own running mean continues moderating honestly
(+13.14% → +10.48%) as more real, varied data accumulates. Also a real finding in its own right: GCC
(memory-bound) and LLVM (frontend-bound) land in different `resource_dominance` clusters despite both
being real-world compilers.
`doc/mining_results.710.omnetpp_r.2026-08-28.md` mined the sixth and (for now) final real frontend-bound
benchmark — `-flto` then PGO both accepted again (+39.90% overall), and the microarch multiplier's own
`-march=znver5` candidate gave a real, directly-verified illustration of why CI overlap (not raw delta)
is the accept criterion: a nominal +2.68% positive delta, still correctly rejected because the two
confidence intervals genuinely overlapped. With this run, frontend-bound `intrate` coverage is
essentially complete (6 benchmarks, PGO/LTO each 5/6 real accepts); only three low-confidence
memory-bound benchmarks (`708.sqlite_r`/`721.gcc_r`/`729.abc_r`) remain to finish the whole `intrate`
suite.
`doc/mining_results.753.ns3_r.2026-08-27.md` landed a real PGO *accept* (+37.99% overall, `-flto` +23.07%
then PGO +11.94% on top — the cluster's largest combined win yet), a welcome real contrast to
`735.gem5_r`'s own PGO reject the run immediately before it — together a clean demonstration that PGO's
real effect genuinely varies by benchmark within one cluster, not a fixed per-cluster property. Also
confirmed the multi-binary audit fix (PR #45) generalizes cleanly to a second, differently-shaped
multi-ELF-file benchmark.
`doc/mining_results.735.gem5_r.2026-08-27.md` landed this project's **first real PGO reject** (every
prior PGO trial — `714.cpython_r`, `727.cppcheck_r`, `723.llvm_r` — was a real accept; `-flto` still
accepted here, +13.62% overall) and, along the way, found and fixed a real bug in the compiled-flags
audit tool itself — `audit_compiled_flags()` only ever inspected the first ELF binary a directory listing
happened to yield, silently wrong for `735.gem5_r`'s own two-executable (`gem5sim`/`gem5stats`) build
shape (PR #45, merged) — investigated live rather than assumed, confirming the real measured ratios
themselves were very likely unaffected (only `gem5sim` is ever timed) before fixing the audit tool
properly.
`doc/mining_results.723.llvm_r.2026-08-26.md` mined LLVM itself, the frontend-bound cluster's third real
benchmark — `-flto` then PGO both accepted (+32.23% overall), confirming the cluster's real PGO/LTO
priors (from `714.cpython_r`/`727.cppcheck_r`) generalize to a third, very different real-world codebase,
and that `-march=native`'s own real rejected prior in this cluster stays correctly separate from its real
accepted priors in `memory-bound`/`compute-bound` (cross-cluster prior separation, not one blended global
average). `doc/mining_results.734.vpr_r.2026-08-27.md` mined the first benchmark with
`allocation_pressure=high` (FPGA place-and-route, a graph/heap-driven memory access pattern genuinely
different from `lbm_r`/`zstd_r`) — `-march=native` accepted again, but by far the smallest real win on
record for that flag (+1.04%, vs. +48.75% on `706.stockfish_r`), a genuinely informative illustration of
why the knowledge table tracks a running mean rather than a single fixed "known-good" verdict: the same
flag's real effect size varies by more than 40x across benchmarks in the same cluster, and the prior mean
dropped from +17.14% to +13.14% accordingly, honestly reflecting the new data rather than staying
anchored to one outsized earlier win. `doc/mining_results.782.lbm_r.2026-08-22.md` was the first genuinely trustworthy `cfm mine`
result (a focused, budget-capped run, zero acceptances — a correct reject, not a bug).
`doc/mining_results.714.cpython_r.2026-08-23.md` was the first *uncapped* corrected run and the first
real accept: `-flto` then real two-pass PGO for **+41.65% overall vs. plain `-O3`**, Phase 6's
`run_pgo_multiplier()` exercised for real for the first time outside mocks.
`doc/mining_results.706.stockfish_r.2026-08-23.md` landed a second real accept, `-march=native` at
+48.75% (confirmed down to the actual AVX-512 feature set enabled), and both real-verified Phase 6
multipliers. `doc/mining_results.782.lbm_r.2026-08-24.md` re-mined lbm to confirm M4 end to end — a real
prior correctly fast-tracked `-march=native` past screening, then correctly rejected it on its own
merits, a genuinely informative negative result. `doc/mining_results.750.sealcrypto_r.2026-08-24.md` is
the first real **compute-bound** benchmark mined — a third real `-march=native` win (+14.17%), plus an
honestly-documented screening-vs-settling-baseline ambiguity (thermal throttling directly ruled out as
the cause with real data). `doc/mining_results.750.sealcrypto_r.2026-08-24b.md` re-mined it again the
same day to verify the Phase 3 screening fix (PR #38) for real — the same benchmark, the same real
settling pattern, and this time all 5 previously-pruned flags correctly survived screening and reached a
clean, real reject. `doc/mining_results.727.cppcheck_r.2026-08-24.md` is the first real **frontend-bound
M4 confirmation** (`-flto` fast-tracked from `714.cpython_r`'s own prior) but, more importantly, real
evidence that **Phase 4/5/6's own CI-overlap test has the same baseline-instability vulnerability Phase
3 already had** — a wide, settling-driven baseline CI plausibly swallowed two genuine wins (`-flto`,
and especially a near-zero-variance PGO measurement). `doc/mining_results.727.cppcheck_r.2026-08-25.md`
confirms the fix (`BASELINE_WARMUP_REPETITIONS`, PR #41) for real: a re-mine of the same benchmark
landed exactly the predicted flip — PGO now correctly **accepted, +10.79%**, this benchmark's first
genuine win, while `-flto` still rejects but now honestly (a real, narrow CI overlap against a
properly-calibrated baseline, not an artifact). `doc/mining_results.777.zstd_r.2026-08-25.md` mined a
sixth benchmark (first-ever real run of it) specifically to stress-test that same fix on a second,
independent `memory-bound` benchmark — no verdict flipped this time, but a counterfactual replay against
the old, unfixed baseline math showed every single candidate's *reported sign* would have come out
backwards (every flag reading as a regression instead of the true mostly-flat/slightly-positive picture)
— the same underlying bug's other failure mode, now confirmed on a second benchmark rather than just the
one that originally exposed it. All eight runs happened after both real bugs below (the
basepeak config-scoping bug and the isolated-candidate-flags bug) were fixed. Every prior "verified"/
"real run" result before 2026-08-21 is still retracted (see both entries in the Non-obvious traps log
below for the full stories) — these are the fresh corrected
re-runs that retraction was pending on, verified end-to-end via real `cfm mine` invocations, not isolated
ad hoc builds. Checked the *entire* real SPEC CPU2026 suite (49 benchmarks) against the reference-matrix
corpus for a genuinely **backend-bound** benchmark — none exists anywhere in it; memory-bound,
frontend-bound, and compute-bound are all covered by at least one real run now, backend-bound appears
not to occur as a dominant shape for this suite at all. See `CLAUDE.md`'s Non-obvious traps log
("Resolved 2026-08-21: `generate_config()`'s per-trial `basepeak = no` override was silently ignored
by SPEC since this project's very first commit") for the full basepeak story: every real trial run
before that fix — M0's own original verification, and all four `doc/mining_results.*.md` write-ups
predating 2026-08-22 (two `706.stockfish_r` runs, the 2026-08-21 `782.lbm_r` run, `714.cpython_r`) —
silently built and measured the fixed *base*-tuning binary (`gcc_O3.cfg`'s own `-g -O3 -march=native`)
regardless of which candidate flags `cfm` intended to test. That bug is now fixed and re-verified live
through `cfm`'s own real `generate_config()`/`build()` code path (a genuinely different binary now gets
built for a genuinely different flag set) — and, as of 2026-08-22, so is the isolated-candidate-flags
bug (the same traps log's 2026-08-22 entry), where screening/confirmation tested a candidate flag alone
rather than layered on `baseline.flags`.
What *is* still true and unaffected by this bug: the mechanical pipeline's plumbing itself (build →
`wspy-run` → `wspy-validate`/`wspy-store`/`wspy-archetype` → `.rsf` ratio parsing → `cfm.db`
recording) all genuinely works, since none of that cares which flags went into a binary, only that one
got built and measured correctly; M1's phase state machine, statistics, and CLI wiring are real code
that ran for real, just against non-signal; Phase 2's `_filter_implausible_candidates()` and the
reference-matrix characterization work (`cfm/reference_matrix.py`) are both untouched by this bug
(neither depends on `generate_config()`'s peak-override rendering). The `knowledge` table's 13 rows
from the four affected runs have been cleared (all contaminated). Compiler-knowledge catalog wiring
beyond M1/M2.5's scope (a full signature-aware *ranking* pass, not just include/exclude — M2's "left to
M2's ranking pass" note, §14), cross-benchmark knowledge transfer, and the LLM driver are still ahead —
M2/M3/M4 (doc/DESIGN.md §13's layout table marks exactly what exists vs. what's still pending, module
by module) — none of which are blocked by this bug either, but none of which have been validated
against real signal yet.

## Documentation map

- `doc/prompt.txt` — the original design brief.
- `doc/DESIGN.md` — the architecture: agents, control flow, data model, cross-benchmark knowledge
  transfer, LLM integration, modularity seams, decisions (§15), and the phased build plan (§14,
  M0-M6). Read this before making any structural change — this file covers *practices*, DESIGN.md
  covers *design*.
- `config/gcc_flag_catalog.seed.json` — seed GCC/GFortran flag knowledge base.
- `schema/cfm_schema.sql` — `cfm.db` schema, kept separate from wspy's own `store.db`.
- `vendor/wspy` — the pinned wspy submodule (see "wspy dependency" below).
- `git log`/`git blame` for history — same convention wspy's `CLAUDE.md` uses; this file covers
  current practice only, not why a decision was made (that's `doc/DESIGN.md` §15, or git history for
  anything DESIGN.md itself doesn't capture).

## wspy dependency

`vendor/wspy` is a **git submodule** pinned to a specific, tested wspy commit — not a live checkout
this project tracks automatically. This exists because cfm's `instrumentation/wspy.py` depends on
wspy's exact CLI output *shape* (manifest field names, the run-index record schema, `wspy-archetype`'s
key=value output), and wspy is under active, independent development; pinning means a wspy change
never silently changes cfm's behavior mid-session, and an update is a deliberate, reviewable step.

- **Bootstrapping a fresh clone**: `./scripts/bootstrap_wspy.sh` — runs `git submodule update --init
  --recursive` then `make -C vendor/wspy` (checks for `gcc` and `sqlite3.h`/`libsqlite3-dev` first,
  with an actionable error if either's missing, rather than a raw compiler failure). Idempotent, safe
  to re-run after a submodule bump.
- **`cfm/config.py`'s default `wspy_dir`** resolves to `vendor/wspy` relative to the package's own
  location (matching `db.py`'s existing trick for finding `schema/cfm_schema.sql`), not the caller's
  cwd. `CFM_WSPY_DIR` still overrides this — point it at a live `~/source/wspy` working tree when
  actively co-developing a wspy change against cfm, before that change is ready to pin.
- **Bumping the pin** (an "orderly update," not an automatic one): on its own `feature/<slug>` branch —
  `cd vendor/wspy && git fetch && git checkout <new-ref> && cd ../.. && git add vendor/wspy` — then
  `make -C vendor/wspy` (rebuilding is not automatic) and `.venv/bin/pytest -q`, confirming
  `tests/test_wspy_interface.py` still passes before opening the PR. Those contract tests exist
  specifically to catch a wspy update silently changing an output shape cfm's parsers depend on — a
  bump that changes their result is real signal, not a flaky test to retry past.
- **`tests/test_wspy_interface.py`** is the interface-test suite the submodule pin exists to be checked
  against: real `wspy`/`wspy-run`/`wspy-store`/`wspy-archetype` invocations against a tiny toy C
  workload (compiled on the fly), asserting the exact manifest/run-index/archetype-output shapes
  `cfm/instrumentation/wspy.py` depends on. Skips cleanly (not a failure) when `vendor/wspy` hasn't
  been built yet, so `pytest -q` still passes on a fresh clone before `bootstrap_wspy.sh` has run.

## Development workflow

Full branch/PR discipline, same shape as wspy's:

- **Branch naming**: `feature/<slug>`, one branch per `doc/DESIGN.md` §14 milestone item (or a
  natural sub-piece of one), not a grab-bag spanning several. Doc-only tweaks (typo fixes, wording,
  a DESIGN.md clarification) can still go straight to `main`, same carve-out wspy uses — this applies
  to anything that changes actual behavior once `cfm/` exists: code, `schema/cfm_schema.sql`,
  `config/gcc_flag_catalog.seed.json` entries.
- **Starting a feature**: `git checkout main && git pull && git checkout -b feature/<slug>`.
- **While working**: commit normally; rebase/merge `main` in as needed, don't rewrite already-pushed
  history.
- **Finishing**: push the branch and open a PR with `gh pr create`. Merge through GitHub — don't
  merge feature branches into `main` locally and push `main` directly.
- **Scope**: keep a branch to one milestone item where practical; a phase-sized effort (e.g. all of
  M1) lands as a series of small merged PRs, not one long-lived branch — mirrors wspy's own
  "one branch per inventory row" rule.

## Schema and prompt-template versioning

- **`cfm.db`**: `schema_meta.schema_version` (already seeded at `1` in `schema/cfm_schema.sql`) bumps
  MINOR for an additive change (new column, new table), MAJOR for anything removed/renamed —
  identical semantics to wspy's `MANIFEST_SCHEMA_VERSION`/`STORE_SCHEMA_VERSION`/
  `RUN_INDEX_SCHEMA_VERSION` constants (see wspy's `CLAUDE.md` "Common edits" section for the exact
  model). A schema change lands with its version bump in the same commit, never separately.
- **LLM prompt templates** (`cfm/llm/prompts/`, once they exist): each template file carries its own
  version constant, bumped whenever a wording change could plausibly change model output — mirrors
  `prompts/perf_analysis.tmpl`'s `PERF_ANALYSIS_TEMPLATE_VERSION` line-comment convention exactly.
- **Automated drift check**: build a `tests/doc_version_check.sh`-equivalent alongside M0/M1 (not
  deferred indefinitely) that greps for `schema/cfm_schema.sql`'s `schema_meta` seed value and every
  prompt template's version constant, and fails if a doc (`doc/DESIGN.md` §7's embedded schema
  excerpt, or a future `doc/PROMPT_INDEX.md`) disagrees with the real file. `doc/DESIGN.md`'s §7 SQL
  excerpt has already drifted out of sync with `schema/cfm_schema.sql` once by hand during design —
  exactly the class of bug this check exists to catch once there's code to run it from.

## Enforced rules (non-negotiable)

- **Never commit SPEC-licensed content to this repo.** No SPEC CPU2026 source, benchmark
  inputs/workloads, or proprietary result files ever land in git history here — only generated
  artifacts we own outright (rendered configs, flag lists, reports, catalog/schema files).
- **No trial's performance number counts without a clean `runcpu --action=validate` pass on that
  exact trial.** No exceptions for flags that "should obviously be safe" — this is `doc/DESIGN.md`
  §11's correctness gate, promoted here so it survives even if DESIGN.md's rationale section is
  trimmed later.
- **Mining jobs assume exclusive machine access.** Perf counters and SPEC's own run discipline both
  want the box to itself (`doc/DESIGN.md` §11, §5) — never launch a mining run on a shared/multi-user
  host without explicit confirmation first, and never launch a second `cfm measure`/`cfm mine`
  invocation while one is already running on this host (`cfm/lock.py` now enforces this mechanically
  and will refuse the second one — see Non-obvious traps below for why it was added).
- **Maintain the "Non-obvious traps" log below.** Same discipline as wspy's
  `doc/INVESTIGATION_ARCHIVE.md` "Non-obvious implementation traps" section — a real gotcha found
  during implementation gets written down here, flagged as required reading before touching related
  code again, not left to be rediscovered.

## Non-obvious traps

- **Resolved 2026-08-09: SPEC's `.rsf` ratio field, confirmed against a real run — field name was right,
  two structural assumptions weren't.** (See the 2026-08-21 `basepeak` entry below for a critical
  caveat on this same verification run: the *parsing* findings here remain correct, but the specific
  numbers quoted may have come from a base-tuning build, not the peak+LTO one this run intended.) A
  real `--action=validate --iterations 3` run of
  `706.stockfish_r` (`gcc_O3` peak, `-O3 -march=native -flto`, 14m25s wall-clock) confirmed `ratio` is
  the correct field name (formula checks out exactly: `ratio == copies * reference / reported_time`,
  `32 * 1260 / 315.907284 == 127.632384`) — but two things the original guess got wrong meant `ratio`
  came back `None` anyway until both were fixed:
  1. **No non-iteration-indexed rollup field exists.** Every field lives under
     `spec.cpu2026.results.<bench>.<tune>.<NNN>.<field>` (`NNN` = zero-padded iteration index, one
     block per `--iterations` run) — never a bare `spec.cpu2026.results.<bench>.<tune>.ratio`. Original
     code stripped the `<bench>.<tune>.` prefix and looked for an exact `"ratio"` key, which could never
     match a scoped key like `"000.ratio"`. Fixed by collecting every `NNN.ratio` value across
     iterations and reporting the **median** (`cfm/workloads/spec_cpu2026.py`'s `_iteration_values()`)
     — deliberately not SPEC's own "reportable run" selection rule, which this project doesn't need to
     replicate; just an outlier-robust aggregate for a mining trial's number.
  2. **`.rsf` uses `"key: value"` (colon-space), not `"key=value"`.** `util.parse_kv_lines()`'s default
     separator is `"="` (correct for `wspy-archetype`'s own trace-output format, which really is
     `=`-separated — confirmed the same session) but wrong for `.rsf`. The hand-written unit-test
     fixtures used `"="` too, so they passed against the *same wrong assumption* this bug depended on —
     they were only caught by testing against `tests/fixtures/706.stockfish_r.peak.sample.rsf`, a real
     captured excerpt, not another hand-written guess. **Lesson for next time this class of bug shows
     up**: a hand-rolled fixture that encodes the same assumption as the code it's testing proves
     nothing; prefer a fixture copied from real captured output whenever one is available cheaply.
- **A bare `subprocess.run()` does not get SPEC's `shrc`-exported environment.** `runcpu` needs
  `PATH`/`PERL5LIB`/etc. that `$SPEC/shrc` exports; wspy's own `workload/cpu2017/run_test.sh` gets
  this for free by sourcing `shrc` once into its own long-lived shell before calling anything else.
  `cfm/workloads/spec_cpu2026.py` doesn't have that luxury (Python subprocess calls don't inherit a
  sourced-but-not-exported shell function's environment), so every `runcpu` invocation is individually
  wrapped as `bash -c 'cd $SPECDIR && source shrc && ulimit -s unlimited && exec runcpu ...'` — don't
  "simplify" this back to a bare `subprocess.run(["runcpu", ...])`, it will fail to find `runcpu` (and
  worse, may silently find a *different* stale `runcpu` on `PATH`) without the sourced environment.
- **`wspy-run`'s run-directory `manifest.json` and a per-pass `run.manifest.json` are two different,
  incompatible schemas.** The former (`layout_version`) is `wspy-run`'s own directory index, listing
  each pass and *its* manifest filename via `passes[].manifest`; the latter is the real wspy manifest
  `wspy-validate` understands. An earlier version of `_validate()` globbed `*manifest*.json` and fed
  both to `wspy-validate`, which always reported `FAIL` on the run-level one (`no schema_version field
  -- doesn't look like a wspy manifest`) and made every run look unvalidated regardless of the actual
  counter collection's health. Fixed by reading `manifest.json`'s own `passes[].manifest` list instead
  of globbing — caught by `tests/test_wspy_interface.py`, a real contract test against the built
  submodule, not by inspection. See `doc/ARTIFACT_CONTRACT.md`'s "Unified output layout" in `vendor/wspy`.
- **`wspy` doesn't create `--run-index`'s (or `--manifest`'s) parent directory.** It just prints
  `warning: unable to open run index file: <path>` to stderr and silently drops the record — no
  nonzero exit, no obvious failure at the call site. The actual symptom shows up two steps downstream:
  `wspy-store` reports `0 record(s)` ingested, and `wspy-archetype --run <host:id>` reports "no run
  found," neither of which mentions the real cause. `characterize()` now `mkdir -p`s both
  `run_index_path.parent` and `store_db.parent` (sqlite3 has the identical behavior) before invoking
  `wspy-run`.
- **`wspy-run --run-id` names the output *directory*, not the run identity `wspy-store`/`wspy-archetype`
  key on.** Each underlying `wspy` process (one per profile "pass") generates its own, unrelated
  `run_id` (`<start-time-to-millisecond>-<pid>`, `doc/ARTIFACT_CONTRACT.md`) and writes *that* to
  `--run-index` — not the `--run-id` string `wspy-run` was called with. `characterize()` originally
  built `wspy_run_ref` from the caller-supplied `run_id` directly, which meant `wspy-archetype --run
  <hostname>:<run_id>` could never find anything (`wspy-archetype: no run found for ...`) even on a
  perfectly healthy run. Fixed via `_resolve_run_identity()`, which diffs the run-index file's line
  count before/after the `wspy-run` call and reads the real `(hostname, run_id)` back off the
  newly-appended record — falling through to `_resolve_multi_pass_identity()` (M1, see the next entry)
  if a multi-pass profile appended more than one new line, rather than guessing.
- **Resolved (M1): a multi-pass profile's "obviously right" pass for archetype data was wrong —
  confirmed live, not by inspection.** `deep-cpu` launches 3 separate `wspy` processes per invocation
  (`systemtime`, `counters`, `amdtopdown` — one `wspy-run --list` entry, three real processes). The
  natural first guess for "which one feeds `wspy-archetype`'s `resource_dominance` scoring" is
  `counters` — `wspy-run --help` literally describes it as "used for topdown characterization," and
  it's the pass covering `topdown2`/`cache2`/`cache3`/`memory`/`float`/`topdown-frontend`/
  `topdown-optlb`. **That guess is wrong**: `counters` runs via wspy's native `--passes=` multipass
  execution with no `--csv` (human-readable output only, matching the `wspy-store`-only-parses-CSV
  trap two entries below), so its own `wspy-archetype --run` scorecard comes back
  `resource_dominance=unknown, confidence=insufficient-data` even though real topdown data was
  measured. It's the plain, non-multiplexed `amdtopdown` pass (`--csv --counters=topdown`) whose
  scorecard is actually populated (`resource_dominance=memory-bound`, `resource_dominance_pct=89.80`
  in a live confirming run against a toy workload). Correlating "pass name" (only in the run-level
  `manifest.json`'s `passes[]` list) to "run_id" (only in the run-index) isn't direct — neither file
  carries the other's identifier — but both independently record the same millisecond-precision
  ISO-8601 `start_time`/`timing.start_time`, confirmed byte-for-byte as an exact join key. Implemented
  in `cfm/instrumentation/wspy.py`'s `_ARCHETYPE_PASS_NAME` map (`{"deep-cpu": "amdtopdown"}`, only
  the one profile M1 actually uses) plus `_resolve_multi_pass_identity()`; any other multi-pass
  profile (`deep-cpu-intel`, `deep-gpu`, `zen4plus-deep`, a comma-composed profile list) still raises
  rather than guessing. **Lesson for next time**: a tool's own docs describing what a pass is "used
  for" describe its human-readable narrative role, not necessarily which pass a *different* downstream
  tool's machine-readable classification actually reads from — check the real scorecard per pass, not
  the profile description, before wiring a new multi-pass profile in here.
- **`wspy-store` only parses metric *values* out of CSV output — human-readable text enriches the
  manifest fields but carries zero `run_features`.** Passing `--counters=topdown` without `--csv`
  still measures and reports the data (visible in the human-readable printout), but
  `wspy-store`'s own summary line says `0 metric-set(s) ingested, 1 skipped`, and every
  `run_features` row lands `coverage=unavailable` — so `wspy-archetype` correctly, silently reports
  `resource_dominance=unknown` even though the counters were genuinely measured. Not a cfm bug once
  understood (`quick`, cfm's own screening-tier profile, is deliberately non-CSV and IPC/system-only —
  see `doc/DESIGN.md` §6 Phase 3, it isn't meant to characterize anything), but a real trap for hand-
  rolled `wspy` invocations (as in `tests/test_wspy_interface.py`'s direct-CLI contract test) or any
  future profile addition that wants `resource_dominance` populated: it must include `--csv`.
- **A toy C workload with no observable result gets its entire loop dead-code-eliminated at `-O2`.**
  `tests/test_wspy_interface.py`'s first toy binary (`return (int)(a & 0)`, discarding the loop's only
  effect) ran in `elapsed 0.002` — gcc had removed the loop entirely, so every topdown-dependent
  assertion downstream was silently measuring process-startup noise, not real counter data. Fixed by
  `printf`-ing the accumulated value, same as wspy's own toy suite in `doc/NEW_WORKLOAD_COOKBOOK.md`
  already does for exactly this reason. Worth remembering for any future hand-written toy/benchmark
  workload, not just this one.
- **SQLite's (standard SQL's) `UNIQUE` constraint never treats two `NULL`s as conflicting --
  `INSERT ... ON CONFLICT(...)` silently stops upserting once a scoping column can be `NULL`.**
  `cfm.db`'s `knowledge` table (§7/§8) is scoped `UNIQUE(cluster_key, compiler, compiler_version,
  target_arch, flag)`, and both `compiler_version`/`target_arch` are nullable columns (a host/GCC
  detection that hasn't run yet, or a caller that hasn't wired it through). `db.py`'s first
  `upsert_knowledge()` used `INSERT ... ON CONFLICT(...) DO UPDATE` — works fine once every scoping
  column is non-`NULL`, but with `compiler_version`/`target_arch` both `NULL` (a real M1 call shape:
  no host/GCC detection wired in yet), SQLite's own unique index never considers two `NULL`-valued
  rows a conflict, so `ON CONFLICT` never fires and every call silently `INSERT`s a fresh row instead
  of accumulating into the existing one — no error, just quietly wrong `n_trials`/`mean_delta_pct`
  from the second call onward. Fixed by looking the existing row up first with SQL `IS` (which *is*
  `NULL`-safe, unlike `=`) and updating it **by id** instead of relying on `ON CONFLICT` at all. Caught
  by `test_upsert_knowledge_null_compiler_version_and_target_arch_still_upserts`, not by inspection --
  worth remembering for any future `UNIQUE`-scoped upsert where one of the scoping columns can be
  `NULL`, not just this table.
- **Resolved 2026-08-18: wspy#270's watch item — `wspy-testpoint`'s "wrong pass" bug is fixed
  upstream, confirmed by the pin bump.** The watch item below (originally filed against PR #194) asked
  to confirm live, before wiring in `wspy-testpoint aggregate --csv` for M2.5, whether
  `collect_archetype_scorecards()`'s `"counters"`-name preference would hit the same empty-CSV trap as
  the `deep-cpu`/`amdtopdown` entry above. It would have — but wspy's own PR #271 (`joblib.py:
  pick_counters_pass_id() prefers a pass with real run_features data`, closing wspy#270) fixed exactly
  this, citing the identical number this project's own trap entry does (`resource_dominance=
  memory-bound` at 89.80% on the real `amdtopdown` pass vs. `unknown`/`insufficient-data` on the
  empty-CSV `counters` pass for the same collection), and PR #273 refined the tie-break to the
  *richest* pass by measured-row count rather than just "first with any data." Both fixes reach
  `wspy-testpoint`'s `collect_archetype_scorecards()`, not just the web UI's own archetype badge.
  `vendor/wspy` was bumped past both (`1c192a7` → `3839815`, `feature/bump-wspy-pin-archetype-axes`);
  `tests/test_wspy_interface.py`'s live `deep-cpu` contract test
  (`test_characterize_succeeds_on_deep_cpu_with_a_populated_scorecard`) still passes against the new
  build, confirming cfm's own direct `wspy-archetype --run` path (`_resolve_multi_pass_identity()`
  above) is unaffected — cfm doesn't call `wspy-testpoint` yet, so the `collect_archetype_scorecards()`
  half of this is confirmed by upstream's own commit evidence and test suite (`testpoint_smoke.sh`),
  not yet independently exercised by a cfm-side test; that's real verification for M2.5 item 2 to pick
  up once `wspy-testpoint aggregate --csv` actually gets wired in here, not before.
- **Superseded by the same bump: several M2.5-item-1 signature axes now ship natively in
  `wspy-archetype` instead of needing cfm-side computation.** The same 113-commit range (past
  `1c192a7`) that closed wspy#270 also closed [wspy#227](https://github.com/mvermeulen/wspy/issues/227)
  — `vectorization_density` (from `float_pct`, PR #269) with low/moderate/high thresholds fit against
  the CPU2026 reference-matrix corpus (147 runs, 3 machines), not a cfm-side single-host guess — plus
  `allocation_pressure` (from `fault_rate`, PR #268) and `frontend_latency_pct`/`frontend_bandwidth_pct`/
  `on_cpu`/`core_utilization` (PRs #266/#267/#272) as further native `run_features`/scorecard axes.
  `doc/DESIGN.md` §14's M2.5 item 1 and §15's wspy#227 entry described cfm computing these itself
  (a `wspy-summary --metric float` shell-out, explicitly labeled uncalibrated) — that plan predates
  this bump and needs updating to read the axes directly off `wspy-archetype`'s scorecard instead.
- **Resolved 2026-08-19: `vectorization_density`/`allocation_pressure`/`core_utilization` read
  `"unknown"` under cfm's own `deep-cpu` profile through a three-issue upstream chain
  (wspy#274 → #275 → #276) — now fixed, confirmed live, pin bumped past all three
  (`3839815` → `bc65f57`).** Timeline, in case this class of "pass fixed upstream, pin bump still
  blocked" recurs:
  1. **wspy#274** (root cause, filed 2026-08-18): `profiles/deep-cpu.conf`'s `counters` pass *does*
     include `float`/`fault_rate`'s source counter groups in its `--passes=...` sweep, but ran with no
     `--csv`, so `wspy-store` never ingested it into `run_features` regardless of which pass
     `wspy-archetype` read from — neither of `deep-cpu`'s other two passes (`systemtime`, `amdtopdown`)
     collects `float`/`fault_rate` either, so there was no `deep-cpu` pass with real data for these axes
     at all.
  2. **wspy#275** closed #274 (adds `--csv` to the `counters` pass), confirmed live to do exactly that —
     but turning `--csv` on for that pass also made `wspy-validate` run its per-column sanity check
     against it for the first time, surfacing a new, previously-latent bug:
  3. **wspy#276** (filed 2026-08-19): `topdown.c`'s `print_l3cache()` divides `l3_miss / l3_access *
     100.0` with no zero-guard; on this host `l3_lookup_state.*` counters are unavailable
     (`/sys/devices/amd_l3/type not found`), so both are `0` and the CSV `l3miss` column came out
     `-nan%`, failing the whole `counters` manifest (`wspy-validate` correctly rejecting a non-finite
     CSV value) even though the other 57/57 counters in the same pass measured fine. Caught by
     `tests/test_wspy_interface.py::test_characterize_succeeds_on_deep_cpu_with_a_populated_scorecard`
     going from pass to fail (`signature.validated` False where it was True) on a trial pin bump to
     `aaf4392` (past #275) — real bump-time signal per the "Bumping the pin" discipline above, not a
     flaky retry. `feature/bump-wspy-pin-text-out-csv-fix` (PR #14) was left open, unmerged, blocked on
     this.
  4. wspy#276 closed same-day (PR #277: a shared `safe_div()` helper applied to every `topdown.c`
     miss/access-style division with the same unguarded shape, not just `print_l3cache()`, plus a
     regression test). Bumped the pin past it (`bc65f57`); `test_characterize_succeeds_...` passes
     again, and — the actual payoff — **`_ARCHETYPE_PASS_NAME["deep-cpu"]` now points at `"counters"`
     instead of `"amdtopdown"`** (`cfm/instrumentation/wspy.py`; the earlier `"amdtopdown"` choice was
     only ever a workaround for `"counters"` having no usable CSV — see the wspy#270-superseded entry
     below). Confirmed live: querying `wspy-archetype` on `"counters"`'s own run_id yields
     `vectorization_density=low, allocation_pressure=low, core_utilization=low, confidence=high` on a
     toy scalar workload (vs. `unknown`/`unknown`/`unknown`/`low` from `"amdtopdown"`), with
     `resource_dominance` itself agreeing between the two passes (`memory-bound`, ~86.6%) — `"counters"`
     is strictly the richer pass now that it validates. `config/gcc_flag_catalog.seed.json`'s
     `vectorization-density-high`-gated entries (`-mprefer-vector-width=256/512`) are now actually
     *reachable* from a real `deep-cpu` trial, not just correctly keyed. **PR #14 merged (`72065b6`,
     2026-08-19)** with this fix and the resulting doc updates.
- **2026-08-20: two concurrent `cfm mine` invocations crashed the host — SPEC's `lock.CPU2026` is not a
  mutex, and nothing in `cfm` itself stopped a second invocation from starting.** Two `cfm mine
  706.stockfish_r` runs were launched ~13 seconds apart (`cfm.db` experiments 3 and 4, `started_at`
  `06:57:45Z`/`06:57:58Z`). Both reached SPECrate's build+run fan-out around the same time — SPECrate
  methodology runs many parallel copies of the benchmark binary (one per core-ish; `stockfish_base.`
  measured 1.5-1.7GB RSS each here) — and the two runs' copies together exceeded the host's 91GB RAM.
  `journalctl -b -1 -k` showed the OOM-killer invoked repeatedly for about 90 seconds, eventually
  killing `systemd-journald` itself, consistent with the box becoming unresponsive enough to need a
  hard reboot. `/home/mev/cpu2026/result/lock.CPU2026` looked like it might be a run mutex but is just
  a run-ID counter (`cat` returns a bare integer, e.g. `092`) — it never blocked the second `runcpu`
  invocation from starting. After reboot, `cfm.db`'s experiments 3/4 (and two older orphans from
  2026-08-09) were left permanently `status='running'` with no `finished_at` — `cli.py`'s `mine`
  handler only calls `db.finish_experiment()` *after* the whole try block succeeds, so any hard failure
  (crash, or even a plain `RuntimeError` from inside the phases) leaves the row stuck; had to fix up by
  hand with `db.finish_experiment(conn, experiment_id, status="failed")` after the fact. **Fixed via
  `cfm/lock.py`**:
  a host-wide `fcntl.flock()`-based lock, held for the duration of any `cfm measure`/`cfm mine`
  invocation, refusing (never queueing) a second concurrent one — deliberately not a hand-rolled PID
  file with a staleness check, because the kernel releases an `flock` automatically when the holding
  process's fd closes for *any* reason (normal exit, exception, or being OOM-killed), so a crashed job's
  lock needs no manual cleanup — the exact failure mode this incident hit. Default lock path is
  `<spec_dir>/.cfm-mining.lock` (host-wide, alongside the SPEC install, not repo-relative — see
  `cfm/config.py`'s `lock_file` field), overridable via `--lock-file`/`CFM_LOCK_FILE` same as every
  other `CfmConfig` path. doc/DESIGN.md §11 previously stated "this project adds no new
  concurrency-control code" for exactly this class of thing — that line is now corrected there.
  **Resolved 2026-08-20 (same day, follow-up fix): the stuck-at-`running` bookkeeping gap itself.**
  `cfm/agents/spec_agent.py`'s `run_one_trial()` now wraps its body (after `experiment_id` is known) in
  a `try/except Exception` that calls `db.finish_experiment(conn, experiment_id, status="failed")`
  before re-raising — every orchestrator phase (screen/confirm/combine) funnels through this one
  function with no per-candidate catch of its own, so an unhandled exception from *any* of them was
  always going to abort the whole `cfm mine` run regardless; this just makes sure `cfm.db` records that
  instead of leaving the row stuck. One case doesn't route through `run_one_trial`'s own try/except,
  though: `orchestrator.run_baseline()`'s "every calibration repetition returned no usable ratio" check
  runs *after* those calls all returned normally (no exception, just no ratio), so it has its own
  matching `finish_experiment(..., status="failed")` immediately before its `raise RuntimeError(...)`.
  Covered by `tests/test_agents_spec_agent.py::test_run_one_trial_marks_experiment_failed_on_unexpected_exception`
  and an assertion added to `tests/test_orchestrator.py::test_run_baseline_raises_when_every_repetition_fails_to_build`.
- **2026-08-20: `mvermeulen.org/workload`'s WordPress REST API serves published pages fully
  anonymously — confirmed live, not assumed — which is what made `cfm/reference_matrix.py` (M2.5 item
  2's deferred half) possible without any credentials on the mining host at all.** `vendor/wspy`'s own
  `web/wp_client.py` always sends a Basic-Auth header (from `~/.config/wspy/publish.json`'s
  `wp_cfg`), so it was easy to assume reading needs the same credentials writing does. Tested directly
  against the real site instead: a plain unauthenticated `GET
  /wp-json/wp/v2/pages?slug=cpu2026` returns real published-page data (`200`, real `id`/`slug`/
  `parent`/`link` fields), and even a deliberately garbage `Authorization: Basic Og==` header (empty
  `:`-only credentials) still returns `200` with real data — WordPress just serves published content
  to anonymous GETs regardless, standard REST API behavior most hosts don't turn off. Two follow-on
  findings from the same investigation:
  1. **`content.raw` needs `context=edit` (auth); `content.rendered` doesn't, and carries the exact
     same `<pre class="wp-block-preformatted">` block text.** `wp_client.fetch_page_raw_content()`
     always requests `context=edit` (needed for its own drift-detection use case, comparing against
     exactly what's stored) — `cfm/reference_matrix.py`'s own `_fetch_rendered_content()` deliberately
     doesn't reuse that function, requesting plain `.rendered` instead, confirmed live to contain the
     identical counters.txt text (it's literally what's shown on the public page).
  2. **The reference-matrix corpus is `mvermeulen.org/**workload**`, a separate WordPress instance
     from `mvermeulen.org` itself** (a subdirectory multisite install, its own `wp-json` root at
     `mvermeulen.org/workload/wp-json/`) — querying the bare `mvermeulen.org/wp-json/...` returns 200
     with real but *unrelated* data (a personal blog/bike-trips site), which looks like a working
     integration until the returned pages never match anything cpu2026-shaped. Caught by checking a
     plain page-listing response's own `link` header, which named the correct subdirectory root
     directly.
  Also confirmed live: `cfm/orchestrator.py`'s `_characterize_baseline()` recovers a real
  `resource_dominance` (`memory-bound`) for `706.stockfish_r` from a completely different real machine
  (`amd-370-64gb`) with zero local setup on this mining host — agreeing with this host's own earlier
  local characterization of the same benchmark. `vectorization_density`/`allocation_pressure` came
  back `unknown` from this path at first (not a cfm bug — `vendor/wspy`'s `web/counter_text.py` wasn't
  yet name-aligned for `float_pct`/`fault_rate` the way it was for the topdown axes; filed upstream as
  [wspy#278](https://github.com/mvermeulen/wspy/issues/278)) — degraded safely regardless, since
  `_filter_implausible_candidates()` never excludes a candidate on unknown/absent signal data.
  **Resolved same day**: wspy#278 closed via #279 (`float_pct`)/#280 (`fault_rate`), pin bumped past it
  (`bc65f57`→`247a6dd`, no C rebuild needed — both fixes are pure-Python). Live-verified the actual
  payoff, not just that the issue closed: `fetch_shape()` now recovers real
  `vectorization_density="moderate"`/`allocation_pressure="high"` from `amd-370-64gb` — and those
  values **exactly match** this host's own local `deep-cpu` characterization of the same benchmark from
  the same day's real mining run (experiment 6), independent confirmation the whole recovery chain
  (HTML fetch → `counters.txt` parsing → `wspy-archetype --run-guest` scoring) is actually correct, not
  merely internally consistent with itself.
- **Resolved 2026-08-21: `generate_config()`'s per-trial `basepeak = no` override was silently ignored
  by SPEC since this project's very first commit — every real trial ever run, M0 through four full
  `cfm mine` runs, actually built and measured the fixed *base*-tuning binary (`-g -O3 -march=native`,
  `gcc_O3.cfg`'s own suite-wide default), never whichever candidate flags `cfm` thought it was testing.**
  Surfaced while scoping real PGO/FDO support (the user's own instinct — "want to work this through
  before we try cpython again... otherwise we aren't really looking at the other benchmarks" — turned
  out to be far more literal than either of us expected). `generate_config()` rendered:
  ```
  {bench}: basepeak = no
  {bench}=peak:
     OPTIMIZE = <candidate flags>
  ```
  — `basepeak = no` as a separate, *unscoped* line before the `{bench}=peak:` block. This looks
  correct (search "706.stockfish_r=peak:" in `Docs/config.html`, the exact example this was modeled
  on) but `Docs/config.txt`'s own `basepeak` entry has a warning easy to read past: *"this works only
  if the basepeak option is placed in the header section [or, per its own worked example, scoped
  per-benchmark-and-tune as `997.noisy=peak: basepeak=yes`]. Put it anywhere else, spend more time
  indoors."* An unscoped `{bench}: basepeak = no` is exactly "anywhere else" — SPEC silently keeps the
  suite-wide `default: basepeak = yes` (`gcc_O3.cfg`'s own shipped default) in effect regardless, so
  peak tuning transparently reuses/rebuilds the *base* binary every time.
  **Confirmed live, reproduced twice, root-caused, and fixed** — not by inspection: a real
  `runcpu --action=build` with `cfm`'s exact unscoped shape built `782.lbm_r` and logged `"Building
  782.lbm_r peak gcc_O3: (build_base_gcc_O3.0000)"` / `"Build successes for fprate: 782.lbm_r(base)"`
  (note "peak" only in the human-readable label — the actual directory name and success line both say
  `base`) with `OPTIMIZE="-g -O3 -march=native"` in the real compile/link command lines, completely
  ignoring the candidate flags requested. The identical config with `basepeak = no` moved *inside* the
  `{bench}=peak:` block built `build_peak_gcc_O3.0000` for real, with the requested flags genuinely
  reaching the compile/link lines. Fix: move `basepeak = no` inside the section. Verified again through
  `cfm`'s own real (now-fixed) `generate_config()`/`build()` code path, not just the hand-written
  diagnostic config, before considering this closed.
  **Blast radius**: every trial recorded before this fix — M0's original "shipped and verified" run,
  and all four `doc/mining_results.*.md` write-ups (two `706.stockfish_r` runs, `782.lbm_r`,
  `714.cpython_r`) — measured the *same binary* regardless of which candidate flag was nominally under
  test. Every "screening ratio"/"confirmation delta"/"accept-reject verdict" in those docs reflects
  pure run-to-run noise between repeated builds of an *identical* program, not any real flag effect;
  every `knowledge` table row those runs produced was upserted from the same non-signal and has been
  cleared (`DELETE FROM knowledge;`, 13 contaminated rows). Silver lining, not spin: since every trial
  in an affected run measured the identical binary, the *timing/environmental* findings in
  `doc/mining_results.782.lbm_r.2026-08-21.md` (the ~7.8-hour monotonic drift) and
  `doc/mining_results.714.cpython_r.2026-08-21.md` (the step-shaped noise) are now known for certain to
  be pure host/environmental noise, unconfounded by any real flag difference — if anything a *cleaner*
  characterization of this host's run-to-run variance than originally realized, even though every
  per-flag conclusion drawn from the same data is void. `_filter_implausible_candidates()` (Phase 2)
  and the reference-matrix characterization work (`cfm/reference_matrix.py`) are both unaffected —
  neither touches `generate_config()`'s peak-override rendering at all.
  **Lesson for next time**: a unit test asserting the exact *unscoped* line as the "correct" rendered
  shape (`tests/test_workloads_spec_cpu2026.py`'s original assertion) passed throughout, because it only
  checked substring presence, never SPEC's own interpretation of the config — exactly the "a hand-rolled
  fixture encodes the same assumption as the code it's testing proves nothing" lesson from the `.rsf`
  entry above, recurring in a new shape: this time the fixture wasn't hand-written data but a
  hand-written *assertion* about correct-looking-but-untested config syntax. Fixed test now asserts
  `basepeak`'s *position* relative to the section header, not just its presence, and a real re-run
  through `runcpu --action=build` is what actually caught this, not any unit test.
- **2026-08-21: ad hoc real-SPEC verification via a direct `run_one_trial()` call bypasses
  `cfm/lock.py` entirely — nearly caused a repeat of the 2026-08-20 OOM incident, self-inflicted this
  time.** While independently re-verifying the basepeak fix (previous entry) against the real pipeline,
  a `python3 -c "run_one_trial(...)"` one-liner was used instead of `cfm measure`/`cfm mine` — the host
  lock is acquired inside `cli.py`'s command handlers, not inside `run_one_trial()`/the orchestrator
  functions themselves, so calling them directly, as any ad hoc script or future debugging session
  might, holds no lock at all. A first such call was killed by a `timeout 300` wrapper that expired
  before a slow (~21 min) `782.lbm_r` trial finished — `timeout` signals only its immediate child
  (`python3`), not the grandchild `runcpu`/`specinvoke`/benchmark-copy process tree underneath it
  (`bash -c '... exec runcpu ...'`'s own `exec` replaces bash with runcpu in place, but the *further*
  children `runcpu` itself forks are unaffected by a signal sent to a process two generations up), so
  the real SPECrate copies kept running, orphaned, after the wrapper exited. A second, immediately-
  following verification call then launched a *second* full set of copies on top of the still-running
  first set — real memory: 91Gi/91Gi used, 7.7Gi/8Gi swap, load average 59, and the kernel OOM-killer
  did fire (confirmed via `dmesg`, four `lbm_r_peak.gcc_` processes killed) before both process trees
  were found and killed by hand (`pkill -9 -f lbm_r_peak` and matching `runcpu`/`specinvoke`/config-name
  patterns). Unlike the 2026-08-20 incident this time the kill list stayed contained to the benchmark
  processes themselves (nothing suite-critical like `systemd-journald` was hit) and the host didn't
  need a hard reboot to recover — confirmed live via `free`/`ps` immediately after — but a reboot was
  still done anyway before the next real run, for certainty rather than because anything specific was
  still known-broken. **Lesson**: `cfm/lock.py`'s protection is real but scoped to the CLI entry
  points (`cli.py`'s `measure`/`mine` handlers) — any direct call into `run_one_trial()`,
  `orchestrator.run_baseline()`, or similar for ad hoc verification/debugging against the real SPEC
  install needs its own manual exclusivity discipline (confirm nothing else is running first, same as
  the rule for `cfm measure`/`cfm mine` themselves) since the lock provides none of its own. Also
  motivated two small, low-risk additions to `run_one_trial()` itself, done the same day: an
  independent post-build compiled-flags audit (`-frecord-gcc-switches` + reading the binary's own
  `.GCC.command.line` section back, since trusting `runcpu`'s own "Build successes" report alone is
  exactly what let the basepeak bug hide undetected for so long) and a per-trial `cpu_temp` record
  (parsed from data `wspy`'s `--system` flag — on by default for every `quick`-profile trial cfm
  already runs — was already collecting and printing, just never read by anything before now) to make
  a future "why did this run's later trials look different" question answerable from `cfm.db` alone,
  without needing to actively gate or wait on thermal state mid-run (a real idea, floated the same
  session, but deliberately not implemented yet — no calibrated threshold/timeout exists to tune an
  active gate against, and adding new blocking logic to an unattended overnight run before one does is
  a real risk, not a free improvement).
- **Resolved 2026-08-22: the "18x slowdown" mystery — screening/confirmation candidates were tested in
  total isolation from the baseline's own `-O3`, not layered on top of it. A genuine `-O0`-vs-`-O3`
  comparison, not a hardware problem.** Surfaced the morning after the basepeak fix (previous entry),
  during the first real, focused post-fix mining run: a screening trial's ratio crashed from
  baseline's ~95-102 to ~7, and its wall-clock exploded from ~7 minutes to ~90+ minutes. Several real
  hypotheses were chased and each was genuinely ruled out with live evidence before finding the actual
  cause — worth recording the sequence, since each dead end was a reasonable thing to check, not a
  wasted detour:
  1. **Power profile** (`powerprofilesctl` showed `"balanced"`, not `"performance"`) — plausible at
     first (a power-constrained mobile/APU chip), but the user's own prior experience running fine on
     `"balanced"` was the right pushback, and a fresh isolated trial afterward under `"performance"`
     mode didn't cleanly separate the two anyway.
  2. **Simple clock-frequency throttling** — directly falsified by the numbers: this chip's sustained
     frequency range under full load tops out around 3-8x slower at the extreme low end, nowhere near
     the observed ~13-18x. Real thermal throttling *cannot* be the sole mechanism for a gap this large.
  3. **Swap thrashing / memory pressure** — ruled out via real historical `sar` data (`sysstat`'s
     10-minute samples): 0% swap used and a flat ~58% memory utilization for the entire window,
     including the slow trials.
  4. **A cold/slow build** — ruled out by reading the actual SPEC log: `"Up to date 706.stockfish_r
     peak gcc_O3"` — the binary was cached, not recompiled; 100% of the ~90-minute anomaly was in the
     *run* phase alone.
  **Actual root cause**, found by directly inspecting the compiled binary's own audit trail (the
  previous entry's `-frecord-gcc-switches` addition) rather than the environment: `cfm/orchestrator.py`
  passed `flags=[candidate.flag]` to `run_one_trial()`/`_confirm_flagset()` in `screen_candidates()`,
  `confirm_candidates()`, and the pair-tournament half of `greedy_combine()` — the candidate flag
  *alone*, never combined with `baseline.flags`. A live audit hypothesis for the slow trial read
  `"compiled-flags audit -- confirmed compiled in: ['-fprefetch-loop-arrays']"` — no `-O3` anywhere.
  Stockfish's NNUE evaluation is extremely sensitive to both optimization level and vector instruction
  availability, so testing it at an effective `-O0` (no `-O` flag at all implies GCC's own default)
  produced exactly the ~13-18x regression observed — no hardware explanation needed. **This bug was
  completely masked by the basepeak bug until the moment that one was fixed**: before the fix, every
  trial silently rebuilt/reused the identical base-tuning binary regardless of what `flags` list was
  passed in, so a wrong `flags` list had zero observable effect. It only became visible the instant
  candidate flags started actually reaching the compiler for the first time in this project's history.
  **Could this have been caught sooner?** Yes — the compiled-flags audit already had the answer
  (baseline's own trial showed `confirmed compiled in: ['-O3']`; the broken trial's own row, sitting in
  the same `cfm.db`, never mentioned `-O3` at all) well before any of the thermal/power/swap
  investigation above started. The gap wasn't the audit's existence, it was that (a) nothing
  cross-referenced a trial's audit against baseline's own, and (b) the orchestrator's own unit tests
  encoded the identical wrong assumption the code had (`ScriptedBackends`' `ratio_sequences` fixtures
  were keyed by the bare candidate flag, e.g. `("-good",)`, matching the bug) — the third recurrence of
  the "a hand-rolled fixture encodes the same assumption as the code it's testing proves nothing" class
  of bug in this project's own history (the `.rsf` entry, the `basepeak` entry, now this).
  **Fix**: `screen_candidates()`/`confirm_candidates()`/`greedy_combine()`'s pair tournament now render
  `baseline.flags + [candidate.flag]` (or `+ sorted({a, b})` for a pair) -- matching the greedy walk's
  own cumulative step, which was already correct. `_confirm_flagset()`'s knowledge-table upsert
  (previously gated on `len(flags) == 1`, now never true for Phase 4 since `flags` always includes
  baseline's own) switched to gating on `phase == "confirmation"` instead, reading the actual candidate
  off `flags[-1]` rather than `flags[0]`. Every affected test's fixture updated to the corrected shape
  — including tests that were passing *for the wrong reason* (an exhausted/never-matched mock queue
  silently producing "no usable ratio," which happened to satisfy the same assertion a real accept/
  reject would have) — not just the ones that outright failed. Verified for real: the identical
  candidate that produced the broken audit now compiles with `-O3` genuinely present, confirmed via
  `audit_compiled_flags()` against a real build.
  **New generic safety net, motivated directly by "could this have been caught sooner"**: the audit
  (`_summarize_compiled_flags_audit()`) now unconditionally checks the compiled dump for *any* `-O`
  optimization level at all and emits a loud `⚠ WARNING` if none is found — regardless of what `flags`
  itself claimed to want, so a *future* caller making this same class of mistake surfaces it
  automatically in `cfm.db`, without requiring a human to notice by manually diffing two trials' audit
  rows against each other (which is what actually happened this time).
- **2026-08-22: real PGO support — SPEC's own native `PASS1_OPTIMIZE`/`PASS2_OPTIMIZE` mechanism, live-
  verified against `782.lbm_r` on this host, including the concurrency question this project needed a
  real answer to before trusting it.** Before writing any rendering code, checked SPEC's own
  `Docs/config.txt` sec. VI first rather than hand-rolling a generate→train→use flow: `runcpu` already
  drives the whole build-instrumented → train (automatically, using the benchmark's own SPEC-provided
  train workload) → rebuild-optimized sequence internally, given just two config lines
  (`PASS1_OPTIMIZE = -fprofile-generate`, `PASS2_OPTIMIZE = -fprofile-use`) — doc/DESIGN.md §15 records
  the decision to use this instead of reimplementing SPEC's own sequencing.
  **The concurrency question, answered with real evidence, not assumption**: SPECrate's own methodology
  runs many parallel copies of a benchmark for the real timed measurement, so a real worry going in was
  whether GCC's default `-fprofile-update=single` would let concurrent copies corrupt each other's
  `.gcda` counters during the FDO training step. Confirmed live it doesn't apply here: a real build
  against `782.lbm_r` logged `"Copy 0 of 782.lbm_r (peak train) run 1 finished"` — the FDO training step
  runs as a single serial copy, never fanned out across SPECrate's own `copies` parameter regardless of
  how many copies the real reference-size run uses (matching `Docs/config.txt` sec. VIII.C's own worked
  FDO example, which shows the identical `"Copy 0"` shape — confirmed against this host's own real
  install, not just trusted from the doc). `-fprofile-update=atomic` is still applied to the pass-1
  build anyway, as cheap insurance against risks not directly ruled out here (`parallel_test` being
  turned on, or a benchmark spawning threads independently of the `OMP_NUM_THREADS=1` SPEC forces for
  OpenMP specifically) rather than a fix for an observed corruption — see doc/DESIGN.md §15 for the full
  reasoning. `-fprofile-correction` is applied to the pass-2 build too, guarding against the real (not
  hypothetical) GCC PGO failure mode of profile-count inconsistencies.
  **Implementation**: `cfm/workloads/spec_cpu2026.py`'s `generate_config()` now renders the two-pass
  config whenever `-fprofile-use` is present in the caller's `flags` — no new parameter, same "flags is
  the trial's full logical identity" convention every other candidate already uses — stripping both PGO
  flags from the flat `OPTIMIZE` line (each belongs on exactly one pass, never both: they're each
  other's catalog `conflicts` entry for this reason) and emitting `PASS1_OPTIMIZE`/`PASS2_OPTIMIZE`
  instead. `cfm/compilers/gcc.py`'s `candidate_flags_for_signature()` now excludes `category == "pgo"`
  catalog entries from the ordinary per-flag candidate list entirely — neither flag is meaningful tested
  alone against a single OPTIMIZE line, exactly the mistake the now-retracted
  `doc/mining_results.714.cpython_r.2026-08-21.md` illustrates live.
  **Verified for real, not just via the config text**: the actual SPEC build log for the confirming
  `782.lbm_r` build shows pass 1 compiling with `-O3 -frecord-gcc-switches -fprofile-generate
  -fprofile-update=atomic`, the training run completing, pass 2 recompiling with `-O3
  -frecord-gcc-switches -fprofile-use -fprofile-correction`, and the final linked binary's own
  `.GCC.command.line` audit section (`audit_compiled_flags()`, same mechanism the basepeak trap taught
  this project to trust over `runcpu`'s own success report) showing `-fprofile-use -fprofile-correction`
  compiled in — never `-fprofile-generate`, confirming the pass-2 rebuild is genuinely what got linked,
  not a silently-reused pass-1 binary.
- **2026-08-22 (same day, follow-up): Phase 6 orchestrator wiring for the PGO slice above.**
  `cfm/orchestrator.py`'s new `run_pgo_multiplier()` calls the PASS1/PASS2 rendering above with Phase
  5's own winning flagset (`combination.winning_flags + [PGO_FLAG]`), reusing `_confirm_flagset()`'s
  existing measure/accept/reject/knowledge-upsert machinery with `phase="multiplier"` (the
  `trials.phase` schema CHECK already had this value, unused until now). A cheap plausibility check
  (`GccCompiler.pgo_topdown_signals()`, mirroring `_filter_implausible_candidates()`'s own "only a
  confident mismatch counts, absence of information never does" rule) skips the trial entirely — no
  ~2x-build-time cost spent — when baseline's characterized shape confidently contradicts every one of
  `-fprofile-use`'s own catalog `topdown_signals`. `cli.py`'s `mine` command gained `--skip-pgo` and
  reports `combination_winning_flags`/`combination_winning_ratio_mean` (Phase 5's own, always) alongside
  `winning_flags`/`winning_ratio_mean` (PGO's result when accepted, Phase 5's unchanged otherwise) plus
  `pgo_attempted`/`pgo_skip_reason`/`pgo_accepted`, so a mining run's JSON summary makes clear whether
  PGO ran, why it didn't if not, and whether it actually won.
  **Verification tier for this PR, deliberately**: the mocked-backend unit-test tier
  (`tests/test_orchestrator.py`'s accept/reject/skip-as-implausible/unknown-shape-not-excluded/
  knowledge-upsert cases, `tests/test_cli.py`'s wiring cases) — not a fresh real `cfm mine` run. The
  higher-risk piece (does the rendered PASS1/PASS2 config actually make SPEC do a genuine two-pass PGO
  build) was already real-verified in isolation by the previous entry; this PR only adds orchestration
  logic on top using machinery (`_confirm_flagset()`, the accept/reject bar, knowledge upserts) already
  real-verified by M1's own shipped run. A full real `cfm mine` run is still the natural next step to
  exercise Phase 6 for real end to end, not a gap specific to this PR.
- **Resolved 2026-08-23: the full real `cfm mine` run that entry called for happened, Phase 6 exercised
  for real for the first time — and produced this project's first genuine accepted win. A benign audit
  false-negative on `-flto` surfaced and was fixed along the way, not just noted.** `cfm mine
  714.cpython_r` (uncapped), picked deliberately: it's the one previously-mined benchmark whose baseline
  (`resource_dominance=frontend-bound`) actually clears `run_pgo_multiplier()`'s own plausibility check
  (`-fprofile-use`'s catalog `topdown_signals` are `["frontend-bound", "speculation-bound"]` — stockfish/
  lbm are both memory-bound, so PGO would be skipped outright for either). Real result: `-flto` accepted
  at Phase 4/5 (+8.00% vs. baseline), then real two-pass PGO accepted on top at Phase 6 (+31.16% vs. the
  `-flto`-including comparison), for **+41.65% overall vs. plain `-O3`** — matching CPython's own
  real-world PGO+LTO story (`--enable-optimizations`) for exactly the reason `frontend-bound` predicts
  (bytecode-dispatch's unpredictable indirect branches, poor icache locality). First accepted candidate
  of any kind in this project's mining history; first real exercise of Phase 6 outside mocks.
  **A real audit puzzle chased down before calling this clean, not waved off**: the PGO trials' own
  compiled-flags audit reported `-flto` as `"NOT FOUND in compiled binary"` — worth taking seriously
  given this project's basepeak history. Verified directly: the real SPEC build log shows `-flto`
  genuinely on every per-translation-unit compile line, plus `lto-wrapper: warning: using serial
  compilation of 51 LTRANS jobs` (real link-time optimization actually ran) — so the win itself was
  never in doubt. The audit's false negative has a real, understood cause: on an LTO build,
  `-frecord-gcc-switches`'s own recorded `.GCC.command.line` section captures GCC's **internal LTRANS
  re-invocation** of itself at final-link time (`readelf` on the real linked binary showed `"GNU GIMPLE
  15.2.0 ... -fltrans"`), not the original per-TU `-flto` flag — GCC's LTO backend transforms the
  recorded invocation at that stage, so a literal `"-flto"` substring check reports "missing" on *every*
  LTO build, correct or not. Same class of gap as `-march=native`/`-mtune=native` (GCC rewrites those
  before recording too) — `-flto` is now added to `cfm/agents/spec_agent.py`'s
  `_AUDIT_UNVERIFIABLE_LITERAL_FLAGS`, so a future LTO trial's audit reports "not independently
  checkable" instead of a misleading "NOT FOUND" that could wrongly suggest LTO was silently dropped.
  See `doc/mining_results.714.cpython_r.2026-08-23.md` for the full write-up.
- **2026-08-23: Phase 6's microarch multiplier — `cfm/hostinfo.py`, deliberately narrow scope, confirmed
  live.** doc/DESIGN.md §6 Phase 6 calls for "a small fixed set of `-march=`/`-mtune=` choices relevant to
  the *detected* host microarchitecture (reusing wspy's own `cpu_info.c` vendor/model detection rather
  than an open-ended search over every `-march` value GCC knows)" — `cfm/hostinfo.py`'s
  `detect_microarch_flags()` shells out to `vendor/wspy/cpu_info` (a real, always-built binary in the
  Makefile's own `all:` target, not a throwaway debug tool, confirmed by reading the Makefile directly)
  and parses its plain-text core listing.
  **Reading `vendor/wspy/cpu_info.h`'s own core-vendor enum directly surfaced a real scoping constraint
  before any code was written, not after**: wspy only distinguishes `CORE_AMD_ZEN5`/`CORE_AMD_ZEN5C` by
  generation — the bare `CORE_AMD_ZEN` bucket (printed as plain `"Zen"`) covers everything from Zen1
  through Zen4 with no way to tell which, and Intel's own buckets (`CORE_INTEL_ATOM`/`CORE_INTEL_CORE`)
  carry no generation info at all. Mapping the ambiguous `"Zen"` label to any specific `-march=znverN`
  would be exactly the kind of unverified guess this project's own discipline exists to avoid, so
  `_LABEL_TO_MARCH` only maps `Zen5`/`Zen5c` → `znver5` — the one case both confidently detectable *and*
  verifiable on this project's own real AMD Zen5 mining host — and degrades to "nothing detected" (skip,
  never a trial) for every other label, including the ambiguous bare `Zen` bucket, an unbuilt/missing
  `cpu_info`, a non-zero exit, or a genuinely mixed/hybrid host where the available cores disagree.
  **`run_microarch_multiplier()`** (`cfm/orchestrator.py`) mirrors `run_pgo_multiplier()`'s own shape:
  tries each detected flag independently (never combined with each other — `-march=X` already implies
  `-mtune=X` as GCC's own default, so pairing them would be redundant, not a distinct third choice),
  layered on top of whatever the *prior* Phase 6 stage left behind (duck-typed `combination` argument —
  accepts either Phase 5's own `CombinationResult` or `run_pgo_multiplier()`'s own `MultiplierResult`,
  both exposing `.winning_flags`/`.winning_ci` under the same names, letting `cli.py` chain PGO → microarch
  without either function needing to know about the other's return type). Skips entirely — no trial spent
  — when nothing was detected, or when the incoming winning set already carries an `-march=`/`-mtune=`
  flag (most likely `-march=native`, already tried via the ordinary ­Phase 2-5 per-flag path — adding a
  second, different microarch flag on top would conflict, not compound).
  **Verified live** (lower risk than PGO's own PASS1/PASS2 mechanism, since this is an ordinary single-
  OPTIMIZE-line flag, not a multi-pass build — but confirmed directly rather than assumed, per this
  project's own discipline): a real `782.lbm_r` build with `-O3 -march=znver5` compiled successfully, and
  — unlike `-march=native`, which GCC expands away before recording (see the `_AUDIT_UNVERIFIABLE_LITERAL_
  FLAGS` entries above) — `-march=znver5`'s literal text survives straight into the compiled binary's own
  `.GCC.command.line` section, confirming both that the flag reached the compiler and that the audit can
  verify it directly, no skip/special-case needed for this one.
  Not yet exercised inside a real `cfm mine` run end to end — same deliberate posture as the PGO
  orchestrator-wiring entry above (mocked-backend unit tests for the wiring logic itself, since the real-
  build risk was independently confirmed in isolation).
- **Resolved 2026-08-23 (same day, follow-up): `run_microarch_multiplier()` exercised for real end to end,
  both its skip guard and its actual trial path, in two separate real runs.** A full, uncapped `cfm mine
  706.stockfish_r` run (this project's first genuinely completed, trustworthy result for this benchmark
  since either bug fix — see `doc/mining_results.706.stockfish_r.2026-08-23.md`) landed a second real
  accepted win, `-march=native` at +48.75% (confirmed directly from the compiled binary: `-march=native`
  expands to `-march=znver5` plus the full AVX-512 feature set, matching well-known real-world Stockfish
  behavior). That run's own microarch multiplier correctly fired its conflict-avoidance guard
  (`"winning set ['-O3', '-march=native'] already has an -march=/-mtune= flag..."`) rather than running a
  trial — real evidence the guard works, since `-march=native` and `-march=znver5` are confirmed
  byte-identical on this host, but it meant the multiplier's *other* code path (the actual
  `_confirm_flagset()` trial) still hadn't run against real SPEC.
  Verified separately, same day: a bounded, single-purpose ad hoc call to `run_microarch_multiplier()`
  against `782.lbm_r`, with a synthetic `combination` deliberately holding no `-march=`/`-mtune=` flag (so
  the guard wouldn't fire) and `CONFIRMATION_REPETITIONS` temporarily reduced to 1 for just this
  verification script (not the module's own real default — this was explicitly about proving the
  mechanism works, not producing a statistically load-bearing result). Real, clean outcome: both detected
  candidates ran genuine SPEC builds and measurements — `-march=znver5` (ratio 15.866, +1.59%) and
  `-mtune=znver5` (ratio 16.017, +2.56%) — both correctly rejected (CI overlaps the wide comparison CI
  reused from `782.lbm_r`'s own real 2026-08-22 baseline data), `phase="multiplier"` trials recorded
  correctly in `cfm.db`, `knowledge` table upserted for both flags under the `memory-bound` cluster, and
  the compiled-flags audit confirmed both flags genuinely reached the compiler (`-march=znver5`/
  `-mtune=znver5` aren't rewritten by GCC the way `-march=native` is, so the literal substring check
  applies directly here, unlike the `native` case). Together, both real runs now cover both of
  `run_microarch_multiplier()`'s code paths with real evidence, not mocks alone.
- **2026-08-23: M4 (cross-benchmark knowledge transfer) implemented — the "clustering" step doc/DESIGN.md
  §8 originally called for (`wspy-archetype --nearest`/`--kmeans`) turned out to already be free.** §8's
  design assumed a separate discovery step to find which existing benchmarks a new one resembles before
  querying `knowledge` by that similarity. Re-reading the design against what M1/M2.5 actually built: no
  such step is needed at all — `knowledge.cluster_key` has been `BaselineResult.resource_dominance`
  itself since M1's very first `upsert_knowledge()` call, a plain, consistent string vocabulary
  (`"memory-bound"`, `"frontend-bound"`, ...) every benchmark's own Phase 1 characterization already
  computes. Querying by a new benchmark's own already-known `cluster_key` directly *is* "finding the
  nearest existing benchmarks and reading their priors" — the extra indirection of naming which specific
  benchmarks matched was never load-bearing for anything downstream. `cfm/agents/knowledge_agent.py`
  (new) is the read side `upsert_knowledge()` has been populating for since M1 with nothing reading it
  back until now. Real data already exists to prove this out: `706.stockfish_r`'s real `-march=native`
  accept (+48.75%) and several real rejects both live in the `memory-bound` cluster `782.lbm_r` also
  belongs to — a fresh `782.lbm_r` run is expected to fast-track `-march=native` directly to Phase 4,
  skipping its own Phase 3 screening trial, which is exactly what a re-mining run is for verifying.
  Implemented at the mocked-backend tier so far (`tests/test_agents_knowledge_agent.py`,
  `tests/test_orchestrator.py`'s split/confirm-known cases, `tests/test_cli.py`'s wiring cases,
  including a real pre-populated `cfm.db` fixture, not just fakes).
  **Resolved 2026-08-24 (same day category, real confirmation): a real, uncapped `cfm mine 782.lbm_r` run
  proved the mechanism end to end — and it's genuinely more than "replay the last result."**
  `-march=native` was fast-tracked straight to Phase 4 on `706.stockfish_r`'s real +48.75% prior — the
  direct proof is mechanical, not just log text: trials 207-209 (`phase="confirmation"`) have no
  preceding `phase="screening"` trial anywhere in the experiment, unlike every normally-screened
  candidate. It was then **correctly rejected** (+1.79%, positive but inside this benchmark's own CI) —
  a real, honest finding: stockfish's NNUE evaluation is extraordinarily AVX-512-dependent (confirmed
  from its own compiled binary), `782.lbm_r`'s lattice-Boltzmann kernel far less so. The knowledge
  table's own running mean for `-march=native` updated from `+48.82%` to `+25.31%` (Welford update
  folding in the real `+1.79%`, `n_accepted` stays `1` of now `2` trials) — a materially more honest
  prior for the *next* memory-bound benchmark than either single run alone would have given. The
  microarch multiplier's own two candidates (`-march=znver5`/`-mtune=znver5`) ran for real in the same
  experiment (the guard didn't fire, since nothing won ahead of them) and landed at consistent,
  corroborating rejections via a completely independent code path. See
  `doc/mining_results.782.lbm_r.2026-08-24.md` for the full write-up.
- **2026-08-24: first real compute-bound benchmark mined (`750.sealcrypto_r`) — a third real
  `-march=native` win (+14.17%), plus a real, honestly-documented screening-vs-settling-baseline
  ambiguity, with thermal throttling directly ruled out as the cause.** Picked deliberately: of 17 real
  benchmarks checked against the external reference-matrix corpus, `750.sealcrypto_r` (SEAL homomorphic
  encryption) was the only one whose real characterized shape actually came back `compute-bound` —
  every prior real run was memory-bound or frontend-bound, leaving the catalog's compute-bound-targeted
  flags (`-Ofast`, `-ffast-math`, `-funroll-loops`) completely untested against real signal until this
  run. `-march=native` accepted again (+14.17%, joining real wins on `706.stockfish_r` and a real reject
  on `782.lbm_r` — the same flag now has real evidence across two clusters). But the three flags this
  run existed to finally test were all pruned at Phase 3 screening, alongside both `-mprefer-vector-
  width` choices, landing in a suspiciously tight ~50.57-50.78 band — worth checking directly rather
  than trusting, given this project's history. Root-caused as far as it goes: baseline's own 3 reps were
  still visibly settling downward (56.18→54.80→52.09) when screening started immediately after, and
  Phase 3 deliberately has no CI at all, comparing a single cheap trial against baseline's raw *mean*
  (pulled up by the two earlier, higher reps) rather than wherever the benchmark's true steady-state
  ratio actually was by the time screening ran — `-march=native`'s own screening trial, run right in the
  middle of the same sequence, jumped to 62.14, proving a real large effect isn't swamped by this, but a
  *small* real effect is exactly what a threshold-against-a-still-settling-mean can't cleanly separate
  from noise. **Thermal throttling directly ruled out with real data, not assumed absent**: lining up
  each trial's own recorded `cpu_temp_c` against its ratio shows temperature staying in a narrow
  90.9-93.9°C band with no correlation to the pattern — trials 221→222→223 sit at 91.5°C→92.0°C→92.2°C
  (flat, if anything rising) while their ratios go 50.65→62.14→50.60, a 23% swing fully explained by
  which flag compiled in, not temperature; the `-march=native` confirmation reps show the same
  disconnect in reverse (temp drops 93.4°C→91.6°C while ratio stays flat at ~62.0). A cooldown pause
  between trials would not be expected to help — there's no thermal signal to wait out here; the real
  cause (SPECrate per-copy startup variance, cache/TLB warm-up state, or something else not currently
  instrumented) remains open. Left deliberately unresolved this run rather than spending another
  ~20-30min/flag on an ad hoc re-check — see `doc/mining_results.750.sealcrypto_r.2026-08-24.md`.
- **Resolved 2026-08-24: Phase 3 screening now compares against baseline's most recent calibration rep,
  not its full-run mean — fixes the exact stale-baseline bias the `750.sealcrypto_r` entry above
  documented, not just a defensive change.** `BaselineResult.most_recent_ratio` (new property,
  `ratios[-1]` — `run_baseline()` builds `ratios` via sequential appends, so this is genuinely the
  last-measured rep) is what `screen_candidates()` now computes its delta against, replacing
  `baseline.ci.mean`. Baseline's own reps can still be visibly settling (e.g. `56.18 → 54.80 → 52.09`)
  by the time Phase 3 starts immediately afterward; comparing against the mean of all 3 — pulled up by
  the earlier, higher reps — systematically biased every subsequent screening delta negative regardless
  of the candidate flag's own real effect. Concretely: `750.sealcrypto_r`'s own 5 pruned flags
  (`-Ofast`/`-ffast-math`/`-funroll-loops`/both `-mprefer-vector-width` choices) scored ~50.6-50.8
  against a mean of 54.35 (pruned, past the 5% bar) but would have scored only ~-2.5% to -2.9% against
  the last rep's own 52.09 (survived) — this fix would have changed that run's own outcome, sending all
  5 flags to a real Phase 4 confirmation trial instead of silently discarding them. Cost: zero — the
  most-recent rep is already collected, no new trial spent. Phase 4/5/6's own comparisons are unaffected
  — they already use the full, statistically-robust CI (`non_overlapping()` + `MIN_PRACTICAL_
  SIGNIFICANCE_PCT`), never just the mean; only Phase 3's own cheap, CI-less point comparison changes.
  Does **not** address the separate, larger multi-hour *continuing* drift case (`782.lbm_r`'s own
  2026-08-21 run) — that's a real, still-open, bigger design question (does every phase need periodic
  re-baselining, not just Phase 3's own reference point) deliberately left out of this fix's scope.
  Verified at the mocked-backend tier (`tests/test_orchestrator.py`'s new `most_recent_ratio`/
  screening-comparison cases, using the real sealcrypto numbers directly as the fixture).
  **Confirmed for real the same day**: a fresh, uncapped re-mine of `750.sealcrypto_r` itself (the exact
  benchmark that exposed the bug) showed baseline settling again (`56.15 → 53.53 → 50.70`, an even
  bigger ~10% spread than the original run), and this time all 5 previously-pruned flags correctly
  survived screening (deltas within ±1% against the new `most_recent_ratio` reference, vs. the original
  run's own ~−6.6% to −7.0% against the stale mean) and reached real Phase 4 confirmation trials. All 5
  were then genuinely, cleanly rejected there (−5.5% to −5.8%, unambiguous — nowhere near the accept
  bar) — the original run's own open "settling or genuine reject?" question is now resolved: genuine
  reject, once measured properly. `-march=native` (fast-tracked via M4 on its own prior from the earlier
  run) was confirmed a third time, +15.63%. See `doc/mining_results.750.sealcrypto_r.2026-08-24b.md` for
  the full write-up.
- **2026-08-24 (same day, follow-up): per-trial package-power sampling added, to test
  `doc/settling_baseline_drift_investigation.2026-08-24.md`'s hypothesis 2 directly.** That doc's own
  cross-experiment analysis (`scripts/analyze_trial_drift.py`, run against all 17 real experiments) found
  `ratio` rising with elapsed time in every affected run — the opposite of what thermal throttling would
  predict, and confirmed the real host is a genuine mobile/notebook AMD Strix Halo part
  (`chassis_type=10`) with governor/EPP already pinned to `performance` (ruling out a governor/EPP
  ramp) — leaving a STAPM-style sustained power limit easing upward over real wall-clock minutes as the
  best-supported remaining explanation, not yet directly observed. `cfm/hostinfo.py`'s new
  `read_package_power_watts()` reads the real `amdgpu` hwmon driver's `power1_average` sensor (this
  APU's combined package power, not GPU-only — discovered by driver *name*, not a hardcoded `hwmonN`
  path, same reasoning `detect_microarch_flags()` already uses for `cpu_info`). Wired into
  `run_one_trial()` the same way `_extract_cpu_temp_c()` already is — a per-trial, best-effort
  `hypotheses` row (`"host package_power at measurement: XX.X W"`), never gating or blocking anything.
  **A real test failure caught a real design gap the same day, not inspection**: an early version called
  `read_package_power_watts()` unconditionally, with no injection seam — since this reads *this actual
  host's* live sysfs state directly regardless of which workload/instrumentation backend is in play, a
  purely mocked-backend orchestrator test running on this real mining host (which does have a real
  `amdgpu` sensor) got a real, non-deterministic extra hypothesis row and broke an "exactly one
  hypothesis row" assertion. Fixed two ways: `run_one_trial()` gained an injectable `power_reader`
  parameter (same DI pattern as `workload`/`instrumentation`, defaulting to the real function) for its
  own unit tests, and the one affected orchestrator test was fixed to filter by rationale prefix rather
  than assume it's the only row — the same "a hand-rolled fixture/test shouldn't assume incidental host
  state" lesson this project has hit before, this time about test determinism rather than production
  correctness. **Verified for real, not just unit-tested**: a real `cfm measure 750.sealcrypto_r --flags
  -O3 --iterations 1` call recorded a genuine `26.09 W` package-power reading during actual sustained
  SPEC load — a large, physically sensible jump from the ~9W idle reading taken earlier the same day
  while investigating the host directly, confirming the sensor really does track real system load, not
  a stuck/fake value. `scripts/analyze_trial_drift.py` extended to parse and correlate this new field
  too (`Pearson r(package_power_w, elapsed_min)`) — not yet run against a multi-trial real sequence long
  enough to show a power ramp, since collection only started with this change; that's the natural next
  real-world verification once a fresh mining run accumulates enough same-session trials.
- **2026-08-24/25: a real mining run (`727.cppcheck_r`) surfaced that Phase 4/5/6's own CI-overlap test
  is vulnerable to an unstable baseline too, not just Phase 3's screening comparison PR #38 already
  fixed — real evidence, not the hypothetical "separate, larger design question" that fix's own write-up
  flagged.** Picked deliberately after checking the *entire* real SPEC CPU2026 suite (49 benchmarks)
  against the reference-matrix corpus specifically for a backend-bound candidate — **none exists
  anywhere in the corpus**, a real, now-confirmed finding in its own right (every benchmark checked
  characterizes as memory-bound, frontend-bound, or compute-bound, never backend-bound as primary or
  even alternative); `727.cppcheck_r` was instead the cleanest, highest-confidence `frontend-bound`
  signal found (71.0%, high confidence). Baseline settled the same way every prior run's own has
  (`44.68 → 43.44 → 41.93`), but this time the resulting confirmation-stage CI (`[39.94, 46.76]`, wide
  because of the one elevated first rep plus only 3 reps) was wide enough to plausibly swallow two real
  wins: `-flto` (confirm mean 43.86, tight own CI `[43.36, 44.36]`, entirely inside baseline's) and, more
  strikingly, real two-pass PGO (`-fprofile-use`, confirm mean 46.57, an almost-zero-variance own CI
  `[46.55, 46.59]` — about as precise a measurement as this pipeline produces — landing *just barely*
  inside baseline's own upper bound). Both trials' compiled-flags audits confirm genuine builds, not an
  artifact. Against `most_recent_ratio` (41.93, the same reference Phase 3 already uses) instead of the
  full-run mean, `-flto` reads +4.60% and PGO reads +11.05% — a materially different picture than the
  officially-reported +1.19%/+7.42% rejects. M4 continued to work correctly on this new benchmark/cluster
  (`-flto`'s own accepted prior from `714.cpython_r` was fast-tracked correctly; `-fprofile-use`'s
  stronger prior correctly never enters that mechanism at all, always routing through the dedicated
  Phase 6 PGO path instead). Package-power sampling (PR #40) produced its first real multi-hour data:
  a real early ramp (~29W → ~31W in the first ~11 minutes) then a stable plateau for the remaining ~3
  hours — a real but weaker signal than hoped, not yet a clean confirmation of the STAPM hypothesis.
  **Not yet fixed**: extending the Phase 3 `most_recent_ratio` fix's own reasoning to Phase 4/5/6's
  baseline CI itself is the natural next real fix, not just a documented curiosity — this run's own
  numbers make a concrete case it would flip `727.cppcheck_r`'s own verdict. See
  `doc/mining_results.727.cppcheck_r.2026-08-24.md` for the full write-up.
- **Resolved 2026-08-25: `run_baseline()` now runs `BASELINE_WARMUP_REPETITIONS` (2) real warm-up reps
  before the calibration reps that actually feed `baseline.ci`, extending the Phase 3 `most_recent_ratio`
  fix's own reasoning to Phase 4/5/6.** Baseline's own calibration reps are measured immediately after
  Phase 1 starts, with no warm-up at all — unlike every later Phase 4/5/6 confirmation trial, which
  naturally benefits from settling time already elapsed earlier in the run. This asymmetry is exactly
  what produced `727.cppcheck_r`'s own too-wide `baseline.ci` (the previous entry): a still-settling
  3-rep sample widens the CI enough to plausibly swallow a real, precisely-measured win. The fix: 2 real
  warm-up trials (same `CALIBRATION_PROFILE`/flags as the real calibration reps) run and persisted to
  `cfm.db` like any other trial — real sustained load is what actually lets the system settle, not
  merely waiting — each with its own explanatory `hypotheses` row, but their ratios are never fed into
  the `ratios`/CI that becomes `baseline.ci`. Cost: 2 extra `quick`-profile trials per mining run
  (one-time, not per-candidate). `BaselineResult.most_recent_ratio` (the Phase 3 fix) benefits
  automatically too, since `ratios` now only ever contains already-settled data. Deliberately does
  **not** address the separate, larger multi-hour *continuing* drift case (`782.lbm_r`'s own 2026-08-21
  run) — a short, fixed warm-up can't fix a drift that keeps moving throughout a whole run's own
  duration; that stays a real, open, bigger design question. Verified at the mocked-backend tier
  (`tests/test_orchestrator.py`'s updated `run_baseline()` fixtures, now requiring 2 extra sentinel
  values to prove warm-up reps are genuinely excluded from the CI, plus a dedicated test for the
  warm-up hypothesis row).
  **Confirmed for real the same day**: a fresh, uncapped re-mine of `727.cppcheck_r` itself (the exact
  benchmark that motivated the fix) landed exactly the predicted flip. Baseline's own CI tightened from
  `[39.94, 46.76]` to `[41.04, 43.72]`; PGO's own near-zero-variance confirm CI (`[46.09, 47.81]`) now
  sits cleanly, unambiguously above it — **accept, +10.79%**, this benchmark's first genuine win.
  `-flto` (+4.20% this time, up from +1.19%) still rejects — but now honestly, its own CI (`[43.51,
  44.81]`) overlapping baseline's new, properly-calibrated upper bound by a narrow real margin, not an
  artifact of measuring baseline too early. The microarch multiplier then correctly chained on top of
  the PGO win (`["-O3", "-fprofile-use", "-march=znver5"]`/`"-mtune=znver5"`, both correctly rejected as
  noise against the higher PGO baseline) — the first real confirmation Phase 6's multiplier-chaining
  works when PGO actually wins, not just when it's skipped or rejected. See
  `doc/mining_results.727.cppcheck_r.2026-08-25.md` for the full write-up.
  **Stress-tested on a second, independent benchmark the same day: `777.zstd_r` (first-ever real mining
  run of this benchmark, `memory-bound` cluster — deliberately different from `727.cppcheck_r`'s own
  `frontend-bound` cluster on every axis).** No verdict flipped here (everything correctly rejects under
  both old and new baseline math), but the fix still mattered, in a different way: recomputing every
  candidate's delta against the **counterfactual old-style baseline** (all 5 reps including the two
  now-excluded warm-up reps, mean 37.820) vs. the real fixed baseline (3 calibration reps only, mean
  37.405) shows every single candidate's *reported sign* would have come out backwards under the old
  code — every flag would have read as a net regression (−0.31% to −1.27%), when the true, properly-
  baselined picture is four genuinely flat flags and two (`-march=native`, `-march=znver5`) with a real,
  statistically-distinguishable (CI non-overlapping) but practically-insignificant +0.7-0.8% edge,
  correctly rejected for falling short of `MIN_PRACTICAL_SIGNIFICANCE_PCT` rather than for being
  (falsely) harmful. Where `727.cppcheck_r`'s own re-mine showed the fix rescuing a swallowed *large*
  win (a too-wide CI), this run shows the same underlying bug's other failure mode: a still-settling
  baseline's inflated *center* systematically biasing every delta's sign, not just its width. M4 also
  confirmed working correctly a second time in this cluster: `-march=native` fast-tracked on its own
  real prior (`706.stockfish_r`'s accept, `782.lbm_r`'s reject), then honestly re-evaluated and correctly
  rejected here too (a real but too-small effect, not a rubber-stamped accept). See
  `doc/mining_results.777.zstd_r.2026-08-25.md` for the full write-up.
- **Resolved 2026-08-25: `cfm measure` never closed out its own experiment — every successful standalone
  call left a `status='running'` row in `cfm.db` forever, with nothing ever finishing it.**
  `run_one_trial()` only calls `db.finish_experiment()` itself on an unhandled exception (the 2026-08-20
  OOM-incident fix's own try/except) — a normal return, even a `build-failed`/`validate-failed` one,
  never reached `finish_experiment()` at all. `cfm mine`'s own handler (`cli.py`) already closes its
  experiment out at the very end (`status="converged"`/`"budget-exhausted"`), but `cfm measure`'s handler
  never did the equivalent for its own one-off experiment, since it calls `run_one_trial()` directly with
  no `experiment_id` passed in — a fresh experiment gets created on every call, and nothing downstream
  ever finishes it. Found via a real stale row (experiment 18), a legitimate ad hoc
  `cfm measure 750.sealcrypto_r --flags -O3 --iterations 1` call from the 2026-08-24 package-power
  verification work (CLAUDE.md's own package-power traps entry above), still showing `status='running'`
  with no `finished_at` a full day later — while checking on an unrelated mining run turned up this as a
  leftover, not something actively broken at the time. Fixed: `cfm measure`'s handler now calls
  `db.finish_experiment(status="converged")` after any normal return, regardless of `build_status` — same
  "converged means the run reached completion, not that everything succeeded" meaning `cfm mine` already
  uses for a real, informative reject. The stale row itself was fixed up by hand
  (`status='converged'`) as a one-time cleanup; this fix prevents recurrence. Covered by
  `tests/test_cli.py`'s `test_measure_calls_finish_experiment_as_converged_on_a_successful_build`/
  `test_measure_still_calls_finish_experiment_as_converged_on_a_build_failure` — no prior test coverage
  existed for `cfm measure`'s CLI wiring at all before this fix, only `cfm mine`'s.
  **Aside, not fixed here (a separate, unrelated, pre-existing quirk noticed while writing that test)**:
  `cfm measure --flags` rejects a single bare flag with no space (e.g. `--flags -O3` alone) as an
  unrecognized option — argparse's own heuristic for "does this look like an option" trips on a
  single-token value starting with `-`; a multi-flag string with a space (e.g. `"-O3 -flto"`, matching
  every real invocation this project has ever actually used, including every `CLAUDE.md` example) parses
  fine. Left as-is since it's never actually blocked a real call, but worth knowing if a future one-flag
  `cfm measure` invocation mysteriously fails to parse.
- **2026-08-26: M2 (signature-aware candidate ranking) implemented — a real gap M2.5 explicitly left
  open, not a guess at what M2 "should" mean.** `compilers/base.py`'s own module docstring had said since
  M1 that `candidate_flags_for_signature()` kept its `signature` argument specifically so M2 could wire
  in real ranking later without an interface change — this is that fill-in. Two concrete design decisions
  worth recording:
  1. **`resource_dominance_pct` had to be threaded through for the first time** (`RunSignature` already
     carried it since M1; nothing downstream — `run_one_trial()`'s return dict, `_characterize_baseline()`,
     `BaselineResult` — ever read it). This is doc/DESIGN.md §4.3's `retiring-high-narrow-margin` row's own
     missing "margin" field, called out explicitly in `_signal_is_implausible()`'s own docstring
     ("there's no margin field to judge it by ... left to M2's own ranking") rather than guessed at
     — confirmed which field was actually the right one by checking both characterization paths
     (`wspy-archetype`'s local scorecard and the external reference-matrix corpus) for what's universally
     available: `resource_dominance_pct` is (both paths already expose it); a `confidence` string exists
     only on the reference-matrix side, so it wasn't usable as a margin proxy without a fallback gap on
     the local-characterization path.
  2. **Ranking counts *matching signals*, not just presence of any match** — the difference matters
     concretely for `-march=<uarch>` (tagged both `compute-bound` and `retiring-high-narrow-margin`)
     vs. `-Ofast`/`-ffast-math`/`-funroll-loops` (tagged `compute-bound` only). A "does *any* signal
     match" scheme would tie all four flags whenever baseline is compute-bound, never differentiating
     them — a *count* scheme gives `-march` an extra point specifically when the margin is narrow
     (`resource_dominance_pct <= _NARROW_MARGIN_MAX_PCT`, a first-cut `60.0` threshold, same
     not-yet-calibrated posture as `MIN_PRACTICAL_SIGNIFICANCE_PCT`), matching §4.3's own "diminishing
     returns for aggressive flags; `-march` for the last few percent" guidance as an actual reordering
     rather than just descriptive prose nothing ever enforced. When the margin is wide instead (a
     confidently, dominantly compute-bound shape), `-march` gets no such boost and ties with the other
     three on catalog order — deliberately not a blanket "always prefer `-march`" rule.
  `RESOURCE_DOMINANCE_SIGNALS` (the `frontend-bound`/`speculation-bound`/`compute-bound`/`backend-bound`
  vocabulary) moved from `orchestrator.py` to `compilers/base.py` in the same change, so `gcc.py`'s new
  ranking code and `orchestrator.py`'s existing filtering code share one definition instead of each
  keeping its own copy in sync by hand — a real duplication risk avoided, not just tidiness, since the
  two lists diverging silently would be exactly the kind of bug this project's own traps log exists to
  prevent for the *next* case, not just this one.
  **Verified at the mocked tier only so far** (`tests/test_compilers_gcc.py`'s dedicated ranking-fixture
  tests — every signal type, both narrow- and wide-margin compute-bound cases, an unknown-pct case, and
  an unknown-baseline case, all via a small fake `signature` object exposing only the three attributes
  the ranking code actually reads; `tests/test_orchestrator.py`'s wiring test proving
  `generate_candidates()` really passes the whole `baseline` through, not just the bare
  `resource_dominance` string, plus a new test for `_characterize_baseline()`'s reference-matrix-found
  path, which had zero orchestrator-level coverage before this change) — matching this project's own
  established two-step discipline (M2.5's own items, M4) of landing at the mocked tier first, then
  real-verifying with an actual mining run once merged.
  **Resolved 2026-08-26: real verification against `707.ntest_r` (a new, never-before-mined `intrate`
  benchmark, deliberately picked over re-mining `750.sealcrypto_r` for broader suite coverage — real
  compute-bound with a narrow margin, 40.6%, medium confidence) immediately caught two real bugs, exactly
  the value real verification exists for.**
  1. **`resource_dominance_pct` came back as a `str`, not a `float`, from the reference-matrix
     characterization path specifically** — `cfm/reference_matrix.py`'s `_score_guest_vector()` returned
     `parse_kv_lines()`'s raw `dict[str, str]` straight through with no numeric coercion at all (unlike
     `instrumentation/wspy.py`'s own `characterize()`, which already coerced this same field correctly
     for the *local* `deep-cpu` characterization path via a private `_to_float()` helper). Invisible until
     this moment because nothing had ever done a *numeric* comparison on `resource_dominance_pct` before —
     M2's own `_signal_matches()` (`pct <= _NARROW_MARGIN_MAX_PCT`) is the first. Crashed the whole
     `cfm mine` run instantly (`TypeError: '<=' not supported between instances of 'str' and 'float'`) the
     moment Phase 2 tried to rank candidates against a baseline whose shape came from the reference-matrix
     path (as `707.ntest_r`'s did) rather than a local trial. **Fixed**: moved `_to_float()` out of
     `instrumentation/wspy.py` into `cfm/util.py` as a shared `to_float()` (the duplication itself — one
     module coercing correctly, the other never coercing at all — is exactly how this class of bug
     happens; sharing one helper closes that gap for any future numeric scorecard field too, not just
     this one), and `_score_guest_vector()` now coerces both known numeric scorecard keys
     (`resource_dominance_pct`, `alternative_pct`) before returning. **Caught by a real test that existed
     but had too shallow an assertion, not a missing test**: `test_score_guest_vector_scores_a_real_wspy_
     archetype_run` already ran the real `wspy-archetype --run-guest` binary (skipped cleanly when
     `vendor/wspy` isn't built) but only asserted `"resource_dominance" in scorecard`, never checking
     `resource_dominance_pct`'s actual type — strengthened to assert `isinstance(..., float)` against the
     real binary's real output, plus a new fast always-run mocked-subprocess test
     (`test_score_guest_vector_coerces_numeric_percentage_fields`) for quick regression coverage without
     needing `vendor/wspy` built. The `_to_float`/`to_float` rename also moved its own unit test from
     `tests/test_instrumentation_wspy.py` to `tests/test_util.py`, matching its new home.
  2. **`cli.py`'s `mine` handler only ever caught `RuntimeError` — any other unhandled exception (like the
     `TypeError` above) crashed straight through, leaving the experiment stuck at `status='running'`
     forever**, the same class of gap the 2026-08-20 traps entry fixed for `run_one_trial()`'s own
     internal exceptions and `run_baseline()`'s "no valid ratio" case — but that fix never covered the
     phase-composition code running directly in `cli.py`'s own function body
     (`generate_candidates()`/`screen_candidates()`/`confirm_candidates()`/etc., each with no try/except
     of its own). A real, independent bug this same incident exposed, not a consequence of bug 1 above —
     confirmed live: experiment 22 sat at `status='running'` with no `finished_at` after the crash, fixed
     up by hand (`status='failed'`) the same way past incidents were. **Fixed**: a new
     `except Exception` clause (after the existing `except RuntimeError`) marks `baseline.experiment_id`
     failed — only if `baseline` is already bound, since a failure inside `run_baseline()` itself has no
     experiment to mark yet beyond what that function's own error path already handles — then **re-raises**
     rather than swallowing into a clean exit code, matching `run_one_trial()`'s own "record it, then
     still let the real traceback surface" posture; a genuine bug should stay loud, just with correct
     bookkeeping first. Covered by
     `tests/test_cli.py::test_mine_marks_experiment_failed_on_an_unexpected_non_runtime_error`.
  Both fixes landed together (same PR) since the same real run exposed both, but they're independent —
  fixing either alone would have left the other gap fully live for the next unrelated bug to hit.
  **Confirmed for real the same day**: a clean re-mine of `707.ntest_r` (experiment 23, after both fixes)
  converged cleanly — `-march=native` accepted at **+14.83%**, remarkably close to its own real prior
  (+14.79% from `750.sealcrypto_r`), the compute-bound cluster's second real accept for this flag (now
  3/3 real trials accepted). The ranking payoff itself was confirmed a different way than originally
  planned: M4's own fast-track pulled `-march=native` out of the ordinary screened-candidate list before
  Phase 2's ranking order would ever show up in a live screening trial sequence — so a direct, read-only
  `candidate_flags_for_signature()` call against this benchmark's exact real characterized shape
  (`resource_dominance="compute-bound"`, `resource_dominance_pct=40.60`, `vectorization_density="low"`)
  is what actually demonstrated it: `-march=native` (2 matching signals: `compute-bound` +
  `retiring-high-narrow-margin`) genuinely outranks `-funroll-loops`/`-Ofast`/`-ffast-math` (1 matching
  signal each), confirmed against real corpus data, not a synthetic fixture. See
  `doc/mining_results.707.ntest_r.2026-08-26.md` for the full write-up.
- **Resolved 2026-08-27: `audit_compiled_flags()` only ever inspected the first ELF binary a directory
  listing happened to yield — silently wrong for any benchmark that legitimately builds more than one
  executable, found live via a real `735.gem5_r` mining run.** `735.gem5_r`'s own build directory
  contains two real ELF binaries, `gem5sim` (the actual simulator) and `gem5stats` (a companion tool) —
  the method's original implementation looped `for entry in candidates[0].iterdir(): ... break` at the
  first ELF found, and `Path.iterdir()`'s own order is filesystem-dependent, not alphabetical or
  otherwise meaningful. All 3 of that run's PGO confirmation trials got a false `⚠ WARNING: no -O
  optimization level found in the compiled binary at all` audit result — directly contradicting a clean
  `runcpu --action=validate` pass on the exact same trials, and every sibling trial in the same
  experiment (the plain `-flto` trials measured immediately before) showing a correct audit.
  **Investigated live before assuming anything, including before assuming the real measured data was
  compromised**: read `run_peak_refrate_gcc_O3.0000/speccmds.cmd` directly and confirmed `gem5stats` is
  never invoked in *any* timed workload command for this benchmark — only `gem5sim` is ever measured —
  so whichever binary the audit's own directory-iteration happened to pick, the real ratios themselves
  (SPEC's own `--action=validate` action already guarantees correctness of whatever binary actually ran)
  were very likely unaffected regardless. This mattered for how to interpret that run's own real PGO
  reject honestly: a real, trustworthy negative result on the merits, not an artifact of a broken build
  — but the audit tool's own secondary-verification signal was still genuinely wrong for those 3 trials,
  a real gap in the tooling worth fixing properly, not dismissing just because the primary correctness
  gate (SPEC's own validate) was unaffected. **Fixed**: `audit_compiled_flags()`
  (`cfm/workloads/spec_cpu2026.py`) now collects *every* ELF binary found in the build directory (not
  just the first), runs `readelf -p .GCC.command.line` on each, and concatenates their dumps together
  (each prefixed with its own filename) — a flag or `-O` level found in *any* component binary now
  counts, matching this method's own "best-effort sanity signal, avoid false negatives" posture rather
  than depending on directory-iteration-order luck. No change to existing single-binary behavior
  (verified: every pre-existing test passed unchanged). New regression test
  (`test_audit_compiled_flags_reads_every_elf_binary_not_just_the_first`) builds two real ELF binaries
  with genuinely different flags and confirms both surface in the combined dump — a mock wouldn't have
  caught the original bug (a fake single-file build dir was exactly what the original tests already
  used), so this one, like the `.rsf`/basepeak-era lessons before it, is built from a shape that actually
  matches the real thing that broke. See `doc/mining_results.735.gem5_r.2026-08-27.md` for the full
  mining-run write-up this was found inside of, including this project's first real PGO reject
  (`-flto` still accepted, +13.62% overall).
- **Resolved 2026-10-16: `detect_microarch_flags()` skipped a hybrid Zen5 + Zen5c host even though both
  labels mean `znver5`.** On the new mining host (`niwot`, Ryzen AI 7 350, 4 Zen5 + 4 Zen5c cores), `cpu_info`
  reports both labels, and the original "available core labels must all agree" rule returned `[]`, so
  Phase 6's microarch multiplier would silently skip every run here. The "don't guess" rule was meant to cover
  cores that need *different* `-march=` targets, and two labels mapping to the same one isn't that. Fixed by
  comparing mapped targets instead of raw labels: any unmapped available-core label still returns `[]`, and so
  do mapped targets that disagree. Confirmed live on this host (`['-march=znver5', '-mtune=znver5']`). Also, a
  host note: this SPEC install has no `gcc_O3.cfg`, so runs here need
  `CFM_SPEC_CONFIG=ryzen350_64gb.gcc_O3.cfg` (label `gcc_O3`, 16 copies).
- **Resolved 2026-10-17: a host-prefixed `CFM_SPEC_CONFIG` silently disabled the reference-matrix lookup.**
  `reference_matrix._slugify_test_point()` turned `ryzen350_64gb.gcc_O3.cfg` into `ryzen350_64gb.gcc_o3-base`.
  Published test points are keyed on the SPEC label (`gcc_o3-base`), so on `niwot` every run's
  `fetch_shape()` returned `None` and fell back to a local `deep-cpu` trial. Nothing was logged, because
  `fetch_shape()` degrades silently by design. That made the first miss (706.stockfish_r) look like a network
  problem until a second run missed the same way. Direct checks without `CFM_SPEC_CONFIG` set had "worked",
  which hid it. Fixed by keeping only the config name's last `.`-separated part. **Lesson:** reproduce a
  "works when I try it" discrepancy with the exact environment the real run used before calling it transient.
- **2026-10-23: `niwot`'s memory side throttles under sustained bandwidth load, halving bandwidth for minutes
  at a time.** `782.lbm_r`'s first mine here measured the same `-O3` binary at 6.32, 3.02, 4.15 and 4.26, and
  was stopped. The core clock and instruction count were identical every trial; only IPC changed (0.25-0.53).
  A 16-thread triad reads about 45 or about 22.5 GB/s. Ruled out with real measurements: the power profile
  (`performance` changed nothing), core clock/power/temperature limits, huge pages, other load, and page
  placement (a long-lived buffer slows and recovers in step with fresh ones). Bandwidth recovers within
  about 30 seconds of idle, but the throttle also starts mid-run. The DIMM temperature sensors aren't
  readable (`spd5118` binds at no SMBus address), and the PN54 BIOS has no memory throttling settings.
  Full write-up: `doc/lbm_swing_investigation.2026-10-23.md`. Worked around, not fixed: `cfm/bandwidth.py`'s
  pre-trial gate plus the one-sided slow-rep rerun (doc/DESIGN.md's measurement-guards bullets). Intrate
  barely saw it (zstd's trial 542 was probably one case); expect it on every bandwidth-heavy fprate
  benchmark. **Lesson:** a probe that runs straight into the next load measures the previous load's tail
  state. Leave idle time before a probe when the question is "what state is the machine in now".

- **2026-10-26: coremark compiles its own compiler flags into the binary, so the no-code-change guard never
  fires for it.** Its Makefile passes `-DFLAGS_STR="<every flag>"` and prints that string in its report. Any
  flagset change therefore changes `.rodata`, and `code_fingerprint()` differs even when the generated code
  doesn't. That costs a timed run per no-op flag on coremark; it doesn't make a result wrong. Other PTS tests
  may do the same, so don't read a never-skipping guard on a PTS test as proof every flag changed the code.
- **2026-11-05: `709.cactus_r` compiles `__DATE__`/`__TIME__` into its binary, so its code fingerprint differs on
  every build.** The Cactus flesh's `datestamp.c` embeds the build time, so even two `-O3` builds never match and
  the no-code-change guard can't skip a cactus trial. Like coremark (above), it costs a timed run per no-op flag
  and doesn't make a result wrong, but matching fingerprints can't be used to check PGO reps on cactus either.
- **Resolved 2026-10-27: `thread_placement()` pinned `821.gcc_s`'s 16 concurrent compiles to one CPU.**
  `benchmark_threading()` read only `@benchsets`, and gcc_s's (`intspeed specspeed`) has no thread
  marker, so it was classed single-threaded and got `taskset -c 2`. But its `object.pm` sets
  `$multiprocess = 'yes'`: specinvoke (`-T 16` in `speccmds.cmd`) runs its ~2,800 `cc1` compiles 16 at a
  time, and every one inherited the same `taskset`. `ps` showed 16 `cc1_s_peak` processes on CPU 2 at
  about 6% CPU each; each timed run took 12,268 s (ratio 0.169). Experiment 181 was stopped after its
  two warm-ups and marked failed. Fixed by a `multiprocess` class, left unpinned like pthread.
  `823.llvm_s` also sets `$multiprocess` but is tagged `pthread`, so it was already unpinned; the
  earlier pinned mines (`853.ns3_s`, `829.abc_s`) don't set it. **Lesson:** "single-threaded" has to
  mean one running process, not just no thread benchset. A pinned trial taking many times its
  expected wall-clock is the symptom.

- **Resolved 2026-11-09: `800.pot3d_s` (`doconcurrent`) was classed single-threaded, so its 32 auto-parallel
  threads ran pinned to one CPU.** Its `@benchsets` are `fpspeed doconcurrent specspeed`, with no `openmp`.
  Its DO CONCURRENT loops are parallelized by the config's `-ftree-parallelize-loops=32`, which makes them
  libgomp parallel regions, but `benchmark_threading()` returned `serial` and every trial got
  `taskset -c 1`. Experiment 15 (chicago) ran at ratio 0.35 and 24.6 W of package power, against 85 W on
  every fprate mine, and its +115.7% `-fno-unswitch-loops` win was measured inside that one-CPU setup.
  Fixed by classing `doconcurrent` as `openmp` (`OMP_PLACES`/`OMP_PROC_BIND` apply to libgomp threads either
  way). It's the only `doconcurrent` benchmark in the suite. **Lesson** (second time after `821.gcc_s`): a
  speed benchmark's package power far below the host's rate-mine level is the symptom to check for.

- **2026-10-27: GCC 15 doesn't record a user `-D` macro in `.GCC.command.line`, so the compiled-flags audit
  reports one as NOT FOUND.** Checked directly on `erie`: `gcc -O3 -DCFM_MARKER -frecord-gcc-switches` records
  `-O3` and the specs' own `-D_FORTIFY_SOURCE=3`, but not `-DCFM_MARKER`; `-U _FORTIFY_SOURCE` *is* recorded,
  which is why the catalog's `-U_FORTIFY_SOURCE` audits fine. When checking that flags reach a new PTS test's
  binary, use a recorded option (`-O1`, `-fno-plt`) as the marker, not a `-D`.

- **2026-10-27: an install.sh that honors `CFLAGS_OVERRIDE` can still discard it.** crafty's sets `CFLAGS`
  from it, then runs `make unix-gcc`, whose target passes `CFLAGS='-O3 -fprofile-use -mpopcnt ...'` on make's
  command line, which overrides the environment. Every flag was silently dropped (PTS's own crafty binary
  doesn't even have a `.GCC.command.line` section). Found by reading the Makefile before the first build, then
  confirmed with a marker build. `phoronix_cflags_survey.md`'s classification reads install.sh only, so a
  "flags reach the compiler" verdict there is a reason to check, not proof: always do the marker build.
  c-ray (2026-10-27) loses them more simply: its install.sh runs a plain `make`, and a Makefile's own
  `CFLAGS = ...` assignment beats the environment's. Its Makefile also links with `LDFLAGS` only, so the build
  override passes the flags there too, or `-flto` and `-fprofile-generate` never reach the link.

- **2026-10-27: PGO's atomic profile counters made c-ray's training run unusably slow.** The Phoronix
  backend builds every instrumented binary with `-fprofile-update=atomic`. c-ray's ray-tracing loop is dense
  with counters, and its 16-thread training render at 1080p hadn't finished after 10 minutes (an ordinary
  render takes 77 s). At 480x270 the instrumented build took 243 s on 16 threads and 138 s on one, against 5 s
  uninstrumented: the contended increments cost more than the threads gain. With one thread and
  `-fprofile-update=single` it took 32 s. `_TRAIN_OVERRIDES` now gives a test its own training command and
  counter mode. **Lesson:** for a multithreaded test, time an instrumented run before the first mine; atomic
  counters can cost more than the test itself.

- **2026-10-28: c-ray's first image tolerance (1e-4 of channel values) rejected correct renders.** Experiment 19's
  `-flto` and PGO trials failed validation with 0.2% of values off, by at most 8 of 255. A strict-IEEE
  `-O2 -mfpmath=387` build (no fast-math, just 80-bit intermediates) differs by 0.13%, at most 7, in the same
  place: the fractal's centre, where rays bounce many times and rounding compounds. The first tolerance was set
  from builds that happened to round alike (`-O0` through `-O3` are byte-identical). Now at most 1% of values may
  differ, none by more than 32. **Lesson:** calibrate a numeric-output tolerance against a build that is correct
  but rounds differently (x87, FMA, another compiler), not only against the flags that happen to agree.

- **2026-10-28: on SPEC, every PGO rep is a different binary, so the slow-rep rerun can hide a bad PGO build.** SPEC retrains for each PGO build, and on `823.llvm_s` all 13 PGO builds had different code fingerprints (every non-PGO flagset reproduced its own exactly). One measured 28% slow with normal bandwidth and power, and the slow-rep rule replaced it with a rebuild. The rule assumes re-running measures the same code; for SPEC PGO it doesn't. Read a PGO flagset's reported mean as a typical build, and check fingerprints before blaming the environment for a slow PGO rep. `doc/opportunities_niwot.md` #32; the Phoronix backend reuses one profile per flagset since PR #63.

## Build & test

```
git submodule update --init --recursive  # or ./scripts/bootstrap_wspy.sh (also builds it, see below)
./scripts/bootstrap_wspy.sh               # builds vendor/wspy -- checks for gcc/libsqlite3-dev first
python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'
.venv/bin/pytest -q                      # unit tests + wspy contract tests (skip cleanly if
                                          # vendor/wspy isn't built yet) -- no real runcpu/SPEC calls
.venv/bin/cfm init-db --db /tmp/x.db     # sanity-checks schema application, no SPEC/wspy needed
.venv/bin/cfm measure 706.stockfish_r --flags "-O3 -march=native -flto"
                                          # the real thing -- needs vendor/wspy built (preflight() says
                                          # so explicitly if it isn't) and a working SPEC CPU2026
                                          # install; a real invocation launches an actual SPEC build+run
                                          # (minutes, real CPU/disk use) -- confirm with the user before
                                          # running this one, per the exclusive-machine-access rule.
.venv/bin/cfm mine 706.stockfish_r --max-trials 20
                                          # M1's full search loop -- same real-SPEC/wspy prerequisites as
                                          # `measure` above, but many more trials (baseline alone is 3
                                          # confirmation-grade deep-cpu builds+runs) -- same "confirm with
                                          # the user first" rule applies, doubly so here; hasn't been run
                                          # for real against this host's SPEC install yet (see Status
                                          # above), only against mocked backends in tests/test_orchestrator.py.
```

`tests/` has two tiers: pure-logic unit tests (config resolution, `.rsf`/trace-output parsing, `cfm.db`
schema and accessors, SPEC config rendering, preflight's binary-existence check, and the orchestrator's
phase logic against mocked `WorkloadBackend`/`InstrumentationBackend` fakes — no SPEC license or wspy
checkout needed at all) and `tests/test_wspy_interface.py`'s contract tests (real
`wspy`/`wspy-run`/`wspy-store`/`wspy-archetype`/`wspy-summary` invocations against a toy C workload,
skipped cleanly rather than failed when `vendor/wspy` isn't built). Neither tier touches a real
`runcpu`/SPEC install — `cfm measure`/`cfm mine` above are the only things that do, and both are
manual/opt-in, never part of the automated suite.

## Architecture

**Data flow (M0):** `cfm measure` (`cli.py`) → `agents/spec_agent.run_one_trial()` → SPEC Runner
(`workloads/spec_cpu2026.py`: render a trial config, build, hand a `runcpu --action=validate` argv to
—) → Instrumentation (`instrumentation/wspy.py`: `wspy-run` executes that argv, then `wspy-validate`/
`wspy-store`/`wspy-archetype` sequence over the result) → back to the SPEC Runner to parse the `.rsf`
ratio → one row each in `cfm.db`'s `experiments`/`trials` tables (`db.py`), regardless of outcome.

**Data flow (M1):** `cfm mine` (`cli.py`) → `orchestrator.run_baseline()` (Phase 1, 3×
`run_one_trial()` at the `deep-cpu` profile) → `orchestrator.throttle_stop_reason()` (since 2026-11-17: when at least 2 of Phase 1's own baseline reps, warm-ups and re-runs included, read more than 10% below the fastest, the mine stops here, marked `failed` with a `throttle stop:` hypothesis and `stopped_as_throttled` in the summary, no knowledge rows; `--no-throttle-stop` skips it; doc/DESIGN.md's throttle-stop bullet) → `orchestrator.generate_candidates()` (Phase 2,
`compilers/gcc.py` filtered by `benchmark_languages()`) → `knowledge_agent.known_flags_for_cluster()` +
`orchestrator.split_candidates_by_known_prior()` (M4: partitions into a real-accepted-prior fast track,
straight to Phase 4 via `orchestrator.confirm_known_candidates()`, and everything else unchanged) →
`orchestrator.screen_candidates()` (Phase 3,
1× `run_one_trial()` per non-fast-tracked candidate at the `quick` profile, prunes clearly-worse) →
`orchestrator.confirm_candidates()` (Phase 4, 3× `run_one_trial()` per survivor, `cfm/stats.py`'s CI
accept/reject vs. baseline, `knowledge` table upsert; since 2026-10-23 any rep more than `SLOW_REP_RERUN_PCT` (10%) below its fastest sibling (or, since 2026-10-27, with three or more reps, below its slowest sibling by more than `SPREAD_RERUN_FACTOR` (4) times the siblings' own spread and at least `SPREAD_RERUN_MIN_PCT` (2%), for precise PTS reps where 10% is too coarse) is re-run and replaced, slowest first, up to `MAX_SLOW_REP_RERUNS` (3) per flagset, here and in Phase 1's calibration reps; since 2026-10-26, with `cfg.power_check` (on in `cfm mine`, `--no-power-check` turns it off), so is a rep whose package power during the run (`run_one_trial()` now samples it every 2 s and takes the median) reads more than `LOW_POWER_RERUN_PCT` (8%) below the baseline calibration reps' median (and, since 2026-11-01, as far below its own highest-power sibling, so a flagset whose code draws less on every rep isn't re-run), after `LOW_POWER_RERUN_IDLE_S` (30 s) of idle; before that, from 2026-10-22, only a single outlier from the median was) → `orchestrator.recheck_baseline()` (since 2026-10-22: one extra baseline-flags rep, flagged in the summary JSON when it sits outside `baseline.ci` by at least `BASELINE_RECHECK_WARN_PCT`; detection only, never changes a verdict) → `orchestrator.greedy_combine()` (Phase 5; since 2026-11-07 its first step reuses the top Phase 4 accept instead of re-measuring it, #39;
cumulative re-confirmation plus a bounded random-pair tournament, which since 2026-11-29 skips a pair the greedy walk already measured in another order, #35, and since 2026-11-30 holds a pair to the same 1% bar over the greedy winner that a greedy step must clear, #29) → `orchestrator.run_pgo_multiplier()`
(Phase 6's PGO slice, real two-pass `-fprofile-use` layered on Phase 5's winning set, always attempted whatever the baseline's shape since 2026-10-23 (the shape-based skip hid +4% to +11% on five of seven niwot benchmarks, `doc/opportunities_niwot.md` #25), skippable only via
`--skip-pgo`; since 2026-10-22 it also tries a second variant with the best `find_near_miss_flags()` flag added -- a Phase 4 reject that was CI-clear of baseline but under the 1% bar) → `orchestrator.run_microarch_multiplier()` (Phase 6's microarch slice, the detected
`-march=`/`-mtune=` pair layered on whatever PGO left behind, skippable via `--skip-microarch`) → `orchestrator.run_vector_width_multiplier()` (since 2026-10-22: the `-mprefer-vector-width=` candidates `defer_vector_width_candidates()` held out of Phases 3-5, tried only on top of a winning set with an `-march=`, skippable via `--skip-vector-width`) → a plain
JSON summary on stdout, every trial along the way still landing in `cfm.db` regardless of phase or
outcome, same as M0.

| File | Responsibility |
|---|---|
| `cfm/util.py` | `parse_kv_lines()` — shared `key=value`-per-line parser for both wspy's trace-style CLI output and SPEC's `.rsf` format; `normalize_flag_base()`/`catalog_flag_base()` — shared flag-name normalization between `scripts/audit_flags_from_spec_results.py` and `compilers/gcc.py`. |
| `cfm/config.py` | `CfmConfig.from_env()` — env-var-driven paths/hostname (`CFM_SPEC_DIR`, `CFM_WSPY_DIR`, ... — see the file for the full list and defaults), explicit kwargs > environment > built-in default, resolved at call time. |
| `cfm/bandwidth.py` | `BandwidthGate` — the pre-trial memory-bandwidth gate (2026-10-23). `run_one_trial()` calls `wait()` between the build and the timed run when `cfg.bandwidth_gate` is set (`cfm mine`/`cfm measure` set it; `--no-bandwidth-gate` clears it; off in `from_env()` so unit tests never probe). Probes with a small OpenMP triad compiled once into `<output_root>/.cache/`, idles and re-probes every 30 s (up to 5 min) while bandwidth reads below 85% of the session's best, and records the probe as a `hypotheses` row. Degrades to letting the trial through on any probe failure. See Non-obvious traps' 2026-10-23 entry. |
| `cfm/lock.py` | `host_lock()` — the host-wide `flock`-based mutex `cfm measure`/`cfm mine` hold for their entire invocation (doc/DESIGN.md §11's "cross-invocation exclusivity" bullet); raises `MiningLockHeld` immediately (never queues/waits) if another invocation already holds it. See Non-obvious traps below for why it's `flock`-based, not a PID file. |
| `cfm/db.py` | Applies `schema/cfm_schema.sql` (idempotent) and provides typed `create_experiment`/`record_trial`/`update_trial_verdict`/`get_experiment`/`list_trials`/`list_trials_by_phase`/`finish_experiment`/`set_baseline_run_ref`/`record_hypothesis`/`upsert_knowledge`/`latest_code_fingerprint` accessors. No ORM. `_migrate()` adds columns introduced after a db was created (`_ADDED_COLUMNS`; schema 1.1's `trials.code_fingerprint` is the first), since `CREATE TABLE IF NOT EXISTS` never alters an existing table. |
| `cfm/stats.py` | Confidence-interval statistics for Phase 4's confirmation stage — `confidence_interval()`/`non_overlapping()`, replicating `wspy-summary`'s own documented CI formula (mean, sample stddev, Student's t 95%) applied to `cfm.db`'s own `trials.ratio` values, since `wspy-summary` itself has no way to see SPEC's `ratio` field (doc/DESIGN.md §6 Phase 4). |
| `cfm/compilers/base.py` | `CompilerBackend` interface + `FlagCandidate`/`ValidationResult` dataclasses (doc/DESIGN.md §4.3/§12). |
| `cfm/compilers/gcc.py` | The only implementation: `candidate_flags_for_signature()` (returns the whole applicable-language catalog minus `category == "pgo"` entries — PGO is Phase 6's own dedicated two-pass flow, never an ordinary per-flag candidate, see Non-obvious traps' 2026-08-22 entry — then, since M2 (2026-08-26), genuinely reads its own `signature` arg and sorts survivors by `_candidate_rank()`: the *count* of `topdown_signals` that confidently match the baseline's shape, highest first, stable otherwise — see `_NARROW_MARGIN_MAX_PCT`/`_signal_matches()` for how this makes `-march=<uarch>` outrank other compute-bound-tagged flags specifically on a narrow-margin baseline), `validate_flagset()` (unknown-flag/conflict checks against `config/gcc_flag_catalog.seed.json`), `render_optimize_string()`, plus `benchmark_languages()` (reads a benchmark's language from SPEC's own `Spec/object.pm`). |
| `cfm/workloads/base.py` | `WorkloadBackend` interface + `BuildResult`/`RunResult` dataclasses (doc/DESIGN.md §4.1/§12). |
| `cfm/workloads/spec_cpu2026.py` | The only implementation: renders a per-trial SPEC config via `include:` + a `<bench>=peak:` override section (`basepeak = no` scoped *inside* it — see Non-obvious traps above for why that scoping is load-bearing), always appends `-frecord-gcc-switches` to the rendered `OPTIMIZE` line, drives `runcpu --action=build`/`--action=validate` through a `shrc`-sourcing `bash -c` wrapper, parses the resulting `.rsf` file. For a SPECspeed (`_s`) benchmark, `thread_placement()` adds a `use_submit_for_speed`/`submit` wrapper by threading model (`benchmark_threading()`, from `object.pm`'s `@benchsets`): `taskset` onto a fastest CPU for single-threaded runs, `OMP_PLACES`/`OMP_PROC_BIND` for OpenMP, nothing for pthread or for `$multiprocess` benchmarks (many concurrent single-threaded commands) (doc/DESIGN.md's thread-placement bullet). When `-fprofile-use` is present in the requested flags, renders SPEC's native `PASS1_OPTIMIZE`/`PASS2_OPTIMIZE` two-pass PGO config instead of the flat line (`-fprofile-update=atomic`/`-fprofile-correction` always added — see Non-obvious traps' 2026-08-22 entry and doc/DESIGN.md §15). `audit_compiled_flags()` independently reads a just-built binary's own `.GCC.command.line` section back via `readelf`, for `run_one_trial()`'s own compiled-flags audit (below). `code_fingerprint()` (2026-10-26) hashes the `exe/*_peak.*` executables after `objcopy` strips symbols, debug info, `.GCC.command.line` and the build ID, so equal fingerprints mean identical code. |
| `cfm/workloads/phoronix.py` | Phoronix Test Suite backend (2026-10-26), for benchmarks named `pts/<test>-<version>` (`workloads/__init__.py`'s `workload_for()` routes by that prefix; `run_one_trial()` and `generate_candidates()` both go through it). Needs the test already installed by PTS (`phoronix-test-suite install pts/coremark`), whose downloaded sources it reuses. Never runs PTS itself: `build()` replays the profile's `install.sh` in `<output_root>/phoronix/<test>/build` (wiped every build) with the trial's flags as `CFLAGS`/`CXXFLAGS` and `HOME` set to that directory, as PTS does; `run_command()` runs the generated test script directly under wspy; `parse_result()` reads each run's `$LOG_FILE` with the profile's `OutputTemplate` and takes the median. Each test needs a `_VALIDATORS` entry (the correctness gate; only `coremark` has one), and only the simplest profile shape is accepted (one `OutputTemplate`, no options menu, no `pre.sh`/`post.sh`, higher-is-better). A test without these is refused before anything builds. `_RUN_OVERRIDES` replaces a profile's wrapper script when it can't express a setting the mine needs: coremark runs with a fixed `COREMARK_ITERATIONS` (600,000 per process) instead of sizing its own run, which on `erie` flipped between 27 s and 47 s runs. `tscp` (2026-10-27) runs 40 times per measurement (`TSCP_RUNS`), pinned with `taskset` to one of the fastest CPUs (`{cpu}` in an override; `fastest_cpus()`, as the SPEC backend's single-threaded placement); a log with several scores contributes their mean, since TSCP's millisecond timer quantizes each one. The trial's flags also go in as `CFLAGS_OVERRIDE`, which the dozen profiles that would otherwise append `-O3 -march=native` after ours read instead. Download packages marked `PlatformSpecific` for other platforms only are skipped, as PTS does. `_BUILD_OVERRIDES` (2026-10-27) replaces install.sh outright for a profile whose build never lets `CFLAGS` reach the compiler (crafty), and `_FIRST_SCORE_ONLY` takes only a log's first score when later ones aren't the result (crafty's cumulative 2-thread pass). `himeno` (2026-10-27) also has a build override: GCC 14+ rejects its implicit `free()`/`strcpy()` declarations (PTS's own install fails on erie), and its fixed 60 s duration is shortened to `HIMENO_TARGET_SECONDS` (20), run `HIMENO_RUNS` (3) times per measurement and averaged, since one run's score varied by about 4%. Its validator checks every run's 3-iteration rehearsal residual, since the final one underflows to 0. `c-ray` (2026-10-27), the first multithreaded and first lower-is-better test (the ratio is 1 / render seconds; `DivideResultBy`/`MultiplyResultBy` are applied first): a build override (its Makefile overrides `CFLAGS`), a run override that fixes the resolution menu at 1080p (`_OPTIONS_FIXED_BY_RUN_OVERRIDE`), and an image check: `_REFERENCE_IMAGES` renders a reference once per output root from an `-O2` build, pins it by sha256, and each run's image must match it but for rounding: at most `IMAGE_MAX_DIFFERING_FRACTION` (1%) of its channel values may differ, none by more than `IMAGE_MAX_CHANNEL_DIFFERENCE` (32). `_TRAIN_OVERRIDES` gives c-ray's PGO training run its own command (one thread, 480x270) and `-fprofile-update=single`. PGO is instrumented build, one training run of the test itself, then rebuild: PTS has no separate training input. Since 2026-10-27 the profile is trained once per flagset per `PhoronixWorkload` instance and reused by later builds of the same flags, so a PGO flagset's reps measure one binary (crafty's training run is nondeterministic, and retraining per rep gave each rep different code). `benchmark_languages()` reads source extensions from the last build. `CFM_PTS_HOME`/`--pts-home` default to `~/.phoronix-test-suite`. |
| `cfm/workloads/elf.py` | ELF helpers both backends' `audit_compiled_flags()`/`code_fingerprint()` share: `command_line_dump()` (`readelf -p .GCC.command.line`), `code_digest()` (sha256 after `objcopy` strips symbols, debug info, `.GCC.command.line` and the build ID). |
| `cfm/instrumentation/base.py` | `InstrumentationBackend` interface + `RunSignature` dataclass (doc/DESIGN.md §4.2/§12). |
| `cfm/instrumentation/wspy.py` | The only implementation: `preflight()` checks all six wspy binaries exist; `characterize()` runs `wspy-run <profile> -- <command>`, then resolves the *real* run identity from the run-index file (see Non-obvious traps — single-pass and the `deep-cpu` multi-pass profile both work), then `wspy-validate`/`wspy-store`/`wspy-archetype`. `check_regression()` wraps `wspy-summary --check-regression` as a secondary environment/counter-sanity guardrail (never the accept/reject decision — that's `cfm/stats.py`, over `cfm.db`'s own data). |
| `cfm/agents/spec_agent.py` | `run_one_trial()` — the M0 pipeline glue described above. `workload`/`instrumentation` backends and `profile` are injectable/overridable per call (`orchestrator.py` needs a different wspy profile per phase, and its own tests inject fakes — no real SPEC/wspy calls); all default to the real M0 behavior when omitted. Also records two best-effort, degrade-gracefully hypothesis notes per trial once a build succeeds: `_summarize_compiled_flags_audit()` (cross-checks the requested flags against `workload.audit_compiled_flags()`'s real compiled-binary readback) and `_extract_cpu_temp_c()` (parses `wspy`'s own already-collected `cpu temp` reading out of `RunSignature.raw_output` — see Non-obvious traps below for why both were added the same day). Since 2026-10-26 it records each trial's `code_fingerprint`, and with `skip_if_same_code_as=<flags>` it skips the timed run when the build's fingerprint equals the one recorded for that flagset in this experiment (the no-code-change guard): every orchestrator phase passes the flagset it layers on (the baseline for Phases 3-4 and pair trials, the running set for greedy steps, the incoming winning set for Phase 6), and an unchanged flagset is rejected with no knowledge-table row. It never skips when either fingerprint is unknown, and is listed in `cfm mine`'s summary as `flagsets_skipped_as_unchanged_code`. With `cfg.settle_seconds` (`cfm mine --settle-seconds`/`CFM_SETTLE_SECONDS`, default 0; 2026-10-31) it idles that long between the build and the bandwidth gate, so a timed run never starts straight off the build's load. The only agent module that exists; `knowledge_agent`/`hypothesis_agent`/`report_agent` are M2-M3. |
| `cfm/orchestrator.py` | Phase state machine (doc/DESIGN.md §5-6). `run_baseline()` (Phase 1, sec. 14 M2.5 item 2: shape — resource_dominance/vectorization_density/allocation_pressure — via `_characterize_baseline()`, which now tries `cfm/reference_matrix.py`'s external corpus lookup first and falls back to one local `deep-cpu --iterations 1` characterization trial only when no matching published entry exists, plus `BASELINE_WARMUP_REPETITIONS` real-but-excluded warm-up reps (since 2026-08-25 — a still-settling baseline was shown to widen `baseline.ci` enough to swallow a real Phase 4+ win; since 2026-10-26 that count is a minimum: warm-up continues until the last two reps agree within `WARMUP_SETTLE_PCT` (1%) and `cfg.warmup_min_seconds` has passed (`cfm mine --warmup-min-seconds`, default 180), up to `BASELINE_WARMUP_MAX_REPETITIONS` (8), because erie's 25-second coremark reps finished inside a 2-minute thermal transient) followed by `CONFIRMATION_REPETITIONS` cheap `quick`-profile calibration trials feeding `cfm/stats.py`'s CI; `_characterize_baseline()` stays the one isolated seam either shape source flows through), `generate_candidates()` (Phase 2: passes `baseline` itself — not just `baseline.resource_dominance` — through to `compilers/gcc.py`'s `candidate_flags_for_signature()` as its duck-typed `signature` argument, since M2's ranking pass (2026-08-26) needs `resource_dominance_pct`/`vectorization_density` too, not just `resource_dominance`; sec. 14 M2.5 item 3's `_filter_implausible_candidates()` still runs on top of that ranked list — drops a candidate only when *every* `topdown_signals` entry is confidently contradicted by the baseline's characterized shape, never on unknown/absent data; since 2026-10-22 the `resource_dominance`-based signals only count as contradicted when `resource_dominance_pct` >= `CONFIDENT_SHAPE_MIN_PCT` (55%), and since 2026-10-25 a flag in `SHAPE_EXEMPT_FLAGS` (`-flto`, since 2026-11-10 `-fno-math-errno`, and since 2026-11-30 `-mprefer-vector-width=256`, #45) is never excluded on shape at all; `cfm mine --no-shape-filter` (2026-10-27, after pts/himeno lost 11 of 15 candidates to a 61.9% memory-bound read) skips this filter entirely; ranking reorders what filtering leaves standing, it doesn't replace it), `screen_candidates()` (Phase 3, one cheap `quick`-profile trial per candidate, prunes only a clearly-worse point estimate against `BaselineResult.most_recent_ratio` — the last calibration rep, not the full-run mean, since 2026-08-24 — a still-settling baseline otherwise biases every screening delta negative regardless of the candidate's own real effect), `confirm_candidates()` (Phase 4, re-confirms each survivor against the baseline's CI via `_confirm_flagset()`'s calibration-profile reps — accept requires both non-overlapping CI *and* a delta clearing `MIN_PRACTICAL_SIGNIFICANCE_PCT`, M2.5 item 3's asymmetric bar — `check_regression()` as a sanity-only guardrail on accept, `knowledge` table upsert per single flag), `greedy_combine()` (Phase 5, cumulative greedy walk re-confirmed against the *current* running set each step via the same `_confirm_flagset()`, plus a bounded random-pair tournament evaluated against baseline that can still replace the greedy winner), `run_pgo_multiplier()` (Phase 6's PGO slice, 2026-08-22: real two-pass PGO layered on Phase 5's winning set via `_confirm_flagset()`'s same machinery with `phase="multiplier"`, always attempted since 2026-10-23 -- its shape-based skip, `GccCompiler.pgo_topdown_signals()`, was removed), `run_microarch_multiplier()` (Phase 6's microarch slice, 2026-08-23: tries `cfm/hostinfo.py`'s detected `-march=`/`-mtune=` pair independently, layered on whatever the prior Phase 6 stage left behind via a duck-typed `combination` argument — accepts either `CombinationResult` or another `MultiplierResult`, letting `cli.py` chain PGO → microarch; skipped when nothing's confidently detected or the winning set already has an `-march=`/`-mtune=` flag). LTO isn't a separate multiplier — it already flows through the ordinary Phase 2-5 per-flag path via its own catalog entry. `split_candidates_by_known_prior()`/`confirm_known_candidates()` (M4, 2026-08-23: cross-benchmark knowledge transfer — partitions Phase 2's candidates into a real-accepted-prior fast track, straight to Phase 4 confirmation, and everything else unchanged through the normal screen-then-confirm flow). |
| `cfm/reference_matrix.py` | `fetch_shape()` — read-only, fully anonymous (no WordPress login/credentials needed at all, confirmed live) external reference-matrix corpus lookup, doc/DESIGN.md §14 M2.5 item 2's deferred half. Walks `mvermeulen.org/workload`'s published page hierarchy directly (own minimal anonymous HTTP client), reuses `vendor/wspy`'s `web/counter_text.py` (direct pinned-submodule import, a deliberate narrow exception to "stable CLI only") to parse recovered `counters.txt` blocks, then scores the result via the real `wspy-archetype --run-guest` CLI. Degrades to `None` on any failure — no network, no matching page, nothing recoverable — never raises; `_characterize_baseline()`'s local `deep-cpu` trial is still the fallback. See CLAUDE.md's Non-obvious traps below for the anonymous-access/`.rendered`-vs-`.raw` finding and the (now-resolved) [wspy#278](https://github.com/mvermeulen/wspy/issues/278) `vectorization_density`/`allocation_pressure` gap. |
| `cfm/hostinfo.py` | `detect_microarch_flags()` — Phase 6's microarch-multiplier host detection, shelling out to `vendor/wspy`'s own `cpu_info` binary (a real, always-built Makefile target, not a debug tool) rather than re-deriving CPUID/vendor detection. Deliberately narrow: only maps the AMD `Zen5`/`Zen5c` core labels wspy can confidently distinguish to a concrete `-march=`/`-mtune=` value (`znver5`) — the ambiguous bare `Zen` bucket (covers Zen1-4, wspy's own enum has no finer distinction), Intel's generation-less buckets, and every ARM Cortex/Neoverse label are all left unmapped rather than guessed at, degrading to "nothing detected" (a clean skip, never a trial). `fastest_cpus()` (2026-10-23) — the online CPUs with the host's highest `cpuinfo_max_freq` (niwot's Zen5 cores, not its Zen5c ones), for pinning single-threaded SPECspeed runs. `read_package_power_watts()` (2026-08-24) — reads the real `amdgpu` hwmon driver's `power1_average` sensor (this APU's combined package power), a per-trial diagnostic sample wired into `run_one_trial()` to test the settling/drift investigation's STAPM hypothesis directly. |
| `cfm/agents/knowledge_agent.py` | `known_flags_for_cluster()` (M4, 2026-08-23) — the read side of cross-benchmark knowledge transfer (doc/DESIGN.md §8). Queries `cfm.db`'s `knowledge` table by `cluster_key` (a benchmark's own `resource_dominance`, already a shared vocabulary since M1/M2.5 — no separate wspy-archetype clustering step needed), returns `KnownFlag`s ordered by `mean_delta_pct` descending. `KnownFlag.qualifies_for_fast_track` (a strict majority of accepts, since 2026-10-22 -- any single accept before, which fast-tracked `-march=native` on one +48% outlier 11 times on `niwot`) is what `cfm/orchestrator.py`'s `split_candidates_by_known_prior()` uses to decide fast-tracking. |
| `cfm/cli.py` | `cfm measure`/`cfm init-db`/`cfm mine`. `mine` wires all five orchestrator phases plus Phase 6's PGO and microarch multipliers (`run_pgo_multiplier()`/`run_microarch_multiplier()`, chained — microarch layers on whatever PGO left behind — each skippable via `--skip-pgo`/`--skip-microarch`) in sequence, plus M4's cross-benchmark knowledge lookup (prints an `"info: known prior for ..."` line per known flag, splits candidates via `split_candidates_by_known_prior()` before screening), `--max-trials` best-effort-caps Phase 2's candidate list (the widest fan-out point — Phase 4/5/6's own trial count isn't separately capped yet), prints a plain JSON summary (`winning_flags`/`winning_ratio_mean` reflect the final Phase 6 result, `combination_winning_flags`/`combination_winning_ratio_mean` always show Phase 5's own unmodified result, `candidates_fast_tracked_from_prior_knowledge` lists M4's fast-tracked flags, plus `pgo_attempted`/`pgo_skip_reason`/`pgo_accepted` and the matching `microarch_*` trio) — no curated report yet, that's M3. |
| `scripts/bootstrap_wspy.sh` | Initializes + builds the `vendor/wspy` submodule ("wspy dependency" above). |
| `vendor/wspy` | Pinned wspy submodule — not part of this project's own code, never edited here. |

## Common edits

- **New workload/suite backend** (e.g. `workloads/spec_cpu2017.py`): implement `WorkloadBackend`'s
  four methods (`workloads/base.py`). `run_command()` must return an argv, not execute anything —
  see that file's docstring for why. Fork wspy's own `workload/cpu2017/run_test.sh` for the real
  `runcpu`/`shrc` mechanics rather than re-deriving them (doc/DESIGN.md §4.1's "existing groundwork"
  note).
- **New instrumentation backend** (e.g. a `perf stat`-only fallback): implement
  `InstrumentationBackend.characterize()` (`instrumentation/base.py`), returning the same
  `RunSignature` shape so nothing downstream needs to know which backend produced it.
- **New `cfm.db` field**: add the column to `schema/cfm_schema.sql` (applied via `executescript()`,
  so a fresh db always gets the latest DDL) *and* to `cfm/db.py`'s `_ADDED_COLUMNS`, which
  `ALTER TABLE`s it onto an existing db (`niwot`'s real `cfm.db` has rows worth keeping; a
  CHECK-constraint change can't be done this way and needs a table rebuild), bump `schema_meta.schema_version` in the same commit (MINOR/MAJOR per the
  "Schema and prompt-template versioning" section above), and update `doc/DESIGN.md` §7's SQL excerpt
  to match — the two have drifted out of sync once already by hand; don't let it happen again in code.
- **New `cfm db.py` accessor**: keep it a direct, obvious SQL statement (no ORM) — matches every
  existing accessor in that file.
