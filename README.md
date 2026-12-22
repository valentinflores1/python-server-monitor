# Python Server Monitor

A Python script that collects server metrics (CPU, memory, disk, processes, network and system information) and saves them as a JSON report with a UTC timestamp.

## What it measures

| Section     | Content                                                                  |
|-------------|--------------------------------------------------------------------------|
| `system`    | Hostname, operating system, kernel, architecture, processor, boot time   |
| `cpu`       | Usage percentage                                                         |
| `memory`    | Total, available, used and usage percentage                              |
| `disk`      | Total, used, free and usage percentage of the filesystem root            |
| `processes` | Top 5 processes by CPU usage (pid, name, user, CPU, memory)              |
| `network`   | Byte, packet and error counters per interface                            |

## Requirements

- Python 3.14 or higher
- [psutil](https://github.com/giampaolo/psutil)

## Installation

```bash
git clone https://github.com/valentinflores1/python-server-monitor.git
cd python-server-monitor
```

With [uv](https://docs.astral.sh/uv/):

```bash
uv sync
```

Or with pip:

```bash
python -m venv .venv
source .venv/bin/activate   # on Windows: .venv\Scripts\activate
pip install -e .
```

## Usage

```bash
python -m python_server_monitor.main
```

(or `uv run python -m python_server_monitor.main`)

The report is printed to the console and saved to `reports/server_report_<YYYYMMDD_HHMMSS>.json`. The folder is created if it does not exist, and the time in the file name is in UTC.

A run takes about 1 second, because the CPU and process measurements each need a sampling interval and run in parallel.

### Example output

```json
{
  "metadata": {
    "project": "Python Server Monitor",
    "timestamp": "2026-12-21T18:15:32.100277+00:00"
  },
  "system": {
    "hostname": "my-server",
    "operating_system": "Linux",
    "kernel_release": "6.8.0",
    "architecture": "x86_64",
    "processor": "x86_64",
    "boot_time": "2026-12-21 18:15:17"
  },
  "cpu": {
    "usage_percent": 1.0
  },
  "memory": {
    "total": 8413249536,
    "available": 8041828352,
    "used": 371421184,
    "usage_percent": 4.4
  },
  "disk": {
    "total": 270553174016,
    "used": 13042163712,
    "free": 64427655168,
    "usage_percent": 16.8
  },
  "processes": [
    {
      "name": "python",
      "pid": 405,
      "memory_percent": 1.93,
      "username": "root",
      "cpu_percent": 1.0,
      "memory_rss": 162680832
    }
  ],
  "network": {
    "eth0": {
      "bytes_sent": 260759,
      "bytes_recv": 213221,
      "packets_sent": 242,
      "packets_recv": 228,
      "errin": 0,
      "errout": 0,
      "dropin": 0,
      "dropout": 0
    }
  }
}
```

Memory, disk and network values are in bytes. `boot_time` and `timestamp` are in UTC.

## Project structure

```
src/python_server_monitor/
├── main.py       # orchestrates data collection and saves the report
├── monitor.py    # functions that query the system through psutil
└── reporter.py   # serializes the report to JSON
tests/
├── test_main.py
├── test_monitor.py
└── test_reporter.py
```

## Tests

```bash
uv run pytest
```

With coverage:

```bash
uv run pytest --cov=python_server_monitor
```

The tests mock `psutil`, so they do not depend on the machine or its time zone.

## Design decisions

- **Separation of concerns:** `monitor` queries the system, `reporter` persists the data and `main` orchestrates.
- **Input validation:** functions validate type and range (for example, they reject `bool` where a number is expected).
- **Disappearing processes:** if a process exits or denies access while being measured, it is skipped instead of breaking the report.
- **Everything in UTC:** the report timestamp, the file name and the boot time all use the same time zone.

## License

This project is licensed under the [MIT License](LICENSE).