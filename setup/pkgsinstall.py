from pathlib import Path
import subprocess


def read_packages(file_path: Path) -> list[str]:
    packages = []

    for line in file_path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            packages.append(line)

    return packages


def install_packages(package_dir: Path) -> None:
    files = sorted(package_dir.glob("*.txt"))

    if not files:
        print("No package lists found.")
        return

    packages = []

    for file in files:
        print(f"Reading {file.name}")
        packages.extend(read_packages(file))

    packages = list(dict.fromkeys(packages))

    if not packages:
        print("No packages to install.")
        return

    subprocess.run(["sudo", "pacman", "-Syu", "--needed", *packages], check=True)
