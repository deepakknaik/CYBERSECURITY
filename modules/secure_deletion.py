"""Module 7: Secure File Deletion Lab (Strictly Isolated to sandbox/)."""

import os
from pathlib import Path

SANDBOX_DIR = Path(__file__).resolve().parent.parent / "sandbox"
DEMO_FILENAME = "secret_demo.txt"


def _safe_target(filename: str = DEMO_FILENAME) -> Path:
    SANDBOX_DIR.mkdir(parents=True, exist_ok=True)
    target = (SANDBOX_DIR / Path(filename).name).resolve()
    if target.parent != SANDBOX_DIR.resolve():
        raise ValueError("Operation blocked: path escapes sandbox directory.")
    return target


def create_demo_file() -> Path:
    """Create a sample sensitive file in sandbox/ for deletion testing."""
    target = _safe_target()
    target.write_text(
        "CONFIDENTIAL DEMO DATA: Password=DemoOnly123 | Key=0xFFAA11\n" * 5,
        encoding="utf-8",
    )
    return target


def normal_delete() -> str:
    """Perform standard OS file deletion (removes directory pointer only)."""
    target = _safe_target()
    if not target.exists():
        return "Demo file does not exist. Create it first."
    size = target.stat().st_size
    target.unlink()
    return (
        f"Normal delete removed '{target.name}' ({size} bytes) from the file index. "
        "The raw bytes remain on disk until the OS overwrites those blocks."
    )


def secure_delete(passes: int = 3) -> str:
    """Overwrite file bytes multiple times (zeros, ones, random) before unlinking."""
    target = _safe_target()
    if not target.exists():
        return "Demo file does not exist. Create it first."
    size = target.stat().st_size

    patterns = [b"\x00" * size, b"\xff" * size, os.urandom(size)]
    with target.open("r+b") as f:
        for i in range(passes):
            f.seek(0)
            f.write(patterns[i % len(patterns)])
            f.flush()
            os.fsync(f.fileno())

    target.unlink()
    return (
        f"Secure delete overwrote '{target.name}' ({size} bytes) across {passes} pass(es) "
        "(0x00, 0xFF, random bytes) and then unlinked it."
    )
