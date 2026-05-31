from __future__ import annotations

import shutil
import subprocess
from datetime import datetime, timezone
from typing import Any

import psutil


def _round(value: float, digits: int = 2) -> float:
    return round(float(value), digits)


def parse_nvidia_smi_csv(output: str) -> list[dict[str, float | str | None]]:
    """Parse nvidia-smi CSV output into dashboard-friendly GPU metrics."""
    gpus: list[dict[str, float | str | None]] = []
    for line in output.splitlines():
        if not line.strip():
            continue
        parts = [part.strip() for part in line.split(",")]
        if len(parts) < 6:
            continue

        name = parts[0]
        temperature_c = _parse_float(parts[1])
        utilization_percent = _parse_float(parts[2])
        power_draw_w = _parse_float(parts[3])
        memory_used_mb = _parse_float(parts[4])
        memory_total_mb = _parse_float(parts[5])
        memory_percent = None
        if memory_used_mb is not None and memory_total_mb:
            memory_percent = _round((memory_used_mb / memory_total_mb) * 100)

        gpus.append(
            {
                "name": name,
                "temperature_c": temperature_c,
                "utilization_percent": utilization_percent,
                "power_draw_w": power_draw_w,
                "memory_used_mb": memory_used_mb,
                "memory_total_mb": memory_total_mb,
                "memory_percent": memory_percent,
            }
        )
    return gpus


def _parse_float(value: str) -> float | None:
    cleaned = value.strip()
    if cleaned in {"", "[N/A]", "N/A", "Not Supported"}:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def get_gpu_metrics() -> list[dict[str, float | str | None]]:
    """Return NVIDIA GPU metrics when nvidia-smi is available, else an empty list."""
    nvidia_smi = shutil.which("nvidia-smi") or shutil.which("nvidia-smi.exe")
    if not nvidia_smi:
        return []

    command = [
        nvidia_smi,
        "--query-gpu=name,temperature.gpu,utilization.gpu,power.draw,memory.used,memory.total",
        "--format=csv,noheader,nounits",
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=2, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return []

    if result.returncode != 0:
        return []
    return parse_nvidia_smi_csv(result.stdout)


def get_system_metrics() -> dict[str, Any]:
    """Collect current CPU, RAM, disk, and GPU metrics."""
    cpu_percent = psutil.cpu_percent(interval=0.1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "cpu": {
            "percent": _round(cpu_percent),
            "cores_physical": psutil.cpu_count(logical=False),
            "cores_logical": psutil.cpu_count(logical=True),
        },
        "ram": {
            "percent": _round(memory.percent),
            "used_gb": _round(memory.used / (1024**3)),
            "total_gb": _round(memory.total / (1024**3)),
            "available_gb": _round(memory.available / (1024**3)),
        },
        "disk": {
            "percent": _round(disk.percent),
            "used_gb": _round(disk.used / (1024**3)),
            "total_gb": _round(disk.total / (1024**3)),
            "free_gb": _round(disk.free / (1024**3)),
        },
        "gpu": get_gpu_metrics(),
    }
