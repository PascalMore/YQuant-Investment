"""Smart Money paths: map legacy references without consulting the old tree."""
from datetime import date
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[4]
NEW = Path("data/source/smart-money")
OLD = Path("skills") / NEW


def checked(path: Path) -> Path:
    """Reject traversal and links, including dangling links in existing parents."""
    if ".." in path.parts or any(c in str(path) for c in "\r\n\0"):
        raise ValueError(f"Unsafe path: {path}")
    for part in (*reversed(path.parents), path):
        if part.is_symlink():
            raise ValueError(f"Ambiguous link: {part}")
    return path


def source_root(repo: Path | None = None) -> Path:
    """Construct the archive root relative to the selected project."""
    return checked((WORKSPACE if repo is None else repo.absolute()) / NEW)


def local_path(value: str | Path) -> Path:
    """Map exact project prefixes; independent relative paths retain cwd semantics."""
    if not value:
        raise ValueError("Missing path")
    path = Path(value)
    if path.is_relative_to(OLD) or path.is_relative_to(NEW):
        path = WORKSPACE / path
    path = path.absolute()
    if path.is_relative_to(WORKSPACE / OLD):
        path = WORKSPACE / NEW / path.relative_to(WORKSPACE / OLD)
    elif path == WORKSPACE / OLD.parent:
        raise ValueError("Retired source directory")
    if path.is_relative_to(WORKSPACE / NEW):
        parts = path.relative_to(WORKSPACE / NEW).parts
        if parts and len(parts[0]) == 10 and parts[0][4] == "-" and parts[0][:4].isdigit():
            if date.fromisoformat(parts[0]).isoformat() != parts[0]:
                raise ValueError("Invalid archive date")
    return checked(path)


def read_root(value: str | Path) -> Path:
    """Do not turn a missing redirected tree into a successful empty scan."""
    root = local_path(value)
    if not root.is_dir():
        raise FileNotFoundError(root)
    return root


def pending_directory(root: Path, day: str) -> Path:
    """Reject linked pending outputs before the existing writer chooses a suffix."""
    directory = dated(root, day, "review_pending")
    if directory.is_dir() and any(item.is_symlink() for item in directory.iterdir()):
        raise ValueError("Linked pending file")
    return directory


def output_file(directory: Path, name: str) -> Path:
    """Keep generated names (including explicit prefixes) inside their directory."""
    if Path(name).name != name:
        raise ValueError("Invalid archive filename")
    return checked(directory / name)


def dated(root: Path, day: str, subdir: str = "") -> Path:
    """Validate the archive day separately from business dates."""
    if date.fromisoformat(day).isoformat() != day or subdir not in (
        "", "image", "message", "review_pending"
    ):
        raise ValueError("Invalid archive directory")
    return checked(local_path(root) / day / subdir)
