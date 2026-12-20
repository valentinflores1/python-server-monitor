import python_server_monitor.monitor as monitor, python_server_monitor.reporter as reporter
from datetime import datetime, timezone


def main():
    project_name = "Python Server Monitor"
    date = datetime.now(timezone.utc).isoformat()

    cpu_usage = monitor.get_cpu_usage()
    ram_usage = monitor.get_memory_usage()
    disk_usage = monitor.get_disk_usage()
    top_processes = monitor.get_processes()
    network_usage = monitor.get_network_usage()
    system_info = monitor.get_system_info()

    report = {
        'metadata': {
            'project' : project_name, 
            'timestamp' : date
            },
            'system' : system_info,
            'cpu' : cpu_usage,
            'memory' : ram_usage,
            'disk' : disk_usage,
            'processes' : top_processes,
            'network' : network_usage
    }
    print(report)

    report_path = reporter.save_report(report)
    print(f"Report saved: {report_path}")

if __name__ == "__main__":
    main()