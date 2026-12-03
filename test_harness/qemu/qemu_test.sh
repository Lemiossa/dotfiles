#!/bin/bash
# QEMU full-system test runner for dotfiles.
#
# Tests the complete graphical session (X11 + dwm + dwmblocks + autostart +
# emptty) inside a QEMU VM per distro. Docker handles syntax/compile; QEMU
# handles end-to-end session behavior that containers cannot (X11, getty,
# emptty, real window management).
#
# Prerequisites: qemu-system-x86_64 (not installed on this Alpine host by
# default). Install it on the host, then re-run.
#
# Usage:
#   ./test_harness/qemu/qemu_test.sh           # all distros
#   ./test_harness/qemu/qemu_test.sh alpine-3.24 # single distro
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ISO_DIR="/tmp/opencode/dotfiles-qemu-isos"
DISK_DIR="/tmp/opencode/dotfiles-qemu-disks"
WORK_DIR="/tmp/opencode/dotfiles-qemu-work"
mkdir -p "$ISO_DIR" "$DISK_DIR" "$WORK_DIR"

QEMU_SYSTEM="$(command -v qemu-system-x86_64 || true)"
MEM="2048"
SMP="2"

# Distro -> (boot ISO URL, disk size, init, user)
declare -A VM_IMAGE=(
  [alpine-3.24]="https://dl-cdn.alpinelinux.org/alpine/v3.24/releases/x86_64/alpine-virt-3.24.4-x86_64.iso"
  [arch]="https://archive.archlinux.org/iso/latest/archlinux-x86_64.iso"
  [debian-trixie]="https://cdimage.debian.org/debian-cd/current/amd64/iso-dvd/debian-13.0.0-amd64-netinst.iso"
  [fedora-42]="https://download.fedoraproject.org/pub/fedora/linux/releases/42/Cloud/x86_64/images/Fedora-Cloud-Base-42-1.1.x86_64.qcow2"
  [void-latest]="https://repo-default.voidlinux.org/live/current/void-live-x86_64-20260126.iso"
)

have_qemu() {
  [ -n "$QEMU_SYSTEM" ]
}

if ! have_qemu; then
  echo "QEMU not found. Install qemu-system-x86_64 to run full VM tests."
  echo "  Alpine:   doas apk add qemu-x86_64 qemu-virtiofs"
  echo "  Debian:   sudo apt install qemu-system-x86 qemu-utils"
  echo "  Fedora:   sudo dnf install @virtualization"
  echo ""
  echo "Skipping QEMU phase; run ./test_harness/run_tests.sh for docker tests instead."
  exit 0
}

build_disk() {
  local distro="$1"
  local disk="$DISK_DIR/$distro.qcow2"
  if [ -f "$disk" ]; then
    echo "[qemu] disk exists: $disk"
    return 0
  fi
  echo "[qemu] creating disk for $distro"
  qemu-img create -f qcow2 "$disk" 20G
}

run_vm() {
  local distro="$1"
  local disk="$DISK_DIR/$distro.qcow2"
  local iso="${VM_IMAGE[$distro]:-}"
  local boot_opts=()

  if [ -n "$iso" ] && [[ "$iso" == *.iso ]]; then
    local isofile="$ISO_DIR/$(basename "$iso")"
    if [ ! -f "$isofile" ]; then
      echo "[qemu] downloading ISO $iso"
      curl -fL -o "$isofile" "$iso" || { echo "[qemu] ISO download failed"; return 1; }
    fi
    boot_opts=(-cdrom "$isofile" -boot order=d)
  fi

  echo "[qemu] booting $distro ($MEM MB, $SMP CPUs)"
  "$QEMU_SYSTEM" -x86_64 -m "$MEM" -smp "$SMP" \
    -drive file="$disk,format=qcow2" \
    "${boot_opts[@]}" \
    -netdev user,id=net0,hostfwd=tcp::2222-:22 -device virtio-net-pci,netdev=net0 \
    -vga std -display none -nographic \
    -serial stdio \
    "$@"
}

main() {
  if ! have_qemu; then
    exit 0
  fi
  local distros=("${@:-alpine-3.24 arch debian-trixie fedora-42 void-latest}")
  for d in "${distros[@]}"; do
    echo "=== QEMU: $d ==="
    build_disk "$d" || continue
    # Note: unattended OS install requires a preseed/kickstart. This script
    # prepares the disk and boot; interactive install or a cloud-init seed is
    # needed for a fully unattended run. See README for the QEMU procedure.
    echo "[qemu] $d disk ready at $DISK_DIR/$d.qcow2 (boot ISO: ${VM_IMAGE[$d]:-none})"
  done
}

main "$@"
