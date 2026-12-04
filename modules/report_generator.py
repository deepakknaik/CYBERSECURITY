"""Module 8: System Security & Hardware Report Generator."""

from datetime import datetime
from pathlib import Path

from modules.cpu_monitor import get_cpu_info
from modules.encryption_checker import check_disk_encryption
from modules.memory_monitor import get_memory_info
from modules.os_inspector import get_os_info
from modules.storage_analyzer import get_partitions, get_physical_disks

REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"


def build_report_text() -> str:
    """Collect data from all monitoring modules into a formatted text report."""
    cpu = get_cpu_info()
    mem = get_memory_info()
    os_info = get_os_info()
    partitions = get_partitions()
    disks = get_physical_disks()
    enc = check_disk_encryption()

    lines = [
        "============================================================",
        "       CYBERGUARD — SYSTEM SECURITY & HARDWARE REPORT       ",
        "============================================================",
        f"Generated At : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "--- 1. OPERATING SYSTEM & BOOT ---",
        f"OS           : {os_info['system']} {os_info['release']} ({os_info['architecture']})",
        f"Hostname     : {os_info['hostname']}",
        f"Last Boot    : {os_info['boot_time']}",
        f"Secure Boot  : {os_info['secure_boot']}",
        "",
        "--- 2. CPU ARCHITECTURE ---",
        f"Processor    : {cpu['processor']}",
        f"Cores        : {cpu['physical_cores']} physical / {cpu['logical_cores']} logical",
        f"Clock Rate   : {cpu['current_mhz']} MHz",
        f"CPU Usage    : {cpu['usage_percent']}%",
        "",
        "--- 3. MEMORY (VOLATILE RAM) ---",
        f"Total RAM    : {mem['total_gb']} GB",
        f"Used RAM     : {mem['used_gb']} GB ({mem['percent']}%)",
        f"Available    : {mem['available_gb']} GB",
        "",
        "--- 4. STORAGE DEVICES (PERSISTENT) ---",
    ]
    for p in partitions:
        lines.append(
            f"Partition {p['device']} ({p['fstype']}): {p['used_gb']} / {p['total_gb']} GB ({p['percent']}%)"
        )
    for d in disks:
        lines.append(
            f"Physical Disk: {d.get('FriendlyName', 'Unknown')} | Type: {d.get('MediaType', '?')} | Bus: {d.get('BusType', '?')}"
        )

    lines.extend([
        "",
        "--- 5. DISK ENCRYPTION ---",
        f"Tool         : {enc['tool']}",
        f"Status       : {enc['summary']}",
        "",
        "--- 6. SECURITY OBSERVATIONS ---",
        "- Keep OS & firmware (BIOS/UEFI) updated and Secure Boot enabled.",
        "- Enable full-disk encryption (BitLocker on Windows / LUKS on Linux) to protect persistent storage.",
        "- Maintain offline backups to protect against ransomware.",
        "============================================================",
    ])
    return "\n".join(lines)


def save_report() -> tuple[Path, str]:
    """Write the report to reports/ and return (path, content)."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    content = build_report_text()
    filename = f"cyberguard_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    path = REPORTS_DIR / filename
    path.write_text(content, encoding="utf-8")
    return path, content
