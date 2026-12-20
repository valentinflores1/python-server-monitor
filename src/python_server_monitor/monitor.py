import psutil, time, platform, socket, datetime

def get_cpu_usage(interval: float = 1.0) -> float:
    return psutil.cpu_percent(interval=interval)

def is_cpu_over_limit(cpu_usage: float, limit: float) -> bool:
    return cpu_usage > limit

def get_memory_usage() -> dict:
    memory = psutil.virtual_memory()
    return {
        'total' : memory.total,
        'available' : memory.available,
        'used' : memory.used,
        'usage_percent'    : memory.percent
    }

def get_disk_usage(path: str = "/") -> dict:
    disk = psutil.disk_usage(path)
    return {
        'total' : disk.total,
        'used' : disk.used,
        'free' : disk.free,
        'usage_percent' : disk.percent
    }

def get_processes(limit: int = 5,  interval: float = 1.0) -> list[dict]:
    processes = []
    attrs = [
        'pid', 
        'name', 
        'username',
        'memory_percent', 
        'memory_info'
    ]
    active_processes = list(psutil.process_iter(attrs=attrs))

    for proc in active_processes:
        try:
            proc.cpu_percent()
        except(psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    
    time.sleep(interval)

    for proc in active_processes:
        try:
            info = proc.info.copy()
            info['cpu_percent'] = proc.cpu_percent()
            mem_info = info.pop('memory_info', None)
            info['memory_rss'] = mem_info.rss if mem_info else None
            processes.append(info)

        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    processes.sort(key= lambda p: p['cpu_percent'], reverse=True)

    return processes[:limit]

def get_network_usage() -> dict[str, dict]:
    network = psutil.net_io_counters(pernic=True)
    return {
        interface: stats._asdict()
        for interface, stats in network.items()
    }

def get_system_info() -> dict:
    boot_timestamp = psutil.boot_time()
    boot_datetime = datetime.datetime.fromtimestamp(boot_timestamp)

    return {
        'hostname' : socket.gethostname(),
        'operating_system' : platform.system(),
        'kernel_release':  platform.release(),
        'architecture' : platform.machine(),
        'processor' : platform.processor(),
        'boot_time' : boot_datetime.strftime("%Y-%m-%d %H:%M:%S")
    }