"""Load the applicant profile from a JSON file."""

import json
from pathlib import Path


def load_profile(file_path: Path) -> dict:
    """Read the file and return its contents as a Python dictionary."""
    with file_path.open("r", encoding="utf-8") as file:
        profile = json.load(file)

    return profile
