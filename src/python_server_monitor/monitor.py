import datetime
import platform
import socket
import time
from pathlib import Path

import psutil

DEFAULT_DISK_PATH = Path.home().anchor  # File system root: "/" on Linux/macOS, "C:\" on Windows.

def _validate_interval(interval) -> None:
    if isinstance(interval, bool) or not isinstance(interval, (int, float)):
        raise TypeError("interval must be a number")

    if interval <= 0:
        raise ValueError("interval must be greater than 0")

def _validate_limit(limit) -> None:
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit must be an integer")

    if limit < 0:
        raise ValueError("limit must be greater than or equal to 0")
    
def get_cpu_usage(interval: float = 1.0) -> float:
    _validate_interval(interval)
    return psutil.cpu_percent(interval=interval)

def get_memory_usage() -> dict:
    memory = psutil.virtual_memory()
    return {
        'total' : memory.total,
        'available' : memory.available,
        'used' : memory.used,
        'usage_percent'    : memory.percent
    }

def get_disk_usage(path: str | Path = DEFAULT_DISK_PATH) -> dict:
    if not isinstance(path, (str, Path)):
        raise TypeError("path must be a string or Path")

    if isinstance(path, str) and not path.strip():
        raise ValueError("path must not be empty")

    disk = psutil.disk_usage(str(path))
    return {
        'total' : disk.total,
        'used' : disk.used,
        'free' : disk.free,
        'usage_percent' : disk.percent
    }

def get_processes(limit: int = 5, interval: float = 1.0) -> list[dict]:
    _validate_limit(limit)
    _validate_interval(interval)

    if limit == 0:
        return []

    attrs = [
        'pid',
        'name',
        'username',
        'memory_percent',
        'memory_info',
    ]
    active_processes = list(psutil.process_iter(attrs=attrs))

    for proc in active_processes:
        try:
            proc.cpu_percent()
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue

    time.sleep(interval)

    processes = []
    for proc in active_processes:
        try:
            info = proc.info.copy()
            info['cpu_percent'] = proc.cpu_percent()
            mem_info = info.pop('memory_info', None)
            info['memory_rss'] = mem_info.rss if mem_info is not None else None
            processes.append(info)
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue

    processes.sort(key=lambda p: p['cpu_percent'], reverse=True)
    return processes[:limit]


def get_network_usage() -> dict[str, dict]:
    network = psutil.net_io_counters(pernic=True)
    return {
        interface: stats._asdict()
        for interface, stats in network.items()
    }

def get_system_info() -> dict:
    boot_timestamp = psutil.boot_time()
    boot_datetime = datetime.datetime.fromtimestamp(
    boot_timestamp, tz=datetime.timezone.utc
)

    return {
        'hostname' : socket.gethostname(),
        'operating_system' : platform.system(),
        'kernel_release':  platform.release(),
        'architecture' : platform.machine(),
        'processor' : platform.processor(),
        'boot_time' : boot_datetime.strftime("%Y-%m-%d %H:%M:%S")
    }