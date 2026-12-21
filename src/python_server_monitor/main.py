import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from python_server_monitor import monitor, reporter


def main():
    project_name = "Python Server Monitor"
    date = datetime.now(timezone.utc).isoformat()

    with ThreadPoolExecutor(max_workers=2) as pool:
        cpu_future = pool.submit(monitor.get_cpu_usage)
        processes_future = pool.submit(monitor.get_processes)

        ram_usage = monitor.get_memory_usage()
        disk_usage = monitor.get_disk_usage()
        network_usage = monitor.get_network_usage()
        system_info = monitor.get_system_info()

        cpu_usage = cpu_future.result()
        top_processes = processes_future.result()

    report = {
        'metadata': {
            'project': project_name,
            'timestamp': date,
        },
        'system': system_info,
        'cpu': {'usage_percent': cpu_usage},
        'memory': ram_usage,
        'disk': disk_usage,
        'processes': top_processes,
        'network': network_usage,
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))

    report_path = reporter.save_report(report)
    print(f"Report saved: {report_path}")


if __name__ == "__main__":
    main()