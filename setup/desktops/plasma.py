import shutil
from pathlib import Path

from common import note, run

CONFIGS: list[str] = []  # nothing in home/ is Plasma-only


def setup(wallpaper: Path, dry_run: bool) -> None:
    if dry_run:
        print(f"Would set the Plasma wallpaper: {wallpaper.name}")
    elif shutil.which("plasma-apply-wallpaperimage") is None:
        note("Plasma wallpaper skipped (Plasma not installed)")
    elif not run("plasma-apply-wallpaperimage", str(wallpaper)):
        note("Could not apply the Plasma wallpaper (needs a Plasma session)")
