from pathlib import Path
import sys
from pkgsinstall import install_packages
from links_handler import link_all
from setup_niri import configure_systemd, configure_wallpaper

DOTFILES = Path(__file__).resolve().parent.parent
EXPECTED = Path.home() / "repos" / "dotfiles"

if EXPECTED != DOTFILES:
    sys.exit(
        f"Repo must live in {EXPECTED}.\nMove it with: mv '{DOTFILES}' '{EXPECTED}'"
    )

HOME_SRC = DOTFILES / "home"
PACKAGES = DOTFILES / "setup" / "package-lists"

WALLPAPER = DOTFILES / "resources" / "wallpaper" / "wall-03.png"
NIRI_SERVICES = [
    "awww-daemon.service",
    "cliphist.service",
    "nm-applet.service",
    "udiskie.service",
    "swaync.service",
    "waybar.service",
    "hypridle.service",
]
NIRI_SOCKETS = [
    # "gcr-ssh-agent.socket",
]
TIMER = "system-age.timer"


def is_arch_linux() -> bool:
    os_release = Path("/etc/os-release").read_text()
    return any(
        line == "ID=arch" or line == 'ID="arch"' for line in os_release.splitlines()
    )


if is_arch_linux():
    choice = (
        input(
            "Arch Linux installation detected. "
            "Do you wish to install packages? [y/N]: "
        )
        .strip()
        .lower()
    )

    while choice not in {"y", "n", ""}:
        print("Please input a valid answer (y/n).")
        choice = input("Install packages? [y/N]: ").strip().lower()

    if choice in {"y"}:
        install_packages(PACKAGES)
    else:
        print("Skipping package installation...")
print("Symlinking config folders")

link_all(HOME_SRC)
print("All files linked")

configure_systemd(NIRI_SERVICES, NIRI_SOCKETS, TIMER)
print("Niri user units set up")

if WALLPAPER.is_file():
    configure_wallpaper(WALLPAPER)
    print("Niri Wallpaper Setup")
else:
    print(f"Wallpaper not found ({WALLPAPER}); skipping wallpaper setup.")


"""
El plan:
revisar si estamos en arch, si es asi:
    preguntar si instalar aur
    preguntar si nstalar Chaotic AUR
    Instalar Paquetes de setup
        manejar los paquetes de lista que no estén en los repos instalados
        preguntar si buscar lista en aur
        dejar una lista de los paquetes que hay que instalar manualmente

crear symlinks de dotfiles y .config
crear carpeta .local/bin y linkear bin
crear carpeta ~/.local/share/PrismLauncher/ y copiar screenshots.py

configurar systemd user units para niri.service con add-wants
    awww-daemon.service,
    cliphist.service,
    nm-applet.service,
    system-age.timer (para toda sesion, no solo add-wants niri),
    udiskie.service,
    swaync.service,
    waybar.service,
    hypridle.service
ver si es posible activar awww-daemon y usar awww img ~/repos/resources/wallpaper/wall-03.png
"""
