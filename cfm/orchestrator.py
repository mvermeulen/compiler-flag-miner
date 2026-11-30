"""Deterministic phase state machine -- doc/DESIGN.md sec. 5-6.

M1 scope (doc/DESIGN.md sec. 14): Phases 1 (baseline), 2 (candidate generation --
trivial, no signature-based filtering yet), 3 (screening), 4 (confirmation), and 5
(greedy combination). Phase 0 (preflight)/7 (finalize+report) are M1-adjacent or
later milestones, not this module's concern yet. Phase 6 (compounding
multipliers) has one slice implemented so far -- `run_pgo_multiplier()`'s real
two-pass PGO trial, 2026-08-22; LTO/microarch multipliers are still open.
"""

from __future__ import annotations

import itertools
import random
import statistics
import time
from dataclasses import dataclass, field
from typing import Optional

from . import db
from . import reference_matrix
from .agents.knowledge_agent import KnownFlag
from .agents.spec_agent import run_one_trial
from .compilers.base import FlagCandidate, RESOURCE_DOMINANCE_SIGNALS
from .compilers.gcc import GccCompiler
from .config import CfmConfig
from .hostinfo import detect_microarch_flags
from .instrumentation.base import InstrumentationBackend
from .stats import ConfidenceInterval, confidence_interval, non_overlapping
from .workloads import workload_for
from .workloads.base import WorkloadBackend

# Repeated-measurement count, doc/DESIGN.md sec. 6: Phase 1 (baseline) and Phase 4
# (confirmation)/5 (combination) all need >=3 confirmation-grade repetitions
# (wspy-summary's own "thin" threshold -- cfm/stats.py's
# ConfidenceInterval.verdict is "WARN:thin" below it) of the *same* flagset, each
# its own full SPEC build/run/measure cycle. Phase 3 (screening) is deliberately
# one cheap run each -- "exists to prune, not conclude" (doc/DESIGN.md sec. 6
# Phase 3).
#
# doc/DESIGN.md sec. 14 M2.5 item 2: "characterization" (workload shape --
# resource_dominance/vectorization_density/allocation_pressure) and "calibration"
# (the actual ratio) are split into two different wspy profiles/costs, since a
# confirmation-grade deep-cpu trial against a real SPEC benchmark measured in the
# hours on this host (PMU multiplexing -- 6 counter slots can't fit deep-cpu's
# full sweep in one pass) while shape only needs measuring once per baseline, not
# once per repetition. CHARACTERIZATION_* is spent exactly once per baseline
# (_characterize_baseline() below); CALIBRATION_* is what CONFIRMATION_REPETITIONS
# now actually repeats, for baseline (Phase 1) and every Phase 4/5 re-confirmation
# alike -- cheap enough that repeating it CONFIRMATION_REPETITIONS times for a CI
# is affordable where deep-cpu wasn't.
CONFIRMATION_REPETITIONS = 3
# Real, twice-independently-confirmed finding, not a hypothetical (CLAUDE.md's
# 2026-08-24/25 traps entries): baseline's own CONFIRMATION_REPETITIONS reps
# can still be visibly settling downward (e.g. 44.68 -> 43.44 -> 41.93,
# 727.cppcheck_r's own real run) by the time they're measured, immediately
# after Phase 1 starts with no warm-up at all -- unlike every later Phase
# 4/5/6 confirmation trial, which naturally benefits from whatever settling
# time has already elapsed earlier in the run. The 2026-08-24 fix
# (BaselineResult.most_recent_ratio) addressed Phase 3 screening's own point
# comparison; this addresses the deeper problem that a still-settling 3-rep
# sample also produces a too-wide baseline.ci -- confirmed live on
# 727.cppcheck_r to plausibly swallow a near-zero-variance, genuinely large
# PGO win (+11.05% against the settled reference, officially rejected against
# the unsettled one). These reps are real trials (real sustained load is what
# actually lets the system settle, not merely waiting), persisted to cfm.db
# like any other, just deliberately excluded from the ratios/CI that becomes
# `baseline.ci` -- cheap, bounded, one-time cost (BASELINE_WARMUP_REPETITIONS
# extra quick-profile trials per mining run, not per candidate).
# Deliberately does NOT address the separate, larger multi-hour *continuing*
# drift case (`782.lbm_r`'s own 2026-08-21 run, which never fully leveled off
# even after hours) -- a short, fixed warm-up can't fix a drift that keeps
# moving throughout the whole run's own duration; that's still a real, open,
# bigger design question.
BASELINE_WARMUP_REPETITIONS = 2
# Since 2026-10-26 BASELINE_WARMUP_REPETITIONS is a minimum. Warm-up continues
# until the last two warm-up ratios agree within WARMUP_SETTLE_PCT and at least
# cfg.warmup_min_seconds of warm-up time has passed, up to
# BASELINE_WARMUP_MAX_REPETITIONS reps. Two fixed reps were sized for SPEC's
# multi-minute trials; erie needs about 2 minutes of all-core load before the CPU
# temperature settles, which two 25-second coremark reps don't cover
# (doc/host_erie.md).
BASELINE_WARMUP_MAX_REPETITIONS = 8
WARMUP_SETTLE_PCT = 1.0
SCREENING_ITERATIONS = 1
CHARACTERIZATION_PROFILE = "deep-cpu"  # needs PR 1's multi-pass identity fix
CHARACTERIZATION_ITERATIONS = 1  # shape needs one measurement, not a 3-rep CI --
# the real repetition/robustness for characterization purposes comes from
# deep-cpu's own ~8-way pass-level multiplexing, not from stacking SPEC's own
# iteration count on top of it (confirmed with the user, doc/DESIGN.md sec. 14).
CALIBRATION_PROFILE = "quick"  # same underlying wspy profile as screening's own
# SCREENING_PROFILE -- named separately since the two are semantically distinct
# (screening prunes, calibration measures the number everything else compares
# against), not because they differ mechanically.
CALIBRATION_ITERATIONS = 1  # mirrors SCREENING_ITERATIONS's own reasoning: the
# robustness calibration wants comes from CONFIRMATION_REPETITIONS independent
# quick-profile trials feeding one CI, not from stacking SPEC's own within-trial
# iteration count on top of that too.
SCREENING_PROFILE = "quick"

# Phase 3's prune bar: a candidate whose single screening run's point-estimate
# ratio is more than this many percent *below* the baseline's mean is dropped as
# "clearly worse" without spending a confirmation-grade trial on it. Deliberately
# generous, not a statistical bar -- Phase 3 has no CI to lean on with just one run
# -- so a marginal or noisy-but-plausible result still reaches Phase 4 rather than
# being pruned on a single noisy measurement.
SCREENING_PRUNE_THRESHOLD_PCT = 5.0

# Phase 5's random-pair tournament is bounded to at most this many trials
# regardless of how many flags survived confirmation, "so it doesn't blow the
# budget" (doc/DESIGN.md sec. 6 Phase 5).
MAX_PAIR_TOURNAMENT_TRIALS = 10

# Phase 6's real two-pass PGO trial (doc/DESIGN.md sec. 6/15). Must match
# cfm/workloads/spec_cpu2026.py's own `_PGO_USE_FLAG` -- that module's
# generate_config() is what actually keys off this literal's presence to render
# the real PASS1_OPTIMIZE/PASS2_OPTIMIZE two-pass config instead of the flat
# single-OPTIMIZE-line shape; this constant just needs the same string, not an
# import of that module's own concrete-workload internals into this
# backend-agnostic orchestrator (cfm/workloads/base.py's `WorkloadBackend`
# abstraction is deliberately never assumed to be the SPEC one here).
PGO_FLAG = "-fprofile-use"

# doc/DESIGN.md sec. 14 M2.5 item 3: Phase 4/5's accept bar requires not just a
# statistically non-overlapping CI but a *practically* significant delta -- a
# technically-non-overlapping-but-tiny gain (the "0.8% up or 0.8% down" case)
# defaults to reject, not to spending more reps trying to resolve it
# (deliberately asymmetric with the reject path -- a false accept permanently
# pollutes the peak config and the cross-benchmark knowledge table, a false
# reject just misses a small real win). DESIGN.md's principled source for this
# threshold is the reference-matrix corpus's own historical stddev/cv_percent,
# once available for a given benchmark; that's not wired in yet (M2.5 item 2
# shipped without the reference-matrix integration), so this is the documented
# fixed fallback instead.
MIN_PRACTICAL_SIGNIFICANCE_PCT = 1.0

# Phase 2's resource_dominance-based exclusions only apply when the baseline's shape is a clear majority. Below this margin,
# the shape is a weak read and the excluded flag families can still be the big
# win: on niwot (doc/opportunities_niwot.md #8), four memory-bound benchmarks at
# 38-45% excluded LTO/PGO that later measured +3% to +16% (vpr, gcc, sqlite,
# abc), while zstd at 64% excluded them correctly. An unknown pct counts as not
# confident, same "absence of information never excludes" rule as everywhere else.
CONFIDENT_SHAPE_MIN_PCT = 55.0

# Flags Phase 2 never excludes on shape, however confident (2026-10-25, opportunity
# #28). On niwot a shape exclusion hid an LTO or PGO gain on five of six memory-bound
# benchmarks, the last at a confident 72.9% (829.abc_s, -flto +2.32%), and only zstd
# was right to exclude. Screening -flto costs one LTO build per mine. PGO was never
# a Phase 2 candidate; Phase 6 always tries it (PR #53). -fno-math-errno added
# 2026-11-10 (#30): its catalog tag is compute-bound, but what it does (inlining sqrt,
# treating libm calls as pure so loops around them vectorize) doesn't depend on the
# bottleneck. 736.ocio_r's --no-shape-filter re-mine accepted it at +4.00% alone and
# +2.10% on top of -march=native after a 58.5% memory-bound shape had excluded it.
# -mprefer-vector-width=256 added 2026-11-30 (#45): the vectorization_density read
# that excludes it comes from the -O3 baseline, which says little about the -march
# build the vector-width multiplier tries it on, and it's only tried where a winning
# set has an -march= (defer_vector_width_candidates()). 838.diamond_s's exclusion hid
# +1.16% on top of its -march=znver5 winner; on the two ntest mines it was flat.
SHAPE_EXEMPT_FLAGS = frozenset({"-flto", "-fno-math-errno", "-mprefer-vector-width=256"})


@dataclass
class BaselineResult:
    """Phase 1's output: the running baseline every subsequent trial is compared
    against, plus the characterized shape (resource_dominance/resource_dominance_pct/
    vectorization_density/allocation_pressure) Phase 2 filters *and* (M2) ranks on, and
    knowledge-transfer upserts key off. ``ci`` is computed only over calibration-
    grade (quick-profile) ratios -- doc/DESIGN.md sec. 14 M2.5 item 2's
    characterization/calibration split, see ``_characterize_baseline()``.
    """

    experiment_id: int
    flags: list[str]
    ratios: list[float]
    ci: ConfidenceInterval
    resource_dominance: Optional[str]
    # How dominant that shape actually is (0-100, e.g. 71.0 for a 71%-frontend-bound
    # read) -- wspy-archetype's own scorecard field, threaded through since M2 (doc/
    # DESIGN.md sec. 4.3's "retiring-high-narrow-margin" row needs a real "margin"
    # signal to judge by, not a guess; see cfm/compilers/gcc.py's ranking code).
    resource_dominance_pct: Optional[float] = None
    vectorization_density: Optional[str] = None
    allocation_pressure: Optional[str] = None
    trial_ids: list[int] = field(default_factory=list)
    # "reference-matrix:<machine-slug>" or "local-deep-cpu-trial" -- doc/DESIGN.md sec. 14 M2.5 item 2,
    # _characterize_baseline()'s own provenance tag. Surfaced through to cli.py's summary JSON so a
    # mining run's output visibly says which shape source it actually used, not just the values.
    characterization_source: Optional[str] = None
    # Median package power of the calibration reps (W), the reference
    # _low_power_rep_indices() checks confirmation reps against. None without a sensor.
    power_w: Optional[float] = None
    # Every usable baseline-flags ratio Phase 1 measured, in order: warm-up reps,
    # calibration reps (including ones the rerun rules later replaced), then the
    # re-runs. throttle_stop_reason() reads it; ``ratios`` above is only the kept
    # calibration reps.
    phase1_ratios: list[float] = field(default_factory=list)

    @property
    def most_recent_ratio(self) -> float:
        """The chronologically most recent calibration-grade ratio (``ratios[-1]``
        -- ``run_baseline()`` builds ``ratios`` via sequential appends, so this is
        genuinely the last-measured rep, not just the last list element by
        convention). ``screen_candidates()`` (Phase 3) compares against this
        instead of ``ci.mean`` -- confirmed live, 2026-08-24 (CLAUDE.md's
        Non-obvious traps log, the `750.sealcrypto_r` entry): baseline's own reps
        can still be visibly settling (e.g. 56.18 -> 54.80 -> 52.09) by the time
        Phase 3 starts immediately afterward, and comparing every screening trial
        against the full-run *mean* (pulled up by the earlier, higher reps) rather
        than wherever the benchmark's throughput had actually settled to biases
        every subsequent screening delta negative, regardless of the candidate
        flag's own real effect -- a real, non-hypothetical cause of a false prune,
        not just added noise. Falls back to ``ci.mean`` if ``ratios`` is somehow
        empty (`run_baseline()` itself never returns a `BaselineResult` with no
        usable ratio -- see its own `raise RuntimeError` -- but a hand-rolled
        `BaselineResult` built directly, e.g. in a test fixture, could still hit
        this; degrade rather than crash).
        """
        return self.ratios[-1] if self.ratios else self.ci.mean


@dataclass
class ScreeningOutcome:
    """One Phase 3 result. ``survived`` candidates are Phase 4's (PR 5) input --
    everything else, including a build/validate failure, is a documented negative
    result already persisted as a trial + hypothesis row, per doc/DESIGN.md sec. 6
    Phase 4's "a documented negative result is exactly the kind of learning that
    should transfer" (screening failures are exactly as informative as
    confirmation-stage ones for this purpose).
    """

    candidate: FlagCandidate
    trial_id: int
    ratio: Optional[float]
    delta_vs_baseline_pct: Optional[float]
    survived: bool
    reason: str
    # The flag left the built code identical to the baseline's, so the timed
    # run was skipped (run_one_trial()'s skip_if_same_code_as).
    unchanged: bool = False


# A confirmation (or baseline calibration) rep more than this far below the
# fastest of its sibling reps is re-run and replaced before the CI is computed,
# up to MAX_SLOW_REP_RERUNS times per flagset. Same-flags reps on niwot normally
# agree within about 1%. The rule is one-sided because the slowdowns seen here
# only ever slow a run: 777.zstd_r's trial 542 (12.20 against 17.08-17.22, all 16
# copies uniformly slow) and 782.lbm_r's memory-bandwidth throttle (ratios from
# 6.33 down to 3.02 for the same -O3 binary,
# doc/lbm_swing_investigation.2026-10-23.md), which could leave two of three reps
# slow -- the symmetric "exactly one outlier from the median" rule this replaced
# (2026-10-22) left those as measured.
SLOW_REP_RERUN_PCT = 10.0
MAX_SLOW_REP_RERUNS = 3

# A second slow-rep rule for precise measurements, where 10% is far too coarse
# (2026-10-27): with three or more reps, a rep is also re-run when it sits below
# the slowest of its siblings by more than SPREAD_RERUN_FACTOR times the
# siblings' own spread, and by at least SPREAD_RERUN_MIN_PCT. On erie's tscp
# mine, trial 215 ran 5.5% slow while its two siblings agreed within 0.2%; it
# widened the greedy step's CI to +-7.8% and got -funroll-loops rejected, a flag
# Phase 4 had just accepted (doc/mining_results.pts_tscp-1.2.2.2026-10-27.md).
# Across erie's experiments 3, 4 and 7 this rule flags only that rep; coremark's
# ~1%-low reps stay under the 2% floor.
SPREAD_RERUN_FACTOR = 4.0
SPREAD_RERUN_MIN_PCT = 2.0

# After Phase 4, one extra baseline-flags rep checks that the baseline hasn't
# drifted. It's flagged (logged and reported, never used to change a verdict)
# when it falls outside baseline.ci *and* differs from the mean by at least this
# much. 729.abc_r's calibration sampled about 0.5% low, found only by a later
# hand re-measure (doc/opportunities_niwot.md #7).
BASELINE_RECHECK_WARN_PCT = 0.5

# With cfg.power_check on, a rep whose package power during the run
# (run_one_trial()'s median of samples) reads more than this far below the
# reference is re-run like a slow rep, after LOW_POWER_RERUN_IDLE_S of idle. The
# reference is the baseline calibration reps' median power for confirmation reps,
# and the highest-power sibling for calibration reps. A confirmation rep also has
# to read that far below its highest-power sibling (when it has one), so a
# flagset whose code draws less power on every rep isn't re-run: on 821.gcc_s
# every PGO build ran at 33-34 W against -O3's 37 W, and the old rule re-ran all
# four PGO flagsets three times each for the same numbers (12 of 71 trials,
# doc/opportunities_niwot.md #33). On erie under the `balanced`
# profile, power fell from about 24 W to 20 W partway through a coremark mine and
# the score fell with it (r = 0.90), biasing every later delta by about -3%
# (doc/mining_results.pts_coremark-1.0.1.2026-10-26.md). Under `performance` it
# held within about 2%.
LOW_POWER_RERUN_PCT = 8.0
LOW_POWER_RERUN_IDLE_S = 30.0

# A mine stops after Phase 1 when at least THROTTLE_STOP_MIN_SLOW_REPS of the
# baseline's own reps (warm-up, calibration and re-runs alike) read more than
# THROTTLE_STOP_PCT below the fastest one: the same binary running on two or more
# throttle levels, which no later phase can measure through
# (doc/opportunities_niwot.md #37 (b)). On niwot, 782.lbm_r, 749.fotonik3d_r and
# 765.roms_r had 4, 10 and 6 such reps; they spent 24-40 hours each for a 0.0%
# result, a false accept and two throttled -march=native rejects in the knowledge
# table. Every clean mine there had none (palm_r's bimodal -O3 spread 3.9%), and
# both 854.graph500_s mines (OpenMP noise, #36) had at most one. Two, not one, so
# a single outlier rep (777.zstd_r's trial 542) doesn't stop a mine.
THROTTLE_STOP_PCT = 10.0
THROTTLE_STOP_MIN_SLOW_REPS = 2

# Indirection so tests can replace the clock and the idle wait.
_clock = time.monotonic
_sleep = time.sleep


def _slow_rep_reason(ratios: list[float], i: int) -> Optional[str]:
    """Why ``ratios[i]`` counts as a slow rep, or None. Either rule is enough:
    more than ``SLOW_REP_RERUN_PCT`` below the fastest rep, or (with at least two
    siblings) more than ``SPREAD_RERUN_FACTOR`` times the siblings' spread, and at
    least ``SPREAD_RERUN_MIN_PCT``, below the slowest sibling."""
    fastest = max(ratios)
    if fastest <= 0:
        return None
    r = ratios[i]
    if (fastest - r) / fastest * 100.0 > SLOW_REP_RERUN_PCT:
        return f"ratio {r:.6g} vs fastest sibling {fastest:.6g} (more than {SLOW_REP_RERUN_PCT:g}% below)"
    siblings = ratios[:i] + ratios[i + 1:]
    if len(siblings) >= 2 and min(siblings) > 0:
        spread_pct = (max(siblings) - min(siblings)) / max(siblings) * 100.0
        gap_pct = (min(siblings) - r) / min(siblings) * 100.0
        if gap_pct > max(SPREAD_RERUN_MIN_PCT, SPREAD_RERUN_FACTOR * spread_pct):
            return (
                f"ratio {r:.6g} is {gap_pct:.2f}% below the slowest sibling {min(siblings):.6g}, "
                f"whose siblings agree within {spread_pct:.2f}% (more than {SPREAD_RERUN_FACTOR:g}x "
                f"that spread and at least {SPREAD_RERUN_MIN_PCT:g}%)"
            )
    return None


def _slow_rep_indices(ratios: list[float]) -> list[int]:
    """Indices of the ratios ``_slow_rep_reason()`` flags, slowest first. Empty
    with fewer than two ratios."""
    if len(ratios) < 2:
        return []
    slow = [i for i in range(len(ratios)) if _slow_rep_reason(ratios, i) is not None]
    return sorted(slow, key=lambda i: ratios[i])


def _low_power_rep_indices(
    cfg: CfmConfig, measured: list[dict], power_reference: Optional[float],
) -> tuple[list[int], Optional[float]]:
    """Indices of the reps whose ``package_power_w`` is more than
    ``LOW_POWER_RERUN_PCT`` below the reference, lowest power first, plus the
    reference used. The reference is ``power_reference`` when given, else the
    highest sibling reading. With ``power_reference`` and at least two readings, a
    rep must also be that far below the highest sibling, so reps that all read low
    together (the flagset's own power, not a dip) are left alone. Empty unless
    ``cfg.power_check`` is on; reps with no reading are never flagged."""
    if not cfg.power_check:
        return [], None
    powers = [r.get("package_power_w") for r in measured]
    known = [p for p in powers if p is not None]
    reference = power_reference if power_reference is not None else (max(known) if known else None)
    if reference is None or reference <= 0:
        return [], reference
    floor = reference * (1.0 - LOW_POWER_RERUN_PCT / 100.0)
    if power_reference is not None and len(known) >= 2:
        floor = min(floor, max(known) * (1.0 - LOW_POWER_RERUN_PCT / 100.0))
    low = [i for i, p in enumerate(powers) if p is not None and p < floor]
    return sorted(low, key=lambda i: powers[i]), reference


def _rerun_slow_reps(
    cfg: CfmConfig, measured: list[dict], rerun, power_reference: Optional[float] = None,
) -> tuple[list[dict], list[dict]]:
    """Re-runs the reps of ``measured`` (trial-result dicts with a usable ratio)
    that ``_slow_rep_indices()`` flags, slowest first, then those
    ``_low_power_rep_indices()`` flags (only with ``cfg.power_check``), lowest
    power first, one ``rerun()`` call each, until none is left or
    ``MAX_SLOW_REP_RERUNS`` re-runs have been spent. A low-power re-run waits
    ``LOW_POWER_RERUN_IDLE_S`` first. Returns ``(measured with each replaced rep
    swapped out, every re-run made)``. A replaced rep's trial row stays in cfm.db
    with a hypothesis saying why it was excluded. A re-run with no usable ratio
    keeps the flagged rep and stops, rather than spending more trials on a build
    or validate that's failing."""
    replacements: list[dict] = []
    while len(replacements) < MAX_SLOW_REP_RERUNS:
        slow = _slow_rep_indices([r["ratio"] for r in measured])
        low_power, reference = ([], None) if slow else _low_power_rep_indices(cfg, measured, power_reference)
        if not slow and not low_power:
            break
        idx = slow[0] if slow else low_power[0]
        rep = measured[idx]
        if slow:
            why = _slow_rep_reason([r["ratio"] for r in measured], idx)
            kind = "slow rep"
        else:
            why = (
                f"package power {rep['package_power_w']:.2f} W vs reference {reference:.2f} W "
                f"(more than {LOW_POWER_RERUN_PCT:g}% below)"
            )
            kind = "low-power rep"
            _sleep(LOW_POWER_RERUN_IDLE_S)
        replacement = rerun()
        replacements.append(replacement)
        conn = db.connect(cfg.db_path)
        try:
            if replacement.get("ratio") is None:
                db.record_hypothesis(
                    conn, trial_id=rep["trial_id"], proposed_by="rule",
                    rationale=(
                        f"{kind}: {why}; re-run as trial {replacement['trial_id']} produced no "
                        f"usable ratio, so the {kind} was kept"
                    ),
                )
                print(
                    f"info: {kind} (trial {rep['trial_id']}, ratio {rep['ratio']:.6g}) re-run as "
                    f"trial {replacement['trial_id']} produced no ratio -- kept it"
                )
                break
            db.record_hypothesis(
                conn, trial_id=rep["trial_id"], proposed_by="rule",
                rationale=(
                    f"{kind} excluded from the CI: {why}; replaced by re-run "
                    f"trial {replacement['trial_id']} (ratio {replacement['ratio']:.6g})"
                ),
            )
            db.record_hypothesis(
                conn, trial_id=replacement["trial_id"], proposed_by="rule",
                rationale=f"re-run replacing {kind} trial {rep['trial_id']} (ratio {rep['ratio']:.6g})",
            )
        finally:
            conn.close()
        print(
            f"info: {kind} (trial {rep['trial_id']}, ratio {rep['ratio']:.6g}; {why}) replaced by "
            f"re-run trial {replacement['trial_id']} (ratio {replacement['ratio']:.6g})"
        )
        measured = measured[:idx] + [replacement] + measured[idx + 1:]
    return measured, replacements


def _characterize_baseline(
    cfg: CfmConfig,
    *,
    benchmark: str,
    base_flags: list[str],
    workload: Optional[WorkloadBackend],
    instrumentation: Optional[InstrumentationBackend],
    reference_matrix_fetch=reference_matrix.fetch_shape,
) -> dict:
    """doc/DESIGN.md sec. 14 M2.5 item 2: shape (``resource_dominance``/
    ``vectorization_density``/``allocation_pressure``), not the ratio -- tried first
    against the external reference-matrix corpus (``reference_matrix.fetch_shape()``,
    read-only/anonymous, ~a few HTTP calls), falling back to exactly one local
    ``deep-cpu`` characterization-grade trial (``CHARACTERIZATION_ITERATIONS`` -- shape
    needs one measurement, not a repetition-based CI) only when no matching published
    entry exists yet. This was a single local trial only until 2026-08-20; this
    function was already kept deliberately isolated for exactly this swap (see git
    history) -- ``run_baseline()`` and everything downstream only consume the
    resulting shape fields, never how they were obtained.

    ``reference_matrix_fetch`` is injectable so tests can force the local-trial path
    deterministically (a lambda returning ``None``) without a real network call --
    the default real function takes only ``(cfg, benchmark)``, matching
    ``reference_matrix.fetch_shape()``'s own signature exactly.

    The experiment row is created here unconditionally (not inside ``run_one_trial()``
    via ``experiment_id=None`` as before) since the reference-matrix path needs one
    regardless of whether a real local trial happens at all.
    """
    conn = db.connect(cfg.db_path)
    try:
        experiment_id = db.create_experiment(
            conn, benchmark=benchmark, hostname=cfg.hostname, compiler="gcc",
        )
    finally:
        conn.close()

    shape = reference_matrix_fetch(cfg, benchmark)
    if shape is not None:
        return {
            "experiment_id": experiment_id,
            "trial_id": None,
            "resource_dominance": shape.get("resource_dominance"),
            "resource_dominance_pct": shape.get("resource_dominance_pct"),
            "vectorization_density": shape.get("vectorization_density"),
            "allocation_pressure": shape.get("allocation_pressure"),
            "characterization_source": "reference-matrix:%s" % shape.get("source_machine", "?"),
        }

    result = run_one_trial(
        cfg, benchmark=benchmark, flags=base_flags, phase="confirmation",
        profile=CHARACTERIZATION_PROFILE, iterations=CHARACTERIZATION_ITERATIONS,
        experiment_id=experiment_id, workload=workload, instrumentation=instrumentation,
    )
    result.setdefault("characterization_source", "local-deep-cpu-trial")
    return result


def _warmup_settled(ratios: list[float]) -> bool:
    """The last two warm-up ratios agree within ``WARMUP_SETTLE_PCT``."""
    if len(ratios) < 2:
        return False
    a, b = ratios[-2], ratios[-1]
    top = max(abs(a), abs(b))
    return top == 0 or abs(a - b) / top * 100.0 <= WARMUP_SETTLE_PCT


def run_baseline(
    cfg: CfmConfig,
    *,
    benchmark: str,
    base_flags: list[str],
    workload: Optional[WorkloadBackend] = None,
    instrumentation: Optional[InstrumentationBackend] = None,
    reference_matrix_fetch=reference_matrix.fetch_shape,
) -> BaselineResult:
    """doc/DESIGN.md sec. 6 Phase 1, sec. 14 M2.5 item 2: one characterization-grade
    trial (``_characterize_baseline()``, shape only -- its ratio is *not* part of
    the CI sample, so a deep-cpu-profile measurement never mixes with quick-profile
    ones in the same statistic), ``BASELINE_WARMUP_REPETITIONS`` real warm-up reps
    (real trials, deliberately excluded from the CI below -- see that constant's
    own docstring for the real 2026-08-24/25 finding that motivated this), then
    ``CONFIRMATION_REPETITIONS`` calibration-grade trials (``quick`` profile, cheap
    enough to repeat for a real CI where ``deep-cpu`` wasn't) establishing the
    running baseline every subsequent trial compares against. ``reference_matrix_fetch``
    passes straight through to ``_characterize_baseline()`` -- see its own docstring.
    """
    char_result = _characterize_baseline(
        cfg, benchmark=benchmark, base_flags=base_flags,
        workload=workload, instrumentation=instrumentation,
        reference_matrix_fetch=reference_matrix_fetch,
    )
    experiment_id = char_result["experiment_id"]
    resource_dominance = char_result.get("resource_dominance")
    resource_dominance_pct = char_result.get("resource_dominance_pct")
    vectorization_density = char_result.get("vectorization_density")
    allocation_pressure = char_result.get("allocation_pressure")
    characterization_source = char_result.get("characterization_source")
    # None when characterization came from the reference matrix -- no real trial
    # happened, nothing to add to the budget-spent list (doc/DESIGN.md sec. 14 M2.5
    # item 2: this is a strict improvement on top of the local-trial path's own
    # budget cost, not just a time saving).
    trial_ids: list[int] = [char_result["trial_id"]] if char_result["trial_id"] is not None else []

    # Warm-up reps: real trials under real sustained load (that's what actually
    # lets the system settle, not merely waiting) -- persisted to cfm.db like any
    # other trial (counted in trial_ids, so --max-trials budgeting stays
    # accurate), but their ratios are deliberately never fed into the
    # ratios/CI below. See BASELINE_WARMUP_REPETITIONS's own comment.
    conn = db.connect(cfg.db_path)
    try:
        warmup_ratios: list[float] = []
        warmup_started = _clock()
        while True:
            warmup_result = run_one_trial(
                cfg, benchmark=benchmark, flags=base_flags, phase="confirmation",
                profile=CALIBRATION_PROFILE, iterations=CALIBRATION_ITERATIONS,
                experiment_id=experiment_id, workload=workload, instrumentation=instrumentation,
            )
            trial_ids.append(warmup_result["trial_id"])
            db.record_hypothesis(
                conn, trial_id=warmup_result["trial_id"], proposed_by="rule",
                rationale=(
                    "baseline warm-up rep -- deliberately excluded from the calibration "
                    "ratios/CI below (CLAUDE.md's 2026-08-24/25 traps entry: baseline's "
                    "own early reps can still be visibly settling, and a still-settling "
                    "CI has been shown to swallow real Phase 4+ wins, not just Phase 3 "
                    "screening noise)"
                ),
            )
            if warmup_result.get("ratio") is None:
                break  # nothing to settle on; the calibration reps fail loudly if this persists
            warmup_ratios.append(warmup_result["ratio"])
            if len(warmup_ratios) < BASELINE_WARMUP_REPETITIONS:
                continue
            elapsed = _clock() - warmup_started
            settled = _warmup_settled(warmup_ratios)
            if (settled and elapsed >= cfg.warmup_min_seconds) or len(warmup_ratios) >= BASELINE_WARMUP_MAX_REPETITIONS:
                note = (
                    f"baseline warm-up {'settled' if settled else 'NOT settled'} after "
                    f"{len(warmup_ratios)} reps, {elapsed:.0f} s (last two "
                    f"{warmup_ratios[-2]:.6g}, {warmup_ratios[-1]:.6g}; settle bar {WARMUP_SETTLE_PCT:g}%, "
                    f"minimum {cfg.warmup_min_seconds:g} s)"
                )
                db.record_hypothesis(conn, trial_id=warmup_result["trial_id"], proposed_by="rule", rationale=note)
                print(f"info: {note}")
                break
    finally:
        conn.close()

    def calibration_rep():
        return run_one_trial(
            cfg, benchmark=benchmark, flags=base_flags, phase="confirmation",
            profile=CALIBRATION_PROFILE, iterations=CALIBRATION_ITERATIONS,
            experiment_id=experiment_id, workload=workload, instrumentation=instrumentation,
        )

    measured: list[dict] = []
    wspy_run_refs: list[str] = []
    for _ in range(CONFIRMATION_REPETITIONS):
        result = calibration_rep()
        trial_ids.append(result["trial_id"])
        if result.get("ratio") is not None:
            measured.append(result)
        if result.get("wspy_run_ref"):
            wspy_run_refs.append(result["wspy_run_ref"])
    phase1_ratios = warmup_ratios + [r["ratio"] for r in measured]
    measured, replacements = _rerun_slow_reps(cfg, measured, calibration_rep)
    trial_ids.extend(r["trial_id"] for r in replacements)
    phase1_ratios += [r["ratio"] for r in replacements if r.get("ratio") is not None]
    ratios = [r["ratio"] for r in measured]
    powers = [r["package_power_w"] for r in measured if r.get("package_power_w") is not None]
    power_w = statistics.median(powers) if powers else None

    if not ratios:
        # Every individual run_one_trial() call above returned normally (no
        # exception -- spec_agent.py's own except-and-mark-failed doesn't apply
        # here), just with no usable ratio; this experiment can't proceed as a
        # baseline, so mark it failed ourselves rather than leaving it stuck at
        # `running` (CLAUDE.md's Non-obvious traps log, 2026-08-20 entry).
        conn = db.connect(cfg.db_path)
        try:
            db.finish_experiment(conn, experiment_id, status="failed")
        finally:
            conn.close()
        raise RuntimeError(
            f"baseline for {benchmark!r} produced no valid ratio across "
            f"{CONFIRMATION_REPETITIONS} calibration repetitions -- see trials "
            f"{trial_ids} in cfm.db"
        )

    ci = confidence_interval(ratios)
    conn = db.connect(cfg.db_path)
    try:
        if wspy_run_refs:
            # The first *calibration* trial's ref, not the characterization
            # trial's -- everything else this experiment measures/compares is a
            # calibration-profile (quick) run too, so this stays apples-to-apples
            # for whatever wspy-summary --check-regression does with it.
            db.set_baseline_run_ref(conn, experiment_id, wspy_run_refs[0])
    finally:
        conn.close()

    return BaselineResult(
        experiment_id=experiment_id, flags=base_flags, ratios=ratios, ci=ci,
        resource_dominance=resource_dominance,
        resource_dominance_pct=resource_dominance_pct,
        vectorization_density=vectorization_density,
        allocation_pressure=allocation_pressure,
        trial_ids=trial_ids,
        characterization_source=characterization_source,
        power_w=power_w,
        phase1_ratios=phase1_ratios,
    )


def throttle_stop_reason(baseline: BaselineResult) -> Optional[str]:
    """Why the mine should stop after Phase 1 because its baseline ran on more
    than one throttle level, or None. See ``THROTTLE_STOP_PCT``."""
    ratios = baseline.phase1_ratios
    if not ratios or max(ratios) <= 0:
        return None
    fastest = max(ratios)
    floor = fastest * (1.0 - THROTTLE_STOP_PCT / 100.0)
    slow = [r for r in ratios if r < floor]
    if len(slow) < THROTTLE_STOP_MIN_SLOW_REPS:
        return None
    return (
        f"{len(slow)} of {len(ratios)} baseline reps read more than {THROTTLE_STOP_PCT:g}% below the "
        f"fastest ({fastest:.6g}): {', '.join(f'{r:.6g}' for r in slow)}. The baseline ran on more "
        f"than one throttle level, so the mine stopped after Phase 1 (doc/opportunities_niwot.md #37)"
    )


# RESOURCE_DOMINANCE_SIGNALS moved to compilers/base.py (2026-08-26, M2) -- shared
# with gcc.py's own ranking pass, one source of truth for the vocabulary instead
# of two modules each keeping a copy in sync by hand. "retiring-high-narrow-margin"
# is deliberately never excluded here (see _signal_is_implausible()'s docstring).


def _signal_is_implausible(signal: str, baseline: BaselineResult) -> bool:
    """doc/DESIGN.md sec. 14 M2.5 item 3: is ``signal`` (one entry of a
    ``FlagCandidate.topdown_signals`` list) confidently contradicted by
    ``baseline``'s characterized shape? Only ever returns True on a *confident*
    mismatch -- absence of information (``None``/``"unknown"``) never counts as
    implausible, matching "de-prioritize/exclude a category whose relevant signal
    is essentially *absent*," not "exclude whenever unsure." ``"retiring-high-
    narrow-margin"`` is never flagged here -- doc/DESIGN.md sec. 4.3's own table
    calls it a "low priority, not exclude" signal (diminishing returns, not
    implausibility), never an *exclude* one -- M2 (``cfm/compilers/gcc.py``'s
    ranking pass, using ``baseline.resource_dominance_pct`` as the real "margin"
    field this function still doesn't have/use) is where it actually affects
    anything, by de-prioritizing the *other* compute-bound-tagged candidates
    relative to ``-march=<uarch>``, not by excluding here.
    """
    if signal == "vectorization-density-high":
        return baseline.vectorization_density == "low"
    if signal == "memory-bound-corroborated":
        if (
            _shape_is_confident(baseline)
            and baseline.resource_dominance is not None
            and baseline.resource_dominance != "memory-bound"
        ):
            return True
        return False  # memory_attribution isn't tracked on BaselineResult (M1 scope)
    if signal in RESOURCE_DOMINANCE_SIGNALS:
        return (
            _shape_is_confident(baseline)
            and baseline.resource_dominance is not None
            and baseline.resource_dominance != signal
        )
    return False


def _shape_is_confident(baseline: BaselineResult) -> bool:
    """Is ``baseline.resource_dominance`` a clear enough majority to exclude
    candidates on? See ``CONFIDENT_SHAPE_MIN_PCT``. Only gates the
    resource_dominance-based signals; ``vectorization-density-high`` has its own
    low/moderate/high bucketing and isn't affected.
    """
    pct = baseline.resource_dominance_pct
    return pct is not None and pct >= CONFIDENT_SHAPE_MIN_PCT


def _filter_implausible_candidates(
    candidates: list[FlagCandidate], baseline: BaselineResult,
) -> list[FlagCandidate]:
    """doc/DESIGN.md sec. 14 M2.5 item 3's "first, cheapest line of defense":
    drop a candidate only when *every one* of its ``topdown_signals`` is
    confidently contradicted by ``baseline``'s characterized shape (a candidate
    with no signals, or with at least one plausible/unknown signal among several,
    is always kept -- excluding only requires the whole claim to be implausible,
    not any part of it). Logged to stderr, not persisted -- there's no trial row
    to attach a hypothesis to for a candidate that never ran. A flag in
    ``SHAPE_EXEMPT_FLAGS`` is always kept, with a note when it would have been
    excluded.
    """
    if baseline.resource_dominance is not None and not _shape_is_confident(baseline):
        print(
            f"info: baseline shape {baseline.resource_dominance!r} at "
            f"{baseline.resource_dominance_pct}% is below the {CONFIDENT_SHAPE_MIN_PCT:g}% "
            "confidence margin -- not excluding any candidate on resource_dominance"
        )
    survivors = []
    for candidate in candidates:
        if candidate.topdown_signals and all(
            _signal_is_implausible(s, baseline) for s in candidate.topdown_signals
        ):
            if candidate.flag in SHAPE_EXEMPT_FLAGS:
                print(
                    f"info: keeping {candidate.flag!r} although its topdown_signals "
                    f"{candidate.topdown_signals} don't match the baseline shape "
                    f"({baseline.resource_dominance!r} at {baseline.resource_dominance_pct}%) "
                    "-- never excluded on shape"
                )
                survivors.append(candidate)
                continue
            print(
                f"info: excluding {candidate.flag!r} from Phase 2 candidates -- "
                f"topdown_signals {candidate.topdown_signals} implausible given baseline shape "
                f"(resource_dominance={baseline.resource_dominance!r} at "
                f"{baseline.resource_dominance_pct}%, "
                f"vectorization_density={baseline.vectorization_density!r})"
            )
            continue
        survivors.append(candidate)
    return survivors


def generate_candidates(
    cfg: CfmConfig, *, benchmark: str, baseline: BaselineResult,
    compiler: Optional[GccCompiler] = None, shape_filter: bool = True,
) -> list[FlagCandidate]:
    """doc/DESIGN.md sec. 6 Phase 2: every catalog entry applicable to this
    benchmark's language(s), signature-*ranked* then filtered. ``baseline`` itself
    (not just ``baseline.resource_dominance``) is passed through as
    ``candidate_flags_for_signature()``'s ``signature`` argument -- duck-typed the
    same way Phase 6's multiplier-chaining already accepts either
    ``CombinationResult`` or ``MultiplierResult`` (both exposing ``.winning_flags``/
    ``.winning_ci`` under the same names): ``compilers/gcc.py``'s M2 ranking reads
    ``.resource_dominance``/``.resource_dominance_pct``/``.vectorization_density``
    off whatever's passed, and ``BaselineResult`` already exposes all three, so no
    new type is needed just to carry them across this module boundary.
    ``_filter_implausible_candidates()`` then drops only a candidate whose every
    ``topdown_signals`` entry is confidently contradicted by the baseline's
    already-characterized shape -- "never spend a trial on a mechanically-
    implausible flag" -- a distinct, still-real *exclude* pass on top of ranking,
    not replaced by it: ranking only reorders what filtering leaves standing.
    ``shape_filter=False`` (``cfm mine --no-shape-filter``) skips that pass and
    keeps every ranked candidate: on pts/himeno (2026-10-27) a 61.9% memory-bound
    read excluded 11 of 15 flags, the fast-math family among them, from a
    vectorized floating-point solver.
    """
    compiler = compiler or GccCompiler()
    languages = workload_for(cfg, benchmark).benchmark_languages(benchmark)
    candidates = compiler.candidate_flags_for_signature(baseline, languages)
    if not shape_filter:
        print("info: --no-shape-filter -- keeping every candidate whatever the baseline shape")
        return candidates
    return _filter_implausible_candidates(candidates, baseline)


def screen_candidates(
    cfg: CfmConfig,
    *,
    experiment_id: int,
    benchmark: str,
    baseline: BaselineResult,
    candidates: list[FlagCandidate],
    workload: Optional[WorkloadBackend] = None,
    instrumentation: Optional[InstrumentationBackend] = None,
) -> list[ScreeningOutcome]:
    """doc/DESIGN.md sec. 6 Phase 3: each candidate flag tried individually, one
    cheap run at the ``quick`` profile -- prunes only a *clearly* worse point
    estimate against ``baseline.most_recent_ratio`` (not ``baseline.ci.mean`` --
    see that property's own docstring for the real, live 2026-08-24 finding that
    motivated the change: comparing against the full-run mean while baseline is
    still settling systematically biases every screening delta negative); no CI
    needed at this stage ("exists to prune, not conclude"). A build/validate
    failure survives=False too (a real, persisted negative result), distinguished
    from a "measured but worse" reject by its ``reason`` text and ``ratio is None``.
    """
    outcomes: list[ScreeningOutcome] = []
    conn = db.connect(cfg.db_path)
    try:
        for candidate in candidates:
            # baseline.flags + [candidate.flag], never candidate.flag alone --
            # confirmed live, 2026-08-22 (CLAUDE.md's Non-obvious traps log):
            # testing a candidate flag in total isolation means no -O level at
            # all reaches the compiled binary, a ~-O0-vs--O3 comparison, not
            # "does this flag help on top of the baseline" -- this was masked
            # the whole time by the basepeak bug (nothing built for real before
            # its fix), so it had zero observable effect until now.
            result = run_one_trial(
                cfg, benchmark=benchmark, flags=baseline.flags + [candidate.flag], phase="screening",
                profile=SCREENING_PROFILE, iterations=SCREENING_ITERATIONS,
                experiment_id=experiment_id, workload=workload, instrumentation=instrumentation,
                skip_if_same_code_as=baseline.flags,
            )
            ratio = result.get("ratio")

            if result.get("unchanged_from_trial_id") is not None:
                outcome = ScreeningOutcome(
                    candidate=candidate, trial_id=result["trial_id"], ratio=None,
                    delta_vs_baseline_pct=None, survived=False, unchanged=True,
                    reason=(
                        f"no code change: {candidate.flag} builds the same executables as the baseline "
                        f"(trial {result['unchanged_from_trial_id']}), so it can't change the ratio"
                    ),
                )
            elif ratio is None:
                outcome = ScreeningOutcome(
                    candidate=candidate, trial_id=result["trial_id"], ratio=None,
                    delta_vs_baseline_pct=None, survived=False,
                    reason=f"no usable ratio (build_status={result['build_status']!r})",
                )
            else:
                reference = baseline.most_recent_ratio
                delta_pct = (ratio - reference) / reference * 100.0
                survived = delta_pct >= -SCREENING_PRUNE_THRESHOLD_PCT
                outcome = ScreeningOutcome(
                    candidate=candidate, trial_id=result["trial_id"], ratio=ratio,
                    delta_vs_baseline_pct=delta_pct, survived=survived,
                    reason=(
                        f"screening ratio {ratio:.6g} vs baseline's most recent "
                        f"calibration rep {reference:.6g} ({delta_pct:+.2f}%)"
                    ),
                )

            db.record_hypothesis(
                conn, trial_id=result["trial_id"], proposed_by="rule", rationale=outcome.reason,
            )
            outcomes.append(outcome)
    finally:
        conn.close()

    return outcomes


@dataclass
class ConfirmationOutcome:
    """One Phase 4/5 result: ``flags`` is the exact flagset re-confirmed (a single
    candidate's flag for Phase 4, a cumulative or pair set for Phase 5). ``ci`` is
    ``None`` iff every repetition failed to produce a usable ratio -- a real,
    persisted negative result (each repetition's own trial row already recorded
    why), rejected outright since there's nothing to compute a CI from.
    """

    flags: list[str]
    trial_ids: list[int]
    ratios: list[float]
    ci: Optional[ConfidenceInterval]
    delta_vs_baseline_pct: Optional[float]
    accepted: bool
    reason: str
    # The flagset's built code was identical to ``compare_flags``'s, so nothing
    # was measured and it's rejected without touching the knowledge table.
    unchanged: bool = False


def _summarize_regression(rows: list[dict]) -> str:
    if not rows:
        return "check_regression: no baseline history yet (or run not found)"
    flagged = [r for r in rows if r["status"] in ("above", "below") or r["baseline_verdict"].startswith("WARN")]
    if not flagged:
        return f"check_regression: {len(rows)} metric(s) checked, all within baseline range"
    parts = [f"{r['metric']}={r['status']}/{r['baseline_verdict']}" for r in flagged]
    return f"check_regression: {len(flagged)}/{len(rows)} metric(s) flagged: {', '.join(parts)}"


def _confirm_flagset(
    cfg: CfmConfig,
    *,
    experiment_id: int,
    benchmark: str,
    baseline: BaselineResult,
    flags: list[str],
    phase: str,
    compare_ci: ConfidenceInterval,
    parent_trial_id: Optional[int] = None,
    workload: Optional[WorkloadBackend] = None,
    instrumentation: Optional[InstrumentationBackend] = None,
    record_knowledge: bool = True,
    compare_flags: Optional[list[str]] = None,
) -> ConfirmationOutcome:
    """Shared confirmation-grade measurement + accept/reject machinery for both
    Phase 4 (doc/DESIGN.md sec. 6, one candidate flag re-run against the
    *baseline*) and Phase 5 (a cumulative or pair flagset re-run against the
    *current running set* -- ``compare_ci`` is which of those two this call means,
    letting Phase 5 re-use this unchanged rather than duplicating it).
    ``record_knowledge=False`` skips the knowledge-table upsert, for a trial
    whose ``flags[-1]`` isn't the only thing it adds (the near-miss PGO variant).
    ``compare_flags`` is the flagset ``compare_ci`` was measured from. When given,
    the first rep checks whether ``flags`` builds the same code as it did; if so
    the flagset is rejected after that one build, with no timed run and no
    knowledge-table row (the "flag" never did anything to measure).
    """
    def confirmation_rep(skip_if_same_code_as=None):
        return run_one_trial(
            cfg, benchmark=benchmark, flags=flags, phase=phase,
            profile=CALIBRATION_PROFILE, iterations=CALIBRATION_ITERATIONS,
            experiment_id=experiment_id,
            parent_trial_id=parent_trial_id, workload=workload, instrumentation=instrumentation,
            skip_if_same_code_as=skip_if_same_code_as,
        )

    first = confirmation_rep(skip_if_same_code_as=compare_flags)
    if first.get("unchanged_from_trial_id") is not None:
        reason = (
            f"no code change: {flags} builds the same executables as {compare_flags} "
            f"(trial {first['unchanged_from_trial_id']}) -- reject without measuring"
        )
        conn = db.connect(cfg.db_path)
        try:
            db.update_trial_verdict(conn, first["trial_id"], verdict="reject")
            db.record_hypothesis(conn, trial_id=first["trial_id"], proposed_by="rule", rationale=reason)
        finally:
            conn.close()
        return ConfirmationOutcome(
            flags=flags, trial_ids=[first["trial_id"]], ratios=[], ci=None,
            delta_vs_baseline_pct=None, accepted=False, reason=reason, unchanged=True,
        )
    trial_results = [first] + [confirmation_rep() for _ in range(CONFIRMATION_REPETITIONS - 1)]
    measured, replacements = _rerun_slow_reps(
        cfg, [r for r in trial_results if r.get("ratio") is not None], confirmation_rep,
        power_reference=baseline.power_w,
    )
    trial_results.extend(replacements)

    trial_ids = [r["trial_id"] for r in trial_results]
    ratios = [r["ratio"] for r in measured]

    if not ratios:
        ci = None
        delta_pct = None
        accepted = False
        build_statuses = [r["build_status"] for r in trial_results]
        reason = (
            f"no usable ratio across {CONFIRMATION_REPETITIONS} repetitions "
            f"(build_status={build_statuses})"
        )
    else:
        ci = confidence_interval(ratios)
        delta_pct = (ci.mean - compare_ci.mean) / compare_ci.mean * 100.0
        # doc/DESIGN.md sec. 14 M2.5 item 3: statistical significance (non-
        # overlapping CI) alone isn't enough -- also require practical
        # significance (delta_pct clearing MIN_PRACTICAL_SIGNIFICANCE_PCT),
        # subsuming the old "ci.mean > compare_ci.mean" check (a positive delta
        # above a positive threshold is already a higher mean). A technically-
        # non-overlapping-but-tiny delta defaults to reject -- deliberately
        # asymmetric, no escalation attempted for a flag that misses this bar.
        accepted = non_overlapping(compare_ci, ci) and delta_pct >= MIN_PRACTICAL_SIGNIFICANCE_PCT
        reason = (
            f"{phase} mean {ci.mean:.6g} (n={ci.n}, 95% CI [{ci.low:.6g}, {ci.high:.6g}]) vs "
            f"comparison mean {compare_ci.mean:.6g} (95% CI [{compare_ci.low:.6g}, "
            f"{compare_ci.high:.6g}]) -- {'accept' if accepted else 'reject'} ({delta_pct:+.2f}%)"
        )

    verdict = "accept" if accepted else "reject"
    ci_overlap = None if ci is None else not non_overlapping(compare_ci, ci)

    conn = db.connect(cfg.db_path)
    try:
        for result in trial_results:
            db.update_trial_verdict(
                conn, result["trial_id"], verdict=verdict,
                delta_vs_baseline_pct=delta_pct, ci_overlap=ci_overlap,
            )
            db.record_hypothesis(conn, trial_id=result["trial_id"], proposed_by="rule", rationale=reason)

        # check_regression() is a secondary environment/counter-sanity guardrail,
        # only worth spending on a flagset we're actually about to accept --
        # doc/DESIGN.md sec. 6 Phase 4, cfm/instrumentation/wspy.py's own docstring
        # for why it's never the accept/reject decision itself.
        if accepted and instrumentation is not None:
            for result in trial_results:
                if result.get("wspy_run_ref"):
                    regression_rows = instrumentation.check_regression(result["wspy_run_ref"])
                    db.record_hypothesis(
                        conn, trial_id=result["trial_id"], proposed_by="rule",
                        rationale=_summarize_regression(regression_rows),
                    )

        # Cross-benchmark knowledge transfer (doc/DESIGN.md sec. 8) is keyed by a
        # single flag -- meaningful for Phase 4's one-flag-at-a-time
        # confirmations and Phase 6's own single-flag PGO multiplier trial
        # (added 2026-08-22 -- run_pgo_multiplier() always calls this with
        # exactly one flag, PGO_FLAG, appended last, same "flags[-1] is the
        # thing under test" shape Phase 4 already has), but never Phase 5's
        # multi-flag cumulative/pair sets, and only when there's a real numeric
        # delta to aggregate (a total-failure confirmation is still persisted
        # above, as trials + hypotheses, just not folded into this numeric
        # aggregate). compiler_version/target_arch are both None -- no
        # host/GCC detection wired in yet (CLAUDE.md's traps log).
        #
        # phase in ("confirmation", "multiplier") -- not len(flags) == 1 -- is
        # what actually distinguishes Phase 4/6 from Phase 5 here: flags is now
        # always baseline.flags + [the one thing under test] (confirmed live,
        # 2026-08-22 -- see confirm_candidates()'s own comment for why it's no
        # longer just [candidate.flag] alone), so it's never length 1 by
        # itself, and Phase 5's own greedy-walk first step has the identical
        # length/shape (baseline.flags + [flag]) -- phase is the only reliable
        # signal. The candidate itself is flags[-1] (the newly-added one), not
        # flags[0] (now baseline's own first flag, e.g. "-O3").
        if record_knowledge and phase in ("confirmation", "multiplier") and ratios:
            db.upsert_knowledge(
                conn, cluster_key=baseline.resource_dominance or "unknown", compiler="gcc",
                compiler_version=None, target_arch=None, flag=flags[-1], accepted=accepted,
                delta_pct=delta_pct, last_benchmark=benchmark,
            )
    finally:
        conn.close()

    return ConfirmationOutcome(
        flags=flags, trial_ids=trial_ids, ratios=ratios, ci=ci,
        delta_vs_baseline_pct=delta_pct, accepted=accepted, reason=reason,
    )


def confirm_candidates(
    cfg: CfmConfig,
    *,
    experiment_id: int,
    benchmark: str,
    baseline: BaselineResult,
    screened: list[ScreeningOutcome],
    workload: Optional[WorkloadBackend] = None,
    instrumentation: Optional[InstrumentationBackend] = None,
) -> list[ConfirmationOutcome]:
    """doc/DESIGN.md sec. 6 Phase 4: each Phase 3 survivor re-run at
    ``CONFIRMATION_REPETITIONS``, ``CALIBRATION_PROFILE`` (``quick`` -- sec. 14
    M2.5 item 2, shape doesn't need re-deriving per candidate), compared against
    the *baseline*'s CI -- accept iff non-overlapping *and* practically
    significant (sec. 14 M2.5 item 3's ``MIN_PRACTICAL_SIGNIFICANCE_PCT``).
    ``screened`` is Phase 3's full output list (not pre-filtered) so a caller can
    just chain ``screen_candidates()``'s return value straight in.
    """
    return [
        # baseline.flags + [candidate.flag], never candidate.flag alone -- same
        # fix and same reasoning as screen_candidates() above.
        _confirm_flagset(
            cfg, experiment_id=experiment_id, benchmark=benchmark, baseline=baseline,
            flags=baseline.flags + [outcome.candidate.flag], phase="confirmation",
            compare_ci=baseline.ci, compare_flags=baseline.flags,
            workload=workload, instrumentation=instrumentation,
        )
        for outcome in screened
        if outcome.survived
    ]


def split_candidates_by_known_prior(
    candidates: list[FlagCandidate], known_flags: dict[str, KnownFlag],
) -> tuple[list[FlagCandidate], list[FlagCandidate]]:
    """doc/DESIGN.md sec. 8 point 3 (M4): partitions Phase 2's candidate list
    into ``(fast_tracked, remaining)`` -- ``fast_tracked`` is every candidate
    whose flag has a majority-accepted prior in this cluster
    (``KnownFlag.qualifies_for_fast_track``), sorted by that prior's own
    ``mean_delta_pct`` descending (best-evidenced first, "seed Phase 2's
    candidate queue with those flags first, ahead of the generic rule-based
    catalog"). ``remaining`` is everything else, in original catalog order --
    including candidates with a real but *rejected* (or only minority-accepted) prior, which still get a
    full, real screening trial against this benchmark (a reject elsewhere
    isn't trusted as a reject here without a real measurement, same posture
    as accepts) -- unchanged from the pre-M4 pipeline.

    ``known_flags`` is a ``{flag: KnownFlag}`` mapping, typically built from
    ``knowledge_agent.known_flags_for_cluster()``'s own list -- kept as a plain
    dict here (not that function's own return shape) so this stays testable
    without a real ``cfm.db`` involved.
    """
    fast_tracked = sorted(
        (c for c in candidates if known_flags.get(c.flag) and known_flags[c.flag].qualifies_for_fast_track),
        key=lambda c: known_flags[c.flag].mean_delta_pct, reverse=True,
    )
    fast_tracked_flags = {c.flag for c in fast_tracked}
    remaining = [c for c in candidates if c.flag not in fast_tracked_flags]
    return fast_tracked, remaining


def confirm_known_candidates(
    cfg: CfmConfig,
    *,
    experiment_id: int,
    benchmark: str,
    baseline: BaselineResult,
    candidates: list[FlagCandidate],
    workload: Optional[WorkloadBackend] = None,
    instrumentation: Optional[InstrumentationBackend] = None,
) -> list[ConfirmationOutcome]:
    """doc/DESIGN.md sec. 8 point 3 (M4): Phase 4 confirmation for candidates
    ``split_candidates_by_known_prior()`` fast-tracked -- skips Phase 3's
    screening trial entirely ("already been screened once, elsewhere"), going
    straight to a full, real confirmation-grade re-measurement against *this*
    benchmark's own baseline. Body is otherwise identical to
    ``confirm_candidates()``'s own list comprehension (same ``baseline.flags +
    [candidate.flag]`` shape, same ``phase="confirmation"`` -- a fast-tracked
    flag is still exactly a Phase 4 confirmation, just reached by a different
    route) -- a cross-benchmark prior changes *which* candidates get a trial
    and in what order, never the correctness bar a trial has to clear to be
    accepted (doc/DESIGN.md sec. 15's "external data is a hypothesis aid,
    never a substitute measurement," applied here to cross-benchmark
    knowledge exactly as it already is to the reference-matrix corpus).
    """
    return [
        _confirm_flagset(
            cfg, experiment_id=experiment_id, benchmark=benchmark, baseline=baseline,
            flags=baseline.flags + [candidate.flag], phase="confirmation",
            compare_ci=baseline.ci, compare_flags=baseline.flags,
            workload=workload, instrumentation=instrumentation,
        )
        for candidate in candidates
    ]


@dataclass
class CombinationResult:
    """Phase 5's output: ``winning_flags``/``winning_ci`` is the final peak
    flagset for this experiment (never worse than the baseline -- greedy/pair
    additions are only kept when they clear the statistical bar). ``steps`` is
    every cumulative-set confirmation tried during the greedy walk, in order;
    ``pair_trials`` is the random-pair tournament's own trials -- both kept for
    traceability even though only the winning path matters for the final config.
    """

    winning_flags: list[str]
    winning_ci: ConfidenceInterval
    steps: list[ConfirmationOutcome] = field(default_factory=list)
    pair_trials: list[ConfirmationOutcome] = field(default_factory=list)
    # Pairs not measured because the greedy walk already measured the same
    # flagset in another order (doc/opportunities_niwot.md #35).
    pairs_skipped_as_greedy_steps: list[list[str]] = field(default_factory=list)


def _record_phase4_reuse(cfg: CfmConfig, outcome: ConfirmationOutcome) -> None:
    if not outcome.trial_ids:
        return
    conn = db.connect(cfg.db_path)
    try:
        db.record_hypothesis(
            conn, trial_id=outcome.trial_ids[0], proposed_by="rule",
            rationale=(
                f"combination step 1 reuses this Phase 4 accept of {outcome.flags} "
                "(same flagset, same baseline comparison) instead of re-measuring it"
            ),
        )
    finally:
        conn.close()


def greedy_combine(
    cfg: CfmConfig,
    *,
    experiment_id: int,
    benchmark: str,
    baseline: BaselineResult,
    confirmed: list[ConfirmationOutcome],
    workload: Optional[WorkloadBackend] = None,
    instrumentation: Optional[InstrumentationBackend] = None,
    max_pair_trials: int = MAX_PAIR_TOURNAMENT_TRIALS,
    rng: Optional[random.Random] = None,
) -> CombinationResult:
    """doc/DESIGN.md sec. 6 Phase 5: confirmed-positive flags (``confirmed``,
    typically ``confirm_candidates()``'s own output) combined greedily by observed
    lift, each cumulative step re-confirmed against the *current running set* (not
    the original baseline -- interaction effects aren't assumed additive), stopping
    when the next addition doesn't clear the bar. A small random-pair tournament
    over the same accepted set catches synergy the greedy order might miss,
    bounded to ``max_pair_trials`` "so it doesn't blow the budget."
    The first step, which is the top Phase 4 accept on the baseline again, reuses
    that Phase 4 result instead of measuring it a second time.
    """
    rng = rng or random.Random()
    accepted = sorted(
        (c for c in confirmed if c.accepted), key=lambda c: c.delta_vs_baseline_pct, reverse=True,
    )

    current_flags: list[str] = list(baseline.flags)
    current_ci = baseline.ci
    parent_trial_id: Optional[int] = None
    steps: list[ConfirmationOutcome] = []

    for candidate in accepted:
        # flags[-1], not flags[0] -- Phase 4's ConfirmationOutcome.flags is now
        # baseline.flags + [the candidate] (confirmed live, 2026-08-22; see
        # confirm_candidates()'s own comment), so the actual candidate flag is
        # the last element, not the first (which is baseline's own, e.g. "-O3").
        flag = candidate.flags[-1]
        if flag in current_flags:
            continue
        trial_flags = current_flags + [flag]
        if trial_flags == candidate.flags and current_ci is baseline.ci and candidate.ci is not None:
            # The first step is the Phase 4 trial over again: same flagset, same
            # baseline comparison. Re-measuring it only gave a second sample that
            # also had to clear the bar alone, and on 737.gmsh_r a wider second CI
            # threw away a +1.7% accept (doc/opportunities_niwot.md #39).
            step = candidate
            _record_phase4_reuse(cfg, candidate)
        else:
            step = _confirm_flagset(
                cfg, experiment_id=experiment_id, benchmark=benchmark, baseline=baseline,
                flags=trial_flags, phase="combination", compare_ci=current_ci, compare_flags=current_flags,
                parent_trial_id=parent_trial_id, workload=workload, instrumentation=instrumentation,
            )
        steps.append(step)
        if step.accepted:
            current_flags = trial_flags
            current_ci = step.ci
            parent_trial_id = step.trial_ids[0]

    # Each pair is evaluated standalone against the *baseline* (not fused with
    # whatever the greedy walk already accumulated) -- the whole point is to catch
    # a synergistic pair the greedy one-at-a-time walk would never have tried
    # together on its own (e.g. two flags each individually rejected that only
    # help in combination), not to re-explore what greedy already covered.
    pair_trials: list[ConfirmationOutcome] = []
    skipped_pairs: list[list[str]] = []
    candidate_flags = [c.flags[-1] for c in accepted]  # see the greedy loop's own comment above
    pairs = list(itertools.combinations(candidate_flags, 2))
    rng.shuffle(pairs)
    # A pair whose flagset a greedy step already measured, in whatever order, is
    # the same build: re-measuring it cost three timed runs on a dozen mines
    # (#35), and cactus-style build stamps hide it from the fingerprint guard.
    # Such pairs are skipped and don't count against max_pair_trials.
    measured = {frozenset(baseline.flags)} | {frozenset(s.flags) for s in steps}
    for a, b in pairs:
        if len(pair_trials) >= max_pair_trials:
            break
        # baseline.flags + the two candidates, never the pair alone -- same
        # fix and same reasoning as screen_candidates()/confirm_candidates().
        pair_flags = baseline.flags + sorted({a, b})
        if frozenset(pair_flags) in measured:
            skipped_pairs.append(pair_flags)
            print(f"info: pair {pair_flags} skipped: the greedy walk already measured this flagset")
            continue
        pair_trials.append(_confirm_flagset(
            cfg, experiment_id=experiment_id, benchmark=benchmark, baseline=baseline,
            flags=pair_flags, phase="combination", compare_ci=baseline.ci,
            compare_flags=baseline.flags, workload=workload, instrumentation=instrumentation,
        ))

    # A pair trial replaces the greedy winner only if it clears the *same* bar
    # each greedy step already had to clear -- non-overlapping CI and a delta of
    # at least MIN_PRACTICAL_SIGNIFICANCE_PCT against the current running set,
    # not just "beats baseline" (which `trial.accepted` alone would only mean).
    # "Catches synergy the greedy order might miss" only has teeth if a winning
    # pair can actually win (doc/DESIGN.md sec. 6 Phase 5). The 1% bar was added
    # 2026-11-30 (#29): on 817.flac_s a pair +0.88% over the greedy winner
    # replaced it, while the greedy step of the same two flags (+0.97%) had been
    # rejected for missing the bar.
    for trial in pair_trials:
        if trial.ci is None:
            continue
        delta_pct = (trial.ci.mean - current_ci.mean) / current_ci.mean * 100.0
        if delta_pct >= MIN_PRACTICAL_SIGNIFICANCE_PCT and non_overlapping(current_ci, trial.ci):
            current_flags = trial.flags
            current_ci = trial.ci

    return CombinationResult(
        winning_flags=current_flags, winning_ci=current_ci, steps=steps, pair_trials=pair_trials,
        pairs_skipped_as_greedy_steps=skipped_pairs,
    )


@dataclass
class BaselineRecheck:
    """``recheck_baseline()``'s result: one extra baseline-flags rep after
    Phase 4. ``flagged`` means the baseline looks offset (see
    ``BASELINE_RECHECK_WARN_PCT``); it's reported, never acted on."""

    trial_id: int
    ratio: Optional[float]
    delta_pct: Optional[float]
    flagged: bool
    reason: str


def recheck_baseline(
    cfg: CfmConfig,
    *,
    experiment_id: int,
    benchmark: str,
    baseline: BaselineResult,
    workload: Optional[WorkloadBackend] = None,
    instrumentation: Optional[InstrumentationBackend] = None,
) -> BaselineRecheck:
    """One calibration-grade rep of ``baseline.flags`` after Phase 4, compared
    against ``baseline.ci``. An offset baseline inflates or deflates every
    Phase 4 delta and the knowledge-table means built from them, and nothing
    else in a mine would notice. This only detects it: the result is logged as a
    hypothesis, printed when flagged, and reported in ``cfm mine``'s summary."""
    result = run_one_trial(
        cfg, benchmark=benchmark, flags=baseline.flags, phase="confirmation",
        profile=CALIBRATION_PROFILE, iterations=CALIBRATION_ITERATIONS,
        experiment_id=experiment_id, workload=workload, instrumentation=instrumentation,
    )
    ratio = result.get("ratio")
    if ratio is None:
        recheck = BaselineRecheck(
            trial_id=result["trial_id"], ratio=None, delta_pct=None, flagged=False,
            reason=f"baseline re-check produced no usable ratio (build_status={result['build_status']!r})",
        )
    else:
        delta_pct = (ratio - baseline.ci.mean) / baseline.ci.mean * 100.0
        outside = ratio < baseline.ci.low or ratio > baseline.ci.high
        flagged = outside and abs(delta_pct) >= BASELINE_RECHECK_WARN_PCT
        recheck = BaselineRecheck(
            trial_id=result["trial_id"], ratio=ratio, delta_pct=delta_pct, flagged=flagged,
            reason=(
                f"baseline re-check after Phase 4: ratio {ratio:.6g} vs baseline mean "
                f"{baseline.ci.mean:.6g} (95% CI [{baseline.ci.low:.6g}, {baseline.ci.high:.6g}]), "
                f"{delta_pct:+.2f}%"
                + (" -- FLAGGED: baseline may be offset; Phase 4 deltas may be biased" if flagged else "")
            ),
        )
    conn = db.connect(cfg.db_path)
    try:
        db.record_hypothesis(conn, trial_id=recheck.trial_id, proposed_by="rule", rationale=recheck.reason)
    finally:
        conn.close()
    if recheck.flagged:
        print(f"warning: {recheck.reason}")
    return recheck


@dataclass
class MultiplierResult:
    """Phase 6's output for a single compounding multiplier -- PGO (real
    two-pass `-fprofile-use`, cfm/workloads/spec_cpu2026.py's PASS1/PASS2
    rendering) or the microarch multiplier (`cfm/hostinfo.py`'s detected
    `-march=`/`-mtune=` pair); LTO isn't a separate multiplier here -- it
    already flows through the ordinary Phase 2-5 per-flag path instead
    (`config/gcc_flag_catalog.seed.json`'s own `-flto` entry). ``attempted``
    is False when the multiplier was skipped entirely -- no trial spent --
    because nothing could be confidently detected/applicable (microarch's
    own check: no `-march=`/`-mtune=` pair detected, or one already present in
    the incoming winning set). ``winning_flags``/``winning_ci`` are always
    populated: the incoming set/CI unchanged when nothing was attempted or
    nothing won, or the accepted trial's own flags/CI when one did.
    ``outcomes`` holds every individual trial actually attempted (PGO tries
    at most one; microarch can try up to two independent candidates), for
    traceability even when the winning one differs from the last attempted --
    mirrors `CombinationResult.steps`/`pair_trials`' own "keep every attempt"
    posture. ``outcome`` is the winning trial if one was accepted, otherwise
    the last trial attempted -- never ``None`` once at least one trial ran
    (only when ``attempted`` is ``False`` is it ``None``), kept for existing
    single-outcome call sites that just want "the one relevant result."
    """

    attempted: bool
    winning_flags: list[str]
    winning_ci: ConfidenceInterval
    skip_reason: Optional[str] = None
    outcome: Optional[ConfirmationOutcome] = None
    outcomes: list[ConfirmationOutcome] = field(default_factory=list)


# -mprefer-vector-width=N only changes code generation when the target ISA has
# vectors wider than 128 bits. The baseline (-O3) targets generic x86-64, so on
# it both settings are no-ops -- every niwot mine measured them flat. They're
# deferred out of Phase 3-5 and tried in Phase 6 instead, on top of a winning set
# that carries an -march= (run_vector_width_multiplier()).
VECTOR_WIDTH_FLAG_PREFIX = "-mprefer-vector-width="


def _has_march(flags: list[str]) -> bool:
    return any(f.startswith("-march=") for f in flags)


def defer_vector_width_candidates(
    candidates: list[FlagCandidate], base_flags: list[str],
) -> tuple[list[FlagCandidate], list[FlagCandidate]]:
    """Splits Phase 2's candidates into ``(deferred, remaining)``: the
    ``-mprefer-vector-width=`` candidates are deferred to
    ``run_vector_width_multiplier()`` when ``base_flags`` has no ``-march=``
    (see ``VECTOR_WIDTH_FLAG_PREFIX``). With an ``-march=`` already in the base,
    nothing is deferred and they're screened normally.
    """
    if _has_march(base_flags):
        return [], list(candidates)
    deferred = [c for c in candidates if c.flag.startswith(VECTOR_WIDTH_FLAG_PREFIX)]
    remaining = [c for c in candidates if not c.flag.startswith(VECTOR_WIDTH_FLAG_PREFIX)]
    return deferred, remaining


def find_near_miss_flags(
    confirmed: list[ConfirmationOutcome], baseline: BaselineResult, winning_flags: list[str],
) -> list[str]:
    """Phase 4 rejects whose CI sits clear above the baseline's but whose
    delta missed ``MIN_PRACTICAL_SIGNIFICANCE_PCT``, best delta first, minus
    any flag already in ``winning_flags``. Alone such a flag isn't worth
    keeping, but it can stack under PGO: on ``727.cppcheck_r`` (niwot,
    2026-10-22) ``-flto`` read +0.96% alone and added +2.62% on top of PGO.
    ``run_pgo_multiplier()`` tries the first one as a second PGO base.
    """
    misses = [
        o for o in confirmed
        if not o.accepted and o.ci is not None and o.delta_vs_baseline_pct is not None
        and o.delta_vs_baseline_pct > 0 and non_overlapping(baseline.ci, o.ci)
        and o.flags[-1] not in winning_flags
    ]
    misses.sort(key=lambda o: o.delta_vs_baseline_pct, reverse=True)
    return [o.flags[-1] for o in misses]


def run_pgo_multiplier(
    cfg: CfmConfig,
    *,
    experiment_id: int,
    benchmark: str,
    baseline: BaselineResult,
    combination: CombinationResult,
    near_miss_flags: Optional[list[str]] = None,
    workload: Optional[WorkloadBackend] = None,
    instrumentation: Optional[InstrumentationBackend] = None,
) -> MultiplierResult:
    """doc/DESIGN.md sec. 6 Phase 6 (PGO slice): real two-pass PGO layered on top
    of Phase 5's winning flagset (``combination.winning_flags``), compared
    against Phase 5's own winning CI -- not the original baseline -- same
    "compare against the current running set" principle `greedy_combine()`'s own
    cumulative steps already use via `_confirm_flagset()`'s `compare_ci` param.

    Always attempted, whatever baseline's shape. Until 2026-10-23 PGO was
    skipped when the shape confidently contradicted `-fprofile-use`'s catalog
    `topdown_signals`, but on niwot (doc/opportunities_niwot.md #25) that skip
    hid a real PGO gain on five of the seven benchmarks later checked by hand
    (vpr, gcc, sqlite, ntest, sealcrypto: +4% to +11%), including sealcrypto
    above the 55% gate. One PGO trial set per mine costs less than that, and
    `_confirm_flagset()`'s CI test rejects PGO where it doesn't help.

    Always renders `flags = combination.winning_flags + [PGO_FLAG]` --
    `generate_config()` keys off `PGO_FLAG`'s literal presence to render the
    real PASS1_OPTIMIZE/PASS2_OPTIMIZE two-pass config, and this is the same
    "flags is the trial's full logical identity" convention every other
    candidate in this module already uses.

    When ``near_miss_flags`` (``find_near_miss_flags()``) is non-empty, a second
    variant also runs: PGO on ``winning_flags + [near_miss_flags[0]]``, against
    the same ``combination.winning_ci``. It wins if plain PGO was rejected, or
    if both were accepted and its CI sits clear above plain PGO's (no 1% bar
    between the two, unlike ``greedy_combine()``'s pair replacement since #29). Its
    knowledge upsert is skipped, since its delta isn't PGO's alone.
    """
    outcome = _confirm_flagset(
        cfg, experiment_id=experiment_id, benchmark=benchmark, baseline=baseline,
        flags=combination.winning_flags + [PGO_FLAG], phase="multiplier",
        compare_ci=combination.winning_ci, compare_flags=combination.winning_flags,
        workload=workload, instrumentation=instrumentation,
    )
    outcomes = [outcome]
    best = outcome if outcome.accepted else None

    if near_miss_flags:
        near_miss = near_miss_flags[0]
        print(
            f"info: also trying PGO with near-miss {near_miss} added "
            f"(CI clear of baseline, under the {MIN_PRACTICAL_SIGNIFICANCE_PCT}% bar alone)"
        )
        variant = _confirm_flagset(
            cfg, experiment_id=experiment_id, benchmark=benchmark, baseline=baseline,
            flags=combination.winning_flags + [near_miss, PGO_FLAG], phase="multiplier",
            compare_ci=combination.winning_ci, compare_flags=combination.winning_flags,
            workload=workload, instrumentation=instrumentation,
            record_knowledge=False,
        )
        outcomes.append(variant)
        if variant.accepted and (
            best is None or (variant.ci.mean > best.ci.mean and non_overlapping(best.ci, variant.ci))
        ):
            best = variant

    if best is not None:
        return MultiplierResult(
            attempted=True, winning_flags=best.flags, winning_ci=best.ci,
            outcome=best, outcomes=outcomes,
        )
    return MultiplierResult(
        attempted=True, winning_flags=combination.winning_flags,
        winning_ci=combination.winning_ci, outcome=outcomes[-1], outcomes=outcomes,
    )


def run_microarch_multiplier(
    cfg: CfmConfig,
    *,
    experiment_id: int,
    benchmark: str,
    baseline: BaselineResult,
    combination,
    workload: Optional[WorkloadBackend] = None,
    instrumentation: Optional[InstrumentationBackend] = None,
) -> MultiplierResult:
    """doc/DESIGN.md sec. 6 Phase 6 (microarch slice): tries `cfm/hostinfo.py`'s
    small, detected `-march=`/`-mtune=` pair, each independently layered on top
    of the incoming winning flagset and compared against its winning CI -- same
    "compare against the current running set" principle as `run_pgo_multiplier()`
    and `greedy_combine()`'s own cumulative steps. ``combination`` is duck-typed
    (only `.winning_flags`/`.winning_ci` are read) so this can chain directly
    off either Phase 5's own `CombinationResult` or `run_pgo_multiplier()`'s own
    `MultiplierResult` -- letting `cli.py` run PGO first, then microarch layered
    on top of *whatever PGO left behind*, both real compounding multipliers
    stacking the way doc/DESIGN.md sec. 6 Phase 6 describes.

    Skips entirely -- no trial spent -- when `detect_microarch_flags()` returns
    nothing (an unbuilt/missing `cpu_info`, or a host/core label it can't
    confidently map without guessing, see that module's own docstring), or when
    the incoming winning set already contains an `-march=`/`-mtune=` flag (most
    likely `-march=native`, tried and possibly accepted via the ordinary Phase
    2-5 per-flag path already -- adding a second, different `-march=`/`-mtune=`
    choice on top would conflict rather than compound).

    Both detected flags are tried independently (not combined with each other --
    `-march=X` already implies `-mtune=X` as its own default, so pairing them
    would be redundant, not a distinct third choice), each its own confirmation-
    grade trial; if more than one is accepted, the larger delta wins, mirroring
    `greedy_combine()`'s own pair-tournament "replace only if it clears the same
    bar" logic.
    """
    detected = detect_microarch_flags(cfg.wspy_dir)
    if not detected:
        reason = "skipping microarch multiplier -- no confidently-detected -march=/-mtune= choice"
        print(f"info: {reason}")
        return MultiplierResult(
            attempted=False, winning_flags=combination.winning_flags,
            winning_ci=combination.winning_ci, skip_reason=reason,
        )
    if any(f.startswith("-march=") or f.startswith("-mtune=") for f in combination.winning_flags):
        reason = (
            f"skipping microarch multiplier -- winning set {combination.winning_flags} already "
            "has an -march=/-mtune= flag, adding another would conflict rather than compound"
        )
        print(f"info: {reason}")
        return MultiplierResult(
            attempted=False, winning_flags=combination.winning_flags,
            winning_ci=combination.winning_ci, skip_reason=reason,
        )

    current_flags = combination.winning_flags
    current_ci = combination.winning_ci
    outcomes: list[ConfirmationOutcome] = []
    for flag in detected:
        outcome = _confirm_flagset(
            cfg, experiment_id=experiment_id, benchmark=benchmark, baseline=baseline,
            flags=combination.winning_flags + [flag], phase="multiplier",
            compare_ci=combination.winning_ci, compare_flags=combination.winning_flags,
            workload=workload, instrumentation=instrumentation,
        )
        outcomes.append(outcome)
        if outcome.accepted and outcome.ci.mean > current_ci.mean:
            current_flags = outcome.flags
            current_ci = outcome.ci

    # The winning outcome if one was accepted, else the last one tried --
    # never None once at least one trial ran, same contract run_pgo_multiplier()
    # already has for its own (always exactly one) trial.
    winner = next((o for o in outcomes if o.flags == current_flags), None) or outcomes[-1]
    return MultiplierResult(
        attempted=True, winning_flags=current_flags, winning_ci=current_ci,
        outcome=winner, outcomes=outcomes,
    )


def run_vector_width_multiplier(
    cfg: CfmConfig,
    *,
    experiment_id: int,
    benchmark: str,
    baseline: BaselineResult,
    combination,
    candidates: list[FlagCandidate],
    workload: Optional[WorkloadBackend] = None,
    instrumentation: Optional[InstrumentationBackend] = None,
) -> MultiplierResult:
    """Phase 6's last slice: the ``-mprefer-vector-width=`` candidates
    ``defer_vector_width_candidates()`` held back, each tried independently on
    top of the incoming winning set and compared against its CI, same shape as
    ``run_microarch_multiplier()`` (``combination`` is duck-typed the same way).
    Skipped, with no trial spent, when there are no deferred candidates (none in
    the catalog, or Phase 2 excluded them on a low vectorization density) or when
    the winning set has no ``-march=`` (the flag is a no-op on generic x86-64).
    """
    if not candidates:
        reason = "skipping vector-width multiplier -- no deferred -mprefer-vector-width= candidates"
        print(f"info: {reason}")
        return MultiplierResult(
            attempted=False, winning_flags=combination.winning_flags,
            winning_ci=combination.winning_ci, skip_reason=reason,
        )
    if not _has_march(combination.winning_flags):
        reason = (
            f"skipping vector-width multiplier -- winning set {combination.winning_flags} has no "
            "-march=, and -mprefer-vector-width= has no effect on the generic x86-64 target"
        )
        print(f"info: {reason}")
        return MultiplierResult(
            attempted=False, winning_flags=combination.winning_flags,
            winning_ci=combination.winning_ci, skip_reason=reason,
        )

    current_flags = combination.winning_flags
    current_ci = combination.winning_ci
    outcomes: list[ConfirmationOutcome] = []
    for candidate in candidates:
        outcome = _confirm_flagset(
            cfg, experiment_id=experiment_id, benchmark=benchmark, baseline=baseline,
            flags=combination.winning_flags + [candidate.flag], phase="multiplier",
            compare_ci=combination.winning_ci, compare_flags=combination.winning_flags,
            workload=workload, instrumentation=instrumentation,
        )
        outcomes.append(outcome)
        if outcome.accepted and outcome.ci.mean > current_ci.mean:
            current_flags = outcome.flags
            current_ci = outcome.ci

    winner = next((o for o in outcomes if o.flags == current_flags), None) or outcomes[-1]
    return MultiplierResult(
        attempted=True, winning_flags=current_flags, winning_ci=current_ci,
        outcome=winner, outcomes=outcomes,
    )
