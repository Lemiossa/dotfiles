# Generic dotfiles test image.
#
# Usage:
#   docker build --build-arg IMAGE=alpine:3.24 --build-arg DISTRO=alpine-3.24 \
#       -t dotfiles-test-img:alpine-3.24 -f test_harness/docker/Dockerfile .
#
# Installs the per-distro package set from docs/install/ so every dotfile test
# can run inside the container. test_harness/rootfs is mounted at /rootfs (rw)
# by the orchestrator; the entrypoint runs TEST_COMMAND against it.

ARG IMAGE=alpine:3.24
ARG DISTRO=alpine-3.24

FROM ${IMAGE}

# Install core tooling first (cached layer).
RUN \
  if [ -x /usr/bin/apt-get ]; then apt-get update && apt-get install -y --no-install-recommends ca-certificates curl; fi \
  && if [ -x /usr/bin/apk ]; then apk add --no-cache ca-certificates curl; fi \
  && if [ -x /usr/bin/dnf ]; then dnf install -y ca-certificates curl; fi \
  && if [ -x /usr/bin/pacman ]; then pacman -Sy --noconfirm ca-certificates curl; fi \
  && if [ -x /usr/bin/xbps-install ]; then xbps-install -Sy ca-certificates curl; fi \
  || true

# Per-distro package set (mirrors docs/install/*).
RUN \
  case "$DISTRO" in \
    alpine-3.24) \
      apk add --no-cache bash curl dbus dbus-openrc feh fontconfig fzf \
        gvim vim iw shadow adwaita-icon-theme pavucontrol rofi \
        font-jetbrains-mono nerd-fonts-all build-base libx11-dev libxinerama-dev \
        libxft-dev pkgconfig setxkbmap xinit xset wireless-tools procps xz \
        git unzip emptty pipewire pipewire-pulse wireplumber dunst \
        mpc mpd ncmpcpp picom ncurses sudo ;; \
    arch) \
      pacman -Syu --noconfirm && pacman -S --needed --noconfirm \
        base-devel libx11 libxinerama libxft xorg xorg-xinit xorg-xsetroot \
        xorg-xset xorg-setxkbmap xorg-xrdb dbus feh fzf gvim xclip \
        adwaita-icon-theme pavucontrol rofi ttf-jetbrains-mono-nerd \
        ttf-nerd-fonts-symbols emptty curl bash iw wireless_tools fontconfig \
        procps-ng git unzip picom pipewire pipewire-pulse wireplumber dunst \
        mpd mpc ncmpcpp ncurses ;; \
    debian-trixie|ubuntu-26.04) \
      apt-get update && apt-get install -y --no-install-recommends \
        xinit x11-xserver-utils x11-xkb-utils xauth dbus build-essential \
        libx11-dev libxinerama-dev libxft-dev libfreetype-dev libfontconfig1-dev \
        pkg-config feh fzf vim vim-gtk3 xclip adwaita-icon-theme pavucontrol \
        rofi pulseaudio-utils fonts-jetbrains-mono fontconfig procps iw \
        wireless-tools curl ca-certificates bash git unzip emptty pipewire \
        pipewire-pulse wireplumber dunst mpd mpc ncmpcpp picom ncurses-bin sudo ;; \
    fedora-42) \
      dnf makecache && dnf install -y \
        xorg-x11-xinit xsetroot xrdb xset setxkbmap xorg-x11-xauth dbus \
        dbus-daemon gcc make libX11-devel libXinerama-devel libXft-devel \
        freetype-devel fontconfig-devel pkgconf-pkg-config feh fzf \
        vim-enhanced vim-X11 pulseaudio-utils xclip adwaita-icon-theme \
        pavucontrol rofi jetbrains-mono-fonts fontconfig procps-ng iw curl \
        bash git unzip pipewire pipewire-pulseaudio wireplumber dunst \
        mpc ncmpcpp picom ncurses sudo ;; \
    void-latest) \
      xbps-install -Su xbps && xbps-install -Suy && xbps-install -Sy \
        bash ca-certificates curl dbus feh fontconfig fzf gvim vim xclip \
        iw wireless_tools shadow adwaita-icon-theme pavucontrol rofi \
        xorg xinit xsetroot xset xrdb setxkbmap xorg-fonts \
        nerd-fonts-ttf nerd-fonts-symbols-ttf gcc make pkg-config \
        libX11-devel libXinerama-devel libXft-devel freetype-devel \
        fontconfig-devel xz git unzip sudo procps-ng emptty pipewire \
        wireplumber dunst pulseaudio-utils mpd mpc ncmpcpp picom ncurses ;; \
    *) echo "Unknown distro: $DISTRO" && exit 1 ;; \
  esac

COPY docker/scripts/docker_entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
