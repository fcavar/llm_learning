"""Command-line entry point for the cover letter assistant."""

import argparse
import json
import sys

from pathlib import Path
from urllib.error import URLError

from .job_analysis import read_job_description_from_url
from .letter_draft import create_cover_letter
from .profile import load_profile


def parse_arguments() -> argparse.Namespace:
    """Read the job posting URL and destination for the draft."""
    parser = argparse.ArgumentParser(description="Create a cover letter from a job posting URL.")
    parser.add_argument("--url", required=True, help="URL of the job posting")
    parser.add_argument(
        "--output", type=Path, default=Path("output/cover_letter.txt"),
        help="Destination for the draft (default: output/cover_letter.txt)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_arguments()
    profile_path = Path("data/profile/profile.json")

    try:
        profile = load_profile(profile_path)
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        print(f"Could not load profile {profile_path}: {error}", file=sys.stderr)
        return 1

    try:
        job_text = read_job_description_from_url(args.url)
    except (URLError, TimeoutError, ValueError, OSError) as error:
        print(f"Could not load the job posting: {error}", file=sys.stderr)
        return 1

    print("Generating cover letter with the local model...")
    try:
        cover_letter = create_cover_letter(profile, job_text).strip()
    except (URLError, TimeoutError, OSError, ValueError, KeyError) as error:
        print(f"Could not generate the cover letter: {error}", file=sys.stderr)
        return 1

    if not cover_letter:
        print("The model returned an empty cover letter.", file=sys.stderr)
        return 1

    print("\nCover letter draft:\n")
    print(cover_letter)
    try:
        with args.output.open("x", encoding="utf-8") as file:
            file.write(cover_letter + "\n")
    except FileExistsError:
        print(f"Output file already exists: {args.output}. Choose another path with --output.", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"Could not save the cover letter: {error}", file=sys.stderr)
        return 1

    print(f"\nDraft saved to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
