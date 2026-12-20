import json
from pathlib import Path
from python_server_monitor.reporter import save_report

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
