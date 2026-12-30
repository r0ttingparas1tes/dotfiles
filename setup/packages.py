import shutil
import subprocess
import tempfile
from pathlib import Path

from common import confirm, note, quiet, run

AUR_HELPERS = ("paru", "yay")
PARU_BIN_URL = "https://aur.archlinux.org/paru-bin.git"


def read_packages(file_path: Path) -> list[str]:
    lines = (line.strip() for line in file_path.read_text().splitlines())
    return [line for line in lines if line and not line.startswith("#")]


def choose_lists(package_dir: Path) -> list[Path]:
    """Ask which common lists to skip. session.txt is always installed."""
    lists = {f.stem: f for f in sorted(package_dir.glob("*.txt"))}
    optional = [name for name in lists if name != "session"]

    print("Package lists: " + " ".join(optional))
    while True:
        skip = set(input("Lists to skip (space separated, Enter for none): ").split())
        if skip <= set(optional):
            return [f for name, f in lists.items() if name not in skip]
        print("Unknown list: " + " ".join(sorted(skip - set(optional))))


def split_by_source(packages: list[str]) -> tuple[list[str], list[str]]:
    """Split into (official repos, AUR or unknown)."""
    listed = subprocess.run(
        ["pacman", "-Slq"], capture_output=True, text=True, check=True
    )
    known = set(listed.stdout.split())
    # -Sp also resolves groups and virtual packages.
    official = [p for p in packages if p in known or quiet("pacman", "-Sp", p)]
    return official, [p for p in packages if p not in official]


def install_paru_bin() -> bool:
    if not run("sudo", "pacman", "-S", "--needed", "base-devel", "git"):
        return False
    with tempfile.TemporaryDirectory() as tmp:
        folder = f"{tmp}/paru-bin"
        if not run("git", "clone", PARU_BIN_URL, folder):
            return False
        if not run("makepkg", "-si", cwd=folder):
            return False
    # The prebuilt binary can lag behind a new pacman (libalpm), so try it.
    return quiet("paru", "--version")


def aur_helper() -> str | None:
    helper = next((h for h in AUR_HELPERS if shutil.which(h)), None)
    if helper is None and confirm("No AUR helper found. Install paru-bin?"):
        if install_paru_bin():
            return "paru"
        note("paru-bin could not be installed or does not run")
    return helper


def install_packages(package_dir: Path, desktops: list[str], dry_run: bool) -> None:
    files = choose_lists(package_dir)
    files += [package_dir / "desktop" / f"{name}.txt" for name in desktops]
    packages = list(dict.fromkeys(p for f in files for p in read_packages(f)))

    if dry_run:
        print(f"Would install {len(packages)} packages: {' '.join(packages)}")
        return

    # Full upgrade first, never a partial one.
    if not run("sudo", "pacman", "-Syu"):
        note("System upgrade failed; no packages installed")
        return

    official, other = split_by_source(packages)
    if official and not run("sudo", "pacman", "-S", "--needed", *official):
        note("pacman did not install: " + " ".join(official))

    if not other:
        return
    helper = aur_helper()
    if helper is None:
        note("Install manually (not in the official repos): " + " ".join(other))
    elif not run(helper, "-S", "--needed", *other):
        note(f"{helper} did not install everything from: " + " ".join(other))
