"""Module 2: Memory Analysis & Memory Hierarchy."""

import psutil


def _bytes_to_gb(num_bytes: int) -> float:
    return round(num_bytes / (1024 ** 3), 2)


def get_memory_info() -> dict:
    """Collect live volatile RAM (DRAM) utilization."""
    mem = psutil.virtual_memory()
    return {
        "total_gb": _bytes_to_gb(mem.total),
        "used_gb": _bytes_to_gb(mem.used),
        "available_gb": _bytes_to_gb(mem.available),
        "percent": mem.percent,
    }


def get_memory_hierarchy() -> list[dict]:
    """Return educational summary of the computer memory hierarchy."""
    return [
        {"Level": "1. Registers", "Type": "Inside CPU", "Volatility": "Volatile", "Speed / Size": "Fastest / Smallest"},
        {"Level": "2. Cache (L1/L2/L3)", "Type": "SRAM", "Volatility": "Volatile", "Speed / Size": "Very Fast / Small"},
        {"Level": "3. Main Memory (RAM)", "Type": "DRAM", "Volatility": "Volatile", "Speed / Size": "Fast / Medium (GBs)"},
        {"Level": "4. ROM / Flash", "Type": "Firmware (BIOS/UEFI)", "Volatility": "Non-Volatile", "Speed / Size": "Slow / Small"},
        {"Level": "5. Secondary Storage", "Type": "SSD / HDD", "Volatility": "Non-Volatile", "Speed / Size": "Slowest / Largest (TBs)"},
    ]
