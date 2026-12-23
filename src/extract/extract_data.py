
import json
from pathlib import Path


def extract_raw_matches(raw_dir):
    """Read saved Bundesliga JSON files."""

    raw_dir = Path(raw_dir)
    all_matches = {}

    files = sorted(raw_dir.glob("*.json"))

    for file_path in files:
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                data = json.load(file)

            if not isinstance(data, list):
                raise ValueError("Expected a JSON list")

            all_matches[file_path.stem] = data

            print(f"{file_path.name}: {len(data)} matches")

        except (json.JSONDecodeError, OSError, ValueError) as error:
            print(f"Error reading {file_path.name}: {error}")
            raise

    return all_matches
