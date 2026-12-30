import shutil
from pathlib import Path

HOME = Path.home()

# Files in home/ that should not be linked directly. .config and .local are
# handled separately: app folders in .config are linked whole, and the ones
# in SHARED are linked file by file because other programs use them too.
SKIP_TOP_LEVEL = {".stowrc", ".stow-local-ignore", ".config", ".local"}
SHARED = {"systemd", "environment.d", "autostart", "xdg-desktop-portal"}


def back_up(target: Path) -> bool:
    """
    Rename `target` to `target.bk` so it is out of the way.

    If a .bk already exists, ask before deleting it.
    Returns True if the target was moved, False if the user declined.
    """
    backup = target.with_name(target.name + ".bk")

    if backup.is_symlink() or backup.exists():
        answer = input(
            f"{backup} already exists. Delete it and back up {target}? [y/N] "
        )
        if answer.strip().lower() != "y":
            print(f"Skipping {target}")
            return False

        if backup.is_dir() and not backup.is_symlink():
            shutil.rmtree(backup)
        else:
            backup.unlink()

    target.rename(backup)
    print(f"Backed up {target} -> {backup}")
    return True


def remove_repo_symlinks_above(folder: Path, repo: Path) -> None:
    """
    Make sure `folder` can become a real directory.

    Tools like `stow` may have replaced a whole folder (or one of its parents)
    with a single symlink into the repo. Writing through such a link would
    modify the repo itself, so we remove any symlink on the way up that is
    either broken or points into the repo. Only the links are deleted,
    never the files they pointed to.
    """
    for path in [folder, *folder.parents]:
        if path == HOME:
            break

        is_broken = path.is_symlink() and not path.exists()
        points_into_repo = path.is_symlink() and path.resolve().is_relative_to(repo)

        if is_broken or points_into_repo:
            path.unlink()
            print(f"Removed old link {path}")


def prune_stale_links(folder: Path, repo: Path) -> None:
    """
    Remove links in `folder` that point into the repo at a file that no longer exists.

    Only broken links aimed at the repo are touched, so links from other tools
    or pointing elsewhere are left alone.
    """
    if not folder.is_dir():
        return

    for entry in folder.iterdir():
        if (
            entry.is_symlink()
            and not entry.exists()
            and entry.resolve().is_relative_to(repo)
        ):
            entry.unlink()
            print(f"Removed stale link {entry}")


def create_link(source: Path, target: Path, repo: Path) -> None:
    """
    Make `target` a symlink pointing to `source`.

    What happens if something is already at `target`:
      - correct link into our repo   -> nothing to do
      - other link into our repo     -> replaced (we own it)
      - broken link                  -> replaced
      - link to somewhere else       -> backed up, then replaced
      - real file or folder          -> backed up, then replaced
    """
    target.parent.mkdir(parents=True, exist_ok=True)

    if target.is_symlink():
        if not target.exists():
            target.unlink()  # broken link
            print(f"Replacing broken link {target}")
        elif target.resolve().is_relative_to(repo):
            if target.resolve() == source.resolve():
                print(f"Already linked {target}")
                return  # already correct
            target.unlink()  # ours, outdated
            print(f"Replacing outdated link {target}")
        elif not back_up(target):  # someone else's link
            return

    if target.exists() and not back_up(target):
        return

    target.symlink_to(source)
    print(f"Linked {target} -> {source}")


def plan_folder(source_dir: Path, target_dir: Path, skip: set[Path]):
    """Keep `target_dir` a real folder and link each item of `source_dir` into it."""
    yield None, target_dir
    for item in sorted(source_dir.iterdir()):
        if item in skip:
            continue
        target = target_dir / item.name
        if item.is_dir() and not item.is_symlink():
            yield from plan_folder(item, target, skip)
        else:
            yield item, target


def plan(home_dir: Path, skip: set[Path]):
    """Yield (source, target) links; source None means "prepare this folder"."""
    config_src = home_dir / ".config"
    config_dst = HOME / ".config"

    yield None, config_dst

    for item in sorted(home_dir.iterdir()):
        if item.name not in SKIP_TOP_LEVEL:
            yield item, HOME / item.name

    for item in sorted(config_src.iterdir()):
        if item in skip:
            continue
        if item.name in SHARED:
            yield from plan_folder(item, config_dst / item.name, skip)
        else:
            yield item, config_dst / item.name

    yield from plan_folder(home_dir / ".local" / "bin", HOME / ".local" / "bin", skip)

    prism = Path(".local/share/PrismLauncher/move_screenshots.py")
    yield home_dir / prism, HOME / prism

    wallpapers = home_dir.parent / "resources" / "wallpapers"
    if wallpapers.is_dir():
        yield wallpapers, HOME / "Pictures" / "Wallpapers"


def link_all(home_dir: Path, skipped: list[str], dry_run: bool) -> None:
    """Link `home/` into the real home, leaving out the paths in `skipped`."""
    repo = home_dir.parent
    skip = {home_dir / path for path in skipped}

    if not dry_run:
        prune_stale_links(HOME, repo)
        prune_stale_links(HOME / ".config", repo)

    for source, target in plan(home_dir, skip):
        if dry_run:
            if source:
                print(f"Would link {target}")
        elif source:
            create_link(source, target, repo)
        else:
            remove_repo_symlinks_above(target, repo)
            prune_stale_links(target, repo)
