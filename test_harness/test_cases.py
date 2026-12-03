"""Test case registry for dotfiles.

Each test case declares:
- dotfile: path relative to repo root
- category: grouping for reporting
- command: shell command executed inside the target environment
- expect: "exit0" | "output_contains" | "file_exists" | "compile"
- cost_tier: "fast" (syntax/file checks) or "expensive" (compile, container boot)

Routing principle (ai-system-architecture): fast tests run first; expensive
tests only run if fast tests pass, minimizing container/cost usage.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TestCase:
    id: str
    dotfile: str
    category: str
    command: str
    expect: str
    cost_tier: str = "fast"
    depends_on: tuple[str, ...] = ()  # test ids that must pass first


# ---------------------------------------------------------------------------
# Category: shell dotfiles
# ---------------------------------------------------------------------------

SHELL_TESTS = [
    TestCase(
        id="shell.bash_profile.syntax",
        dotfile="home/.bash_profile",
        category="shell",
        command="bash -n /rootfs/home/.bash_profile",
        expect="exit0",
        cost_tier="fast",
    ),
    TestCase(
        id="shell.bashrc.syntax",
        dotfile="home/.bashrc",
        category="shell",
        command="bash -n /rootfs/home/.bashrc",
        expect="exit0",
        cost_tier="fast",
    ),
    TestCase(
        id="shell.profile.syntax",
        dotfile="home/.profile",
        category="shell",
        command="bash -n /rootfs/home/.profile",
        expect="exit0",
        cost_tier="fast",
    ),
    TestCase(
        id="shell.bashrc.aliases",
        dotfile="home/.bashrc",
        category="shell",
        command=(
            "grep -qE '^alias (cp|mv|rm|grep|ls)=' /rootfs/home/.bashrc && echo ALIASES_OK"
        ),
        expect="output_contains:ALIASES_OK",
        cost_tier="fast",
        depends_on=("shell.bashrc.syntax",),
    ),
    TestCase(
        id="shell.bashrc.path_local_bin",
        dotfile="home/.bashrc",
        category="shell",
        command=(
            "grep -q 'HOME/.local/bin' /rootfs/home/.bashrc && echo PATH_OK"
        ),
        expect="output_contains:PATH_OK",
        cost_tier="fast",
    ),
]

# ---------------------------------------------------------------------------
# Category: vim
# ---------------------------------------------------------------------------

VIM_TESTS = [
    TestCase(
        id="vim.vimrc.syntax",
        dotfile="home/.vimrc",
        category="vim",
        command="vim -u NONE -N -c 'source /rootfs/home/.vimrc' -c 'qa!' /dev/null",
        expect="exit0",
        cost_tier="fast",
    ),
    TestCase(
        id="vim.vimrc.colorscheme",
        dotfile="home/.vimrc",
        category="vim",
        command="grep -q 'colorscheme nord' /rootfs/home/.vimrc && echo COLORSCHEME_OK",
        expect="output_contains:COLORSCHEME_OK",
        cost_tier="fast",
    ),
]

# ---------------------------------------------------------------------------
# Category: dwmblocks (scripts + colors.conf)
# ---------------------------------------------------------------------------

DWMBLOCKS_SCRIPTS = [
    "battery.sh", "cpu.sh", "memory.sh", "network.sh", "time.sh", "volume.sh",
]

DWMBLOCKS_TESTS = [
    TestCase(
        id="dwmblocks.colors.conf",
        dotfile="home/.config/dwmblocks/colors.conf",
        category="dwmblocks",
        command=(
            "grep -qE '^COLOR_(PURPLE|GREEN|BLUE|YELLOW|TEAL|ORANGE)=' "
            "/rootfs/home/.config/dwmblocks/colors.conf && echo COLORS_OK"
        ),
        expect="output_contains:COLORS_OK",
        cost_tier="fast",
    ),
]

for _script in DWMBLOCKS_SCRIPTS:
    DWMBLOCKS_TESTS.append(
        TestCase(
            id=f"dwmblocks.{_script}.syntax",
            dotfile=f"home/.config/dwmblocks/scripts/{_script}",
            category="dwmblocks",
            command=f"sh -n /rootfs/home/.config/dwmblocks/scripts/{_script}",
            expect="exit0",
            cost_tier="fast",
        )
    )
    DWMBLOCKS_TESTS.append(
        TestCase(
            id=f"dwmblocks.{_script}.runs",
            dotfile=f"home/.config/dwmblocks/scripts/{_script}",
            category="dwmblocks",
            command=(
                f"sh /rootfs/home/.config/dwmblocks/scripts/{_script} 2>&1 | head -c 200"
            ),
            expect="exit0",
            cost_tier="fast",
            depends_on=(f"dwmblocks.{_script}.syntax",),
        )
    )

# ---------------------------------------------------------------------------
# Category: suckless (dwm, st, dmenu, dwmblocks)
# ---------------------------------------------------------------------------

SUCKLESS_APPS = ["dwm", "st", "dmenu", "dwmblocks"]

SUCKLESS_TESTS = []
for _app in SUCKLESS_APPS:
    SUCKLESS_TESTS.extend([
        TestCase(
            id=f"suckless.{_app}.make",
            dotfile=f"home/Suckless/{_app}/Makefile",
            category="suckless",
            command=(
                f"cd /rootfs/home/Suckless/{_app} && make 2>&1 | tail -n 20"
            ),
            expect="exit0",
            cost_tier="expensive",
        ),
        TestCase(
            id=f"suckless.{_app}.binary_exists",
            dotfile=f"home/Suckless/{_app}/{_app}",
            category="suckless",
            command=f"test -x /rootfs/home/Suckless/{_app}/{_app} && echo BIN_OK",
            expect="output_contains:BIN_OK",
            cost_tier="fast",
            depends_on=(f"suckless.{_app}.make",),
        ),
    ])

# st terminfo registration
SUCKLESS_TESTS.append(
    TestCase(
        id="suckless.st.terminfo",
        dotfile="home/Suckless/st/st.info",
        category="suckless",
        command="tic -sx /rootfs/home/Suckless/st/st.info && echo TERMINFO_OK",
        expect="output_contains:TERMINFO_OK",
        cost_tier="fast",
    ),
)

# dwm patches present
SUCKLESS_TESTS.append(
    TestCase(
        id="suckless.dwm.patches",
        dotfile="home/Suckless/dwm/patches",
        category="suckless",
        command=(
            "for p in dwm-autostart-20210120-cb3f58a.diff "
            "dwm-status2d-6.3.diff dwm-vanitygaps-6.5.diff; do "
            "test -f /rootfs/home/Suckless/dwm/patches/$p || echo MISSING:$p; "
            "done && echo PATCHES_OK",
        ),
        expect="output_contains:PATCHES_OK",
        cost_tier="fast",
    ),
)

# ---------------------------------------------------------------------------
# Category: root files (emptty, disable-emptty-getty, dwm.desktop)
# ---------------------------------------------------------------------------

ROOT_TESTS = [
    TestCase(
        id="root.emptty.conf",
        dotfile="root/etc/emptty/conf",
        category="root",
        command=(
            "grep -qE '^DEFAULT_SESSION=dwm' /rootfs/etc/emptty/conf "
            "&& grep -qE '^TTY_NUMBER=' /rootfs/etc/emptty/conf "
            "&& echo EMPTYTTY_OK"
        ),
        expect="output_contains:EMPTYTTY_OK",
        cost_tier="fast",
    ),
    TestCase(
        id="root.disable_emptty_getty.syntax",
        dotfile="root/usr/local/bin/disable-emptty-getty",
        category="root",
        command="sh -n /rootfs/usr/local/bin/disable-emptty-getty",
        expect="exit0",
        cost_tier="fast",
    ),
    TestCase(
        id="root.disable_emptty_getty.help",
        dotfile="root/usr/local/bin/disable-emptty-getty",
        category="root",
        command="/rootfs/usr/local/bin/disable-emptty-getty 2>&1 | head -n 1",
        expect="exit0",
        cost_tier="fast",
    ),
    TestCase(
        id="root.dwm.desktop.valid",
        dotfile="root/usr/share/xsessions/dwm.desktop",
        category="root",
        command=(
            "grep -qE '^Exec=/usr/bin/env PATH=' /rootfs/usr/share/xsessions/dwm.desktop "
            "&& grep -qE '^TryExec=/usr/local/bin/dwm' /rootfs/usr/share/xsessions/dwm.desktop "
            "&& echo DESKTOP_OK"
        ),
        expect="output_contains:DESKTOP_OK",
        cost_tier="fast",
    ),
]

# ---------------------------------------------------------------------------
# Category: config (mpd, ncmpcpp, picom)
# ---------------------------------------------------------------------------

CONFIG_TESTS = [
    TestCase(
        id="config.mpd.conf.exists",
        dotfile="home/.config/mpd/mpd.conf",
        category="config",
        command="test -s /rootfs/home/.config/mpd/mpd.conf && echo MPD_OK",
        expect="output_contains:MPD_OK",
        cost_tier="fast",
    ),
    TestCase(
        id="config.ncmpcpp.exists",
        dotfile="home/.config/ncmpcpp/config",
        category="config",
        command="test -s /rootfs/home/.config/ncmpcpp/config && echo NCMPCPP_OK",
        expect="output_contains:NCMPCPP_OK",
        cost_tier="fast",
    ),
    TestCase(
        id="config.picom.conf.exists",
        dotfile="home/.config/picom/picom.conf",
        category="config",
        command="test -s /rootfs/home/.config/picom/picom.conf && echo PICOM_OK",
        expect="output_contains:PICOM_OK",
        cost_tier="fast",
    ),
]

# ---------------------------------------------------------------------------
# Category: local bin / autostart / wallpaper
# ---------------------------------------------------------------------------

LOCAL_TESTS = [
    TestCase(
        id="local.set-wallpaper.syntax",
        dotfile="home/.local/bin/set-wallpaper",
        category="local",
        command="sh -n /rootfs/home/.local/bin/set-wallpaper",
        expect="exit0",
        cost_tier="fast",
    ),
    TestCase(
        id="local.autostart.syntax",
        dotfile="home/.local/share/dwm/autostart.sh",
        category="local",
        command="sh -n /rootfs/home/.local/share/dwm/autostart.sh",
        expect="exit0",
        cost_tier="fast",
    ),
    TestCase(
        id="local.wallpaper.exists",
        dotfile="home/Pictures/wallpapers/nord.png",
        category="local",
        command="test -s /rootfs/home/Pictures/wallpapers/nord.png && echo WALLPAPER_OK",
        expect="output_contains:WALLPAPER_OK",
        cost_tier="fast",
    ),
]


ALL_TEST_CASES: list[TestCase] = (
    SHELL_TESTS + VIM_TESTS + DWMBLOCKS_TESTS + SUCKLESS_TESTS
    + ROOT_TESTS + CONFIG_TESTS + LOCAL_TESTS
)


def test_cases_by_category(category: str) -> list[TestCase]:
    return [t for t in ALL_TEST_CASES if t.category == category]


def test_case(test_id: str) -> TestCase | None:
    for t in ALL_TEST_CASES:
        if t.id == test_id:
            return t
    return None


def all_test_ids() -> list[str]:
    return [t.id for t in ALL_TEST_CASES]
