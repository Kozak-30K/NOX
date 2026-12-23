
import json
from pathlib import Path


class JSONStore:

    def __init__(self):

        # Locate the NOX project root
        self.project_root = Path(__file__).resolve().parent.parent

        # Define the output directory
        self.output_dir = self.project_root / "output"

        # Define the snapshot file
        self.file_path = self.output_dir / "network_snapshot.json"

    def save(self, snapshot):

        # Ensure output directory exists
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Convert snapshot into formatted JSON
        json_data = json.dumps(
            snapshot,
            indent=4,
            ensure_ascii=False
        )

        # Write the latest snapshot (overwrites previous file)
        self.file_path.write_text(
            json_data,
            encoding="utf-8"
        )

        return self.file_path
