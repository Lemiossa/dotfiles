#!/bin/bash
# In-guest test script (to be run INSIDE a QEMU VM after OS installation).
#
# Copies the dotfiles repo into the VM, installs distro packages, compiles
# suckless, and runs the dotfile test suite end-to-end. This is what validates
# the full graphical session (X11 + dwm + dwmblocks + autostart + emptty),
# which containers cannot fully reproduce.
#
# Usage inside the VM:
#   curl -fsSL <repo raw>/test_harness/qemu/in_guest_test.sh | bash
set -euo pipefail

REPO_DIR="$HOME/dotfiles-test"
SUDO="sudo"; command -v doas >/dev/null 2>&1 && SUDO=doas

echo "[in-guest] detecting distro"
if [ -f /etc/os-release ]; then . /etc/os-release; fi
DISTRO="${ID:-unknown}"
VERSION="${VERSION_ID:-}"

echo "[in-guest] distro=$DISTRO $VERSION"

echo "[in-guest] installing base packages"
case "$DISTRO" in
  alpine)
    $SUDO apk add --no-cache bash curl dbus dbus-openrc feh fontconfig fzf \
      gvim vim iw shadow adwaita-icon-theme pavucontrol rofi \
      font-jetbrains-mono nerd-fonts-all build-base libx11-dev libxinerama-dev \
      libxft-dev pkgconfig setxkbmap xinit xset wireless-tools procps xz \
      git unzip emptty pipewire pipewire-pulse wireplumber dunst \
      mpc mpd ncmpcpp picom ncurses sudo xf86-video-virtio xf86-input-vmmouse \
      xorg-server xwayland ;;
  arch)
    $SUDO pacman -Syu --noconfirm && $SUDO pacman -S --needed --noconfirm \
      base-devel libx11 libxinerama libxft xorg xorg-xinit dbus feh fzf gvim \
      xclip adwaita-icon-theme pavucontrol rofi ttf-jetbrains-mono-nerd \
      ttf-nerd-fonts-symbols emptty curl bash iw wireless_tools fontconfig \
      procps-ng git unzip picom pipewire pipewire-pulse wireplumber dunst \
      mpd mpc ncmpcpp ncurses xf86-video-qxl virt-viewer ;;
  debian|ubuntu)
    $SUDO apt-get update && $SUDO apt-get install -y --no-install-recommends \
      xinit x11-xserver-utils dbus build-essential libx11-dev libxinerama-dev \
      libxft-dev libfreetype-dev libfontconfig1-dev pkg-config feh fzf vim \
      xclip adwaita-icon-theme pavucontrol rofi pulseaudio-utils \
      fonts-jetbrains-mono fontconfig procps iw wireless-tools curl \
      ca-certificates bash git unzip emptty pipewire pipewire-pulse \
      wireplumber dunst mpd mpc ncmpcpp picom ncurses-bin sudo ;;
  fedora)
    $SUDO dnf install -y xorg-x11-xinit xsetroot xrdb xset setxkbmap dbus \
      gcc make libX11-devel libXinerama-devel libXft-devel freetype-devel \
      fontconfig-devel pkgconf-pkg-config feh fzf vim-enhanced pulseaudio-utils \
      xclip adwaita-icon-theme pavucontrol rofi jetbrains-mono-fonts fontconfig \
      procps-ng iw curl bash git unzip pipewire pipewire-pulseaudio \
      wireplumber dunst mpc ncmpcpp picom ncurses sudo ;;
  void)
    $SUDO xbps-install -Sy bash curl dbus feh fontconfig fzf gvim vim xclip \
      iw wireless_tools shadow adwaita-icon-theme pavucontrol rofi xorg xinit \
      xsetroot xset xrdb setxkbmap xorg-fonts nerd-fonts-ttf \
      nerd-fonts-symbols-ttf gcc make pkg-config libX11-devel \
      libXinerama-devel libXft-devel freetype-devel fontconfig-devel xz \
      git unzip sudo procps-ng emptty pipewire wireplumber dunst \
      pulseaudio-utils mpd mpc ncmpcpp picom ncurses xf86-video-virtio ;;
  *) echo "[in-guest] unsupported distro $DISTRO; continuing anyway" ;;
esac

echo "[in-guest] cloning/copying dotfiles"
if [ ! -d "$REPO_DIR" ]; then
  git clone /vagrant "$REPO_DIR" 2>/dev/null || \
    git clone https://github.com/USER/dotfiles.git "$REPO_DIR" || true
fi
# If repo is mounted via 9p/virtiofs at /mnt/host:
if [ ! -d "$REPO_DIR" ] && [ -d /mnt/host ]; then
  cp -a /mnt/host "$REPO_DIR"
fi

cd "$REPO_DIR"

echo "[in-guest] preparing rootfs and running tests"
python3 -m test_harness.orchestrator --local --force || true

echo "[in-guest] done. See test_harness/results/report.json"
