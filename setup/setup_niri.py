from pathlib import Path
import shutil
import subprocess


def unit_exists(unit: str) -> bool:
    """True if systemd (user instance) can find this unit."""
    result = subprocess.run(
        ["systemctl", "--user", "cat", unit],
        capture_output=True,
    )
    return result.returncode == 0


def systemctl_user(*args: str) -> bool:
    """Run a `systemctl --user` command, warn on failure instead of raising."""
    result = subprocess.run(["systemctl", "--user", *args])
    if result.returncode != 0:
        print(f"Warning: systemctl --user {' '.join(args)} failed")
    return result.returncode == 0


def split_existing(units: list[str]) -> list[str]:
    """
    Return the units that exist, warning about the ones that don't.
    """
    present = [unit for unit in units if unit_exists(unit)]
    for unit in units:
        if unit not in present:
            print(f"Warning: {unit} not found (package not installed?), skipping")
    return present


def configure_systemd(niri_services: list[str], niri_sockets: list[str], timer: str) -> None:
    """Make niri start its helper services, and enable the independent timer."""
    subprocess.run(["systemctl", "--user", "daemon-reload"], check=True)

    services = split_existing(niri_services)
    if services:
        systemctl_user("add-wants", "niri.service", *services)

    sockets = split_existing(niri_sockets)
    if sockets:
        systemctl_user("enable", *sockets)

    if unit_exists(timer):
        systemctl_user("enable", "--now", timer)
    else:
        print(f"Warning: {timer} not found, skipping")

    print("Systemd user units processed")


def configure_wallpaper(wallpaper: Path) -> None:
    """Start AWWW and set the initial wallpaper."""
    if shutil.which("awww") is None:
        print("AWWW is not installed; skipping wallpaper setup.")
        return

    started = subprocess.run(["systemctl", "--user", "start", "awww-daemon.service"])
    applied = (
        started.returncode == 0
        and subprocess.run(["awww", "img", str(wallpaper)]).returncode == 0
    )

    if not applied:
        print("Could not apply the wallpaper (it needs a running Wayland session).")
        return

    print(f"Wallpaper applied: {wallpaper}")
    subprocess.run(["awww", "kill"])
