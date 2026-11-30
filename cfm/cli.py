"""``cfm`` command-line entry point. ``measure`` (M0) runs one fixed, hand-chosen
flag set through the mechanical pipeline; ``mine`` (M1) runs the full rule-based
search (doc/DESIGN.md sec. 6 Phases 1-5) end to end for one benchmark.
"""

from __future__ import annotations

import argparse
import json
import sys

from . import db, orchestrator
from .agents.knowledge_agent import known_flags_for_cluster
from .agents.spec_agent import run_one_trial
from .compilers.gcc import GccCompiler
from .config import CfmConfig
from .lock import host_lock


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cfm",
        description=(
            "compiler-flag-miner -- see doc/DESIGN.md sec. 14. M1: rule-based "
            "search only (Phases 1-5), no signature-aware filtering (M2) or LLM "
            "(M3) yet."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    measure = sub.add_parser(
        "measure",
        help="build+run+measure one benchmark (SPEC CPU2026, or a pts/ Phoronix test) "
             "with one fixed flag set",
    )
    measure.add_argument("benchmark", help="e.g. 706.stockfish_r, or pts/coremark-1.0.1")
    measure.add_argument(
        "--flags", required=True,
        help="space-separated OPTIMIZE flags, e.g. '-O3 -march=native -flto'",
    )
    measure.add_argument(
        "--tune", default="peak", choices=["peak"],
        help="v1 mines peak only (doc/DESIGN.md sec. 15); base tuning is M6",
    )
    measure.add_argument("--iterations", type=int, default=3)
    measure.add_argument("--spec-dir", default=None)
    measure.add_argument("--spec-config", default=None)
    measure.add_argument("--wspy-dir", default=None)
    measure.add_argument("--pts-home", default=None, help="Phoronix Test Suite user directory")
    measure.add_argument("--output-root", default=None)
    measure.add_argument("--db", dest="db_path", default=None)
    measure.add_argument("--wspy-profile", default=None)
    measure.add_argument("--lock-file", default=None)
    measure.add_argument(
        "--no-bandwidth-gate", action="store_true",
        help="don't probe memory bandwidth and wait out a throttled state before the run "
             "(cfm/bandwidth.py)",
    )

    mine = sub.add_parser(
        "mine",
        help="rule-based flag search (doc/DESIGN.md sec. 6 Phases 1-6): baseline, "
             "screen, confirm, greedy-combine, PGO + microarch multipliers",
    )
    mine.add_argument("benchmark", help="e.g. 706.stockfish_r, or pts/coremark-1.0.1")
    mine.add_argument(
        "--base-flags", default="-O3",
        help="starting/baseline OPTIMIZE flags (default: '-O3')",
    )
    mine.add_argument(
        "--max-trials", type=int, default=None,
        help="best-effort budget ceiling (doc/DESIGN.md sec. 5/11) -- caps Phase "
             "2's candidate list, the pipeline's widest fan-out point; Phase "
             "4/5's own trial count still depends on how many of those survive "
             "screening, not separately capped yet. Omit for no cap.",
    )
    mine.add_argument("--catalog", default=None, help="override the GCC flag catalog path")
    mine.add_argument(
        "--skip-pgo", action="store_true",
        help="skip Phase 6's real two-pass PGO multiplier trial (doc/DESIGN.md sec. 6) -- "
             "roughly 2x a normal confirmation's build cost (an instrumented build, a "
             "training run, and an optimized rebuild), useful for a cheaper/faster "
             "focused run",
    )
    mine.add_argument(
        "--no-shape-filter", action="store_true",
        help="don't drop Phase 2 candidates whose topdown_signals contradict the baseline's "
             "characterized shape; screen every catalog flag",
    )
    mine.add_argument(
        "--skip-vector-width", action="store_true",
        help="skip Phase 6's vector-width multiplier (-mprefer-vector-width=256/512, tried "
             "only on top of a winning set that has an -march=)",
    )
    mine.add_argument(
        "--skip-microarch", action="store_true",
        help="skip Phase 6's microarch multiplier trial (doc/DESIGN.md sec. 6) -- the "
             "detected host's -march=/-mtune= pair, layered on top of whatever PGO left "
             "behind",
    )
    mine.add_argument("--spec-dir", default=None)
    mine.add_argument("--spec-config", default=None)
    mine.add_argument("--wspy-dir", default=None)
    mine.add_argument("--pts-home", default=None, help="Phoronix Test Suite user directory")
    mine.add_argument("--output-root", default=None)
    mine.add_argument("--db", dest="db_path", default=None)
    mine.add_argument("--lock-file", default=None)
    mine.add_argument(
        "--no-bandwidth-gate", action="store_true",
        help="don't probe memory bandwidth and wait out a throttled state before each "
             "trial (cfm/bandwidth.py)",
    )
    mine.add_argument(
        "--warmup-min-seconds", type=float, default=180.0,
        help="keep the baseline warm-up going until at least this many seconds have passed, "
             "as well as until two warm-up reps agree within 1%% (default 180; 0 for count-only)",
    )
    mine.add_argument(
        "--no-power-check", action="store_true",
        help="don't re-run confirmation/calibration reps whose package power during the run "
             "reads well below the baseline's",
    )
    mine.add_argument(
        "--no-throttle-stop", action="store_true",
        help="keep mining even when the baseline's own reps sit on more than one throttle "
             "level (two or more more than 10%% below the fastest)",
    )
    mine.add_argument(
        "--settle-seconds", type=float, default=None,
        help="idle this many seconds between each trial's build and its timed run "
             "(default 0, or CFM_SETTLE_SECONDS)",
    )

    init_db = sub.add_parser("init-db", help="create/upgrade cfm.db at the configured path")
    init_db.add_argument("--db", dest="db_path", default=None)

    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "init-db":
        cfg = CfmConfig.from_env(db_path=args.db_path)
        db.connect(cfg.db_path).close()
        print(f"cfm.db ready at {cfg.db_path}")
        return 0

    if args.command == "measure":
        cfg = CfmConfig.from_env(
            spec_dir=args.spec_dir, spec_config=args.spec_config, wspy_dir=args.wspy_dir,
            pts_home=args.pts_home,
            output_root=args.output_root, db_path=args.db_path, wspy_profile=args.wspy_profile,
            lock_file=args.lock_file, bandwidth_gate=not args.no_bandwidth_gate,
        )
        try:
            with host_lock(cfg, command=f"cfm measure {args.benchmark}"):
                result = run_one_trial(
                    cfg, benchmark=args.benchmark, flags=args.flags.split(),
                    tune=args.tune, iterations=args.iterations,
                )
        except RuntimeError as exc:
            print(f"cfm measure: {exc}", file=sys.stderr)
            return 1
        # run_one_trial() only calls finish_experiment() itself on an unhandled
        # exception (spec_agent.py's own try/except) -- a normal return here,
        # even a build-failed/validate-failed one, means the single trial ran
        # to completion without crashing, same "converged" meaning `cfm mine`
        # already uses for a run that found nothing to accept. Without this,
        # every standalone `cfm measure` call leaves its own one-off experiment
        # stuck at status='running' forever, since nothing else ever closes it
        # out (caught 2026-08-25 via a real stale row from an earlier ad hoc
        # verification call -- CLAUDE.md's Non-obvious traps log).
        conn = db.connect(cfg.db_path)
        try:
            db.finish_experiment(conn, result["experiment_id"], status="converged")
        finally:
            conn.close()
        print(json.dumps(result, indent=2, default=str))
        return 0 if result.get("build_status") == "ok" else 1

    if args.command == "mine":
        cfg = CfmConfig.from_env(
            spec_dir=args.spec_dir, spec_config=args.spec_config, wspy_dir=args.wspy_dir,
            pts_home=args.pts_home,
            output_root=args.output_root, db_path=args.db_path, lock_file=args.lock_file,
            bandwidth_gate=not args.no_bandwidth_gate,
            warmup_min_seconds=args.warmup_min_seconds, power_check=not args.no_power_check,
            settle_seconds=args.settle_seconds,
        )
        compiler = GccCompiler(catalog_path=args.catalog) if args.catalog else GccCompiler()
        base_flags = args.base_flags.split()
        baseline = None  # bound inside the try below; checked in the broad except handler

        try:
            with host_lock(cfg, command=f"cfm mine {args.benchmark}"):
                baseline = orchestrator.run_baseline(cfg, benchmark=args.benchmark, base_flags=base_flags)

                throttle_reason = None if args.no_throttle_stop else orchestrator.throttle_stop_reason(baseline)
                if throttle_reason:
                    # Stopped before any candidate is measured, so no knowledge
                    # row is written. experiments.status has no 'throttled'
                    # value (a CHECK change needs a table rebuild); 'failed' plus
                    # this hypothesis row and the summary's stopped_as_throttled
                    # say what happened.
                    conn = db.connect(cfg.db_path)
                    try:
                        db.record_hypothesis(
                            conn, trial_id=baseline.trial_ids[-1], proposed_by="rule",
                            rationale=f"throttle stop: {throttle_reason}",
                        )
                        db.finish_experiment(conn, baseline.experiment_id, status="failed")
                    finally:
                        conn.close()
                    print(f"warning: {throttle_reason}")
                    print(json.dumps({
                        "experiment_id": baseline.experiment_id,
                        "benchmark": args.benchmark,
                        "baseline_flags": baseline.flags,
                        "baseline_ratio_mean": baseline.ci.mean,
                        "baseline_phase1_ratios": baseline.phase1_ratios,
                        "baseline_resource_dominance": baseline.resource_dominance,
                        "baseline_resource_dominance_pct": baseline.resource_dominance_pct,
                        "baseline_power_w": baseline.power_w,
                        "stopped_as_throttled": True,
                        "throttle_stop_reason": throttle_reason,
                        "winning_flags": baseline.flags,
                        "gain_vs_baseline_pct": None,
                    }, indent=2, default=str))
                    return 0

                candidates = orchestrator.generate_candidates(
                    cfg, benchmark=args.benchmark, baseline=baseline, compiler=compiler,
                    shape_filter=not args.no_shape_filter,
                )
                budget_exhausted = False
                if args.max_trials is not None:
                    remaining_budget = max(args.max_trials - len(baseline.trial_ids), 0)
                    if len(candidates) > remaining_budget:
                        budget_exhausted = True
                    candidates = candidates[:remaining_budget]

                # doc/DESIGN.md sec. 8 (M4): cross-benchmark knowledge transfer.
                # A candidate with a real *accepted* prior in this benchmark's
                # own cluster (baseline.resource_dominance) skips Phase 3's
                # screening trial entirely -- "already been screened once,
                # elsewhere" -- going straight to Phase 4 confirmation
                # (confirm_known_candidates()); everything else (a rejected
                # prior, or no prior at all) still goes through the normal
                # screen-then-confirm flow unchanged.
                cluster_key = baseline.resource_dominance or "unknown"
                known_flags = {}
                if candidates:  # skip the lookup entirely when there's nothing to split
                    known_flags = {
                        k.flag: k for k in known_flags_for_cluster(cfg, cluster_key=cluster_key)
                    }
                    candidate_flags = {c.flag for c in candidates}
                    for k in known_flags.values():
                        # A prior can name a flag that isn't a Phase 2-5 candidate
                        # here: -fprofile-use (always Phase 6) or a flag Phase 2
                        # excluded. Saying "fast-tracked" for those misleads.
                        if k.flag not in candidate_flags:
                            action = ("tried in Phase 6" if k.flag == orchestrator.PGO_FLAG
                                      else "not a candidate here")
                        elif k.qualifies_for_fast_track:
                            action = "fast-tracked"
                        else:
                            action = "screened normally"
                        print(
                            f"info: known prior for {k.flag!r} in cluster {cluster_key!r} -- "
                            f"accepted {k.n_accepted} of {k.n_trials} before "
                            f"(mean {k.mean_delta_pct:+.2f}%, last seen on {k.last_benchmark!r}) -- "
                            f"{action}"
                        )
                # -mprefer-vector-width= is a no-op without an -march=, so it
                # waits for Phase 6 (run_vector_width_multiplier()) instead.
                deferred_vector_width, candidates = orchestrator.defer_vector_width_candidates(
                    candidates, baseline.flags,
                )
                fast_tracked, remaining_candidates = orchestrator.split_candidates_by_known_prior(
                    candidates, known_flags,
                )

                screened = orchestrator.screen_candidates(
                    cfg, experiment_id=baseline.experiment_id, benchmark=args.benchmark,
                    baseline=baseline, candidates=remaining_candidates,
                )
                confirmed = orchestrator.confirm_candidates(
                    cfg, experiment_id=baseline.experiment_id, benchmark=args.benchmark,
                    baseline=baseline, screened=screened,
                )
                confirmed_known = orchestrator.confirm_known_candidates(
                    cfg, experiment_id=baseline.experiment_id, benchmark=args.benchmark,
                    baseline=baseline, candidates=fast_tracked,
                )
                # One extra baseline rep: detects (never corrects) a baseline
                # that sampled offset, which would bias every delta above.
                baseline_recheck = orchestrator.recheck_baseline(
                    cfg, experiment_id=baseline.experiment_id, benchmark=args.benchmark,
                    baseline=baseline,
                )
                combination = orchestrator.greedy_combine(
                    cfg, experiment_id=baseline.experiment_id, benchmark=args.benchmark,
                    baseline=baseline, confirmed=confirmed_known + confirmed,
                )

                # Phase 4 rejects that were CI-clear but under the 1% bar get
                # a second chance as a PGO base (find_near_miss_flags()).
                near_miss_flags = orchestrator.find_near_miss_flags(
                    confirmed_known + confirmed, baseline, combination.winning_flags,
                )
                pgo_result = None
                if not args.skip_pgo:
                    pgo_result = orchestrator.run_pgo_multiplier(
                        cfg, experiment_id=baseline.experiment_id, benchmark=args.benchmark,
                        baseline=baseline, combination=combination,
                        near_miss_flags=near_miss_flags,
                    )

                microarch_result = None
                if not args.skip_microarch:
                    # Chains off pgo_result when PGO ran (layering microarch on
                    # top of *whatever PGO left behind*, both real compounding
                    # multipliers stacking) -- falls back to combination
                    # (Phase 5's own result) when --skip-pgo was passed.
                    # run_microarch_multiplier() duck-types this argument, only
                    # reading .winning_flags/.winning_ci -- both CombinationResult
                    # and MultiplierResult expose them under the same names.
                    microarch_result = orchestrator.run_microarch_multiplier(
                        cfg, experiment_id=baseline.experiment_id, benchmark=args.benchmark,
                        baseline=baseline, combination=pgo_result or combination,
                    )

                # Only called when something was deferred, so a mine with no
                # vector-width candidates logs nothing extra.
                vector_width_result = None
                if not args.skip_vector_width and deferred_vector_width:
                    vector_width_result = orchestrator.run_vector_width_multiplier(
                        cfg, experiment_id=baseline.experiment_id, benchmark=args.benchmark,
                        baseline=baseline, combination=microarch_result or pgo_result or combination,
                        candidates=deferred_vector_width,
                    )
        except RuntimeError as exc:
            print(f"cfm mine: {exc}", file=sys.stderr)
            return 1
        except Exception:
            # Any *other* unhandled exception -- a real bug in a phase function,
            # not an expected "no valid ratio"-style RuntimeError -- still needs
            # to mark the experiment failed, not leave it stuck at
            # status='running' forever. run_one_trial()'s own internal exceptions
            # (and run_baseline()'s "no valid ratio" case) already handle this
            # themselves (CLAUDE.md's 2026-08-20 traps entry) -- this covers the
            # phase-composition code that runs directly in this function body
            # instead (generate_candidates()/screen_candidates()/confirm_
            # candidates()/etc., each with no try/except of its own), caught for
            # real 2026-08-26 by a genuine crash mid-generate_candidates() during
            # a real 707.ntest_r mining run (a type bug in M2's ranking code,
            # fixed separately -- but this gap in cli.py's own bookkeeping was a
            # second, independent problem the same incident exposed). Re-raises
            # after marking failed, matching run_one_trial()'s own "record it,
            # then still let the real traceback surface" posture -- this is a
            # genuine bug, not something to silently convert into a clean exit.
            if baseline is not None:
                conn = db.connect(cfg.db_path)
                try:
                    db.finish_experiment(conn, baseline.experiment_id, status="failed")
                finally:
                    conn.close()
            raise

        conn = db.connect(cfg.db_path)
        try:
            db.finish_experiment(
                conn, baseline.experiment_id,
                status="budget-exhausted" if budget_exhausted else "converged",
            )
        finally:
            conn.close()

        # pgo_result/microarch_result are None only when their own --skip-* flag
        # was passed -- otherwise Phase 6 always runs (possibly skipping the
        # trial itself as implausible/inapplicable, still a MultiplierResult
        # either way), so winning_flags/winning_ci already collapse back to the
        # prior stage's own when a multiplier wasn't attempted or didn't win
        # (run_pgo_multiplier()/run_microarch_multiplier()'s own docstrings).
        # microarch_result chains off pgo_result (or combination, if PGO was
        # skipped) already, so its own winning_flags/winning_ci is always the
        # final answer once both multipliers have had their turn.
        if vector_width_result:
            final_flags, final_ci = vector_width_result.winning_flags, vector_width_result.winning_ci
        elif microarch_result:
            final_flags, final_ci = microarch_result.winning_flags, microarch_result.winning_ci
        elif pgo_result:
            final_flags, final_ci = pgo_result.winning_flags, pgo_result.winning_ci
        else:
            final_flags, final_ci = combination.winning_flags, combination.winning_ci
        gain_pct = (final_ci.mean - baseline.ci.mean) / baseline.ci.mean * 100.0
        # Flagsets skipped because they built the same code as the set they were
        # layered on (run_one_trial()'s skip_if_same_code_as): no timed run spent.
        unchanged_flagsets = [baseline.flags + [o.candidate.flag] for o in screened if o.unchanged]
        for outcome in (
            confirmed_known + combination.steps + combination.pair_trials
            + [o for r in (pgo_result, microarch_result, vector_width_result) if r for o in r.outcomes]
        ):
            if outcome.unchanged:
                unchanged_flagsets.append(outcome.flags)
        summary = {
            "experiment_id": baseline.experiment_id,
            "benchmark": args.benchmark,
            "baseline_flags": baseline.flags,
            "baseline_ratio_mean": baseline.ci.mean,
            # The actual reference point Phase 3 screening compares against
            # (BaselineResult.most_recent_ratio, not the mean above) -- surfaced
            # directly so a future stale-baseline suspicion is checkable from a
            # run's own summary JSON, not just by querying cfm.db (CLAUDE.md's
            # Non-obvious traps log, 2026-08-24 sealcrypto entry).
            "baseline_most_recent_calibration_ratio": baseline.most_recent_ratio,
            "baseline_resource_dominance": baseline.resource_dominance,
            # M2's own "margin" signal (cfm/compilers/gcc.py's ranking pass) --
            # surfaced here for the same reason as every other baseline shape
            # field: a run's own summary JSON should show what its candidate
            # ordering was actually based on, not just the values downstream of it.
            "baseline_resource_dominance_pct": baseline.resource_dominance_pct,
            "baseline_vectorization_density": baseline.vectorization_density,
            "baseline_allocation_pressure": baseline.allocation_pressure,
            "baseline_characterization_source": baseline.characterization_source,
            "baseline_power_w": baseline.power_w,
            "baseline_recheck_ratio": baseline_recheck.ratio,
            "baseline_recheck_delta_pct": baseline_recheck.delta_pct,
            "baseline_recheck_flagged": baseline_recheck.flagged,
            "stopped_as_throttled": False,
            "candidates_screened": len(screened),
            "candidates_confirmed": sum(1 for c in confirmed + confirmed_known if c.accepted),
            "candidates_fast_tracked_from_prior_knowledge": [c.flag for c in fast_tracked],
            "flagsets_skipped_as_unchanged_code": unchanged_flagsets,
            "pairs_skipped_as_greedy_steps": combination.pairs_skipped_as_greedy_steps,
            "combination_winning_flags": combination.winning_flags,
            "combination_winning_ratio_mean": combination.winning_ci.mean,
            "pgo_attempted": pgo_result.attempted if pgo_result else False,
            "pgo_skip_reason": pgo_result.skip_reason if pgo_result else "--skip-pgo",
            "pgo_accepted": bool(pgo_result and pgo_result.outcome and pgo_result.outcome.accepted),
            "pgo_near_miss_flags": near_miss_flags,
            "pgo_near_miss_variant_won": bool(
                pgo_result and pgo_result.outcome and pgo_result.outcome.accepted and near_miss_flags
                and near_miss_flags[0] in pgo_result.outcome.flags
            ),
            "microarch_attempted": microarch_result.attempted if microarch_result else False,
            "microarch_skip_reason": microarch_result.skip_reason if microarch_result else "--skip-microarch",
            "microarch_accepted": bool(
                microarch_result and microarch_result.outcome and microarch_result.outcome.accepted
            ),
            "vector_width_attempted": vector_width_result.attempted if vector_width_result else False,
            "vector_width_skip_reason": (
                vector_width_result.skip_reason if vector_width_result
                else "--skip-vector-width" if args.skip_vector_width
                else "no deferred -mprefer-vector-width= candidates"
            ),
            "vector_width_accepted": bool(
                vector_width_result and vector_width_result.outcome and vector_width_result.outcome.accepted
            ),
            "winning_flags": final_flags,
            "winning_ratio_mean": final_ci.mean,
            "gain_vs_baseline_pct": gain_pct,
            "budget_exhausted": budget_exhausted,
        }
        print(json.dumps(summary, indent=2, default=str))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
