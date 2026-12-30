from common import confirm, note, quiet, run, system_unit_exists

# Enabled without --now, so the current network and session are not interrupted.
SERVICES = ["NetworkManager.service", "bluetooth.service", "cups.socket"]
OTHER_LOGIN_MANAGERS = ["sddm.service", "gdm.service", "plasmalogin.service"]


def enable(unit: str) -> bool:
    if not system_unit_exists(unit):
        note(f"Service not found, skipped: {unit}")
        return False
    if not run("sudo", "systemctl", "enable", unit):
        note(f"Could not enable {unit}")
        return False
    return True


def enable_ly() -> None:
    other = next(
        (u for u in OTHER_LOGIN_MANAGERS if quiet("systemctl", "is-enabled", u)), None
    )
    if other:
        note(f"ly not enabled because {other} already is")
    elif enable("ly@tty1.service"):
        run("sudo", "systemctl", "disable", "getty@tty1.service")


def enable_firewall() -> None:
    # `ufw enable` blocks incoming connections right away, so ask first.
    if not confirm(
        "Turn on the firewall (blocks incoming connections, including SSH)?"
    ):
        note("Firewall left off")
    elif enable("ufw.service") and not run("sudo", "ufw", "enable"):
        note("`ufw enable` failed")


def setup(dry_run: bool) -> None:
    if dry_run:
        print(f"Would enable: {', '.join(SERVICES)}, ly, and ask about ufw")
        return

    for unit in SERVICES:
        enable(unit)
    if quiet("systemctl", "is-enabled", "iwd.service"):
        note("iwd is also enabled and can clash with NetworkManager")
    enable_ly()
    enable_firewall()
