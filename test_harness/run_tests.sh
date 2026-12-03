#!/bin/bash
# Entry point to run the full dotfile test suite across all environments.
#
# Usage:
#   ./run_tests.sh                 # all envs, fast locally then docker compile
#   ./run_tests.sh --local         # host fast tests only (no docker)
#   ./run_tests.sh --env alpine-3.24 --env arch  # specific envs
#   ./run_tests.sh --fast-only     # skip expensive compile tests
#   ./run_tests.sh --force         # ignore cache, re-run everything
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$REPO_ROOT"

python3 -m test_harness.orchestrator "$@"
