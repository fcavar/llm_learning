"""Read job descriptions from text files or web pages."""

import json
import re

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen


# Define skill aliases for matching
SKILL_ALIASES = {
    "data analysis": ["Datenanalyse"],
}


# Class to parse HTML and extract visible text
class PageTextParser(HTMLParser):
    """Collect visible text while skipping scripts and styles."""
    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden_depth = 0

    # Override method to handle data
    def handle_data(self, data):
        if not self.hidden_depth and data.strip():
            self.parts.append(" ".join(data.split()))

    # Override method to handle end tags
    def handle_endtag(self, tag):
        if tag in {"script", "style", "noscript"} and self.hidden_depth:
            self.hidden_depth -= 1

    # Override methods to handle HTML tags and data
    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "noscript"}:
            self.hidden_depth += 1
# 
def analyze_skills(skills: list[str], required_skills: str) -> dict:
    """Analyze skills against job text and return a dictionary of results."""
    matched_skills = find_matched_skills(skills, required_skills)
    unmatched_skills = find_unmatched_skills(skills, matched_skills)

    return {
        "matched_skills": matched_skills,
        "unmatched_skills": unmatched_skills,
    }


# Function to extract job sections
def extract_job_sections(job_text: str) -> str:
    """Extract tasks and requirements from a job posting."""
    start = job_text.find("Deine Aufgaben:")
    end = job_text.find("Das bieten wir Dir:", start)

    # Check whether both headings were found.
    if start == -1 or end == -1:
        return job_text

    # Return the text between start and end.
    return job_text[start:end].strip()


# Function to find matching skills in job text
def find_matched_skills(skills: list[str], job_text: str) -> list[str]:
    """Return profile skills mentioned in the job text, ignoring case."""
    matches = []
    for skill in skills:
        # Skip empty skills
        if not skill.strip():
            continue
        # Use regex to match whole words, ignoring case
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"
        if re.search(pattern, job_text, flags=re.IGNORECASE):
            matches.append(skill)
        else:
            # Check for aliases if the skill itself is not found
            for alias in SKILL_ALIASES.get(skill.casefold(), []):
                alias_pattern = r"(?<!\w)" + re.escape(alias) + r"(?!\w)"
                if re.search(alias_pattern, job_text, flags=re.IGNORECASE):
                    matches.append(skill)
                    break
    return matches


# Function to find unmatched skills
def find_unmatched_skills(skills: list[str], matching_skills: list[str]) -> list[str]:
    """Return profile skills not mentioned in the job text."""
    unmatched = []
    for skill in skills:
        if skill not in matching_skills:
            unmatched.append(skill)
    return unmatched


# Function to load job descriptions from a file
def read_job_description_from_file(file_path: Path) -> str:
    """Return the contents of a UTF-8 encoded job description."""
    return file_path.read_text(encoding="utf-8")


# Function to load job descriptions from a URL
def read_job_description_from_url(url: str) -> str:
    """Fetch an HTTP(S) page and extract its text."""
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Enter a complete HTTP or HTTPS URL.")

    # Use a User-Agent header to avoid being blocked by some websites
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=15) as response:
        if response.headers.get_content_type() != "text/html":
            raise ValueError("The URL did not return an HTML page.")
        encoding = response.headers.get_content_charset() or "utf-8"
        html = response.read().decode(encoding, errors="replace")

    # Parse the HTML and extract visible text
    parser = PageTextParser()
    parser.feed(html)
    text = "\n".join(parser.parts)
    if not text:
        raise ValueError("No page text was found.")
    return text


# Function to save analysis results
def save_analysis(file_path: Path, analysis: dict) -> None:
    """Save an analysis as a UTF-8 encoded JSON file."""
    # Save the analysis dictionary as a JSON file with indentation and UTF-8 encoding.
    json_text = json.dumps(analysis, indent=2, ensure_ascii=False)

    # Use "x" mode to create the file only if it does not already exist, preventing overwriting
    with file_path.open("x", encoding="utf-8") as file:
        file.write(json_text)
