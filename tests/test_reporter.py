import json
from pathlib import Path
from python_server_monitor.reporter import save_report
from datetime import datetime, timezone
from unittest.mock import patch

def test_save_report(tmp_path):
    report = {
        "cpu": {
            "usage_percent": 25.5
        },
        "memory": {
            "usage_percent": 60.2
        }
    }
    file_path = save_report(report, tmp_path)

    assert Path(file_path).exists()
    assert Path(file_path).suffix == ".json"

    with open(file_path, "r", encoding="utf-8") as file:
        saved_report = json.load(file)

    assert saved_report == report

def test_save_report_filename_uses_utc(tmp_path):
    fixed = datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc)

    with patch("python_server_monitor.reporter.datetime") as mock_dt:
        mock_dt.now.return_value = fixed
        file_path = save_report({"a": 1}, tmp_path)

    assert Path(file_path).name == "server_report_20260102_030405.json"
    mock_dt.now.assert_called_once_with(timezone.utc)