from pathlib import Path

PROTECTED_DIRS = {
    ".local",
    ".local/bin",
    ".local/share",
    ".local/share/PrismLauncher",
    ".config",
    ".config/autostart",
    ".config/environment.d",
    ".config/systemd",
    ".config/systemd/user",
    ".config/xdg-desktop-portal",
}
FILES_IGNORED = {
    ".stowrc",
    ".stow-local-ignore",
}

EXPECTED_DIR = Path.home() / "Projects" / "dotfiles"
DOTFILES = Path(__file__).resolve().parent.parent
HOME_DOTS = DOTFILES / "home"
TARGET_HOME = Path.home()


def install_node(source: Path, home: Path) -> None:
    """Instalar source en home, enlazándolo o recorriéndolo si es protegido."""
    relative = source.relative_to(HOME_DOTS)
    target = home / relative

    if str(relative) in PROTECTED_DIRS:
        open_protected_dir(source, target, home)

    else:
        link_item(source, target)


def open_protected_dir(source: Path, target: Path, home: Path) -> None:
    """Asegurar que target sea una carpeta real e instalar su contenido."""
    if target.is_symlink():
        print(f"Deslinkeando symlink a carpeta protegida: {target}")
        target.unlink()

    if target.is_file():
        make_backup(target)

    if not target.exists():
        print(f"Creando carpeta {target}")
        target.mkdir()

    for node in source.iterdir():
        install_node(node, home)


def link_item(source: Path, target: Path) -> None:
    """Enlazar target a source, respaldando lo que ya exista."""
    if target.is_symlink() and target.resolve() == source.resolve():
        print(f"Saltando {target}, ya existe.")
        return

    if target.exists():
        make_backup(target)

    elif target.is_symlink():
        print(f"Deslinkeando symlink roto: {target}")
        target.unlink()

    print(f"Linkeando {target} -> {source}")
    target.symlink_to(source)


def make_backup(target: Path) -> None:
    """Renombrar el target como '.bk' o '.bkN', sin sobrescribir."""
    backup = target.with_name(f"{target.name}.bk")
    counter = 1

    while backup.exists() or backup.is_symlink():
        backup = target.with_name(f"{target.name}.bk{counter}")
        counter += 1

    print(f"Respaldando {target} -> {backup.name}")
    target.rename(backup)


def main() -> None:
    """Validar las rutas e instalar los dotfiles en TARGET_HOME."""
    if DOTFILES != EXPECTED_DIR:
        print(
            "Ubicación de dotfiles incorrecta, "
            f"por favor mover directorio base a {EXPECTED_DIR}."
        )
        return

    if not TARGET_HOME.exists():
        print("Ubicación de usuario no encontrada, saliendo.")
        return

    for node in HOME_DOTS.iterdir():
        if node.name not in FILES_IGNORED:
            install_node(node, TARGET_HOME)


if __name__ == "__main__":
    main()
