"""Module 5: Disk Encryption Checker (BitLocker on Windows / LUKS on Linux)."""

import platform
import subprocess


def check_disk_encryption() -> dict:
    """Inspect disk encryption status for the current OS."""
    system = platform.system()
    if system == "Windows":
        return _check_windows_bitlocker()
    if system == "Linux":
        return {
            "platform": "Linux",
            "tool": "LUKS (dm-crypt)",
            "summary": "Linux typically uses LUKS/dm-crypt for full-disk encryption (check via `lsblk -f` or `cryptsetup status`).",
            "raw_output": "",
        }
    return {
        "platform": system,
        "tool": "N/A",
        "summary": f"Encryption check is not implemented for {system}.",
        "raw_output": "",
    }


def _check_windows_bitlocker() -> dict:
    """Run manage-bde -status on Windows and handle permission errors gracefully."""
    try:
        proc = subprocess.run(
            ["manage-bde", "-status"],
            capture_output=True,
            text=True,
            timeout=8,
        )
        output = (proc.stdout or proc.stderr or "").strip()
        lower = output.lower()

        if "access is denied" in lower or "administrative" in lower or proc.returncode != 0 and not output:
            return {
                "platform": "Windows",
                "tool": "BitLocker",
                "summary": "Administrator privileges required to query BitLocker status (`manage-bde -status`).",
                "raw_output": output or "Access Denied. Run terminal as Administrator to inspect BitLocker.",
            }

        if "protection on" in lower or "percentage encrypted: 100" in lower:
            summary = "BitLocker Protection is ON (Volume encrypted)."
        elif "protection off" in lower or "fully decrypted" in lower:
            summary = "BitLocker Protection is OFF (Volume not encrypted)."
        else:
            summary = "BitLocker status retrieved (see details below)."

        return {
            "platform": "Windows",
            "tool": "BitLocker",
            "summary": summary,
            "raw_output": output,
        }
    except FileNotFoundError:
        return {
            "platform": "Windows",
            "tool": "BitLocker",
            "summary": "`manage-bde` tool not found (BitLocker may not be available on this Windows edition).",
            "raw_output": "",
        }
    except Exception as exc:
        return {
            "platform": "Windows",
            "tool": "BitLocker",
            "summary": f"Could not check BitLocker: {exc}",
            "raw_output": "",
        }
