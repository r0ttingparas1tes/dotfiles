"""
Moves Minecraft screenshots from all Prism Launcher instances into a centralized
"Minecraft Screenshots" folder inside the system Pictures folder.

If the Pictures folder can't be found or created, the folder next to the script
is used instead.

Intended Usage
--------------
Configure as the Prism Launcher post-exit command.
The script must be placed next to Prism Launcher's 'instances' folder.
"""

import ctypes
import filecmp
import logging
import shutil
import subprocess
import sys
from ctypes import wintypes
from logging.handlers import RotatingFileHandler
from pathlib import Path


class GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wintypes.DWORD),
        ("Data2", wintypes.WORD),
        ("Data3", wintypes.WORD),
        ("Data4", ctypes.c_ubyte * 8),
    ]


FOLDERID_PICTURES = "{33E28130-4E1E-4676-835A-98395C3BC3BB}"

SCRIPT_DIR = Path(__file__).absolute().parent
FOLDER_NAME = "Minecraft Screenshots"
base = SCRIPT_DIR / "instances"
log_file = SCRIPT_DIR / "screenshots.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        RotatingFileHandler(
            log_file, maxBytes=3_000_000, backupCount=3, encoding="utf-8"
        ),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger(__name__)


def get_system_pictures_dir() -> Path | None:
    try:
        if sys.platform == "win32":
            return get_windows_pictures_dir()
        else:
            return get_unix_pictures_dir()
    except (OSError, RuntimeError) as e:
        log.warning("Could not determine system Pictures folder: %s", e)
        return None


def get_windows_pictures_dir() -> Path:
    guid = GUID()
    ctypes.oledll.ole32.CLSIDFromString(FOLDERID_PICTURES, ctypes.byref(guid))

    func = ctypes.oledll.shell32.SHGetKnownFolderPath
    func.argtypes = [
        ctypes.POINTER(GUID),
        wintypes.DWORD,
        wintypes.HANDLE,
        ctypes.POINTER(ctypes.c_wchar_p),
    ]

    path_ptr = ctypes.c_wchar_p()
    func(ctypes.byref(guid), 0, None, ctypes.byref(path_ptr))

    path = path_ptr.value
    ctypes.windll.ole32.CoTaskMemFree(path_ptr)
    if path is None:
        raise OSError("SHGetKnownFolderPath returned no path")
    return Path(path)


def get_unix_pictures_dir() -> Path:
    fallback = Path.home() / "Pictures"
    try:
        result = subprocess.run(
            ["xdg-user-dir", "PICTURES"],
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
        output = result.stdout.strip()
        if output and Path(output) != Path.home():
            return Path(output)
        log.warning("xdg-user-dir returned no usable path, using fallback")
    except (OSError, subprocess.SubprocessError, UnicodeDecodeError) as e:
        log.warning("xdg-user-dir failed (%s), using fallback", e)
    return fallback


def is_identical(original: Path, destination: Path) -> bool:
    if original.stat().st_size != destination.stat().st_size:
        return False

    return filecmp.cmp(original, destination, shallow=False)


def resolve_target(screenshot: Path, target: Path) -> tuple[Path, str]:
    n = 1
    candidate = target
    while candidate.exists():
        if is_identical(screenshot, candidate):
            return candidate, "delete_source"
        log.info(
            "Duplicate name detected for '%s': '%s' already exists",
            screenshot.name,
            candidate,
        )
        new_name = f"{screenshot.stem}_{n}{screenshot.suffix}"
        candidate = target.parent / new_name
        n += 1
    return candidate, "move"


def main():
    log.info("Run started")

    if not base.is_dir():
        log.error("'instances' folder not found next to script: '%s'", base)
        raise SystemExit(1)

    pictures_dir = get_system_pictures_dir()

    if pictures_dir is None:
        screenshots = SCRIPT_DIR / FOLDER_NAME
    else:
        screenshots = pictures_dir / FOLDER_NAME

    try:
        screenshots.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        log.warning(
            "Could not create '%s' (%s), using script folder instead",
            screenshots,
            e,
        )
        screenshots = SCRIPT_DIR / FOLDER_NAME
        screenshots.mkdir(parents=True, exist_ok=True)
    log.info("Screenshots destination: '%s'", screenshots)

    instances_dirs = sorted(p for p in base.iterdir() if p.is_dir())
    moved = 0
    deleted = 0
    failed = 0

    for game_dir in instances_dirs:
        src = game_dir / "minecraft" / "screenshots"
        if not src.is_dir():
            log.debug("No screenshots dir in '%s'", game_dir.name)
            continue

        log.info("Scanning instance '%s'", game_dir.name)

        for mc_screenshot in list(src.iterdir()):
            if not mc_screenshot.is_file():
                continue

            try:
                target, action = resolve_target(
                    mc_screenshot, screenshots / mc_screenshot.name
                )
            except OSError:
                log.exception("Failed to compare '%s'", mc_screenshot)
                failed += 1
                continue

            if action == "delete_source":
                log.info(
                    "Identical file already exists, deleting source '%s'", mc_screenshot
                )
                try:
                    mc_screenshot.unlink()
                    deleted += 1
                except OSError:
                    log.exception("Failed to delete '%s'", mc_screenshot)
                    failed += 1
            else:
                log.info("Moving '%s' -> '%s'", mc_screenshot.name, target)
                try:
                    shutil.move(mc_screenshot, target)
                    moved += 1
                except OSError:
                    log.exception("Failed to move '%s'", mc_screenshot)
                    failed += 1

    log.info("Run finished: %d moved, %d deleted, %d failed", moved, deleted, failed)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log.exception("Unhandled error")
        raise
