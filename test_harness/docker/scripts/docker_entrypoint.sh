#!/bin/sh
# Entry point for dotfiles test containers.
# Reads TEST_COMMAND from the environment and executes it against /rootfs.
# Exits with the command's exit code so the orchestrator can judge pass/fail.

set -eu

echo "==> dotfiles test container: env=$TEST_ENV"
echo "==> command: $TEST_COMMAND"

# The host mounts test_harness/rootfs at /rootfs (rw) so compile tests can
# write object files into the Suckless trees.
sh -c "$TEST_COMMAND"

status=$?
echo "==> exit code: $status"
exit "$status"
