"""Environment definitions for dotfile testing.

Encodes the per-distro package lists and service setup from docs/install/.
Follows ai-system-architecture: each environment is a self-contained
declaration with init system, package manager, sudo/doas, and the package
set required to build and run the dotfiles.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable


@dataclass
class Environment:
    name: str                      # short id, e.g. "alpine-3.24"
    display: str                   # human name
    image: str                     # docker image
    init: str                      # "systemd" | "runit" | "openrc" | "none"
    privilege: str                 # "sudo" | "doas" | "root"
    pkg_manager: str               # "apk" | "pacman" | "apt" | "dnf" | "xbps"
    pkg_install_cmd: str           # template with {pkgs} placeholder
    pkg_update_cmd: str | None     # optional pre-update command
    packages: list[str]            # packages to install
    nerd_font_urls: list[str] = field(default_factory=list)
    extra_setup: list[str] = field(default_factory=list)
    # Whether the environment can run a full X11/dwm session (QEMU-friendly)
    graphical: bool = False


# ---------------------------------------------------------------------------
# Docker environments (fast, cheap; suitable for syntax + compile tests)
# ---------------------------------------------------------------------------

DOCKER_ENVS: list[Environment] = [
    Environment(
        name="alpine-3.24",
        display="Alpine Linux 3.24",
        image="alpine:3.24",
        init="openrc",
        privilege="doas",
        pkg_manager="apk",
        pkg_update_cmd="apk update",
        pkg_install_cmd="apk add --no-cache {pkgs}",
        packages=[
            "bash", "curl", "dbus", "dbus-openrc", "feh", "fontconfig", "fzf",
            "gvim", "vim", "iw", "shadow", "adwaita-icon-theme", "pavucontrol",
            "rofi", "font-jetbrains-mono", "nerd-fonts-all", "build-base",
            "libx11-dev", "libxinerama-dev", "libxft-dev", "pkgconfig",
            "setxkbmap", "xinit", "xset", "wireless-tools", "procps", "xz",
            "git", "unzip", "emptty", "pipewire", "pipewire-pulse",
            "wireplumber", "dunst", "mpc", "mpd", "ncmpcpp", "picom",
            "ncurses", "sudo",
        ],
        graphical=True,
    ),
    Environment(
        name="arch",
        display="Arch Linux",
        image="archlinux:base",
        init="systemd",
        privilege="sudo",
        pkg_manager="pacman",
        pkg_update_cmd="pacman -Syu --noconfirm",
        pkg_install_cmd="pacman -S --needed --noconfirm {pkgs}",
        packages=[
            "base-devel", "libx11", "libxinerama", "libxft",
            "xorg", "xorg-xinit", "xorg-xsetroot", "xorg-xset",
            "xorg-setxkbmap", "xorg-xrdb", "dbus", "feh", "fzf", "gvim",
            "xclip", "adwaita-icon-theme", "pavucontrol", "rofi",
            "ttf-jetbrains-mono-nerd", "ttf-nerd-fonts-symbols",
            "emptty", "curl", "bash", "iw", "wireless_tools", "fontconfig",
            "procps-ng", "git", "unzip", "picom", "pipewire",
            "pipewire-pulse", "wireplumber", "dunst", "mpd", "mpc",
            "ncmpcpp", "ncurses",
        ],
        graphical=True,
    ),
    Environment(
        name="debian-trixie",
        display="Debian trixie",
        image="debian:trixie",
        init="systemd",
        privilege="sudo",
        pkg_manager="apt",
        pkg_update_cmd="apt update",
        pkg_install_cmd="apt install -y --no-install-recommends {pkgs}",
        packages=[
            "xinit", "x11-xserver-utils", "x11-xkb-utils", "xauth", "dbus",
            "build-essential", "libx11-dev", "libxinerama-dev", "libxft-dev",
            "libfreetype-dev", "libfontconfig1-dev", "pkg-config",
            "feh", "fzf", "vim", "vim-gtk3", "xclip", "adwaita-icon-theme",
            "pavucontrol", "rofi", "pulseaudio-utils",
            "fonts-jetbrains-mono", "fontconfig", "procps", "iw",
            "wireless-tools", "curl", "ca-certificates", "bash", "git",
            "unzip", "emptty", "pipewire", "pipewire-pulse", "wireplumber",
            "dunst", "mpd", "mpc", "ncmpcpp", "picom", "ncurses-bin", "sudo",
        ],
        nerd_font_urls=[
            "https://github.com/ryanoasis/nerd-fonts/releases/latest/download/JetBrainsMono.zip",
            "https://github.com/ryanoasis/nerd-fonts/releases/latest/download/NerdFontsSymbolsOnly.zip",
        ],
        graphical=True,
    ),
    Environment(
        name="ubuntu-26.04",
        display="Ubuntu 26.04",
        image="ubuntu:26.04",
        init="systemd",
        privilege="sudo",
        pkg_manager="apt",
        pkg_update_cmd="apt update",
        pkg_install_cmd="apt install -y --no-install-recommends {pkgs}",
        packages=[
            "xinit", "x11-xserver-utils", "x11-xkb-utils", "xauth", "dbus",
            "build-essential", "libx11-dev", "libxinerama-dev", "libxft-dev",
            "libfreetype-dev", "libfontconfig1-dev", "pkg-config",
            "feh", "fzf", "vim", "vim-gtk3", "xclip", "adwaita-icon-theme",
            "pavucontrol", "rofi", "pulseaudio-utils",
            "fonts-jetbrains-mono", "fontconfig", "procps", "iw",
            "wireless-tools", "curl", "ca-certificates", "bash", "git",
            "unzip", "emptty", "pipewire", "pipewire-pulse", "wireplumber",
            "dunst", "mpd", "mpc", "ncmpcpp", "picom", "ncurses-bin", "sudo",
        ],
        nerd_font_urls=[
            "https://github.com/ryanoasis/nerd-fonts/releases/latest/download/JetBrainsMono.zip",
            "https://github.com/ryanoasis/nerd-fonts/releases/latest/download/NerdFontsSymbolsOnly.zip",
        ],
        graphical=True,
    ),
    Environment(
        name="fedora-42",
        display="Fedora 42",
        image="fedora:42",
        init="systemd",
        privilege="sudo",
        pkg_manager="dnf",
        pkg_update_cmd="dnf makecache",
        pkg_install_cmd="dnf install -y {pkgs}",
        packages=[
            "xorg-x11-xinit", "xsetroot", "xrdb", "xset", "setxkbmap",
            "xorg-x11-xauth", "dbus", "dbus-daemon", "gcc", "make",
            "libX11-devel", "libXinerama-devel", "libXft-devel",
            "freetype-devel", "fontconfig-devel", "pkgconf-pkg-config",
            "feh", "fzf", "vim-enhanced", "vim-X11", "pulseaudio-utils",
            "xclip", "adwaita-icon-theme", "pavucontrol", "rofi",
            "jetbrains-mono-fonts", "fontconfig", "procps-ng", "iw",
            "curl", "bash", "git", "unzip", "pipewire", "pipewire-pulseaudio",
            "wireplumber", "dunst", "mpc", "ncmpcpp", "picom", "ncurses",
            "sudo",
        ],
        nerd_font_urls=[
            "https://github.com/ryanoasis/nerd-fonts/releases/latest/download/JetBrainsMono.zip",
            "https://github.com/ryanoasis/nerd-fonts/releases/latest/download/NerdFontsSymbolsOnly.zip",
        ],
        graphical=True,
    ),
    Environment(
        name="void-latest",
        display="Void Linux",
        image="voidlinux/voidlinux:latest",
        init="runit",
        privilege="sudo",
        pkg_manager="xbps",
        pkg_update_cmd="xbps-install -Su xbps && xbps-install -Suy",
        pkg_install_cmd="xbps-install -Sy {pkgs}",
        packages=[
            "bash", "ca-certificates", "curl", "dbus", "feh", "fontconfig",
            "fzf", "gvim", "vim", "xclip", "iw", "wireless_tools", "shadow",
            "adwaita-icon-theme", "pavucontrol", "rofi", "xorg", "xinit",
            "xsetroot", "xset", "xrdb", "setxkbmap", "xorg-fonts",
            "nerd-fonts-ttf", "nerd-fonts-symbols-ttf", "gcc", "make",
            "pkg-config", "libX11-devel", "libXinerama-devel", "libXft-devel",
            "freetype-devel", "fontconfig-devel", "xz", "git", "unzip",
            "sudo", "procps-ng", "emptty", "pipewire", "wireplumber", "dunst",
            "pulseaudio-utils", "mpd", "mpc", "ncmpcpp", "picom", "ncurses",
        ],
        graphical=True,
    ),
]


def find_environment(name: str) -> Environment | None:
    for env in DOCKER_ENVS:
        if env.name == name:
            return env
    return None


def all_environments() -> list[Environment]:
    return list(DOCKER_ENVS)
