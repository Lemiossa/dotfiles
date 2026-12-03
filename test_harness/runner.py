"""Test runner: executes test cases in local or Docker environments.

Routing (ai-system-architecture / ai-cost-optimization):
- Fast tests (syntax, file checks) run locally first on the host rootfs.
- Expensive tests (compile, full session) run per-distro in Docker containers.
- Results are cached; cache hits skip re-execution.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable
from test_harness.cache import ResultCache, TestResult
from test_harness.environments import Environment, find_environment
from test_harness.test_cases import TestCase, all_test_ids, test_case

REPO_ROOT = Path(__file__).resolve().parents[1]
ROOTFS = REPO_ROOT / "test_harness" / "rootfs"
DOCKERFILE_DIR = REPO_ROOT / "test_harness" / "docker"
ENTRYPOINT = REPO_ROOT / "test_harness" / "scripts" / "docker_entrypoint.sh"


@dataclass
class RunContext:
    environment: Environment | None  # None = local host
    cache: ResultCache
    verbose: bool = False
    force: bool = False


def now_ms() -> int:
    return int(time.time() * 1000)


# ---------------------------------------------------------------------------
# Rootfs preparation
# ---------------------------------------------------------------------------

def prepare_rootfs() -> None:
    """Mirror install locations under test_harness/rootfs so tests can run
    against a realistic filesystem layout without touching the real system."""
    if ROOTFS.exists():
        shutil.rmtree(ROOTFS)
    ROOTFS.mkdir(parents=True)

    mappings = [
        ("home/.bash_profile", "home/.bash_profile"),
        ("home/.bashrc", "home/.bashrc"),
        ("home/.profile", "home/.profile"),
        ("home/.vimrc", "home/.vimrc"),
        ("home/.config/dwmblocks/colors.conf",
         "home/.config/dwmblocks/colors.conf"),
        ("home/.config/mpd/mpd.conf", "home/.config/mpd/mpd.conf"),
        ("home/.config/ncmpcpp/config", "home/.config/ncmpcpp/config"),
        ("home/.config/picom/picom.conf", "home/.config/picom/picom.conf"),
        ("home/.local/bin/set-wallpaper", "home/.local/bin/set-wallpaper"),
        ("home/.local/share/dwm/autostart.sh",
         "home/.local/share/dwm/autostart.sh"),
        ("home/Pictures/wallpapers/nord.png",
         "home/Pictures/wallpapers/nord.png"),
        ("root/etc/emptty/conf", "etc/emptty/conf"),
        ("root/usr/local/bin/disable-emptty-getty",
         "usr/local/bin/disable-emptty-getty"),
        ("root/usr/share/xsessions/dwm.desktop",
         "usr/share/xsessions/dwm.desktop"),
    ]

    for src_rel, dst_rel in mappings:
        src = REPO_ROOT / src_rel
        dst = ROOTFS / dst_rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.exists():
            shutil.copy2(src, dst)
        else:
            # Missing source: create placeholder so the test can report it.
            dst.write_text(f"# MISSING SOURCE: {src_rel}\n")

    # Suckless trees copied whole (Makefile, sources, patches).
    for app in ("dwm", "st", "dmenu", "dwmblocks"):
        src = REPO_ROOT / "home/Suckless" / app
        dst = ROOTFS / "home/Suckless" / app
        if src.exists():
            shutil.copytree(src, dst)

    # dwmblocks scripts directory (referenced by colors.conf via relative path).
    src = REPO_ROOT / "home/.config/dwmblocks/scripts"
    dst = ROOTFS / "home/.config/dwmblocks/scripts"
    if src.exists():
        shutil.copytree(src, dst)

    # Make scripts executable as the install step does.
    for script in ROOTFS.rglob("*.sh"):
        script.chmod(0o755)
    for binary in ROOTFS.rglob("disable-emptty-getty"):
        binary.chmod(0o755)
    for desktop in ROOTFS.rglob("*.desktop"):
        desktop.chmod(0o644)


# ---------------------------------------------------------------------------
# Command execution
# ---------------------------------------------------------------------------

def run_local(command: str, timeout: int = 120) -> tuple[int, str, str]:
    """Run a command locally against the prepared rootfs."""
    if isinstance(command, (list, tuple)):
        command = " ".join(str(c) for c in command)
    # Rewrite /rootfs/ to the actual ROOTFS path for local execution.
    local_cmd = command.replace("/rootfs/", str(ROOTFS) + "/")
    proc = subprocess.run(
        local_cmd, shell=True, capture_output=True, text=True,
        timeout=timeout,
    )
    return proc.returncode, proc.stdout, proc.stderr


def run_docker(env: Environment, command: str, timeout: int = 600
               ) -> tuple[int, str, str]:
    """Run a command inside a Docker container for the given environment."""
    container_name = f"dotfiles-test-{env.name}"
    # Remove any leftover container.
    subprocess.run(
        ["docker", "rm", "-f", container_name],
        capture_output=True,
    )

    # Build image if not present.
    dockerfile = DOCKERFILE_DIR / f"Dockerfile.{env.name}"
    build = subprocess.run(
        ["docker", "build", "-q", "-t", f"dotfiles-test-img:{env.name}",
         "-f", str(dockerfile), str(DOCKERFILE_DIR)],
        capture_output=True, text=True, timeout=900,
    )
    if build.returncode != 0:
        return build.returncode, "", build.stderr

    run_cmd = [
        "docker", "run", "--rm", "--name", container_name,
        "-v", f"{ROOTFS}:/rootfs:rw",
        "-e", f"TEST_ENV={env.name}",
        "-e", f"TEST_COMMAND={command}",
        f"dotfiles-test-img:{env.name}",
    ]
    proc = subprocess.run(run_cmd, capture_output=True, text=True,
                          timeout=timeout)
    return proc.returncode, proc.stdout, proc.stderr


# ---------------------------------------------------------------------------
# Test execution
# ---------------------------------------------------------------------------

def evaluate(result_code: int, stdout: str, stderr: str, expect: str) -> str:
    """Return 'pass'/'fail' based on the expectation."""
    if expect == "exit0":
        return "pass" if result_code == 0 else "fail"
    if expect.startswith("output_contains:"):
        needle = expect.split(":", 1)[1]
        haystack = stdout + stderr
        return "pass" if needle in haystack else "fail"
    if expect == "file_exists":
        return "pass" if result_code == 0 else "fail"
    if expect == "compile":
        return "pass" if result_code == 0 else "fail"
    return "fail" if result_code != 0 else "pass"


def run_test(context: RunContext, tc: TestCase) -> TestResult:
    env = context.environment
    env_name = env.name if env else "local"
    content_hash = ResultCache.content_hash(REPO_ROOT / tc.dotfile)

    # Cache lookup (ai-cost-optimization: avoid re-running expensive tests).
    if not context.force:
        cached = context.cache.get(
            env_name, tc.dotfile, tc.id, content_hash,
            command=tc.command, expect=tc.expect,
        )
        if cached is not None:
            return cached

    start = now_ms()
    if env is None:
        code, out, err = run_local(tc.command)
    else:
        code, out, err = run_docker(env, tc.command)
    duration = now_ms() - start

    status = evaluate(code, out, err, tc.expect)
    result = TestResult(
        environment=env_name,
        dotfile=tc.dotfile,
        test=tc.id,
        status=status,
        duration_ms=duration,
        output=out.strip()[-2000:],  # cap output size
        error=err.strip()[-1000:],
        timestamp=time.time(),
    )
    context.cache.set(result, content_hash=content_hash,
                      command=tc.command, expect=tc.expect)
    return result


def should_run_expensive(passed_fast: set[str], tc: TestCase) -> bool:
    """ai-cost-optimization routing: only run expensive tests if their fast
    dependencies passed."""
    if tc.cost_tier != "expensive":
        return True
    for dep in tc.depends_on:
        if dep not in passed_fast:
            return False
    return True


def run_tests_for_environment(
    env: Environment,
    tests: list[TestCase],
    cache: ResultCache,
    force: bool,
    verbose: bool,
    passed_fast: set[str] | None = None,
) -> list[TestResult]:
    """Run a list of tests inside the given docker environment."""
    from dataclasses import replace as _replace
    results: list[TestResult] = []
    for tc in tests:
        # Cost routing: skip expensive tests whose fast deps failed.
        if tc.cost_tier == "expensive":
            if passed_fast is not None and not should_run_expensive(passed_fast, tc):
                results.append(_replace(
                    TestResult(
                        environment=env.name, dotfile=tc.dotfile, test=tc.id,
                        status="skip", duration_ms=0, output="",
                        error="skipped: fast dependency failed",
                    ),
                    cached=False,
                ))
                continue
        context = RunContext(environment=env, cache=cache,
                             verbose=verbose, force=force)
        result = run_test(context, tc)
        results.append(result)
        if verbose:
            print(f"  [{result.status}] {tc.test} ({result.duration_ms}ms)")
    return results
