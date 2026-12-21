import json
import pathlib
from datetime import datetime, timezone


def save_report(report: dict, output_dir: pathlib.Path = pathlib.Path("reports")) -> str:
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filename = f"server_report_{timestamp}.json"

    file_path = output_dir / filename

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    return str(file_path)
