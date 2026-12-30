#!/usr/bin/env python3
import argparse
import os
import shutil
import sys
from pathlib import Path

import chaotic
import common
import services
from common import note, run, user_unit_exists
from desktops import niri, plasma
from fixes_handler import offer_fixes
from links import link_all
from packages import install_packages


def projects_dir() -> Path:
    """XDG projects dir from user-dirs.dirs, falling back to ~/Projects."""
    config_home = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    try:
        for line in (config_home / "user-dirs.dirs").read_text().splitlines():
            line = line.strip()
            if line.startswith("XDG_PROJECTS_DIR="):
                value = line.split("=", 1)[1].strip().strip('"')
                return Path(value.replace("$HOME", str(Path.home())))
    except OSError:
        pass
    return Path.home() / "Projects"


DOTFILES = Path(__file__).resolve().parent.parent
SETUP = DOTFILES / "setup"
HOME_SRC = DOTFILES / "home"
WALLPAPER = DOTFILES / "resources" / "wallpapers" / "wall-01.png"
TIMER = "system-age.timer"
DESKTOPS = {"niri": niri, "plasma": plasma}


def is_arch_linux() -> bool:
    try:
        os_release = Path("/etc/os-release").read_text()
    except OSError:
        return False
    return any(
        line == "ID=arch" or line == 'ID="arch"' for line in os_release.splitlines()
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Set up the dotfiles.")
    parser.add_argument("--desktop", choices=["niri", "plasma", "both"])
    parser.add_argument(
        "--dry-run", action="store_true", help="show the plan, change nothing"
    )
    return parser.parse_args()


def choose_desktops(choice: str | None) -> list[str]:
    answers = {"1": "niri", "2": "plasma", "3": "both"}
    while choice is None:
        choice = answers.get(input("Desktop: 1) niri  2) Plasma  3) both: ").strip())
    return list(DESKTOPS) if choice == "both" else [choice]


def setup_user_units(dry_run: bool) -> bool:
    """Reload systemd and enable the timer. False if there is no user session."""
    if dry_run:
        print(f"Would enable {TIMER}")
        return True
    if not run("systemctl", "--user", "daemon-reload"):
        note("No systemd user session; user units skipped")
        return False
    if not user_unit_exists(TIMER) or not run(
        "systemctl", "--user", "enable", "--now", TIMER
    ):
        note(f"Could not enable {TIMER}")
    return True


def main() -> None:
    args = parse_args()

    expected = (projects_dir() / "dotfiles").resolve()
    if expected != DOTFILES:
        sys.exit(
            f"Repo must live in {expected}.\nMove it with: mv '{DOTFILES}' '{expected}'"
        )

    desktops = choose_desktops(args.desktop)
    dry_run = args.dry_run
    arch = is_arch_linux()

    if arch and common.confirm("Add the Chaotic-AUR repo?"):
        chaotic.setup(dry_run)

    if arch and common.confirm("Install packages?"):
        install_packages(SETUP / "package-lists", desktops, dry_run)

    skipped = [
        p for name, d in DESKTOPS.items() if name not in desktops for p in d.CONFIGS
    ]
    link_all(HOME_SRC, skipped, dry_run)

    if setup_user_units(dry_run):
        for name in desktops:
            DESKTOPS[name].setup(WALLPAPER, dry_run)

    if (
        not dry_run
        and shutil.which("matugen")
        and not run(str(HOME_SRC / ".local" / "bin" / "set-wallpaper"))
    ):
        note("set-wallpaper failed")

    if arch:
        services.setup(dry_run)
        offer_fixes(SETUP / "fixes", desktops, dry_run)

    print("\nDry run, nothing changed." if dry_run else "\nDone.")
    if common.issues:
        print("Skipped or failed:")
        for issue in common.issues:
            print(f"  - {issue}")


if __name__ == "__main__":
    main()
