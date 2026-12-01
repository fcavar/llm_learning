"""Command-line entry point for the application assistant."""

import argparse

from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from urllib.error import URLError

from .job_analysis import (
    analyze_skills,
    extract_job_sections,
    read_job_description_from_file,
    read_job_description_from_url,
    save_analysis,
)
from .profile import load_profile


def display_skills(title: str, skills: list[str]) -> None:
    """Display a list of skills with a title."""
    if skills:
        print(f"\n{title}:")
        for skill in skills:
            print(f"- {skill}")
    else:
        print(f"\nNo {title.lower()} found.")


# Function to parse command-line arguments
def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments."""
    # Create an argument parser with a description of the program
    parser = argparse.ArgumentParser(
        description="Read an applicant profile and a job description."
    )

    # Create a mutually exclusive group for the source of the job description
    source_group = parser.add_mutually_exclusive_group()
    source_group.add_argument("--url", help="URL of a job posting")
    source_group.add_argument("--file", help="Path to a job description file")

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("output/analysis.json"),
        help="Path for the analysis JSON (default: output/analysis.json)",
    )
    parser.add_argument("--show-job", action="store_true", help="Display the job description text")

    return parser.parse_args()


# Function to load a job description based on command-line arguments
def read_job_description(args) -> Optional[tuple[str, str]]:
    """Load a job description from a file or URL based on command-line arguments."""
    try:
        if args.url:
            source = args.url
            job_description = read_job_description_from_url(source)
        elif args.file:
            source = args.file
            job_description = read_job_description_from_file(Path(source))
        # If no URL or file is provided, use a default job description
        else:
            source = "data/job_descriptions/example.txt"
            job_description = read_job_description_from_file(Path(source))

        return job_description, str(source)
    except FileNotFoundError as error:
        print(f"Job description not found: {error.filename}")
        return
    except (URLError, TimeoutError, ValueError, OSError) as error:
        print(f"Could not load the job posting: {error}")
        return


# Main function to run the application
def main() -> None:
    # Parse command-line arguments
    args = parse_arguments()

    # Load the applicant profile
    profile_path = Path("data/profile/profile.json")
    try:
        profile = load_profile(profile_path)
    except FileNotFoundError:
        print(f"Profile file not found: {profile_path}")
        print(
            "Run the program from the project directory and create your profile there."
        )
        return

    # Find and display profile skills
    profile_skills = profile["skills"]
    display_skills(f"Skills of {profile['name']}'s profile", profile_skills)

    # Load the job description from a file or URL
    result_job_description = read_job_description(args)
    if result_job_description is None:
        print("No job description could be loaded.")
        return
    job_description, source = result_job_description

    # Extract and display the relevant sections of the job description
    job_sections = extract_job_sections(job_description)
    # Compare job_sections with job_description to check if they are the same
    if job_sections == job_description:
        print("\nNo specific job sections found; using the full page text.")

    # If the --show-job flag is set, display the extracted job sections
    if args.show_job:
        print("\nExtracted job sections:")
        print(job_sections)

    # Save the analysis results to a JSON file
    analysis = analyze_skills(profile_skills, job_sections)
    analysis["created_at"] = datetime.now(timezone.utc).isoformat()
    analysis["source"] = source
    try:
        save_analysis(args.output, analysis)
    except FileExistsError:
        print(f"Analysis file already exists: {args.output}.\nChoose a different output path with \"--output\".")
        return
    except OSError as error:
        print(f"Could not save the analysis: {error}")
        return
    print(f"\nAnalysis saved to {args.output}")

    # Display matching skills
    display_skills("Matched skills", analysis["matched_skills"])

    # Display unmatched skills
    display_skills("Unmatched skills", analysis["unmatched_skills"])

if __name__ == "__main__":
    main()
