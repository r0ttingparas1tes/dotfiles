from pathlib import Path
import shutil

HOME = Path.home()

# Files in home/ that only matter to GNU Stow and should not be linked
SKIP_TOP_LEVEL = {".stowrc", ".stow-local-ignore"}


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

    elif target.exists():  # real file or folder
        if not back_up(target):
            return

    target.symlink_to(source)
    print(f"Linked {target} -> {source}")


def link_folder_contents(source_dir: Path, target_dir: Path, repo: Path) -> None:
    """Keep `target_dir` a real folder and link each item of `source_dir` into it."""
    remove_repo_symlinks_above(target_dir, repo)
    prune_stale_links(target_dir, repo)

    for item in source_dir.iterdir():
        create_link(item, target_dir / item.name, repo)


def link_prism_script(repo: Path) -> None:
    """Link the screenshot script next to Prism Launcher's `instances` folder."""
    prism_dir = HOME / ".local" / "share" / "PrismLauncher"

    remove_repo_symlinks_above(prism_dir, repo)
    prune_stale_links(prism_dir, repo)

    create_link(
        repo / "scripts" / "screenshots-prism.py",
        prism_dir / "screenshots-prism.py",
        repo,
    )


def link_all(home_dir: Path) -> None:
    """Link everything in the repo's `home/` folder into the real home."""
    repo = home_dir.parent
    config_src = home_dir / ".config"
    config_dst = HOME / ".config"

    remove_repo_symlinks_above(config_dst, repo)

    prune_stale_links(HOME, repo)
    prune_stale_links(config_dst, repo)

    for item in home_dir.iterdir():
        if item.name not in SKIP_TOP_LEVEL:
            create_link(item, HOME / item.name, repo)

    for item in config_src.iterdir():
        if item.name != "systemd":
            create_link(item, config_dst / item.name, repo)

    link_folder_contents(
        config_src / "systemd" / "user",
        config_dst / "systemd" / "user",
        repo,
    )
    link_folder_contents(home_dir / ".local" / "bin", HOME / ".local" / "bin", repo)
    link_prism_script(repo)
