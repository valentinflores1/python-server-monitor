from unittest.mock import patch, MagicMock
from python_server_monitor import monitor


def test_get_cpu_usage():
    with patch("python_server_monitor.monitor.psutil.cpu_percent", return_value=35.5) as mock_cpu:
        result = monitor.get_cpu_usage(interval=1.0)

    assert result == 35.5
    mock_cpu.assert_called_once_with(interval=1.0)


def test_is_cpu_over_limit():
    assert monitor.is_cpu_over_limit(90, 80) is True
    assert monitor.is_cpu_over_limit(50, 80) is False
    assert monitor.is_cpu_over_limit(80, 80) is False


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
    assert result["boot_time"] == "1969-12-31 21:00:00"
