import shutil
import time
from pathlib import Path

from common import note, quiet, run, user_unit_exists

# Paths inside home/ that are linked only when niri is selected.
CONFIGS = [
    *(
        f".config/{name}"
        for name in ("niri", "waybar", "fuzzel", "swaync", "wlogout", "foot", "hypr")
    ),
    ".config/xdg-desktop-portal/niri-portals.conf",
    ".config/environment.d/10-kde-on-niri.conf",
    ".config/systemd/user/awww-daemon.service",
    ".config/systemd/user/cliphist.service",
    ".config/systemd/user/nm-applet.service",
    ".config/systemd/user/udiskie.service",
    ".config/systemd/user/swaync.service.d",
    ".local/bin/fuzzel-cliphist-img",
]

SERVICES = [
    "awww-daemon.service",
    "cliphist.service",
    "nm-applet.service",
    "udiskie.service",
    "swaync.service",
    "waybar.service",
    "hypridle.service",
    "plasma-polkit-agent.service",
]
AWWW_UNIT = "awww-daemon.service"


def wait_for_daemon(timeout: float = 5.0) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if quiet("awww", "query"):
            return True
        time.sleep(0.25)
    return False


def set_wallpaper(wallpaper: Path) -> None:
    if shutil.which("awww") is None or not wallpaper.is_file():
        note("niri wallpaper skipped (awww or image missing)")
        return

    was_running = quiet("systemctl", "--user", "is-active", AWWW_UNIT)
    if (
        not was_running
        and not run("systemctl", "--user", "start", AWWW_UNIT)
        or not wait_for_daemon()
    ):
        note("niri wallpaper skipped (awww-daemon needs a Wayland session)")
        return

    if not run("awww", "img", "--transition-type", "none", str(wallpaper)):
        note("Could not apply the niri wallpaper")

    if not was_running:
        run("systemctl", "--user", "stop", AWWW_UNIT)


def setup(wallpaper: Path, dry_run: bool) -> None:
    if dry_run:
        print(f"Would add to niri.service: {', '.join(SERVICES)}")
        print(f"Would set the niri wallpaper: {wallpaper.name}")
        return

    present = [unit for unit in SERVICES if user_unit_exists(unit)]
    for unit in set(SERVICES) - set(present):
        note(f"User unit not found, skipped: {unit}")
    if present and not run(
        "systemctl", "--user", "add-wants", "niri.service", *present
    ):
        note("Could not add the services to niri.service")

    set_wallpaper(wallpaper)
