import json
from pathlib import Path


class JsonStore:

    def __init__(self, output_dir="output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def save_snapshot(self, data):
        file_path = self.output_dir / "network_snapshot.json"

        file_path.write_text(
            json.dumps(data, indent=4),
            encoding="utf-8"
        )
        return file_path

    def save_processed_output(self, data):
        file_path = self.output_dir / "processed_output.json"

        file_path.write_text(
            json.dumps(data, indent=4),
            encoding="utf-8"
        )

        return file_path
    