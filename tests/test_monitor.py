from unittest.mock import patch, MagicMock
from python_server_monitor import monitor
import pytest
from python_server_monitor.monitor import get_processes, get_cpu_usage, get_disk_usage
from pathlib import Path

@pytest.mark.parametrize("interval", [0, -1, -0.5])
def test_get_cpu_usage_rejects_invalid_interval(interval):
    with pytest.raises(ValueError, match="interval must be greater than 0"):
        get_cpu_usage(interval=interval)


@pytest.mark.parametrize("interval", ["1", None, True])
def test_get_cpu_usage_rejects_invalid_interval_type(interval):
    with pytest.raises(TypeError, match="interval must be a number"):
        get_cpu_usage(interval=interval)

def test_get_cpu_usage():
    with patch("python_server_monitor.monitor.psutil.cpu_percent", return_value=35.5) as mock_cpu:
        result = monitor.get_cpu_usage(interval=1.0)

    assert result == 35.5
    mock_cpu.assert_called_once_with(interval=1.0)

def test_get_memory_usage():
    mock_memory = MagicMock()
    mock_memory.total = 16000
    mock_memory.available = 8000
    mock_memory.used = 8000
    mock_memory.percent = 50.0

    with patch(
        "python_server_monitor.monitor.psutil.virtual_memory",
        return_value=mock_memory
    ):
        result = monitor.get_memory_usage()

    assert result == {
        "total": 16000,
        "available": 8000,
        "used": 8000,
        "usage_percent": 50.0
    }

@pytest.mark.parametrize("path", [123, None, True, []])
def test_get_disk_usage_rejects_invalid_path_type(path):
    with pytest.raises(TypeError, match="path must be a string or Path"):
        get_disk_usage(path)


@pytest.mark.parametrize("path", ["", " "])
def test_get_disk_usage_rejects_empty_path(path):
    with pytest.raises(ValueError, match="path must not be empty"):
        get_disk_usage(path)

def test_get_disk_usage():
    mock_disk = MagicMock()
    mock_disk.total = 100000
    mock_disk.used = 40000
    mock_disk.free = 60000
    mock_disk.percent = 40.0

    with patch(
        "python_server_monitor.monitor.psutil.disk_usage",
        return_value=mock_disk
    ) as mock_usage:
        result = monitor.get_disk_usage("/")

    mock_usage.assert_called_once_with("/")
    assert result["total"] == 100000
    assert result["usage_percent"] == 40.0

def test_get_disk_usage_uses_default_path():
    mock_disk = MagicMock(total=100, used=40, free=60, percent=40.0)

    with patch(
        "python_server_monitor.monitor.psutil.disk_usage",
        return_value=mock_disk
    ) as mock_usage:
        monitor.get_disk_usage()

    mock_usage.assert_called_once_with(str(monitor.DEFAULT_DISK_PATH))


def test_get_disk_usage_accepts_path_object():
    mock_disk = MagicMock(total=100, used=40, free=60, percent=40.0)

    with patch(
        "python_server_monitor.monitor.psutil.disk_usage",
        return_value=mock_disk
    ) as mock_usage:
        monitor.get_disk_usage(Path("/tmp"))

    mock_usage.assert_called_once_with(str(Path("/tmp")))

def test_get_network_usage():
    mock_stats = MagicMock()
    mock_stats._asdict.return_value = {
        "bytes_sent": 1000,
        "bytes_recv": 2000
    }

    with patch(
        "python_server_monitor.monitor.psutil.net_io_counters",
        return_value={"eth0": mock_stats}
    ) as mock_network:
        result = monitor.get_network_usage()

    mock_network.assert_called_once_with(pernic=True)

    assert result == {
        "eth0": {
            "bytes_sent": 1000,
            "bytes_recv": 2000
        }
    }


def test_get_system_info():
    with (
        patch("python_server_monitor.monitor.socket.gethostname", return_value="test-server"),
        patch("python_server_monitor.monitor.platform.system", return_value="Linux"),
        patch("python_server_monitor.monitor.platform.release", return_value="6.8.0"),
        patch("python_server_monitor.monitor.platform.machine", return_value="x86_64"),
        patch("python_server_monitor.monitor.platform.processor", return_value="CPU Test"),
        patch("python_server_monitor.monitor.psutil.boot_time", return_value=0)
    ):
        result = monitor.get_system_info()

    assert result["hostname"] == "test-server"
    assert result["operating_system"] == "Linux"
    assert result["kernel_release"] == "6.8.0"
    assert result["architecture"] == "x86_64"
    assert result["processor"] == "CPU Test"
    assert result["boot_time"] == "1970-01-01 00:00:00"


@pytest.mark.parametrize("limit", [-1, -5])
def test_get_processes_rejects_negative_limit(limit):
    with pytest.raises(ValueError, match="limit must be greater than or equal to 0"):
        get_processes(limit=limit)


@pytest.mark.parametrize("limit", ["5", 2.5, True])
def test_get_processes_rejects_invalid_limit_type(limit):
    with pytest.raises(TypeError, match="limit must be an integer"):
        get_processes(limit=limit)

@pytest.mark.parametrize("interval", [0, -1, -0.5])
def test_get_processes_rejects_invalid_interval(interval):
    with pytest.raises(ValueError, match="interval must be greater than 0"):
        get_processes(interval=interval)


@pytest.mark.parametrize("interval", ["1", None, True])
def test_get_processes_rejects_invalid_interval_type(interval):
    with pytest.raises(TypeError, match="interval must be a number"):
        get_processes(interval=interval)

def test_get_processes_returns_empty_list_when_limit_is_zero():
    assert get_processes(limit=0) == []

def test_get_processes_sorting_and_limit():
    processes = []

    cpu_values = [10.0, 80.0, 40.0]

    for i, cpu_value in enumerate(cpu_values):
        proc = MagicMock()

        proc.info = {
            "pid": i + 1,
            "name": f"process_{i + 1}",
            "username": "test_user",
            "memory_percent": 5.0,
            "memory_info": MagicMock(rss=1000)
        }

        proc.cpu_percent.return_value = cpu_value
        processes.append(proc)

    with (
        patch(
            "python_server_monitor.monitor.psutil.process_iter",
            return_value=processes
        ),
        patch("python_server_monitor.monitor.time.sleep")
    ):
        result = monitor.get_processes(limit=2, interval=1.0)

    assert len(result) == 2
    assert result[0]["cpu_percent"] == 80.0
    assert result[1]["cpu_percent"] == 40.0
    assert result[0]["memory_rss"] == 1000


def test_get_processes_skips_disappeared_process():
    process = MagicMock()

    process.info = {
        "pid": 123,
        "name": "test_process",
        "username": "test_user",
        "memory_percent": 5.0,
        "memory_info": MagicMock(rss=1000)
    }

    process.cpu_percent.side_effect = [
        0.0,
        monitor.psutil.NoSuchProcess(123)
    ]

    with (
        patch(
            "python_server_monitor.monitor.psutil.process_iter",
            return_value=[process]
        ),
        patch("python_server_monitor.monitor.time.sleep")
    ):
        result = monitor.get_processes()

    assert result == []

def test_get_processes_skips_access_denied():
    process = MagicMock()

    process.cpu_percent.side_effect = [
        0.0,
        monitor.psutil.AccessDenied(123)
    ]

    with (
        patch(
            "python_server_monitor.monitor.psutil.process_iter",
            return_value=[process]
        ),
        patch("python_server_monitor.monitor.time.sleep")
    ):
        result = monitor.get_processes()

    assert result == []

def test_get_processes_skips_process_during_cpu_initialization():
    process = MagicMock()

    process.cpu_percent.side_effect = monitor.psutil.AccessDenied(123)

    with (
        patch(
            "python_server_monitor.monitor.psutil.process_iter",
            return_value=[process]
        ),
        patch("python_server_monitor.monitor.time.sleep")
    ):
        result = monitor.get_processes()

    assert result == []

def test_get_processes_handles_missing_fields():
    process = MagicMock()
    process.info = {
        "pid": 1,
        "name": "restricted_process",
        "username": None,
        "memory_percent": None,
        "memory_info": None,
    }
    process.cpu_percent.return_value = 1.0

    with (
        patch(
            "python_server_monitor.monitor.psutil.process_iter",
            return_value=[process]
        ),
        patch("python_server_monitor.monitor.time.sleep")
    ):
        result = monitor.get_processes()

    assert len(result) == 1
    assert result[0]["memory_rss"] is None
    assert result[0]["username"] is None