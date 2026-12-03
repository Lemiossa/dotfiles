"""Main orchestrator for dotfile testing across environments.

Architecture (ai-system-architecture):
  orchestrator -> environments (docker/local) -> test cases -> results aggregator
Routing (ai-cost-optimization):
  fast tests (syntax/file) run locally first; expensive tests (compile)
  run per-distro only if fast deps pass; results are cached.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from typing import Iterable

from test_harness.cache import ResultCache, TestResult
from test_harness.environments import Environment, all_environments, find_environment
from test_harness.reporter import environment_block, full_report, summary_line
from test_harness.runner import (
    REPO_ROOT,
    RunContext,
    run_test,
    run_tests_for_environment,
)
from test_harness.test_cases import ALL_TEST_CASES


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Test dotfiles across environments (docker + local).",
    )
    parser.add_argument(
        "--env", action="append", default=[],
        help="Environment name to test (repeatable). Default: all.",
    )
    parser.add_argument(
        "--local", action="store_true",
        help="Run fast tests on the host only (no docker).",
    )
    parser.add_argument(
        "--force", action="store_true",
        help="Ignore cache and re-run all tests.",
    )
    parser.add_argument(
        "--fast-only", action="store_true",
        help="Skip expensive (compile) tests entirely.",
    )
    parser.add_argument(
        "--verbose", "-v", action="store_true",
        help="Verbose output.",
    )
    parser.add_argument(
        "--report-out", default="test_harness/results/report.json",
        help="Path to write JSON report.",
    )
    return parser.parse_args()


def select_environments(args: argparse.Namespace) -> list[Environment | None]:
    if args.local:
        return [None]
    if args.env:
        envs = [find_environment(e) for e in args.env]
        missing = [e for e, env in zip(args.env, envs) if env is None]
        if missing:
            print(f"Unknown environments: {missing}", file=sys.stderr)
            print(f"Available: {[e.name for e in all_environments()]}")
            sys.exit(2)
        return envs
    return all_environments()


def filter_tests(args: argparse.Namespace) -> list:
    tests = ALL_TEST_CASES
    if args.fast_only:
        tests = [t for t in tests if t.cost_tier == "fast"]
    return tests


def build_image(env: Environment, verbose: bool = False) -> bool:
    """Build the docker image for an environment. Returns True on success."""
    tag = f"dotfiles-test-img:{env.name}"
    cmd = [
        "docker", "build", "-q", "-t", tag,
        "--build-arg", f"IMAGE={env.image}",
        "--build-arg", f"DISTRO={env.name}",
        "-f", str(REPO_ROOT / "test_harness" / "docker" / "Dockerfile"),
        str(REPO_ROOT / "test_harness" / "docker"),
    ]
    if verbose:
        print(f"[build] {env.name} ({env.image}) ...")
    proc = subprocess.run(
        cmd, capture_output=True, text=True, timeout=1200,
    )
    if proc.returncode != 0:
        err = proc.stderr.strip()
        if "permission denied" in err or "docker API" in err:
            print(
                f"[skip] {env.name}: Docker daemon indisponível sem privilégios. "
                f"Adicione o usuário ao grupo 'docker' ou rode com privilégios elevados.",
                file=sys.stderr,
            )
        elif verbose:
            print(err[-1500:], file=sys.stderr)
    return proc.returncode == 0


def write_report(path: str, results: Iterable[TestResult]) -> None:
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    serializable = []
    for r in results:
        d = {
            "environment": r.environment,
            "dotfile": r.dotfile,
            "test": r.test,
            "status": r.status,
            "duration_ms": r.duration_ms,
            "output": r.output,
            "error": r.error,
            "cached": r.cached,
            "timestamp": r.timestamp,
        }
        serializable.append(d)
    out_path.write_text(json.dumps(serializable, indent=2, ensure_ascii=False))


def main() -> int:
    args = parse_args()
    cache = ResultCache()

    # Prepare a rootfs mirroring install locations.
    from test_harness.runner import prepare_rootfs
    prepare_rootfs()

    envs = select_environments(args)
    tests = filter_tests(args)

    # Phase 1: fast tests on the host first (cheap; builds the passed_fast set
    # used to gate expensive per-distro tests). Always runs, even in --local.
    fast_tests = [t for t in tests if t.cost_tier == "fast"]
    passed_fast: set[str] = set()
    all_results: list[TestResult] = []

    local_ctx = RunContext(environment=None, cache=cache,
                           verbose=args.verbose, force=args.force)
    for tc in fast_tests:
        r = run_test(local_ctx, tc)
        all_results.append(r)
        if r.status == "pass":
            passed_fast.add(r.test)
    if args.verbose:
        print(f"[phase 1] local fast tests: {summary_line(all_results)}")

    # Phase 2: per-environment tests (fast + expensive) in docker.
    if not args.local:
        for env in envs:
            if env is None:
                continue
            if not build_image(env, verbose=args.verbose):
                print(f"[skip] {env.name}: image build failed", file=sys.stderr)
                continue
            env_results = run_tests_for_environment(
                env, tests, cache, args.force, args.verbose,
                passed_fast=passed_fast,
            )
            all_results.extend(env_results)

    # Report.
    print(full_report(all_results))
    write_report(args.report_out, all_results)
    print(f"\nReport written to {args.report_out}")

    stats = cache.stats()
    print(f"Cache: hits={stats['hits']} misses={stats['misses']}")

    failures = sum(1 for r in all_results if r.status in ("fail", "error"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
