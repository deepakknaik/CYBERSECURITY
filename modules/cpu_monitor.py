"""Module 1: CPU Monitoring & Architecture Concepts."""

import platform
import psutil


def get_cpu_info() -> dict:
    """Collect live CPU metrics and hardware specifications."""
    freq = psutil.cpu_freq()
    return {
        "processor": platform.processor() or "Unknown CPU",
        "architecture": platform.machine(),
        "physical_cores": psutil.cpu_count(logical=False) or 0,
        "logical_cores": psutil.cpu_count(logical=True) or 0,
        "current_mhz": round(freq.current, 1) if freq else 0.0,
        "max_mhz": round(freq.max, 1) if freq and freq.max else 0.0,
        "usage_percent": psutil.cpu_percent(interval=0.4),
        "per_core_percent": psutil.cpu_percent(interval=0.2, percpu=True),
    }


def simulate_instruction_cycle(a: int = 12, b: int = 5) -> list[dict]:
    """Return a step-by-step Fetch -> Decode -> Execute -> Store simulation."""
    return [
        {
            "stage": "1. FETCH",
            "component": "Control Unit (CU) + Buses + Registers",
            "detail": f"CU fetches instruction 'ADD {a}, {b}' from RAM over the Data/Address Bus into CPU Registers.",
        },
        {
            "stage": "2. DECODE",
            "component": "Control Unit (CU)",
            "detail": f"CU decodes the instruction: Opcode = ADD, Register R1 = {a}, Register R2 = {b}.",
        },
        {
            "stage": "3. EXECUTE",
            "component": "Arithmetic Logic Unit (ALU)",
            "detail": f"ALU performs arithmetic operation: {a} + {b} = {a + b}.",
        },
        {
            "stage": "4. STORE (Write Back)",
            "component": "Registers / RAM",
            "detail": f"Result ({a + b}) is stored back into Register R3 and written to RAM if needed.",
        },
    ]
