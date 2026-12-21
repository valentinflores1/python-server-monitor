from datetime import datetime, timedelta
from unittest.mock import patch
from python_server_monitor import main


def test_main():
    with (
        patch("python_server_monitor.main.monitor.get_cpu_usage", return_value=25.5),
        patch("python_server_monitor.main.monitor.get_memory_usage", return_value={"usage_percent": 60.0}),
        patch("python_server_monitor.main.monitor.get_disk_usage", return_value={"usage_percent": 40.0}),
        patch("python_server_monitor.main.monitor.get_processes", return_value=[]),
        patch("python_server_monitor.main.monitor.get_network_usage", return_value={}),
        patch("python_server_monitor.main.monitor.get_system_info", return_value={"hostname": "test-server"}),
        patch("python_server_monitor.main.reporter.save_report", return_value="reports/test.json") as mock_save,
    ):
        main.main()

    report = mock_save.call_args.args[0]

    assert report["cpu"]["usage_percent"] == 25.5
    assert report["memory"]["usage_percent"] == 60.0
    assert report["disk"]["usage_percent"] == 40.0
    assert report["processes"] == []
    assert report["network"] == {}
    assert report["system"]["hostname"] == "test-server"

    assert report["metadata"]["project"] == "Python Server Monitor"

    timestamp = datetime.fromisoformat(report["metadata"]["timestamp"])
    assert timestamp.tzinfo is not None
    assert timestamp.utcoffset() == timedelta(0)

    mock_save.assert_called_once()
