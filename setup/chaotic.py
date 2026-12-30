"""Add the Chaotic-AUR repo, using the values from its docs page."""

import argparse
import re
import subprocess
import urllib.request
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

from common import note

DOCS_URL = "https://aur.chaotic.cx/docs"
TRUSTED_KEY = "EF925EA60F33D0CB85C44AD13056513887B78AEB"
TRUSTED_DOMAIN = "chaotic.cx"
PACMAN_CONF = Path("/etc/pacman.conf")


@dataclass
class ChaoticConfig:
    key_id: str
    keyserver: str
    keyring_url: str
    mirrorlist_url: str
    repo_name: str
    include_path: str


class TextExtractor(HTMLParser):
    """Visible text of a page. Highlighting spans are joined back together."""

    BLOCKS = frozenset({"br", "div", "p", "pre", "li", "h1", "h2", "h3", "h4", "tr"})

    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.hidden += 1
        elif tag in self.BLOCKS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.hidden -= 1
        elif tag in self.BLOCKS:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def is_trusted_url(url: str) -> bool:
    parsed = urlparse(url)
    host = parsed.hostname or ""
    return parsed.scheme == "https" and (
        host == TRUSTED_DOMAIN or host.endswith("." + TRUSTED_DOMAIN)
    )


def fetch_docs() -> str:
    request = urllib.request.Request(DOCS_URL, headers={"User-Agent": "dotfiles-setup"})
    with urllib.request.urlopen(request, timeout=20) as response:
        if not is_trusted_url(response.url):
            raise ValueError(f"docs page redirected to {response.url}")
        return response.read().decode("utf-8", errors="replace")


def find_one(pattern: str, text: str, what: str) -> tuple[str, ...]:
    """Return the groups of the only distinct match, or fail."""
    matches = {m.groups() for m in re.finditer(pattern, text)}
    if len(matches) != 1:
        raise ValueError(f"expected one {what} on the page, found {len(matches)}")
    return matches.pop()


def parse_config(html: str) -> ChaoticConfig:
    extractor = TextExtractor()
    extractor.feed(html)
    extractor.close()
    text = "".join(extractor.parts).replace("\xa0", " ")

    key_id, keyserver = find_one(
        r"--recv-keys?\s+([0-9A-Fa-f]+)\s+--keyserver\s+([A-Za-z0-9.-]*[A-Za-z0-9])",
        text,
        "signing key",
    )
    (keyring_url,) = find_one(
        r"(https://[^\s'\"]+chaotic-keyring\.pkg\.tar\.zst)", text, "keyring URL"
    )
    (mirrorlist_url,) = find_one(
        r"(https://[^\s'\"]+chaotic-mirrorlist\.pkg\.tar\.zst)", text, "mirrorlist URL"
    )
    repo_name, include_path = find_one(
        r"\[([a-z0-9-]*chaotic[a-z0-9-]*)\]\s*Include\s*=\s*"
        r"(/etc/pacman\.d/[A-Za-z0-9_-]+)",
        text,
        "pacman.conf block",
    )

    if len(key_id) != 40:
        raise ValueError(f"key is not a full fingerprint: {key_id}")
    for url in (keyring_url, mirrorlist_url):
        if not is_trusted_url(url):
            raise ValueError(f"untrusted package URL: {url}")

    return ChaoticConfig(
        key_id.upper(), keyserver, keyring_url, mirrorlist_url, repo_name, include_path
    )


def install_commands(config: ChaoticConfig) -> list[list[str]]:
    return [
        [
            "sudo",
            "pacman-key",
            "--recv-key",
            config.key_id,
            "--keyserver",
            config.keyserver,
        ],
        ["sudo", "pacman-key", "--lsign-key", config.key_id],
        ["sudo", "pacman", "-U", "--needed", config.keyring_url],
        ["sudo", "pacman", "-U", "--needed", config.mirrorlist_url],
    ]


def repo_enabled(repo_name: str) -> bool:
    pattern = rf"^\s*\[{re.escape(repo_name)}\]"
    return re.search(pattern, PACMAN_CONF.read_text(), re.MULTILINE) is not None


def accept_key(key_id: str) -> bool:
    if key_id == TRUSTED_KEY:
        return True
    print("WARNING: the signing key on the page has changed.")
    print(f"  trusted: {TRUSTED_KEY}")
    print(f"  page:    {key_id}")
    print("Verify it from another source before accepting.")
    return input("Type 'yes' to trust the new key: ").strip() == "yes"


def add_repo(config: ChaoticConfig) -> None:
    block = f"\n[{config.repo_name}]\nInclude = {config.include_path}\n"
    subprocess.run(["sudo", "cp", str(PACMAN_CONF), f"{PACMAN_CONF}.bak"], check=True)
    subprocess.run(
        ["sudo", "tee", "-a", str(PACMAN_CONF)],
        input=block,
        text=True,
        stdout=subprocess.DEVNULL,
        check=True,
    )


def setup(dry_run: bool = False) -> bool:
    """Enable Chaotic-AUR. False if it could not be done."""
    try:
        config = parse_config(fetch_docs())

        if dry_run:
            print(config)
            if config.key_id != TRUSTED_KEY:
                print("WARNING: page key differs from the trusted key")
            for command in install_commands(config):
                print("Would run:", " ".join(command))
            print(f"Would add [{config.repo_name}] to {PACMAN_CONF} if missing")
            print("Would run: sudo pacman -Syu")
            return True

        if repo_enabled(config.repo_name):
            print(f"[{config.repo_name}] is already enabled")
            return True

        if not accept_key(config.key_id):
            note("Chaotic-AUR skipped: new signing key not accepted")
            return False

        for command in install_commands(config):
            subprocess.run(command, check=True)
        add_repo(config)
        subprocess.run(["sudo", "pacman", "-Syu"], check=True)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        note(f"Chaotic-AUR setup failed: {error}")
        return False
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Add the Chaotic-AUR repo.")
    parser.add_argument("--dry-run", action="store_true")
    raise SystemExit(0 if setup(parser.parse_args().dry_run) else 1)
