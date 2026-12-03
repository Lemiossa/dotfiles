"""Compact test reporting (token-saver principle: concise, no fluff)."""

from __future__ import annotations

from collections import defaultdict
from typing import Iterable

from test_harness.cache import TestResult


def summary_line(results: Iterable[TestResult]) -> str:
    results = list(results)
    total = len(results)
    if total == 0:
        return "no results"
    counts = defaultdict(int)
    for r in results:
        counts[r.status] += 1
    parts = [f"{total} total"]
    for s in ("pass", "fail", "skip", "error"):
        if counts[s]:
            parts.append(f"{s}={counts[s]}")
    return ", ".join(parts)


def environment_block(env: str, results: Iterable[TestResult]) -> str:
    results = list(results)
    lines = [f"## {env}: {summary_line(results)}"]
    fails = [r for r in results if r.status in ("fail", "error")]
    for r in fails[:10]:  # cap to keep output compact
        lines.append(
            f"  [{r.status}] {r.test} ({r.dotfile}) {r.duration_ms}ms"
        )
        if r.error:
            lines.append(f"      err: {r.error[:200]}")
        elif r.output:
            lines.append(f"      out: {r.output[:200]}")
    if len(fails) > 10:
        lines.append(f"  ... and {len(fails)-10} more failures")
    return "\n".join(lines)


def full_report(all_results: list[TestResult]) -> str:
    by_env: dict[str, list[TestResult]] = defaultdict(list)
    for r in all_results:
        by_env[r.environment].append(r)

    lines = ["DOTFILES TEST REPORT", "=" * 40, ""]
    total_pass = total_fail = total_error = total_skip = 0
    for env in sorted(by_env):
        env_results = by_env[env]
        lines.append(environment_block(env, env_results))
        lines.append("")
        for r in env_results:
            if r.status == "pass":
                total_pass += 1
            elif r.status == "fail":
                total_fail += 1
            elif r.status == "error":
                total_error += 1
            else:
                total_skip += 1

    lines.append("-" * 40)
    lines.append(
        f"TOTAL: pass={total_pass} fail={total_fail} "
        f"error={total_error} skip={total_skip} "
        f"={total_pass+total_fail+total_error+total_skip}"
    )
    return "\n".join(lines)
