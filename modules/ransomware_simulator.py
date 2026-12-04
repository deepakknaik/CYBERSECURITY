"""Module 6: Safe Ransomware Simulation Lab (Strictly Isolated to sandbox/)."""

from pathlib import Path

SANDBOX_DIR = Path(__file__).resolve().parent.parent / "sandbox"
DEMO_KEY = 0x5A  # Simple reversible XOR byte for educational demonstration only

SAMPLE_FILES = {
    "notes.txt": "Day 1 Notes: CPU has Control Unit, ALU, and Registers.\n",
    "budget.txt": "Hardware Lab Budget:\n- SSD NVMe: $60\n- RAM 16GB: $45\n",
    "project_plan.txt": "CyberGuard Milestones:\n1. Monitor Hardware\n2. Check Security\n",
}


def _ensure_sandbox() -> Path:
    SANDBOX_DIR.mkdir(parents=True, exist_ok=True)
    return SANDBOX_DIR


def _safe_path(filename: str) -> Path:
    """Guarantee path stays inside SANDBOX_DIR."""
    target = (_ensure_sandbox() / Path(filename).name).resolve()
    if target.parent != SANDBOX_DIR.resolve():
        raise ValueError("Operation blocked: path escapes sandbox directory.")
    return target


def reset_sandbox_samples() -> list[str]:
    """Create or reset harmless sample .txt files inside sandbox/."""
    _ensure_sandbox()
    for item in SANDBOX_DIR.iterdir():
        if item.is_file() and (item.name.endswith(".locked") or item.name == "READ_ME_DEMO.txt"):
            item.unlink()
    created = []
    for name, content in SAMPLE_FILES.items():
        path = _safe_path(name)
        path.write_text(content, encoding="utf-8")
        created.append(name)
    return created


def list_sandbox_files() -> list[dict]:
    """List files currently inside sandbox/ with size and short preview."""
    _ensure_sandbox()
    files = []
    for item in sorted(SANDBOX_DIR.iterdir()):
        if not item.is_file():
            continue
        raw = item.read_bytes()
        preview = raw[:60].decode("utf-8", errors="replace").replace("\n", " ")
        files.append({
            "File": item.name,
            "Bytes": len(raw),
            "Preview (first 60 chars)": preview,
        })
    return files


def simulate_ransomware_encrypt() -> list[str]:
    """Encrypt sample .txt files in sandbox/ using a reversible XOR demo."""
    _ensure_sandbox()
    locked = []
    for item in sorted(SANDBOX_DIR.iterdir()):
        if item.is_file() and item.suffix == ".txt" and item.name != "READ_ME_DEMO.txt":
            data = item.read_bytes()
            transformed = bytes(b ^ DEMO_KEY for b in data)
            locked_path = _safe_path(item.name + ".locked")
            locked_path.write_bytes(transformed)
            item.unlink()
            locked.append(locked_path.name)

    ransom_note = _safe_path("READ_ME_DEMO.txt")
    ransom_note.write_text(
        "EDUCATIONAL SIMULATION: Your sandbox sample files were encrypted.\n"
        "Click 'Recover Files' in CyberGuard to restore them using the recovery key.\n",
        encoding="utf-8",
    )
    return locked


def simulate_ransomware_decrypt() -> list[str]:
    """Recover .locked files inside sandbox/ back to original .txt files."""
    _ensure_sandbox()
    recovered = []
    for item in sorted(SANDBOX_DIR.iterdir()):
        if item.is_file() and item.name.endswith(".locked"):
            data = item.read_bytes()
            restored = bytes(b ^ DEMO_KEY for b in data)
            orig_name = item.name[: -len(".locked")]
            orig_path = _safe_path(orig_name)
            orig_path.write_bytes(restored)
            item.unlink()
            recovered.append(orig_path.name)

    note = _safe_path("READ_ME_DEMO.txt")
    if note.exists():
        note.unlink()
    return recovered
