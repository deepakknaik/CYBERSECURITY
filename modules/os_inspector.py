"""Module 4: Operating System Inspection & Process Monitoring."""

from datetime import datetime
import platform
import subprocess
import psutil


def get_secure_boot_status() -> str:
    """Check UEFI Secure Boot status on Windows."""
    if platform.system() != "Windows":
        return "Check via mokutil --sb-state on Linux"
    cmd = ["powershell", "-NoProfile", "-Command", "Confirm-SecureBootUEFI"]
    try:
        out = subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT, timeout=5).strip()
        if out.lower() == "true":
            return "Enabled"
        if out.lower() == "false":
            return "Disabled"
        return out
    except subprocess.CalledProcessError as exc:
        msg = (exc.output or "").lower()
        if "not supported" in msg:
            return "Not Supported (Legacy BIOS)"
        return "Requires Administrator privileges to query UEFI"
    except Exception:
        return "Unavailable"


def get_os_info() -> dict:
    """Collect OS version, architecture, hostname, boot time, and Secure Boot status."""
    boot_ts = psutil.boot_time()
    return {
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "architecture": platform.machine(),
        "hostname": platform.node(),
        "boot_time": datetime.fromtimestamp(boot_ts).strftime("%Y-%m-%d %H:%M:%S"),
        "secure_boot": get_secure_boot_status(),
    }


def get_top_processes(limit: int = 10) -> list[dict]:
    """Return top running processes sorted by RAM usage."""
    procs = []
    for proc in psutil.process_iter(["pid", "name", "memory_info"]):
        try:
            info = proc.info
            mem_mb = round(info["memory_info"].rss / (1024 ** 2), 1) if info["memory_info"] else 0.0
            procs.append({"PID": info["pid"], "Process Name": info["name"], "RAM (MB)": mem_mb})
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    procs.sort(key=lambda item: item["RAM (MB)"], reverse=True)
    return procs[:limit]
