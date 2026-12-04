"""Module 3: Storage Analysis — Partitions, SSD/HDD & SATA/NVMe."""

import json
import platform
import subprocess
import psutil


def _bytes_to_gb(num_bytes: int) -> float:
    return round(num_bytes / (1024 ** 3), 2)


def get_partitions() -> list[dict]:
    """Return mounted storage partitions and capacity metrics."""
    partitions = []
    for part in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(part.mountpoint)
        except (PermissionError, OSError):
            continue
        partitions.append({
            "device": part.device,
            "mountpoint": part.mountpoint,
            "fstype": part.fstype,
            "total_gb": _bytes_to_gb(usage.total),
            "used_gb": _bytes_to_gb(usage.used),
            "free_gb": _bytes_to_gb(usage.free),
            "percent": usage.percent,
        })
    return partitions


def get_physical_disks() -> list[dict]:
    """Query physical disk type (SSD/HDD) and bus interface (NVMe/SATA) on Windows."""
    if platform.system() != "Windows":
        return []
    cmd = [
        "powershell",
        "-NoProfile",
        "-Command",
        "Get-PhysicalDisk | Select-Object FriendlyName, MediaType, BusType, Size | ConvertTo-Json",
    ]
    try:
        out = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL, timeout=5).strip()
        if not out:
            return []
        data = json.loads(out)
        disks = data if isinstance(data, list) else [data]
        for d in disks:
            if isinstance(d.get("Size"), (int, float)):
                d["SizeGB"] = _bytes_to_gb(int(d["Size"]))
        return disks
    except Exception:
        return []
