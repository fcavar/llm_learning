import json
import pytest

from application_agent.job_analysis import (
    analyze_skills,
    extract_job_sections,
    find_matched_skills,
    find_unmatched_skills,
    read_job_description_from_file,
    save_analysis,
)


# Tests for analyze_skills
def test_analyze_skills():
    skills = ["Python", "SQL", "Java"]
    job_text = "We are looking for Python and SQL experience."

    analysis = {
        "matched_skills": ["Python", "SQL"],
        "unmatched_skills": ["Java"],
    }

    assert analyze_skills(skills, job_text) == analysis


# Tests for extract_job_sections
def test_job_sections_extracted():
    job_text = "Menu\nDeine Aufgaben:\nPython\nDas bieten wir Dir:\nUrlaub"
    expected_sections = "Deine Aufgaben:\nPython"

    sections = extract_job_sections(job_text)
    assert sections == expected_sections


def test_no_job_sections_extracted():
    job_text = "This is a job description for a Python job without any sections."
    sections = extract_job_sections(job_text)
    assert sections == job_text


# Tests for find_matched_skills
@pytest.mark.parametrize("skill", ["Data analysis", "DATA ANALYSIS", "data analysis"])
def test_alias_lookup_ignores_profile_skill_case(skill):
    assert find_matched_skills([skill], "Erfahrung mit Datenanalyse") == [skill]


@pytest.mark.parametrize("job_text", ["Datenanalyse", "DATENANALYSE", "Data analysis and Datenanalyse"])
def test_alias_matches_once_using_profile_name(job_text):
    assert find_matched_skills(["Data analysis"], job_text) == ["Data analysis"]


def test_alias_respects_word_boundaries():
    assert find_matched_skills(["Data analysis"], "Datenanalyseplattform") == []


def test_case_insensitivity():
    skills = ["Python", "sql"]
    job_text = "We are looking for PYTHON and SQL experience."

    matching_skills = find_matched_skills(skills, job_text)
    assert matching_skills == ["Python", "sql"]


def test_differentiate_similar_skills():
    skills = ["Java", "JavaScript"]
    job_text = "We are looking for JavaScript experience."

    matching_skills = find_matched_skills(skills, job_text)
    assert matching_skills == ["JavaScript"]


def test_find_matching_skills():
    skills = ["Python", "SQL", "Java"]
    job_text = "We are looking for Python and SQL experience."

    matching_skills = find_matched_skills(skills, job_text)
    assert matching_skills == ["Python", "SQL"]


# Tests for find_unmatched_skills
def test_all_skills_matched():
    skills = ["Python", "SQL"]
    matching_skills = ["Python", "SQL"]

    unmatched_skills = find_unmatched_skills(skills, matching_skills)
    assert unmatched_skills == []


def test_find_unmatched_skills():
    skills = ["Python", "SQL"]
    matching_skills = ["Python"]

    unmatched_skills = find_unmatched_skills(skills, matching_skills)
    assert unmatched_skills == ["SQL"]


# Tests for read_job_description_from_file
def test_load_job_description(tmp_path):
    job_file = tmp_path / "job_description.txt"
    job_text = "This is a test job description."
    job_file.write_text(job_text, encoding="utf-8")

    loaded_text = read_job_description_from_file(job_file)
    assert loaded_text == "This is a test job description."


def test_missing_file_path(tmp_path):
    non_existing_file = tmp_path / "non_existing_file.txt"

    with pytest.raises(FileNotFoundError):
        read_job_description_from_file(non_existing_file)


# Tests for save_analysis
def test_save_analysis_does_not_overwrite_existing_file(tmp_path):
    output_file = tmp_path / "analysis.json"
    original_text = '{"existing": true}'
    output_file.write_text(original_text, encoding="utf-8")

    with pytest.raises(FileExistsError):
        save_analysis(output_file, {"new": "data"})

    assert output_file.read_text(encoding="utf-8") == original_text


def test_save_analysis(tmp_path):
    output_file = tmp_path / "analysis.json"
    analysis = {"matching_skills": ["Python"], "note": "für dich"}

    save_analysis(output_file, analysis)
    assert analysis == json.loads(output_file.read_text(encoding="utf-8"))
