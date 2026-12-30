import subprocess

# Everything skipped or failed, printed at the end.
issues: list[str] = []


def note(message: str) -> None:
    print(message)
    issues.append(message)


def confirm(question: str) -> bool:
    return input(f"{question} [y/N]: ").strip().lower() == "y"


def run(*command: str, **kwargs) -> bool:
    """Run a command; True if it succeeded."""
    try:
        return subprocess.run(command, check=False, **kwargs).returncode == 0
    except OSError:
        return False


def quiet(*command: str) -> bool:
    return run(*command, capture_output=True)


def user_unit_exists(unit: str) -> bool:
    return quiet("systemctl", "--user", "cat", unit)


def system_unit_exists(unit: str) -> bool:
    return quiet("systemctl", "cat", unit)
