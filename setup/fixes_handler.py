from pathlib import Path

from common import confirm, note, run

NVIDIA_FIX = "install-nvidia-profile.sh"


def has_nvidia_gpu(devices: Path = Path("/sys/bus/pci/devices")) -> bool:
    for device in devices.glob("*"):
        try:
            vendor = (device / "vendor").read_text().strip()
            kind = (device / "class").read_text().strip()
        except OSError:
            continue
        if vendor == "0x10de" and kind.startswith("0x03"):  # display controller
            return True
    return False


def offer_fixes(fixes_dir: Path, desktops: list[str], dry_run: bool) -> None:
    for group in ["common", *desktops]:
        for script in sorted((fixes_dir / group).glob("*.sh")):
            if script.name == NVIDIA_FIX and not has_nvidia_gpu():
                continue
            if dry_run:
                print(f"Would offer fix: {group}/{script.name}")
            elif confirm(f"Run fix {group}/{script.name}?") and not run(
                "bash", str(script)
            ):
                note(f"Fix failed: {script.name}")
